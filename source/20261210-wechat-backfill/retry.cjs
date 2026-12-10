// Reconcile first; create at most once per missing canonical article; never mass-send.
const fs=require('fs'),path=require('path'),cp=require('child_process'),crypto=require('crypto');
const root=process.cwd(),base=__dirname;
const axios=require(path.join(root,'pipeline/m2/node_modules/axios'));
const {WeChatClient}=require(path.join(root,'pipeline/m2/wechat-api/client'));
const env=Object.fromEntries(fs.readFileSync('.env','utf8').split('\n').map(x=>x.match(/^(\w+)=(.+)$/)).filter(Boolean).map(x=>[x[1],x[2].trim()]));
const client=new WeChatClient(env.WECHAT_APP_ID,env.WECHAT_APP_SECRET);
const only=process.argv[2];
const plan=JSON.parse(fs.readFileSync(path.join(base,'plan.json'))).filter(p=>!only||p.slug===only);
const results=only&&fs.existsSync(path.join(base,'results.json'))?JSON.parse(fs.readFileSync(path.join(base,'results.json'))).filter(p=>p.slug!==only):[];
const save=(name,x)=>fs.writeFileSync(path.join(base,name),JSON.stringify(x,null,2));
const check=(x,m)=>{if(!x)throw Error(m)};
async function api(ep,data){for(let i=0;i<2;i++){const token=await client.getAccessToken();const x=(await axios.post(`https://api.weixin.qq.com/cgi-bin/${ep}?access_token=${token}`,data,{timeout:30000})).data;if(i===0&&[40001,42001,40014].includes(x.errcode)){client.accessToken=null;client.tokenExpiry=null;continue}return x}}
async function list(ep){let rows=[];for(let offset=0;;offset+=20){let x=await api(ep+'/batchget',{offset,count:20,no_content:0});if(x.errcode)return {error:`${x.errcode}: ${x.errmsg}`,rows};check(Array.isArray(x.item),'incomplete remote '+ep);rows.push(...x.item);if(x.item.length<20)return {rows}}}
async function verify(p,receipt,dir){
 const remote=await api('draft/get',{media_id:receipt.mediaId});check(!remote.errcode,`draft/get ${remote.errcode} ${remote.errmsg}`);check(remote.news_item?.length===1,'unexpected article count');const a=remote.news_item[0];
 for(const [k,v] of Object.entries({title:receipt.title,author:receipt.author,digest:receipt.digest,content_source_url:p.blogUrl,need_open_comment:1,only_fans_can_comment:0}))check(a[k]===v,'remote field mismatch '+k);
 check(a.thumb_media_id,'missing cover');const log=path.join(dir,'m2.log');if(fs.existsSync(log))check(fs.readFileSync(log,'utf8').includes('Cover uploaded: media_id='+a.thumb_media_id),'cover ID mismatch');
 fs.writeFileSync(path.join(dir,'wechat-remote-body.html'),a.content);
 cp.execFileSync('python3',[path.join(base,'compare-body.py'),p.slug,dir],{cwd:root,stdio:'pipe'});
 const comparison=JSON.parse(fs.readFileSync(path.join(dir,'wechat-body-comparison.json')));check(comparison.canonicalContentEqual,'body mismatch');check(comparison.images.length>=3,'missing body images');
 const assets=await Promise.all(comparison.images.map(async x=>{let r=await axios.get(x.url,{responseType:'arraybuffer',timeout:30000});check(r.status===200&&r.headers['content-type'].startsWith('image/'),'bad image');return {url:x.url,status:r.status,bytes:r.data.length,contentType:r.headers['content-type']}}));
 const r={slug:p.slug,blogUrl:p.blogUrl,mediaId:receipt.mediaId,archivedMediaId:'',wechatStatus:'draft',wechatError:'',checkedAt:new Date().toISOString(),thumbMediaId:a.thumb_media_id,canonicalBodyVerified:true,fieldsVerified:['title','author','digest','content_source_url','thumb_media_id','content','need_open_comment','only_fans_can_comment'],images:assets};fs.writeFileSync(path.join(dir,'verification.json'),JSON.stringify(r,null,2));return r;
}
(async()=>{
 const drafts=await list('draft'),published=await list('freepublish');check(!drafts.error,'cannot read drafts: '+drafts.error);
 save('remote-before.json',{checkedAt:new Date().toISOString(),draftCount:drafts.rows.length,publishedError:published.error||'',matchingDrafts:drafts.rows.filter(x=>x.content?.news_item?.some(a=>plan.some(p=>a.content_source_url===p.blogUrl))).map(x=>({mediaId:x.media_id,titles:x.content.news_item.map(a=>a.title)}))});
 for(const p of plan){
  const dir=path.join(base,p.slug);fs.mkdirSync(dir,{recursive:true});let created=false;
  try{
   const live=await axios.get(p.blogUrl,{timeout:30000});check(live.status===200&&live.data.includes(p.title),'live article missing/wrong');
   const remote=(await list('draft'));check(!remote.error,'draft reread failed');
   const matches=remote.rows.filter(x=>x.content?.news_item?.some(a=>a.content_source_url===p.blogUrl||a.title===p.wechatTitle));
   const receiptPath=path.join(root,'pipeline/m2/output',p.slug+'.json');let receipt=fs.existsSync(receiptPath)?JSON.parse(fs.readFileSync(receiptPath)):null;
   if(!receipt&&matches.length)throw Error('Remote match found without local rendered receipt; reconcile before creation');
   if(receipt){check(remote.rows.some(x=>x.media_id===receipt.mediaId),'Local receipt absent remotely; preserve possible published credential, no recreation');}
   else{
    check(!p.archivedIds.length,'Historical media credential exists; no recreation');
    const lock=path.join(dir,'attempt.lock');const fd=fs.openSync(lock,'wx');fs.writeSync(fd,new Date().toISOString());fs.closeSync(fd);
    const out=cp.spawnSync('node',['pipeline/m2/index.js',p.article,'--theme','blue'],{cwd:root,encoding:'utf8',timeout:180000});fs.writeFileSync(path.join(dir,'m2.log'),(out.stdout||'')+(out.stderr||''));check(out.status===0,'M2 failed; inspect persisted log, never blindly recreate');check(fs.existsSync(receiptPath),'M2 missing receipt');receipt=JSON.parse(fs.readFileSync(receiptPath));created=true;
   }
   const r=await verify(p,receipt,dir);r.newlyCreated=created||(fs.existsSync(path.join(dir,'m2.log'))&&fs.readFileSync(path.join(dir,'m2.log'),'utf8').includes('Draft created: media_id='+receipt.mediaId));results.push(r);console.log(p.slug+': '+(created?'created and verified':'reused and verified'));
  }catch(e){const r={slug:p.slug,blogUrl:p.blogUrl,wechatStatus:'failed',wechatError:e.message,creationAttempted:created,checkedAt:new Date().toISOString()};results.push(r);console.log(p.slug+': FAILED '+e.message);}
  save('results.json',results);
 }
 save('remote-after.json',{checkedAt:new Date().toISOString(),draftCount:(await list('draft')).rows.length,publishedError:published.error||''});
})().catch(e=>{save('batch-error.json',{error:e.message});console.error(e.message);process.exitCode=1});
