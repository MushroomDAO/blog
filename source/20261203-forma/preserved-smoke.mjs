import {loadForma} from '/tmp/forma-20261203/lib/index.mjs';
import assert from 'node:assert/strict';import {writeFileSync,statSync} from 'node:fs';
const root='source/20261203-forma/';
const code=`flange = box(4, 2, 0.4) | cut(cyl(0.5,1)) | cut(cyl(0.25,1), at=[(-1.4,-0.5,0),(-1.4,0.5,0),(1.4,-0.5,0),(1.4,0.5,0)])\nsection(flange,0.0)`;
const engine=await loadForma();const session=engine.createSession();
try{const observation=session.eval(code,{strict:true});assert(observation.ok);assert(observation.text.includes('WT=ok')&&observation.text.includes('NM=0'));const invariants=session.invariants();
const exports=[];for(const format of ['glb','step','3mf','stl','obj','png','svg']){const p=root+'flange.'+format;const bytes=session.exportBytes(format,{size:512});writeFileSync(p,bytes);exports.push({format,bytes:bytes.length});}
const before=session.inspect();session.tx('checkpoint','base');session.eval('extra = box(1,1,1) | translate(10,0,0)',{strict:true});assert(session.inspect().text.includes('parts=2'));session.tx('rollback','base');assert(session.inspect().text.includes('parts=1'));
let rejected=false;try{const bad=session.eval('bad = not_a_primitive(1)',{strict:true});rejected=!bad.ok;}catch{rejected=true;}assert(rejected);assert(session.inspect().text.includes('parts=1'));
const result={checkedAt:new Date().toISOString(),sourcePin:'2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c',runtime:'Node26.10.0 macOS arm64, bundled WASM; no GPU or native speed benchmark',observation,invariants,exports,checkpointRollback:true,invalidEvalRetainsScene:true,wasmBytes:statSync('/tmp/forma-20261203/wasm/forma.wasm').size};writeFileSync(root+'runtime-result.json',JSON.stringify(result,null,2));writeFileSync(root+'flange.forma',code);console.log(JSON.stringify(result));}finally{session.free();}
