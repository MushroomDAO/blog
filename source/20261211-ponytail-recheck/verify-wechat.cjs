const fs=require('fs'),path=require('path');
const root=process.cwd(),slug='ponytail-lazy-senior-dev-ai-agent-simplicity-skill';
const axios=require(path.join(root,'pipeline/m2/node_modules/axios'));
const {WeChatClient}=require(path.join(root,'pipeline/m2/wechat-api/client'));
const env=Object.fromEntries(fs.readFileSync('.env','utf8').split('\n').map(x=>x.match(/^(\w+)=(.+)$/)).filter(Boolean).map(x=>[x[1],x[2].trim()]));
(async()=>{
 const local=JSON.parse(fs.readFileSync(`pipeline/m2/output/${slug}.json`));const client=new WeChatClient(env.WECHAT_APP_ID,env.WECHAT_APP_SECRET);const token=await client.getAccessToken();
 const post=async(p,b)=>(await axios.post(`https://api.weixin.qq.com/cgi-bin/${p}?access_token=${token}`,b,{timeout:30000})).data;
 const published=await post('freepublish/batchget',{offset:0,count:20,no_content:0});
 const direct=await post('draft/get',{media_id:local.mediaId});
 let items=[],total=0;
 for(let offset=0;;offset+=20){const b=await post('draft/batchget',{offset,count:20,no_content:0});if(b.errcode)throw Error(`draft/batchget ${b.errcode} ${b.errmsg}`);items.push(...b.item);total=b.total_count;if(items.length>=total||!b.item.length)break;}
 const matches=items.filter(x=>x.media_id===local.mediaId||JSON.stringify(x.content).toLowerCase().includes('ponytail-lazy-senior-dev-ai-agent-simplicity-skill')||x.content.news_item?.some(a=>a.title===local.title));
 const x={checkedAt:new Date().toISOString(),archivedMediaId:local.mediaId,publishedListError:published.errcode?{code:published.errcode,message:published.errmsg}:null,directDraftError:direct.errcode?{code:direct.errcode,message:direct.errmsg}:null,totalDrafts:total,matches:matches.map(x=>({mediaId:x.media_id,titles:x.content.news_item.map(a=>a.title)})),newDraftCreated:false};
 if(!direct.errcode){x.wechatStatus='draft';x.mediaId=local.mediaId;fs.writeFileSync(path.join(__dirname,'wechat-current-draft.json'),JSON.stringify(direct,null,2));}
 else if(matches.length===0&&published.errcode===48001){x.wechatStatus='recorded';x.mediaId='';x.wechatError=`旧草稿不在远程草稿箱，draft/get返回${direct.errcode}；已发布列表接口48001无权限，当前是否已发表未核验。保留旧创建凭证，不重复创建。`;}
 else{x.wechatStatus='unverified';x.mediaId='';x.wechatError='Remote state requires inspection; no create performed.';}
 fs.writeFileSync(path.join(__dirname,'wechat-verification.json'),JSON.stringify(x,null,2));console.log(JSON.stringify(x));
})().catch(e=>{console.error(e.message);process.exitCode=1});
