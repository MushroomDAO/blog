const {chromium}=require('/tmp/littlecity-20261208/node_modules/playwright');
const fs=require('fs'),path=require('path');
(async()=>{const browser=await chromium.launch({headless:true});let errors=[];const page=await browser.newPage({viewport:{width:1280,height:900},deviceScaleFactor:1});page.on('pageerror',e=>errors.push(String(e)));
try{
 await page.goto('https://mirui.rs',{waitUntil:'networkidle',timeout:60000});await page.waitForFunction(()=>document.querySelector('canvas')?.width>0);const rows=[];
 for(const name of ['MCU','Watch','Phone','Browser']){
  await page.getByRole('radio',{name,exact:true}).click();await page.waitForTimeout(400);if(await page.getByRole('radio',{name,exact:true}).getAttribute('aria-checked')!=='true')throw Error('preset did not become active');
  const state=await page.evaluate(()=>{const c=document.querySelector('canvas');return {canvas:{width:c.width,height:c.height},text:document.querySelector('.workbench')?.innerText||document.body.innerText.slice(0,2100),selected:[...document.querySelectorAll('button')].filter(e=>e.textContent.trim().match(/^(MCU|Watch|Phone|Browser)$/)).map(e=>({text:e.textContent.trim(),class:e.className,checked:e.getAttribute('aria-checked')}))}});
  if(!state.canvas.width||!state.canvas.height)throw Error('invalid canvas');rows.push({preset:name,...state});
 }
 await page.screenshot({path:'/Users/jason/.heinu1-bot/jobs/a666a29d-baa7-4bb2-bbdb-1881253c6498/browser-desktop.png'});
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(500);const mobile=await page.evaluate(()=>({viewport:{width:innerWidth,height:innerHeight},scrollWidth:document.documentElement.scrollWidth,canvasCount:document.querySelectorAll('canvas').length,bodyText:document.body.innerText.slice(0,700)}));await page.screenshot({path:'/Users/jason/.heinu1-bot/jobs/a666a29d-baa7-4bb2-bbdb-1881253c6498/browser-mobile.png'});
 fs.writeFileSync(path.join(__dirname,'browser-smoke-results.json'),JSON.stringify({checkedAt:new Date().toISOString(),browser:'headless Chromium, desktop and mobile-size emulation; no physical devices',url:'https://mirui.rs',presets:rows,mobile,pageErrors:errors},null,2));console.log(JSON.stringify({presets:rows.map(x=>({name:x.preset,canvas:x.canvas})),mobile,pageErrors:errors}));
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
