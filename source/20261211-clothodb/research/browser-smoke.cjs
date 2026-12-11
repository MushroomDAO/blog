const fs=require('fs');
const {chromium}=require('/tmp/littlecity-20261208/node_modules/playwright');
(async()=>{
 const r=JSON.parse(fs.readFileSync(__dirname+'/local-smoke-result.json'));
 const b=await chromium.launch({headless:true});const p=await b.newPage({viewport:{width:1440,height:1000}});const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(r.sessionUrl,{waitUntil:'networkidle'});
 await p.locator('#sceneList').getByText('Signal check: SMPTE color bars appear.').click();
 await p.waitForFunction(()=>{const v=document.querySelector('video');return v && v.readyState>=1 && v.currentSrc.includes('/content') && document.querySelector('#playerTime').textContent.includes('00:02')});
 const state=await p.evaluate(()=>({url:document.querySelector('video').currentSrc,localTime:document.querySelector('video').currentTime,clock:document.querySelector('#playerTime').textContent,header:document.querySelector('#playerTitle')?.textContent||null}));
 if(!state.url.endsWith(r.searchHit.media_url)||Math.abs(state.localTime)>.3||errors.length)throw Error(JSON.stringify({state,errors}));
 await p.screenshot({path:__dirname+'/local-workspace.png',fullPage:false});
 fs.writeFileSync(__dirname+'/browser-smoke-result.json',JSON.stringify({checkedAt:new Date().toISOString(),state,errors,scope:'Desktop Chromium note selection and source playback mapping only; no mobile, editor or VLM test'},null,2));await b.close();console.log(state);
})().catch(e=>{console.error(e);process.exitCode=1});
