'use strict';
const assert=require('node:assert/strict');
const {fitBoardSize,controlLayout,applyDelta,inputDue}=require('../web/client_core.js');
assert.deepEqual(fitBoardSize(800,316,true),{w:800,h:316});
assert.deepEqual(fitBoardSize(800,316,false),{w:561,h:316});
const st={phase:'playing',mode:'tag',you:'a',layout:'devices',players:[{id:'a',alive:true}],data:{}};
const move=['a',0,2,8,'','moveAction'];
assert(controlLayout(st,move,true).moving);
assert(controlLayout(st,move,true).action);
assert(!controlLayout({...st,mode:'bingo'},['a',0,2,8,'','tap'],true).moving);
assert(controlLayout({...st,mode:'hockey'},['a',0,2,8,'','move'],true).paddle);
assert(!controlLayout({...st,mode:'hockey'},['a',0,2,8,'','move'],true).moving);
assert(controlLayout({...st,mode:'hockey',layout:'shared',controller:true},['a',0,2,8,'','move'],true).moving);
assert(!controlLayout({...st,spectator:true},move,true).active);
assert(!controlLayout({...st,players:[]},move,true).moving);
const base={phase:'playing',old:3,data:{x:4,b:2}};
const result=applyDelta(base,4,{type:'delta',base:4,rev:5,set:{phase:'results'},remove:['old'],dataSet:{x:5},dataRemove:['b']});
assert.deepEqual(result,{state:{phase:'results',data:{x:5}},rev:5});
assert.deepEqual(base,{phase:'playing',old:3,data:{x:4,b:2}});
assert.equal(applyDelta(base,3,{base:4,rev:5}),null);
assert.equal(applyDelta(base,4,{base:4,rev:4}),null);
const unsafe=JSON.parse('{"__proto__":{"polluted":1},"constructor":{"bad":1},"legit":2}');
assert.equal(applyDelta(base,4,{base:4,rev:5,set:unsafe}).state.legit,2);
assert.equal({}.polluted,undefined);
assert(!inputDue('0.00:0.00','1.00:0.00',10,42,120,true));
assert(inputDue('1.00:0.00','0.00:0.00',1,42,120,false));
assert(inputDue('1.00:0.00','1.00:0.00',120,42,120,true));
console.log('V12 viewport fit/fill, contextual controls, delta reconstruction and input pacing PASS.');

const {stickVector,firstGamepad}=require('../web/client_core.js');
assert.deepEqual(stickVector(.02,.03),{x:0,y:0});
const diagonal=stickVector(1,1,1.5);
assert(Math.abs(Math.hypot(diagonal.x,diagonal.y)-1)<1e-9);
assert.equal(diagonal.x,diagonal.y);
assert.deepEqual(stickVector(NaN,1),{x:0,y:0});
assert.equal(firstGamepad([null,{connected:false},{id:'second',connected:true}]).id,'second');
console.log('Radial input and gamepad selection PASS.');

// Action dispatch must not depend on optional audio/haptics being available.
{
 const fs=require('node:fs'),vm=require('node:vm');
 const app=fs.readFileSync('web/app.js','utf8');
 const start=app.indexOf('let lastTapFeedback=0;'),end=app.indexOf('function view(v)',start);
 assert(start>=0&&end>start);
 for(const feedback of [undefined,()=>{throw Error('audio unavailable')}]) {
  let sent=0;
  const ctx={performance:{now:()=>200},S:{phase:'playing'},session:{},window:{V7UI:{tapFeedback:feedback}},
   req:()=>{sent++;return Promise.resolve()},notice:()=>{}};
  vm.runInNewContext(app.slice(start,end)+';send({op:"action",kind:"lifeline"})',ctx);
  assert.equal(sent,1);
 }
}
console.log('Action dispatch survives missing or failed feedback PASS.');
