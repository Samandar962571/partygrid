/* PartyGrid V9 private browser-hosted LAN rooms. Signaling routes SDP/ICE only. */
(function(){
'use strict';
const $=id=>document.getElementById(id);
const opts=new URLSearchParams(location.search);
let selected=opts.get('local')==='1',mode=null,engine=null,hostSession=null,guestSession=null,
    signal=null,guestPeer=null,peers=new Map(),published=null,publishTimer=null,watchFn=null,errorFn=null,
    lastState=null,stopping=false,publishBusy=false,workerSeq=0,wPending=new Map(),reqSeq=0,
    pending=new Map(),reconnectTimer=null,pingTimer=null,rtt=0,wakeLock=null,watchEnd=null;
const signalURL=()=> (location.protocol==='https:'?'wss:':'ws:')+'//'+location.host+'/local-signal';
const supports=()=>typeof RTCPeerConnection!=='undefined'&&typeof Worker!=='undefined'&&typeof WebSocket!=='undefined'&&window.isSecureContext!==false;
function progress(t){const e=$('local-progress');if(e)e.textContent=t||''}
function notifyError(e){progress(e);if(errorFn)errorFn(e)}
function setSelected(v){
 selected=!!v;if(!selected)progress('');
 const a=$('choose-online-play'),b=$('choose-local-play'),desc=$('local-explain');
 if(a&&b){a.classList.toggle('net-selected',!selected);b.classList.toggle('net-selected',selected);a.setAttribute('aria-pressed',String(!selected));b.setAttribute('aria-pressed',String(selected))}
 if(desc)desc.textContent=selected?'Same Wi-Fi · one browser hosts all games. Internet needed to pair; gameplay stays direct. No installation.':'Internet private rooms · hosted on Render.';
}
if($('choose-online-play'))$('choose-online-play').onclick=()=>setSelected(false);
if($('choose-local-play'))$('choose-local-play').onclick=()=>setSelected(true);
if(opts.get('controller')==='1'&&$('network-modes'))$('network-modes').hidden=true;
setSelected(selected);
function timed(p,ms,message){return new Promise((resolve,reject)=>{const t=setTimeout(()=>reject(Error(message)),ms);p.then(v=>{clearTimeout(t);resolve(v)},e=>{clearTimeout(t);reject(e)})})}
function workerRequest(type,payload){
 return new Promise((resolve,reject)=>{if(!engine){reject(Error('Local engine not running'));return}const id=++workerSeq,timer=setTimeout(()=>{wPending.delete(id);reject(Error('Local engine timed out'))},10000);wPending.set(id,{resolve,reject,timer});engine.postMessage({type,id,payload})})
}
async function startEngine(){
 progress('Loading the browser game engine…');
 await timed(new Promise((resolve,reject)=>{
  try{engine=new Worker('/local_worker.js')}catch(e){reject(e);return}
  engine.onmessage=e=>{let m=e.data;if(m.type==='progress')progress(m.text);else if(m.type==='ready')resolve();else if(m.type==='fatal'){reject(Error(m.error));notifyError(m.error)}else if(m.type==='result'){let p=wPending.get(m.id);if(p){clearTimeout(p.timer);wPending.delete(m.id);m.error?p.reject(Error(m.error)):p.resolve(m.data)}}};
  engine.onerror=e=>reject(Error('Browser game engine could not load: '+(e.message||'unknown error')));
  engine.postMessage({type:'init'})
 }),90000,'Browser engine took too long. Check internet and retry.');
}
function sendSignal(m){if(signal&&signal.readyState===1)signal.send(JSON.stringify(m));}
function onSignal(m){
 if(m.type==='peer_join'&&mode==='host'){makePeer(m.peer,true);return}
 if(m.type==='peer_signal_closed'){const p=peers.get(m.peer);if(p&&p.channel?.readyState!=='open'){p.pc.close();peers.delete(m.peer)}return}
 const peer=mode==='host'?peers.get(m.peer):guestPeer;
 if(!peer)return;
 if(['offer','answer','ice'].includes(m.type)){
  peer.chain=peer.chain.then(async()=>{
   if(m.type==='ice'){if(peer.pc.remoteDescription){await peer.pc.addIceCandidate(m.candidate)}else peer.ice.push(m.candidate);return}
   await peer.pc.setRemoteDescription(m.description);
   for(const candidate of peer.ice.splice(0))await peer.pc.addIceCandidate(candidate);
   if(m.type==='offer'){
    await peer.pc.setLocalDescription(await peer.pc.createAnswer());
    sendSignal({type:'answer',description:peer.pc.localDescription})
   }
  }).catch(e=>{console.warn('Local negotiation:',e);if(peer.channel?.readyState!=='open')peer.rejectOpen(Error('Could not negotiate a direct Wi-Fi connection'));if(mode==='host'&&peer.channel?.readyState!=='open'){peer.pc.close();peers.delete(peer.id)}})
 }
}
let reconnectDelay=1000;
function connectSignal(role,code){
 return new Promise((resolve,reject)=>{
  let ws,registered=false,settled=false;
  const fail=message=>{
   if(settled)return;settled=true;clearTimeout(timer);
   if(signal===ws)signal=null;
   try{ws?.close()}catch{}
   reject(Error(message))
  };
  const timer=setTimeout(()=>fail('Local pairing service did not respond. Check internet and retry.'),65000);
  try{ws=new WebSocket(signalURL());signal=ws}catch(e){fail(e.message);return}
  ws.onopen=()=>ws.send(JSON.stringify({type:role,code}));
  ws.onmessage=e=>{try{const m=JSON.parse(e.data);
   if(m.type==='error'){if(!registered)fail(m.error);else notifyError(m.error);return}
   if(m.type==='registered'||m.type==='joined'){
    if(settled)return;registered=true;settled=true;clearTimeout(timer);reconnectDelay=1000;
    if(role==='join')guestPeer=makePeer(m.peer,false);resolve(m);return
   }
   if(signal===ws)onSignal(m)
  }catch(e){if(!registered)fail(e.message);else console.warn(e)}};
  ws.onerror=()=>{if(!registered)fail('Could not connect to the Local pairing service')};
  ws.onclose=()=>{
   if(!registered)fail('Local pairing connection closed');
   const current=signal===ws;if(current)signal=null;
   if(current&&!stopping&&mode==='host'&&registered&&hostSession)scheduleSignalReconnect()
  }
 })
}
function scheduleSignalReconnect(){
 clearTimeout(reconnectTimer);
 const delay=reconnectDelay;reconnectDelay=Math.min(30000,delay*2);
 reconnectTimer=setTimeout(async()=>{
  if(stopping||mode!=='host'||signal||!hostSession)return;
  try{await connectSignal('host',hostSession.code)}catch(e){if(!stopping)scheduleSignalReconnect()}
 },delay+Math.random()*250)
}
function makePeer(id,isHost){
 const pc=new RTCPeerConnection({iceServers:[],iceTransportPolicy:'all'});
 const peer={id,pc,channel:null,session:null,ice:[],chain:Promise.resolve(),ops:Promise.resolve(),queuedOps:0,closed:false,initial:true,lastPush:0,window:0,count:0};
 let resolveOpen,rejectOpen;
 peer.open=new Promise((res,rej)=>{resolveOpen=res;rejectOpen=rej});peer.open.catch(()=>{});
 peer.rejectOpen=rejectOpen;
 if(isHost)peers.set(id,peer);
 pc.onicecandidate=e=>{if(e.candidate)sendSignal({type:'ice',peer:isHost?id:undefined,candidate:e.candidate.toJSON?e.candidate.toJSON():e.candidate})};
 function bind(channel){
  peer.channel=channel;
  channel.onopen=()=>resolveOpen(channel);
  channel.onmessage=e=>{if(typeof e.data!=='string'||e.data.length>2000000)return;try{const msg=JSON.parse(e.data);if(isHost)queuePeer(peer,msg,e.data.length);else handleGuest(msg)}catch(err){console.warn('Local packet',err)}};
  channel.onclose=()=>{peer.closed=true;if(isHost){if(peers.get(id)===peer)peers.delete(id);pc.close()}else if(!stopping)notifyError('Direct local connection interrupted. Refresh to reconnect to the host.');};
  channel.onerror=()=>rejectOpen(Error('Direct Wi-Fi data connection failed'));
 }
 pc.onconnectionstatechange=()=>{if(['failed','closed'].includes(pc.connectionState)&&peer.channel?.readyState!=='open')rejectOpen(Error('No direct Wi-Fi route. Check both devices are on the same Wi-Fi.'))};
 if(isHost){
  bind(pc.createDataChannel('partygrid',{ordered:true}));
  peer.chain=peer.chain.then(async()=>{await pc.setLocalDescription(await pc.createOffer());sendSignal({type:'offer',peer:id,description:pc.localDescription})}).catch(e=>{rejectOpen(e);pc.close();peers.delete(id)});
 }else pc.ondatachannel=e=>bind(e.channel);
 return peer;
}
function dcSend(peer,msg){if(!peer||peer.channel?.readyState!=='open')throw Error('Direct Wi-Fi connection is closed');peer.channel.send(JSON.stringify(msg))}
// Ordered data-channel delivery does not serialize asynchronous worker calls.
function queuePeer(peer,msg,len){
 if(peer.closed)return;
 if(peer.queuedOps>=96){
  if(msg&&msg.rid!=null)try{dcSend(peer,{type:'ack',rid:msg.rid,error:'Local connection busy'})}catch{}
  return
 }
 peer.queuedOps++;
 peer.ops=peer.ops.then(()=>{if(!peer.closed)return handlePeer(peer,msg,len)}).catch(()=>{})
  .finally(()=>{peer.queuedOps--});
}
async function handlePeer(peer,msg,len){
 if(!msg||typeof msg!=='object'||len>16000)return;
 const t=performance.now();if(t-peer.window>1000){peer.window=t;peer.count=0}if(++peer.count>90)return;
 if(msg.type==='ping'){try{dcSend(peer,{type:'pong',stamp:msg.stamp})}catch{}return}
 if(msg.type!=='op'||!msg.action||typeof msg.action!=='object')return;
 const a=msg.action,rid=msg.rid;
 let value;
 try{
  if(!peer.session){
   if(a.op==='resume'){
    if(a.id===hostSession.id)throw Error('Host cannot be resumed on another device');
    const q={code:hostSession.code,token:String(a.token||''),initial:true},[state]=await workerRequest('states',[q]);
    if(!state||state.you!==a.id)throw Error('Local session expired');
    if(peer.closed)return;
    peer.session={...q,id:state.you,display:state.display,controller:state.controller,layout:state.layout};
    for(const old of peers.values())if(old!==peer&&old.session?.id===peer.session.id){old.session=null;try{old.channel.close()}catch{}}
    value=peer.session
   }else{
    if(!['join','spectate'].includes(a.op))throw Error('Join the local room first');
    const result=await workerRequest('request',{...a,code:hostSession.code,token:undefined});
    if(!result.ok)throw Error(result.error);
    if(peer.closed){
     // A new seat was created while the channel closed. Release it, unlike a resumed seat.
     await workerRequest('request',{op:'leave',code:hostSession.code,token:result.value.token}).catch(()=>{});return
    }
    peer.session=result.value;value=result.value
   }
  }else{
   if(['create','join','spectate','resume'].includes(a.op))throw Error('Already connected');
   const result=await workerRequest('request',{...a,code:hostSession.code,token:peer.session.token});
   if(!result.ok)throw Error(result.error);value=result.value;
   if(a.op==='leave')peer.session=null
  }
  if(rid!=null)dcSend(peer,{type:'ack',rid,result:value})
 }catch(e){if(rid!=null)try{dcSend(peer,{type:'ack',rid,error:e.message||String(e)})}catch{}}
}
function handleGuest(m){
 if(m.type==='state'){
  lastState=m.state;if(watchFn)watchFn(m.state,rtt);return
 }
 if(m.type==='pong'){rtt=Math.max(0,performance.now()-Number(m.stamp||0));return}
 if(m.type==='error'){notifyError(m.error);return}
 if(m.type==='ack'){
  const q=pending.get(m.rid);if(q){clearTimeout(q.timer);pending.delete(m.rid);m.error?q.reject(Error(m.error)):q.resolve(m.result)}
 }
}
function peerRequest(a){
 if(!guestPeer||guestPeer.channel?.readyState!=='open')return Promise.reject(Error('Local Wi-Fi connection is closed'));
 if(['input','cursor'].includes(a.op)){
  if(guestPeer.channel.bufferedAmount>48000&&!(a.op==='input'&&!a.dx&&!a.dy))return Promise.reject(Error('Local connection busy'));
  try{dcSend(guestPeer,{type:'op',action:a});return Promise.resolve({ok:true})}catch(e){return Promise.reject(e)}
 }
 const rid=++reqSeq;
 return new Promise((resolve,reject)=>{
  const timer=setTimeout(()=>{pending.delete(rid);reject(Error('Local host did not respond'))},8000);pending.set(rid,{resolve,reject,timer});
  try{dcSend(guestPeer,{type:'op',rid,action:a})}catch(e){clearTimeout(timer);pending.delete(rid);reject(e)}
 })
}
async function publish(){
 if(stopping||publishBusy||!hostSession)return;
 publishBusy=true;
 try{
  const active=[...peers.values()].filter(p=>p.session&&p.channel?.readyState==='open'&&p.channel.bufferedAmount<56000);
  const targets=[{...hostSession,initial:!published},...active.map(p=>({...p.session,initial:p.initial}))];
  const states=await workerRequest('states',targets);lastState=states[0];published=true;
  if(lastState&&watchFn)watchFn(lastState,0);
  active.forEach((p,i)=>{const st=states[i+1];if(!st){try{dcSend(p,{type:'error',error:'Local room or player session expired'})}catch{}return}try{dcSend(p,{type:'state',state:st});p.initial=false}catch{}})
 }catch(e){notifyError(e.message||'Local engine interrupted')}finally{publishBusy=false}
}
async function request(a){
 if(mode==='host'){
  const res=await workerRequest('request',{...a,code:hostSession.code,token:hostSession.token});
  if(!res.ok)throw Error(res.error);return res.value
 }
 if(mode==='guest')return peerRequest(a);
 throw Error('Local session not active');
}
async function holdScreen(){
 try{if(navigator.wakeLock&&!document.hidden)wakeLock=await navigator.wakeLock.request('screen')}catch{}
}
async function host(a){
 if(!supports())throw Error('This browser cannot host peer-to-peer games. Try current Chrome/Edge on phone or PC.');
 close();stopping=false;mode='host';
 try{
  await startEngine();
  const r=await workerRequest('request',a);if(!r.ok)throw Error(r.error);
  hostSession={...r.value,local:true,localHost:true};progress('Registering local room code…');
  await connectSignal('host',hostSession.code);
  publishTimer=setInterval(publish,90);publish();holdScreen();progress('Local room ready. Share the QR or local room code.');return hostSession
 }catch(e){close();progress(e.message||String(e));throw e}
}
async function join(a){
 if(!supports())throw Error('This browser does not support direct Local Play. Use a current browser or Online Play.');
 close();stopping=false;mode='guest';
 try{
  progress('Finding local host…');await connectSignal('join',String(a.code||'').toUpperCase());
  progress('Connecting directly over Wi-Fi…');await timed(guestPeer.open,25000,'Direct Wi-Fi connection failed. Use the same Wi-Fi, not an isolated guest network. Online Play is still available.');
  const res=await peerRequest(a);guestSession={...res,local:true,localHost:false};
  pingTimer=setInterval(()=>{try{dcSend(guestPeer,{type:'ping',stamp:performance.now()})}catch{}},1500);
  progress('Direct Wi-Fi connection ready.');return guestSession
 }catch(e){close();progress(e.message||String(e));throw e}
}
function watch(cb,err){watchFn=cb;errorFn=err;if(lastState)cb(lastState,rtt);return new Promise(resolve=>{watchEnd=resolve})}
function close(){
 stopping=true;mode=null;watchFn=null;errorFn=null;
 if(watchEnd){watchEnd();watchEnd=null}
 clearInterval(publishTimer);clearInterval(pingTimer);clearTimeout(reconnectTimer);
 if(signal){try{signal.close()}catch{}signal=null}
 for(const p of peers.values())try{p.pc.close()}catch{}peers.clear();
 if(guestPeer){try{guestPeer.pc.close()}catch{}guestPeer=null}
 if(engine){engine.terminate();engine=null}
 for(const q of wPending.values()){clearTimeout(q.timer);q.reject(Error('Local session closed'))}wPending.clear();
 for(const q of pending.values()){clearTimeout(q.timer);q.reject(Error('Local session closed'))}pending.clear();
 if(wakeLock){try{wakeLock.release()}catch{}wakeLock=null}
 hostSession=null;guestSession=null;lastState=null;published=null;publishBusy=false;rtt=0
}
document.addEventListener('visibilitychange',()=>{if(mode==='host'&&!document.hidden)holdScreen()});
window.PartyLocal={get selected(){return selected},host,join,request,watch,close,setSelected,supports};
})();
