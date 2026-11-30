const fs=require('fs'),path=require('path'),assert=require('assert');
const root=path.resolve(__dirname,'../..'), req=require('module').createRequire(path.join(root,'pipeline/m2/index.js')), axios=req('axios');
const {WeChatClient}=req('./wechat-api/client'),{render}=req('./renderer/wechat-renderer'),{lint}=req('./wechat-lint');
(async()=>{
const env=Object.fromEntries(fs.readFileSync(path.join(root,'.env'),'utf8').split('\n').filter(x=>/^[A-Z_]+=/.test(x)).map(x=>{let i=x.indexOf('=');return[x.slice(0,i),x.slice(i+1).replace(/^["']|["']$/g,'')]}));
const c=new WeChatClient(env.WECHAT_APP_ID,env.WECHAT_APP_SECRET),token=await c.getAccessToken();
const slug='perplexity-teammates-27x-automation-workflow-boundaries', base=path.join(root,'pipeline/m2/output',slug), rec=JSON.parse(fs.readFileSync(base+'.json'));
const expected='prCUE631thH1cmNLi42prI8U8PUuN4PwrtTSX1r2dFDo5l5BUdqJj42ZpNOoEqzV';assert.equal(rec.mediaId,expected);
const post=async(api,payload)=>(await axios.post('https://api.weixin.qq.com/cgi-bin/'+api+'?access_token='+token,payload,{timeout:45000})).data;
const before=await post('draft/get',{media_id:expected});assert(!before.errcode,JSON.stringify(before));const a=before.news_item[0];assert.equal(a.title,rec.title);assert.equal(a.digest,rec.digest);assert.equal(a.content_source_url,'https://blog.mushroom.cv/blog/'+slug+'/');
const markdown=fs.readFileSync(path.join(root,'src/content/blog',slug+'.md'),'utf8'),check=lint(markdown);assert.equal(check.errors.length,0,JSON.stringify(check.errors));const result=await render(markdown,'blue',c);
const payload={media_id:expected,index:0,articles:{title:check.title,author:rec.author,digest:check.digest,content:result.html,content_source_url:a.content_source_url,thumb_media_id:a.thumb_media_id,need_open_comment:a.need_open_comment,only_fans_can_comment:a.only_fans_can_comment,original_article_type:1}};
const privatePath='/Users/jason/.heinu1-bot/jobs/d8f89182-45b9-4d5c-b5b2-e134a04f9a05/teammates-update-payload-private.json';fs.writeFileSync(privatePath,JSON.stringify(payload));
const response=await post('draft/update',payload);assert.equal(response.errcode,0,JSON.stringify(response));
fs.writeFileSync(base+'.html',result.html);const updated={...rec,title:check.title,digest:check.digest,updatedAt:new Date().toISOString(),updateReason:'Expanded bilingual capability and integration research; updated same verified remote draft and preserved cover/mediaId.'};fs.writeFileSync(base+'.json',JSON.stringify(updated,null,2)+'\n');
const proof={checkedAt:new Date().toISOString(),mediaId:expected,operation:'draft/update',createdNewDraft:false,coverMediaId:a.thumb_media_id,publishedAtPreserved:rec.publishedAt,response};fs.writeFileSync(path.join(__dirname,'wechat-update.json'),JSON.stringify(proof,null,2));console.log(JSON.stringify(proof));
})().catch(e=>{console.error(e.message);process.exit(1)});
