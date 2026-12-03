const {createRequire}=require('node:module');
const {chromium}=createRequire('/tmp/casmo-treejs-20261203/package.json')('playwright');
// Run from repository root; requires the pinned test checkout and Playwright from the tree.js test environment.
const fs=require('node:fs');const assert=require('node:assert/strict');
(async()=>{const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const context=await browser.newContext({viewport:{width:1280,height:720}});await context.setOffline(true);const page=await context.newPage();const errors=[],requests=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url());});
await page.goto('file:///tmp/cinderwatch-20261203/index.html#seed=4&manual=1');await page.waitForFunction(()=>window.__cw);
const state=()=>page.evaluate(()=>({phase:__cw.G.phase,wave:__cw.G.k,towers:__cw.G.towers.length,lives:__cw.G.lives,player:__cw.UI.playerActive(),paused:__cw.G.paused,speed:__cw.G.speed}));
await page.evaluate(()=>{for(let i=0;i<1800;i++)__cw.tick(1/60,false);__cw.tick(1/60,true);});const initial=await state();assert.equal(initial.phase,'play');assert(initial.towers>0);assert(initial.wave>0);assert.equal(initial.player,false);
await page.keyboard.press('c');assert.equal((await state()).player,true);await page.keyboard.press('c');assert.equal((await state()).player,false);
await page.keyboard.press('p');assert.equal((await state()).paused,true);await page.keyboard.press('p');assert.equal((await state()).paused,false);
await page.keyboard.press('Tab');assert.equal((await state()).speed,2);assert.deepEqual(requests,[]);assert.deepEqual(errors,[]);
await page.screenshot({path:'source/20261203-cinderwatch/offline-desktop.png'});
const out={checkedAt:new Date().toISOString(),mode:'offline file://, software WebGL via SwiftShader; not GPU performance',initial,final:await state(),checks:['offline boot','autonomous towers built','wave advanced','manual takeover','return to commander','pause','resume','2x speed','no HTTP requests','no page errors'],requests,errors};fs.writeFileSync('source/20261203-cinderwatch/offline-result.json',JSON.stringify(out,null,2));console.log(JSON.stringify(out));
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1});
