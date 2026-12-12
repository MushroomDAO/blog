from pathlib import Path
import sys,json
import numpy as np
import soundfile as sf
sys.path.insert(0,sys.argv[1])
from acemusic.audio_output import write_audio,RATE
out=Path(__file__).parent;t=np.arange(RATE//2)/RATE
# Our synthetic test signal, not model-generated music or vocals.
x=np.column_stack([.08*np.sin(2*np.pi*440*t),.08*np.sin(2*np.pi*660*t)]).astype(np.float32)
p=out/'synthetic-export-check.flac';gain=write_audio(x,p,'flac');info=sf.info(p);y,sr=sf.read(p,dtype='float32',always_2d=True)
assert sr==48000 and info.channels==2 and info.frames==24000 and info.subtype=='PCM_24' and info.format=='FLAC'
assert np.isfinite(y).all() and float(np.abs(y).max())<=1
r={'sampleRate':sr,'channels':info.channels,'frames':info.frames,'seconds':info.duration,'format':info.format,'subtype':info.subtype,'gain':gain,'finiteSamples':True,'scope':'Actual upstream listening-export function on our synthetic sine tones only; no model or vocal/song generation'};(out/'audio-export-result.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
