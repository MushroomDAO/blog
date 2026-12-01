from pathlib import Path
import json,time,platform,hashlib,traceback
out=Path(__file__).resolve().parent
r={'model':'ibm-granite/granite-docling-v2-500m','revision':'54ee27705cf09546fe711a6641a30fc65db52bf9','platform':platform.platform(),'scope':'one generated English page, greedy inference and DocLang export; not a benchmark'}
try:
 import torch,transformers
 from PIL import Image,ImageDraw,ImageFont
 from huggingface_hub import snapshot_download
 from transformers import AutoModelForImageTextToText,AutoProcessor
 from docling_core.transforms.deserializer.doclang import DocLangDocDeserializer
 r.update(torch=torch.__version__,transformers=transformers.__version__)
 im=Image.new('RGB',(768,768),'white');d=ImageDraw.Draw(im);font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',30);d.text((50,50),'Local document check',fill='black',font=font);d.text((50,120),'Invoice 42',fill='black',font=font);d.text((50,180),'Total: 123.45 USD',fill='black',font=font);im.save(out/'smoke-input.png')
 local=snapshot_download(r['model'],revision=r['revision'],allow_patterns=['*.json','*.jinja','model.safetensors']);r['snapshot']=local
 processor=AutoProcessor.from_pretrained(local);device='mps'if torch.backends.mps.is_available()else'cpu';r['device']=device
 model=AutoModelForImageTextToText.from_pretrained(local,dtype=torch.float32,attn_implementation='eager').to(device).eval()
 messages=[{'role':'user','content':[{'type':'image','image':im},{'type':'text','text':'<doclang>'}]}]
 def prepare(fine=False):return processor.apply_chat_template(messages,add_generation_prompt=True,tokenize=True,return_dict=True,return_tensors='pt',processor_kwargs={'fine_route':fine}).to(device)
 inputs=prepare()
 with torch.inference_mode():
  fine=bool(model.model.predict_fine_route(inputs['pixel_values'],inputs['pixel_attention_mask'])[0]);r['fineRoute']=fine
  if fine:inputs=prepare(True)
  y=model.generate(**inputs,max_new_tokens=512,do_sample=False)
 text=processor.decode(y[0,inputs['input_ids'].shape[1]:],skip_special_tokens=False).removesuffix(processor.tokenizer.eos_token);(out/'smoke-output.doclang').write_text(text);r['outputTokens']=y.shape[1]-inputs['input_ids'].shape[1];r['expectedTextFound']={v:v in text for v in ['Local document check','Invoice 42','123.45 USD']};r['terminatedWithinBudget']=r['outputTokens']<512
 doc=DocLangDocDeserializer().deserialize_str(text);doc.save_as_json(out/'smoke-document.json');doc.save_as_markdown(out/'smoke-document.md');r['exportSucceeded']=True;r['status']='passed'if all(r['expectedTextFound'].values())and r['terminatedWithinBudget']else'partial'
except Exception as e:r.update(status='failed',error=type(e).__name__+': '+str(e));traceback.print_exc()
r['checkedAt']=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat();(out/'smoke-result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2));print(json.dumps(r,ensure_ascii=False))
