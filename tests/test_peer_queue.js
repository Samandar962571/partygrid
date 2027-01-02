'use strict';
// Exercise the actual admission handler with a delayed worker, without WebRTC.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync('web/local_p2p.js','utf8');
const handlers=source.slice(source.indexOf('function queuePeer('),source.indexOf('function handleGuest('));
async function main(){
 const replies=[],calls=[];let release;
 const ctx={performance:{now:()=>1},hostSession:{code:'ABCDEF',id:'host'},peers:new Map(),
  dcSend:(_,m)=>replies.push(m),workerRequest:(type,a)=>{
   calls.push(a.op||type);
   if(a.op==='join')return new Promise(resolve=>{release=()=>resolve({ok:true,value:{id:'guest',token:'secret'}})});
   return Promise.resolve({ok:true,value:{ok:true}})
  }};
 vm.createContext(ctx);vm.runInContext(handlers,ctx);
 const peer={ops:Promise.resolve(),queuedOps:0,closed:false,window:0,count:0};
 ctx.queuePeer(peer,{type:'op',rid:1,action:{op:'join'}},20);
 ctx.queuePeer(peer,{type:'op',rid:2,action:{op:'join'}},20);
 await new Promise(setImmediate);assert.deepEqual(calls,['join']);release();await peer.ops;
 assert.deepEqual(calls,['join']);assert.equal(replies[0].result.id,'guest');
 assert.match(replies[1].error,/Already connected/);
 const peer2={ops:Promise.resolve(),queuedOps:0,closed:false,window:0,count:0};
 ctx.queuePeer(peer2,{type:'op',rid:3,action:{op:'join'}},20);
 await new Promise(setImmediate);peer2.closed=true;release();await peer2.ops;
 assert.deepEqual(calls,['join','join','leave']);assert.equal(peer2.session,undefined);
 console.log('Serialized local admission and closed-channel cleanup PASS.');
}
main().catch(e=>{console.error(e);process.exitCode=1});
