const fs=require('fs');
const vm=require('vm');
const path=require('path');
const root=process.argv[2];
const source=fs.readFileSync(path.join(root,'gallery.js'),'utf8');
const expression=source.match(/duration = (Math\.max\(6, Math\.min\(14, 6 \+ Math\.round\(item\.shapes \/ 36\)\)\));/)[1];
const samples=[{shapes:0,seconds:6},{shapes:36,seconds:7},{shapes:403,seconds:14}];
for(const row of samples){if(vm.runInNewContext(expression,{Math,item:{shapes:row.shapes}},{timeout:1000})!==row.seconds)throw Error('Unexpected playback formula');}
const catalog=JSON.parse(fs.readFileSync(path.join(root,'gallery-catalog.json'),'utf8'));
const result={checkedAt:new Date().toISOString(),expression,checksPassed:3,samples,categoryCounts:Object.fromEntries(catalog.map(x=>[x.id,x.cases.length])),galleryCases:catalog.reduce((n,x)=>n+x.cases.length,0),scope:'Only the inspected gallery playback-duration expression executed in a VM context; not a browser session, model latency or output quality evaluation.'};
fs.writeFileSync(path.join(__dirname,'gallery-checks.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));
