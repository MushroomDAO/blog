import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { writeFileSync, mkdirSync } from 'node:fs';
const root=resolve(process.argv[2] ?? '/tmp/littlecity-20261208');
const output=resolve(process.argv[3] ?? '/Users/jason/.heinu1-bot/jobs/1f368ff5-7efd-40a4-b546-f1bdb1dca750');
process.env.VITE_POSTHOG_KEY=''; process.env.VITE_FORUM_URL='';
const {startServer}=await import(pathToFileURL(root+'/tools/lib/vite.mjs'));
const {launchBrowser,openPage}=await import(pathToFileURL(root+'/tools/lib/browser.mjs'));
const server=await startServer();const browser=await launchBrowser();
try {
  const {page,errors}=await openPage(browser,server.url+'/?seed=3&gen=1&season=summer&weather=clear');
  await page.waitForFunction(()=>!!window.__lc);
  await page.click('[data-ui="menu-button"]');await page.click('[data-menu="grow"]');
  await page.click('[data-menu="grow-here"]');await page.click('[data-menu="town-any"]');
  await page.waitForFunction(()=>window.__lc.ui.growth.active);
  await page.mouse.click(640,400);await page.waitForFunction(()=>!window.__lc.ui.growth.active);
  const state=await page.evaluate(()=>{
    const gl=document.querySelector('canvas').getContext('webgl2');const ext=gl.getExtension('WEBGL_debug_renderer_info');
    return {blocks:window.__lc.world().blocks.size,floors:window.__lc.world().floors.size,renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),webglVersion:gl.getParameter(gl.VERSION)};
  });
  mkdirSync(output,{recursive:true});await page.screenshot({path:output+'/browser-desktop.png'});
  const phone=await openPage(browser,server.url+'/?seed=7&season=summer&weather=clear',{width:390,height:844,hasTouch:true,isMobile:true,welcome:true});
  await phone.page.waitForSelector('[data-ui="welcome"]');await phone.page.screenshot({path:output+'/browser-phone-emulation.png'});
  if(errors.length || phone.errors.length)throw new Error(JSON.stringify({desktop:errors,phone:phone.errors}));
  const report={checkedAt:new Date().toISOString(),browser:browser.version(),desktopViewport:{width:1280,height:800},phoneViewport:{width:390,height:844},state,uncaughtErrors:[],physicalPhone:false,notes:'Local upstream dev build, original browser helper, no external posts; browser observation and screenshots, not a throughput benchmark.'};
  writeFileSync(output+'/browser-observation.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report));
} finally {await browser.close();await server.close();}
