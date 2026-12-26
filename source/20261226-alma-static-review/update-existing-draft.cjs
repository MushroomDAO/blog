// Repair the existing article with M2's renderer; never create another draft.
const fs=require('fs'),path=require('path');const root=path.resolve(__dirname,'../..');
const axios=require(path.join(root,'pipeline/m2/node_modules/axios'));
const {WeChatClient}=require(path.join(root,'pipeline/m2/wechat-api/client'));
const {render}=require(path.join(root,'pipeline/m2/renderer/wechat-renderer'));
const {lint}=require(path.join(root,'pipeline/m2/wechat-lint'));
(async()=>{
 const s='alma-herdr-agent-desktop-mobile-review',file=path.join(root,'pipeline/m2/output',s+'.json');
 const receipt=JSON.parse(fs.readFileSync(file));
 const env=Object.fromEntries(fs.readFileSync(path.join(root,'.env'),'utf8').split('\n').map(x=>x.match(/^(\w+)=(.+)$/)).filter(Boolean).map(x=>[x[1],x[2].trim().replace(/^["']|["']$/g,'')]));
 const c=new WeChatClient(env.WECHAT_APP_ID,env.WECHAT_APP_SECRET),t=await c.getAccessToken();
 const {data:old}=await axios.post(`https://api.weixin.qq.com/cgi-bin/draft/get?access_token=${t}`,{media_id:receipt.mediaId},{timeout:30000});
 if(old.errcode||old.news_item?.length!==1)throw Error('Existing draft could not be verified: '+old.errcode);
 const a=old.news_item[0];if(a.content_source_url!==receipt.blogUrl||a.title!==receipt.title)throw Error('Wrong draft identity');
 const md=fs.readFileSync(path.join(root,'src/content/blog',s+'.md'),'utf8'),check=lint(md);if(check.errors.length)throw Error(check.errors.join(';'));
 const result=await render(md,'blue',c);
 const srcs=[...result.html.matchAll(/<img[^>]+src="([^"]+)"/g)].map(x=>x[1]);
 if(srcs.length!==3||srcs.some(u=>!u.includes('mmbiz.qpic.cn/')))throw Error('Three uploaded body images required before draft/update');
 const articles={title:check.title,author:receipt.author,digest:check.digest,content:result.html,content_source_url:receipt.blogUrl,thumb_media_id:a.thumb_media_id,need_open_comment:1,only_fans_can_comment:0,original_article_type:1};
 const {data}=await axios.post(`https://api.weixin.qq.com/cgi-bin/draft/update?access_token=${t}`,{media_id:receipt.mediaId,index:0,articles},{timeout:30000});
 if(data.errcode!==0)throw Error('draft/update error '+data.errcode+' '+data.errmsg);
 fs.writeFileSync(path.join(root,'pipeline/m2/output',s+'.html'),result.html);receipt.updatedAt=new Date().toISOString();receipt.recovery='Updated same draft with JPEG body images after WebP40005';fs.writeFileSync(file,JSON.stringify(receipt,null,2));
 fs.writeFileSync(path.join(__dirname,'wechat-update-result.json'),JSON.stringify({checkedAt:receipt.updatedAt,mediaId:receipt.mediaId,action:'draft/update',errcode:0,images:srcs,additionalDraftsCreated:0},null,2));console.log('Existing draft updated: '+receipt.mediaId);
})().catch(e=>{console.error(e.message);process.exitCode=1});
