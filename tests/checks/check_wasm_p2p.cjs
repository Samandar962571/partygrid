const fs=require('fs'),vm=require('vm'),{spawn}=require('child_process'),assert=require('assert');
const {RTCPeerConnection:RTC}=require('werift'),{loadPyodide}=require('pyodide');
const PORT=8805,BASE='http://127.0.0.1:'+PORT,source=fs.readFileSync('web/local_p2p.js','utf8'),delay=ms=>new Promise(r=>setTimeout(r,ms));
const server=spawn('python',['online_server.py'],{env:{...process.env,PORT:String(PORT)},stdio:['ignore','ignore','pipe']});server.stderr.on('data',d=>console.log(d.toString()));
let host,guest,third;
(async()=>{
 for(let i=0;i<60;i++){try{if((await fetch(BASE+'/health')).ok)break}catch{}await delay(100)}
 const py=await loadPyodide();py.FS.writeFile('/tmp/local-engine.zip',fs.readFileSync('web/local-engine.zip'));py.runPython("import sys\nsys.path.insert(0,'/tmp/local-engine.zip')\nfrom partygrid.browser_bridge import request, states, advance");
 const req=py.globals.get('request'),st=py.globals.get('states'),advance=py.globals.get('advance');
 function post(op,s={},a={}){let v=JSON.parse(req(JSON.stringify({...s,...a,op})));assert(v.ok,v.error);return v.value}
 let h=post('create',{}, {name:'Host',layout:'shared'}),a=post('join',{}, {code:h.code,name:'A'}),b=post('join',{}, {code:h.code,name:'B'});
 function state(...p){return JSON.parse(st(JSON.stringify(p.map(x=>({...x,initial:true})))))}
 const cat=state(h)[0].catalog;assert.equal(Object.keys(cat).length,32);
 for(let [m,meta] of Object.entries(cat)){if(meta[2]>2)continue;post('start',h,{mode:m});advance();assert.equal(state(h,a)[0].mode,m);post('lobby',h)}
 const c=post('join',{}, {code:h.code,name:'C'});post('start',h,{mode:'mystery'});advance();assert.equal(state(h)[0].data.role,'Audience');post('lobby',h);post('leave',h);
 console.log('V12 actual WASM: 32-mode startup and pure registry import passed.');
 class Worker{postMessage(m){if(m.type==='init'){this.timer=setInterval(()=>advance(),33);setTimeout(()=>this.onmessage({data:{type:'ready'}}),1);return}setTimeout(()=>{try{let value=JSON.parse((m.type==='request'?req:st)(JSON.stringify(m.payload)));this.onmessage({data:{type:'result',id:m.id,data:value}})}catch(e){this.onmessage({data:{type:'result',id:m.id,error:String(e)}})}},0)}terminate(){clearInterval(this.timer)}}
 function context(){const el={};for(const id of ['local-progress','choose-online-play','choose-local-play','local-explain','network-modes'])el[id]={textContent:'',classList:{toggle(){}},setAttribute(){},hidden:false};
 const ctx={console,URLSearchParams,location:{search:'?local=1',protocol:'http:',host:'127.0.0.1:'+PORT},document:{getElementById:id=>el[id],addEventListener(){},hidden:false},navigator:{},Worker,WebSocket,RTCPeerConnection:class extends RTC{constructor(conf){super({...conf,iceInterfaceAddresses:{udp4:'127.0.0.1'},iceUseIpv6:false,iceUseDefaultStunServer:false,iceUseTcp:false})}},setTimeout,clearTimeout,setInterval,clearInterval,performance,Map,Promise,JSON,Error,Number,String,window:null};ctx.window=ctx;ctx.isSecureContext=true;vm.createContext(ctx);vm.runInContext(source,ctx);return ctx.PartyLocal}
 host=context();guest=context();third=context();let hs=await host.host({op:'create',name:'TV',layout:'shared'});let H,A,B;host.watch(s=>H=s,e=>console.error(e));
 let as=await guest.join({op:'join',name:'A',code:hs.code});guest.watch(s=>A=s,e=>console.error(e));
 let bs=await third.join({op:'join',name:'B',code:hs.code});third.watch(s=>B=s,e=>console.error(e));
 await host.request({op:'start',mode:'cards'});await delay(500);assert(H.data.hand.length===0&&A.data.hand.length===7&&B.data.hand.length===7);
 await host.request({op:'lobby'});await delay(200);await host.request({op:'start',mode:'tag'});await delay(350);let x=A.players.find(v=>v.id===as.id).x;await guest.request({op:'input',dx:1,dy:0,seq:1});await delay(400);await guest.request({op:'input',dx:0,dy:0,seq:2});let x2=A.players.find(v=>v.id===as.id).x;assert(x!==x2);server.kill('SIGKILL');await new Promise(r=>server.once('exit',r));await guest.request({op:'input',dx:-1,dy:0,seq:3});await delay(400);assert(A.players.find(v=>v.id===as.id).x!==x2);
 console.log('V12 direct WebRTC: controller privacy, movement, and continued play without signaling server verified.');
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{host?.close();guest?.close();third?.close();if(!server.killed)server.kill('SIGKILL');setTimeout(()=>process.exit(process.exitCode||0),500)})
