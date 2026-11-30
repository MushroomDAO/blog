import assert from 'node:assert/strict';
import {createKernel} from '/tmp/unkernel-runtime-20261130/package/dist/node.mjs';
import {writeFile} from 'node:fs/promises';
const reports=[];let active;const watchdog=setTimeout(()=>{active?.stop({reason:'smoke watchdog'});process.exitCode=2},90000);
try{
 for(const distro of [null,'/tmp/unkernel-runtime-20261130/alpine.erofs']){
  let consoleText='';const progress=[];
  active=await createKernel({...(distro?{distro}:{}),memoryMiB:128,cpus:1,log:()=>{},onBootProgress:p=>progress.push(p.stage)});
  active.onOutput(b=>{consoleText+=new TextDecoder().decode(b)});
  const command='uname -s; uname -r; uname -m; printf unkernel-smoke >/tmp/probe; cat /tmp/probe; echo; printf abc | gzip | gunzip; echo; cat /proc/net/dev; '+(distro?'cat /etc/alpine-release; cat /usr/lib/kw-distro; grep " / " /proc/mounts':'id -u');
  const result=await active.exec('sh',['-c',command],{timeout:30000});
  assert.equal(result.exitCode,0,result.stderr);assert.match(result.stdout,/Linux/);assert.match(result.stdout,/aarch64/);assert.match(result.stdout,/unkernel-smoke/);assert.match(result.stdout,/abc/);assert(!/eth0:/.test(result.stdout));
  if(distro){assert.match(result.stdout,/alpine/);assert.match(result.stdout,/overlay \/ overlay/)}
  active.write('\npoweroff\n');const exit=await active.exited;assert.equal(exit.code,0,JSON.stringify(exit));
  reports.push({distro:distro?'Alpine':'base',memoryMiB:128,cpus:1,netConfigured:false,hostMounts:[],progress,result,exit,console:consoleText});active=undefined;
 }
 const out={checkedAt:new Date().toISOString(),node:process.version,host:process.platform+' '+process.arch,packageRelease:'v0.3.0-261129-61519ce',passedBoots:reports.length,reports,limits:['actual Node SDK guest execution, not a browser measurement','no cold/warm boot benchmark or speedup claim','no Debian, persistent disk, SMP, graphics/audio, browser storage or Wisp test','kernel/base bundle and Alpine downloaded before smoke; network not configured in guest','no host directory mounts or host command bridges']};await writeFile(new URL('./runtime-smoke.json',import.meta.url),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
}finally{active?.stop({reason:'cleanup'});clearTimeout(watchdog)}
