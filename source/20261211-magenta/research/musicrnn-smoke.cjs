const fs=require('fs');
const path=require('path');
const tf=require('/tmp/magenta-js-review/node_modules/@tensorflow/tfjs');
const {MusicRNN}=require('/tmp/magenta-js-review/node_modules/@magenta/music/node/music_rnn');
const out=__dirname;
(async()=>{
 await tf.setBackend('cpu'); await tf.ready();
 const model=new MusicRNN('https://storage.googleapis.com/magentadata/js/checkpoints/music_rnn/basic_rnn');
 await model.initialize();
 const primer={notes:[60,64,67,72].map((pitch,i)=>({pitch,quantizedStartStep:i*4,quantizedEndStep:(i+1)*4})),quantizationInfo:{stepsPerQuarter:4},totalQuantizedSteps:16,tempos:[{time:0,qpm:120}]};
 const results=[];
 for(let i=0;i<3;i++){
  const seq=await model.continueSequence(primer,32,0.7);
  if(!seq.notes.length || seq.totalQuantizedSteps!==32 || seq.notes.some(n=>n.pitch<48||n.pitch>83||n.quantizedEndStep<=n.quantizedStartStep||n.quantizedEndStep>32))throw Error('Invalid generated sequence');
  fs.writeFileSync(path.join(out,`continuation-${i+1}.json`),JSON.stringify(seq,null,2));
  results.push({case:i+1,notes:seq.notes.length,totalQuantizedSteps:seq.totalQuantizedSteps,pitches:seq.notes.map(n=>n.pitch)});
 }
 model.dispose();
 fs.writeFileSync(path.join(out,'musicrnn-smoke-result.json'),JSON.stringify({checkedAt:new Date().toISOString(),package:'@magenta/music@1.23.1',node:process.version,backend:tf.getBackend(),primer,results,scope:'JS CPU inference only; no Python install, audio rendering, quality or speed benchmark'},null,2));
 console.log(JSON.stringify(results));
})().catch(e=>{console.error(e);process.exitCode=1});
