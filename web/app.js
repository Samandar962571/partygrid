'use strict';
const $=id=>document.getElementById(id),cv=$('board'),ctx=cv.getContext('2d'),W=960,H=540;
const store={get(k){try{return localStorage.getItem(k)}catch{return null}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
const deviceProfileId=store.get('pg-device-id')||(globalThis.crypto?.randomUUID?.()||'pg-'+Date.now()+'-'+Math.random().toString(36).slice(2));store.set('pg-device-id',deviceProfileId);
const avatars={robot:'🤖',cat:'🐱',frog:'🐸',fox:'🦊',panda:'🐼',alien:'👽',ninja:'🥷',ghost:'👻',bear:'🐻',dog:'🐶',owl:'🦉',rabbit:'🐰',unicorn:'🦄',octopus:'🐙',tiger:'🐯',penguin:'🐧',star:'🌟',crown:'👑',dragon:'🐉',wizard:'🧙'};
const categories={tag:'quick',color:'quick',kitchen:'quick',golf:'sports',party:'quick',mystery:'table',draw:'table',gravity:'quick',race:'sports',turbo:'sports',soccer:'sports',pool:'sports',chess:'table',hockey:'sports',clash:'quick',trails:'quick',gems:'quick'};
const icons={tag:'💣',color:'🎨',kitchen:'🥪',golf:'⛳',party:'🏁',mystery:'🔎',draw:'✏️',gravity:'🌀',race:'🏎️',turbo:'🚘',soccer:'⚽',pool:'🎱',chess:'♟️',hockey:'🏒',clash:'🥊',trails:'⚡',gems:'💎'};
let catalog={},session=null,S=null,polling=false,lastInput='',keys=new Set(),direction=new Set(),drawing=null,localLines=[],drawPending=[],drawBusy=false,uiKey='',prevPhase='',selectedLayout='devices',avatar=store.get('pg-avatar')||'robot',homeFilter='all',lobbyFilter='all',lastQR='';
let joystick={x:0,y:0},penColor='#243349',penWidth=6,displayPositions={},lastFrame=performance.now(),boardSignature='',lastDraw=0;
let objectPositions={},renderKey='',showPicker=false,localCursor=null,aiming=false,cursor={x:W/2,y:H/2},cursorDirty=false,cursorBusy=false,inputBusy=false,inputQueue=null,inputSequence=0,frameRequested=true,controllerActive=false,layoutKey='';
const mobile=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>1,nativeRatio=mobile?1:Math.min(1.35,window.devicePixelRatio||1);let ratio=nativeRatio,quality=store.get("pg-quality")||"auto",targetMs=mobile?22:16;function setQuality(v){quality=v;let q={potato:[.5,40],low:[.67,33],medium:[.85,22],high:[nativeRatio,16],auto:[mobile ? .85 : 1,mobile?22:16]}[v]||[1,22];ratio=q[0];targetMs=q[1];cv.width=Math.round(W*ratio);cv.height=Math.round(H*ratio);ctx.setTransform(ratio,0,0,ratio,0,0);renderKey="";store.set("pg-quality",v)}setQuality(quality);
const params=new URLSearchParams(location.search),qrJoin=params.get('controller')==='1';
document.body.classList.toggle('touch-device',mobile);
if(qrJoin){document.body.classList.add('qr-join');$('qrjoinbanner').hidden=false;$('join').textContent='Connect controller'}
function putText(id,v){const e=$(id),n=String(v??'');if(e.textContent!==n)e.textContent=n}
function putHTML(id,v){const e=$(id);if(e.dataset.rendered!==v){e.innerHTML=v;e.dataset.rendered=v}}
function notice(s){putText('notice',s||'');putText('game-error',s||'');$('game-error').hidden=!s}
function fitBoardSize(w,h){const scale=Math.min(w/W,h/H);return {w:Math.floor(W*scale),h:Math.floor(H*scale)}}
function fitCanvas(){
 if($('game').hidden||cv.hidden)return;
 const stage=$('stage'),w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;
 const size=fitBoardSize(w,h),cw=size.w,ch=size.h;
 if(cv.style.width!==cw+'px')cv.style.width=cw+'px';if(cv.style.height!==ch+'px')cv.style.height=ch+'px';
}
if(typeof ResizeObserver!=='undefined'){new ResizeObserver(fitCanvas).observe($('stage'))}
window.addEventListener('resize',fitCanvas);window.visualViewport?.addEventListener('resize',fitCanvas);document.addEventListener('fullscreenchange',()=>requestAnimationFrame(fitCanvas));
function esc(t){return String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function avatarMarkup(id){return avatars[id]||avatars.robot}
function selectAvatar(id){const won=Number(JSON.parse(store.get('pg-stats')||'{}').wins||0),unlock={star:1,crown:3,dragon:5,wizard:10};if(unlock[id]&&won<unlock[id])id='robot';avatar=id;store.set('pg-avatar',id);$('avatars').innerHTML=Object.entries(avatars).map(([key,v])=>{const locked=unlock[key]&&won<unlock[key];return '<button type="button" class="avatar-option '+(avatar===key?'selected':'')+'" data-avatar="'+key+'" aria-label="'+key+'" title="'+(locked?'Unlock after '+unlock[key]+' wins':key)+'" '+(locked?'disabled':'')+'>'+v+'</button>'}).join('');document.querySelectorAll('[data-avatar]').forEach(b=>b.onclick=()=>selectAvatar(b.dataset.avatar))}

selectAvatar(avatars[avatar]?avatar:'robot');
$('name').value=store.get('partygrid-name')||'';$('code').value=(new URLSearchParams(location.search).get('room')||'').toUpperCase();
function layout(l){
 selectedLayout=l==='shared'?'shared':'devices';
 document.querySelectorAll('[data-layout]').forEach(b=>{let picked=b.dataset.layout===selectedLayout;b.classList.toggle('chosen',picked);b.setAttribute('aria-pressed',String(picked))});
 putText('layoutstatus','Selected: '+(selectedLayout==='shared'?'TV / Shared screen ✓':'Individual screens ✓'));
 putText('create',selectedLayout==='shared'?'Create shared-screen room':'Create individual room');
}
document.querySelectorAll('[data-layout]').forEach(b=>{
 b.onclick=()=>layout(b.dataset.layout);
 b.onkeydown=e=>{if(e.key==='Enter'||e.key===' '||e.keyCode===13){e.preventDefault();layout(b.dataset.layout)}}
});layout(params.get('host')==='tv'?'shared':'devices');
let liveSocket=null,liveReady=false,livePing=0,liveSequence=0,livePending=new Map(),lastInputSend=0,streamRetry=0;
async function req(a){
 if(session?.local)return window.PartyLocal.request(a);
 if(session&&liveReady&&liveSocket?.readyState===1&&!['create','join','spectate'].includes(a.op)){
  if(['input','cursor'].includes(a.op)){if(liveSocket.bufferedAmount<32000||a.op==='input'&&!a.dx&&!a.dy){liveSocket.send(JSON.stringify({type:'op',action:a}));return {ok:true}}throw Error('Connection busy')}
  const rid=++liveSequence;
  return new Promise((resolve,reject)=>{const timer=setTimeout(()=>{livePending.delete(rid);reject(Error('Server response timed out. Please retry if needed.'))},8000);livePending.set(rid,{resolve,reject,timer});try{liveSocket.send(JSON.stringify({type:'op',rid,action:a}))}catch(e){clearTimeout(timer);livePending.delete(rid);reject(e)}})
 }
 let r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...session,...a})});let b=await r.json();if(!r.ok||b.error)throw Error(b.error||'Connection error');return b
}
function receiveState(data,ms,stream=false){if(!data)return;S=data;catalog=data.catalog||catalog;const net=session?.local?'LOCAL P2P · ':stream?'ONLINE LIVE · ':'ONLINE / LAN · ';putText('connection','● '+net+(session?.local&&session.localHost?'HOST':ms?Math.round(ms)+'ms':'Connected'));putText('game-connection',net+(session?.local&&session.localHost?'HOST':ms?Math.round(ms)+'ms':'Connected'));render();rememberReplay(data);if(window.V7UI)V7UI.update(S)}
function stream(current){
 return new Promise(resolve=>{
  let sock,done=false,established=false,timeout=null,pingTimer=null;
  const cleanup=()=>{if(done)return;done=true;clearTimeout(timeout);clearInterval(pingTimer);if(liveSocket===sock){liveSocket=null;liveReady=false;for(let q of livePending.values()){clearTimeout(q.timer);q.reject(Error('Connection interrupted'))}livePending.clear()}resolve(established)};
  try{sock=new WebSocket((location.protocol==='https:'?'wss:':'ws:')+'//'+location.host+'/ws');liveSocket=sock}catch{cleanup();return}
  timeout=setTimeout(()=>{try{sock.close()}catch{}cleanup()},10000);
  sock.onopen=()=>{if(session!==current){sock.close();return}sock.send(JSON.stringify({type:'auth',code:current.code,token:current.token}));pingTimer=setInterval(()=>{if(sock.readyState===1&&session===current)sock.send(JSON.stringify({type:'ping',stamp:performance.now()}))},2000)};
  sock.onmessage=e=>{if(session!==current){sock.close();return}try{let m=JSON.parse(e.data);if(m.type==='state'){clearTimeout(timeout);if(!liveReady){liveReady=true;established=true;sock.send(JSON.stringify({type:'ping',stamp:performance.now()}))}receiveState(m.state,livePing,true)}else if(m.type==='pong'){livePing=performance.now()-Number(m.stamp||0)}else if(m.type==='ack'){let q=livePending.get(m.rid);if(q){clearTimeout(q.timer);livePending.delete(m.rid);m.error?q.reject(Error(m.error)):q.resolve(m.result||{ok:true})}}else if(m.type==='error'){sock.close()}}catch(err){console.error(err)}};
  sock.onerror=()=>{try{sock.close()}catch{}cleanup()};sock.onclose=cleanup
 })
}
let entering=false;async function enter(op){if(session||entering)return;entering=true;for(const id of ['create','join','directShared','spectate'])$(id).disabled=true;
 // On touch devices, the Join/Create tap is the gesture that allows native fullscreen.
 if(mobile&&!document.fullscreenElement&&document.documentElement.requestFullscreen){
  document.documentElement.requestFullscreen().then(async()=>{try{await screen.orientation?.lock?.('landscape')}catch{}requestAnimationFrame(fitCanvas)}).catch(()=>{});
 }
 try{notice('');const a={op,name:$('name').value,avatar,profile_id:deviceProfileId,layout:selectedLayout,password:$('room-password').value,code:$('code').value.trim().toUpperCase()};
  if(!a.name.trim())throw Error('Enter your nickname');
  const local=window.PartyLocal?.selected;
  if(local){session=await (op==='create'?window.PartyLocal.host(a):window.PartyLocal.join(a))}
  else session=await req(a);
  store.set('partygrid-name',$('name').value);saveSession();streamRetry=0;poll()
 }catch(e){notice(e.message)}finally{entering=false;for(const id of ['create','join','directShared','spectate'])$(id).disabled=false}}
$('create').onclick=()=>enter('create');$('directShared').onclick=()=>{layout('shared');enter('create')};$('join').onclick=()=>enter('join');$('spectate').onclick=()=>enter('spectate');
$('homebrand').onclick=e=>{e.preventDefault();if(!session)window.scrollTo({top:0,behavior:'smooth'})};
function saveSession(){try{sessionStorage.setItem('pg-session',JSON.stringify(session));sessionStorage.setItem('pg-seq',String(inputSequence))}catch{}
 if(session&&!session.localHost)store.set('pg-resume',JSON.stringify({session,seq:inputSequence,until:Date.now()+180000,origin:location.origin}));
 else store.set('pg-resume','');
}
function resumeTicket(){try{const v=JSON.parse(store.get('pg-resume')||'null');if(v&&v.until>Date.now()&&v.origin===location.origin&&v.session)return v;store.set('pg-resume','')}catch{}return null}
async function restoreSession(saved,seq){
 if(!saved||session)return;inputSequence=Number(seq||0)+10000;
 if(saved.local){
  window.PartyLocal?.setSelected(true);
  if(saved.localHost){session=null;saveSession();notice('The browser host was reloaded. Create a new Local room.');return}
  if(!window.PartyLocal){notice('Local Play needs a modern browser');return}
  entering=true;try{session=await window.PartyLocal.join({op:'resume',code:saved.code,token:saved.token,id:saved.id});saveSession();poll()}catch(e){session=null;saveSession();notice(e.message)}finally{entering=false}
 }else if(params.get('local')!=='1'){session=saved;poll()}
}
function send(a){if(session)req(a).catch(e=>notice(e.message))}
function view(v){for(const id of ['home','lobby','game'])$(id).hidden=id!==v;document.body.classList.toggle('playing',v==='game');if(v!=='game')document.body.classList.remove('controller-mode','display-mode','precision-mode','private-controls');else requestAnimationFrame(fitCanvas)}
async function leave(){if(session)try{await req({op:'leave'})}catch{}const wasLocal=session?.local;session=null;saveSession();if(wasLocal)window.PartyLocal?.close();if(liveSocket)try{liveSocket.close()}catch{}S=null;polling=false;prevPhase='';inputQueue=null;drawPending=[];cursorDirty=false;lastInput='';keys.clear();direction.clear();joystick={x:0,y:0};view('home');notice('');$('connection').textContent='LAN / PRIVATE ROOMS'}
async function fullscreen(){try{if(document.fullscreenElement){await document.exitFullscreen?.()}else if(document.documentElement.requestFullscreen){await document.documentElement.requestFullscreen();if(mobile)try{await screen.orientation?.lock?.('landscape')}catch{}}else notice('Rotate your phone to landscape; it will fill the available screen.')}catch{notice('Fullscreen blocked by browser. Rotate your phone to landscape.')}requestAnimationFrame(fitCanvas)}
$('fullscreen').onclick=fullscreen;$('readyfullscreen').onclick=fullscreen;
$('leave').onclick=leave;$('quit').onclick=leave;$('back').onclick=()=>{showPicker=false;send({op:'lobby'})};$('restart').onclick=()=>send({op:'restart'});$('another').onclick=()=>{showPicker=true;send({op:'lobby'})};$('next').onclick=()=>send({op:'next'});
function configure(format){send({op:'configure',format,round_count:Number($('rounds').value)})}
document.querySelectorAll('[data-format]').forEach(b=>b.onclick=()=>configure(b.dataset.format));$('rounds').onchange=()=>configure('tournament');
function inviteURL(){const local=!session?.local&&['localhost','127.0.0.1'].includes(location.hostname);let base=local&&S?.lan_urls?.length?($('lanselect').value||S.lan_urls[0]):location.origin;return base+'/?room='+session.code+(session?.local?'&local=1':'')+(S?.layout==='shared'?'&controller=1':'')}
function showInvite(){let local=!session?.local&&['localhost','127.0.0.1'].includes(location.hostname),options=S.lan_urls||[];const picker=$('lanpicker'),select=$('lanselect');
 if(options.length>1){picker.hidden=false;let k=options.join(',');if(select.dataset.key!==k){select.innerHTML=options.map(u=>'<option value="'+esc(u)+'">'+esc(u)+'</option>').join('');select.dataset.key=k}}else{picker.hidden=true;select.innerHTML=''}
 if(local&&!options.length){$('qrwrap').hidden=true;$('lanlink').textContent='Open the game on the PC using its IPv4 address to generate a phone-ready QR.';return}
 let url=inviteURL();$('qrwrap').hidden=false;$('lanlink').textContent=url;if(lastQR!==url){$('roomqr').src='/api/qr?url='+encodeURIComponent(url);lastQR=url}
}
$('lanselect').onchange=showInvite;
$('copy').onclick=async()=>{let url=inviteURL();if(!session?.local&&['localhost','127.0.0.1'].includes(location.hostname)&&!S?.lan_urls?.length){notice('Open the game using your PC IPv4 address before sharing.');return}try{await navigator.clipboard.writeText(url);notice('Invite copied!')}catch{notice('Share this link: '+url)}};
function chooseFilter(id,v){if(id==='home'){homeFilter=v;renderCatalog('home')}else{lobbyFilter=v;uiKey='';renderCatalog('lobby')}}
$('homefilter').onchange=e=>chooseFilter('home',e.target.value);$('lobbyfilter').onchange=e=>chooseFilter('lobby',e.target.value);
function compatible(id){const m=catalog[id],n=S?.players?.length||0;if(S?.players?.some(p=>p.bot)&&!['tag','color','kitchen','gravity','party','race','turbo','soccer','clash','gems','trails','golf','hockey','freeze','delivery','musical','volley','prop','memory','stack','bump','cards','bingo','ludo'].includes(id))return false;return n>=m[2]&&n<=m[3]&&(S?.format!=='teams'||(m[6]&&n%2===0))}
function renderCatalog(where){
 const lobby=where==='lobby',filter=lobby?lobbyFilter:homeFilter,el=$(lobby?'modes':'homecatalog'),host=lobby&&S?.host===S?.you;
 const fav=JSON.parse(store.get('pg-favorites')||'[]'),recent=JSON.parse(store.get('pg-recent')||'[]');const items=Object.entries(catalog).filter(([id])=>filter==='all'||categories[id]===filter||(filter==='favorites'&&fav.includes(id))||(filter==='recent'&&recent.includes(id)));
 if(!items.length){el.innerHTML='<p class="fine">No games in this category.</p>';return}
 el.innerHTML=items.map(([id,m])=>{
  const n=lobby?S.players.length:0,allowed=lobby?compatible(id):true;
  const disabled=lobby&&(!host||!allowed);
  const why=lobby&&!allowed?(S.format==='teams'&&!m[6]?'Not for team mode':n<m[2]?'Need '+m[2]+' players':n>m[3]?'Max '+m[3]+' players':'Use an even player count'):'';
  return '<article class="gamecard card-'+id+'"><div class="card-image thumb-sprite" data-thumb="'+id+'" aria-hidden="true"></div><div class="card-text"><div class="card-meta"><span>'+(icons[id]||'🎮')+' '+(categories[id]==='sports'?'SPORTS':categories[id]==='table'?'TABLETOP':'PARTY')+'</span><span>'+m[2]+(m[3]===m[2]?'':'–'+m[3])+' players · '+Math.ceil(m[1]/60)+' min</span></div><h3>'+esc(m[0])+'</h3><p>'+esc(m[4])+'</p><button class="'+(lobby?'play-card':'learn-card')+'" data-mode="'+id+'" '+(disabled?'disabled':'')+'>'+(lobby?(why||(!host?'Host selects':'Play')):'Choose room')+'</button><button data-tutorial="'+id+'">How to play</button><button class="favorite" data-fav="'+id+'">'+(fav.includes(id)?'★':'☆')+'</button>'+(lobby?'<button data-vote="'+id+'">Vote</button>':'')+'</div></article>'
 }).join('');
 el.querySelectorAll('[data-tutorial]').forEach(b=>b.onclick=()=>window.V7UI?.tutorial(b.dataset.tutorial));
 el.querySelectorAll('[data-fav]').forEach(b=>b.onclick=()=>{const ids=JSON.parse(store.get('pg-favorites')||'[]');store.set('pg-favorites',JSON.stringify(ids.includes(b.dataset.fav)?ids.filter(x=>x!==b.dataset.fav):[...ids,b.dataset.fav]));renderCatalog(where)});el.querySelectorAll('[data-vote]').forEach(b=>b.onclick=()=>send({op:'vote_game',mode:b.dataset.vote}));
 el.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{if(lobby)send({op:'start',mode:b.dataset.mode});else{$('name').focus();window.scrollTo({top:$('name').getBoundingClientRect().top+scrollY-90,behavior:'smooth'});notice('Create or join a room to play '+catalog[b.dataset.mode][0])}})
}
fetch('/api/catalog').then(r=>r.json()).then(c=>{catalog=c;putText('game-count',Object.keys(c).length);putText('games-heading-count',Object.keys(c).length);if(!qrJoin)renderCatalog('home')}).catch(()=>notice('Could not load game library. Start the server and refresh.'));
async function poll(){if(polling||!session)return;polling=true;const current=session;try{
 if(current.local){await window.PartyLocal.watch((data,ms)=>{if(session===current)receiveState(data,ms,true)},e=>{if(session===current){putText('connection','LOCAL INTERRUPTED');notice(e)}});return}
 while(session===current){
  const useStream=typeof WebSocket!=='undefined'&&(location.protocol==='https:'||params.get('online')==='1');
  if(useStream&&performance.now()>=streamRetry){const established=await stream(current);streamRetry=established?performance.now()+3500:Number.POSITIVE_INFINITY;if(session!==current)break}
  try{const ping=performance.now();let r=await fetch('/api/state?code='+encodeURIComponent(current.code),{cache:'no-store',headers:{'X-Party-Token':current.token}});let data=await r.json();
   if(session!==current)break;
   if(!r.ok){if(r.status===404){await leave();notice('Room expired. Join again.');break}throw Error(data.error||'Server error')}
   receiveState(data,performance.now()-ping)
  }catch(e){$('connection').textContent='RECONNECTING';notice('Connection or app interrupted; retrying…');console.error(e)}
  let delay=location.protocol==='https:'?(S?.phase==='playing'?S?.controller?190:130:350):(S?.controller?110:72);
  await new Promise(ok=>setTimeout(ok,delay));
 }
}finally{polling=false}}
function badge(p,score=false){return '<span class="player" style="--player-color:'+p.color+'"><span class="badge-avatar">'+avatarMarkup(p.avatar)+'</span><span>'+esc(p.name)+(p.id===S.you?' (you)':'')+(S.format==='teams'?' · '+(p.team===0?'Electric':'Sunset'):'')+(score?' · '+p.score:'')+(p.alive===false&&S.phase!=='lobby'?' · OUT':'')+'</span></span>'}
function extension(m){if(window.PartyGridRenderers?.[m])return window.PartyGridRenderers[m];if(['cards','bingo','ludo'].includes(m))return window.V8Table;if(m==='stack')return window.V8Stack;if(m==='bump')return window.V8Bump;if(['prop','freeze','delivery','musical','memory'].includes(m))return window.V7Party;if(['trivia','mines','relay','pulse'].includes(m))return window.V7Table;if(m==='volley')return window.V7Sports;if(['race','turbo','soccer'].includes(m))return globalThis.ExtraDrive;if(['pool','chess','hockey'].includes(m))return globalThis.ExtraTable;if(['clash','trails','gems'].includes(m))return globalThis.ExtraParty;return null}
function render(){
 if(!S)return;
 const host=S.host===S.you,m=S.mode,controller=S.layout==='shared'&&!S.display;
 $('game').dataset.mode=m;
 if(S.phase==='lobby'){
  if(prevPhase!=='lobby'){view('lobby');notice('');uiKey='';lastQR='';displayPositions={}}
  document.body.classList.toggle('controller-lobby-mode',controller);$('controllerLobby').hidden=!controller;$('hostLobby').hidden=controller;
  if(controller){
   const me=S.players.find(p=>p.id===S.you);putText('readyname',avatarMarkup(me?.avatar)+' '+(me?.name||'Player'));putText('roomcode',S.code);putText('layoutlabel','PHONE CONTROLLER');putText('hostnote','Connected to TV room');prevPhase=S.phase;return;
  }
  $('layoutlabel').textContent=(session?.local?'LOCAL P2P · ':'')+(S.layout==='shared'?'SHARED SCREEN · QR CONTROLLERS':'INDIVIDUAL SCREENS · PRIVATE ROOM');
  $('roomcode').textContent=S.code;$('roomcode2').textContent=S.code;
  $('count').textContent=S.players.length+'/8';putHTML('roster',S.players.map(p=>badge(p)).join('')||(S.display?'<p class="fine">Waiting for phones to scan the QR.</p>':''));
  $('hostnote').textContent=(host?(S.display?'This device is the shared display.':'You are hosting and playing.'):'You are connected. Waiting for the host.');
  $('qrcaption').textContent=S.layout==='shared'?'Scan to use phone as controller':'Scan to join room';showInvite();
  document.querySelectorAll('[data-format]').forEach(b=>{b.classList.toggle('chosen',b.dataset.format===S.format);b.disabled=!host;b.setAttribute('aria-pressed',b.dataset.format===S.format)});
  $('roundlabel').hidden=S.format!=='tournament';$('rounds').disabled=!host;$('rounds').value=String(S.round_count);
  $('formatnote').textContent=S.format==='teams'?'Balanced teams. Even number of players required. Team-compatible games only.':S.format==='tournament'?'After the opening game, compatible games rotate. Placement points decide the champion. Ties trigger extra rounds.':'Choose any game compatible with your room.';
  $('selecttitle').textContent=S.format==='tournament'?'Choose tournament opening match':'Pick the next game';
  let k='lobby:'+S.players.length+':'+host+':'+S.format+':'+lobbyFilter;
  if(uiKey!==k){renderCatalog('lobby');uiKey=k}if(showPicker){showPicker=false;requestAnimationFrame(()=>$('selecttitle').scrollIntoView?.({block:'start',behavior:'smooth'}))}
 }else{
  if(prevPhase==='lobby'||!prevPhase){view('game');notice('');uiKey='';localLines=[];drawPending=[];displayPositions={};boardSignature='';localCursor=null;aiming=false;keys.clear();direction.clear();joystick={x:0,y:0};cursor={x:W/2,y:H/2};updatePadPointer();layoutKey='';document.body.classList.remove('controller-lobby-mode')}
  if(prevPhase==='results'&&S.phase==='playing'){uiKey='';localLines=[];drawPending=[];drawing=null;keys.clear();direction.clear();joystick={x:0,y:0};cursor={x:W/2,y:H/2};updatePadPointer();boardSignature=''}
  const d=S.data,meta=catalog[m],kind=meta?.[5]||'move',ext=extension(m),me=S.players.find(p=>p.id===S.you),precision=kind==='tap'||kind==='draw',stageControls=['trivia','pulse','cards','bingo','ludo'].includes(m)||(m==='party'&&d.stage===2)||(m==='mystery'&&d.voting);
  const platform=m==='tag'||(m==='party'&&d.stage===0);const active=S.phase==='playing'&&me?.alive!==false&&!me?.finished&&!S.display,move=active&&!precision&&!stageControls,usesPad=controller&&active&&((kind==='tap'&&!['trivia','pulse','cards','bingo','ludo'].includes(m))||(['draw','relay'].includes(m)&&d.drawer===S.you));
  document.body.classList.toggle('private-controls',controller&&['cards','bingo','ludo'].includes(m)&&S.phase==='playing');document.body.classList.toggle('display-mode',S.display);document.body.classList.toggle('controller-mode',controller);document.body.classList.toggle('precision-mode',precision&&!controller);
  $('board').hidden=controller;$('controllercard').hidden=!controller;$('padwrap').hidden=!usesPad;$('padconfirm').hidden=!(usesPad&&kind==='tap');
  $('padlabel').textContent=['draw','relay'].includes(m)?'DRAW HERE · INK APPEARS ON TV':'TOUCHPAD · MOVE TV CURSOR';
  $('padconfirm').textContent=m==='chess'?'Select square':'Shoot / confirm';
  $('controllerwait').hidden=usesPad||move||S.phase!=='playing'||stageControls||(['draw','relay'].includes(m)&&d.drawer!==S.you);
  putText('meavatar',avatarMarkup(me?.avatar));putText('controllername',me?.name||'');putText('controllerinstruction',usesPad?'Watch the colored cursor on the TV.':m==='mystery'&&d.evidence?.length?'Verified safe: '+d.evidence.join(', '):stageControls?'Use the buttons below.':'Look at the shared screen.');
  putText('controllerstatus',S.phase==='results'?'Round complete':me?.alive===false?'OUT · Watch the big screen':'Score: '+(me?.score??0));
  putText('mode-label',(meta?.[0]||m).toUpperCase()+(S.format==='tournament'?' · MATCH '+S.tournament?.round:''));
  putText('timer',S.phase==='results'?'FIN':Math.ceil(m==='tag'?(d.boom||0):S.seconds)+'s');putText('objective',S.phase==='results'?S.message:(meta?.[4]||''));
  $('scores').hidden=controller;putHTML('scores',controller?'':[...S.players].sort((a,b)=>b.score-a.score).map(p=>badge(p,true)).join(''));
  $('movement').hidden=!move;$('playarea').classList.toggle('has-movement',move);
  $('playarea').classList.toggle('has-action',move&&kind==='moveAction'&&(!(m==='party')||d.stage===0));$('playarea').classList.toggle('platform-controls',platform);
  let layoutId=[controller,S.display,precision,move,kind==='moveAction',usesPad,S.phase,m].join(':');if(layoutId!==layoutKey){layoutKey=layoutId;requestAnimationFrame(fitCanvas)}
  const label=ext?.actionLabel?.(S)|| (platform?(me?.dash_cooldown>0?'DASH '+Math.ceil(me.dash_cooldown)+'s':'DASH'):m==='gravity'?'Flip':m==='kitchen'?'Drop':m==='tag'?(me?.dash_cooldown>0?'Dash '+Math.ceil(me.dash_cooldown)+'s':'Dash'):m==='color'?(me?.dash_cooldown>0?'Splash '+Math.ceil(me.dash_cooldown)+'s':'Splash'):'Action');
  putText('action',label);$('action').disabled=(platform||m==='color')&&me?.dash_cooldown>0;
  $('action').hidden=kind!=='moveAction'||(m==='party'&&d.stage!==0);$('stack-drop').hidden=m!=='stack'||!move;$('jump').hidden=!platform||!move;putText('jump',me?.jumps_left===0?'JUMP · WAIT':'JUMP');$('jump').disabled=me?.jumps_left===0;
  let hint='';
  if(ext?.hint)hint=ext.hint(S);
  else if(m==='tag')hint=S.display?'Jump, double jump, dash and pass the marker • Round '+d.round+' • '+Math.ceil(d.boom)+'s':me?.alive?(d.holder===S.you?'YOU HAVE IT! Tag a friend.':'Avoid the tagged player!')+' · '+Math.ceil(d.boom)+'s · Jump twice, dash or drop through ledges.':'You are out. Watch the round.';
  else if(m==='color')hint='Paint tiles · Splash claims a 3×3 patch of tiles every 5 seconds.';
  else if(m==='kitchen')hint='Orders: '+d.delivered+' · Streak: '+(d.combo||0)+' · Recipe: '+d.recipe.map((x,i)=>i<d.progress?'✓ '+x:x).join(' → ')+(me?' · Carrying: '+(me.carry||'nothing'):'');
  else if(m==='golf')hint=S.display?'Aim and shoot using your controllers.':controller?'Move the TV cursor with the touchpad, then Shoot. Strokes: '+me?.strokes:'Tap to aim, farther tap = stronger shot. Strokes: '+me?.strokes;
  else if(m==='gravity')hint='Move right. Flip gravity to avoid obstacles.';
  else if(m==='party')hint=['Jump between platforms, dash and reach the finish flag.','Keep off the disappearing floor.','Memorize the sequence; repeat using buttons.'][d.stage]||'';
  else if(m==='mystery')hint=S.phase==='playing'?(S.display?'Watch the mystery unfold.':('Role: '+d.role+' · '))+(d.voting?' Vote now!':' Evidence: '+d.collected+'/'+d.required)+(d.evidence?.length?' · Verified safe: '+d.evidence.join(', '):''):'Saboteur: '+(S.players.find(p=>p.id===d.saboteur)?.name||'Unknown');
  else if(['draw','relay'].includes(m))hint=S.phase==='results'?'Word: '+d.word:S.display?'Watch the artist; guess using your phone.':d.drawer===S.you?'Draw: '+d.word:'Guess the mystery word!';
  if(controller&&m==='chess')hint=hint.replace('Select piece, then marked square.','Move TV cursor, press Select twice.');
  if(controller&&m==='pool')hint=hint.replace('Tap an aim point (farther = stronger), then pocket your group.','Move TV cursor, then press Shoot.');
  if(m==='tag'&&d.map_title)hint=d.map_title+' · '+hint;if(m==='mystery'&&d.case_title)hint=d.case_title+' · '+hint;if(d.pack_name&&['trivia','draw','relay'].includes(m))hint=d.pack_name+' · '+hint;if(d.afk_remaining!=null)hint+=' · AFK '+Math.ceil(d.afk_remaining)+'s';
  putText('gamehint',S.phase==='results'?S.message:hint||meta?.[4]||'');
  controls(m,d,me);$('guesslog').hidden=controller||!['draw','relay'].includes(m);if(['draw','relay'].includes(m)&&!controller)putHTML('guesslog',(d.guesses||[]).slice(-6).map(g=>'<span><b>'+esc(g.name)+':</b> '+esc(g.text)+'</span>').join(''));
  $('postgame').hidden=S.phase!=='results'||controller||!!replayStart;
  if(S.phase==='results'&&!controller){
   const t=S.tournament,winning=t?.winner&&S.players.find(p=>p.id===t.winner),leaders=[...S.players].sort((a,b)=>b.score-a.score);
   $('winner-title').textContent=winning?'🏆 Champion: '+winning.name:S.format==='teams'&&S.team_result?(S.team_result[0]===S.team_result[1]?'Teams tied':(S.team_result[0]>S.team_result[1]?'Electric':'Sunset')+' team wins'):S.format==='tournament'?'Match '+t?.round+' standings':S.message||'Round complete';
   $('tournamentboard').innerHTML=t?Object.entries(t.points).sort((a,b)=>b[1]-a[1]).map(([id,v])=>'<span class="rank-row">'+esc(S.players.find(p=>p.id===id)?.name||'Left player')+'<b>'+v+' pts</b></span>').join(''):S.team_result?'<span class="rank-row">Electric <b>'+S.team_result[0]+'</b></span><span class="rank-row">Sunset <b>'+S.team_result[1]+'</b></span>':leaders.map(p=>badge(p,true)).join('');
   $('next').hidden=!host||!t||!!t.winner;$('next').textContent=t?.ties?.length?'Tiebreaker match':'Next match';
   $('back').hidden=!host;$('another').hidden=!host;$('restart').hidden=!host;$('restart').textContent=t?'Restart tournament':'Restart';$('waitnote').textContent=host?'Restart, pick another game, or go back to the lobby.':'Waiting for the host.';
  }
 }
 prevPhase=S.phase;
}
function controls(m,d,me){
 const box=$('interactive'),tableKey=['cards','bingo','ludo'].includes(m)?JSON.stringify([d.turn,d.hand,d.can_play,d.card_draw_allowed,d.called,d.bingo_board,d.ludo_roll,d.ludo_phase,d.ludo_legal,d.ludo_pawns]):'',k=S.phase+':'+m+':'+(d.stage??'')+':'+(d.voting??'')+':'+(d.voted??'')+':'+(d.show_until>0)+':'+d.drawer+':'+S.display+':'+(d.trivia_round??'')+':'+(d.answer_locked??'')+':'+(d.relay_round??'')+':'+(d.reveal??'')+':'+(d.flag_mode??'')+':'+tableKey;
 if(k===uiKey)return;uiKey=k;box.innerHTML='';if(S.phase!=='playing'||S.display)return;
 function button(t,a){let b=document.createElement('button');b.textContent=t;b.onclick=()=>send({op:'action',...a});box.append(b)}
 if(['cards','bingo','ludo'].includes(m)){
   const own=d.turn===S.you;
   const wrap=document.createElement('div');wrap.className='v8-private '+m;
   const head=document.createElement('div');head.className='v8-private-head';head.textContent=own?'YOUR TURN':('Waiting for '+(S.players.find(p=>p.id===d.turn)?.name||'player'));wrap.append(head);
   const row=document.createElement('div');row.className='v8-grid';
   function tile(t,a,disabled=false,style=''){const b=document.createElement('button');b.textContent=t;b.className=style;b.disabled=disabled;b.onclick=()=>send({op:'action',...a});row.append(b);return b}
   if(m==='cards'){
     let chosen=store.get('pg-card-color')||'red';const pick=document.createElement('select');pick.setAttribute('aria-label','Wild card color');pick.innerHTML=['red','yellow','green','blue'].map(c=>'<option value="'+c+'">'+c.toUpperCase()+'</option>').join('');pick.value=chosen;pick.onchange=()=>{chosen=pick.value;store.set('pg-card-color',chosen)};
     const top=document.createElement('p');top.textContent='Top: '+(d.top_card?.color||'')+' '+(d.top_card?.rank??'')+' · Match '+(d.active_color||'');wrap.append(top,pick);
     for(const c of d.hand||[]){const b=tile(String(c.rank).toUpperCase(),{kind:'play',card:c.id},!own||!(d.can_play||[]).includes(c.id),'v8-card v8-'+c.color);b.onclick=()=>send({op:'action',kind:'play',card:c.id,color:chosen})}
     tile('DRAW',{kind:'draw'},!d.card_draw_allowed,'v8-draw');
   }else if(m==='bingo'){
     const marked=d.called||[];for(const n of d.bingo_board||[])tile(String(n),{kind:'call',number:n},!own||marked.includes(n),marked.includes(n)?'v8-marked':'');
   }else{
     const p=d.ludo_pawns?.[S.you]||[];head.textContent+=(d.ludo_roll?' · Dice '+d.ludo_roll:'');
     tile('ROLL DICE',{kind:'roll'},!own||d.ludo_phase!=='roll','v8-draw');for(let i=0;i<4;i++)tile('Pawn '+(i+1)+' · '+(p[i]===-1?'Home':p[i]??0),{kind:'pawn',pawn:i},!own||d.ludo_phase!=='move'||!(d.ludo_legal||[]).includes(i));
   }
   wrap.append(row);box.append(wrap);return
 }
 if(m==='trivia'&&d.options&&!d.answer_locked&&d.stage==='answer'){d.options.forEach((v,i)=>button(S.controller?String.fromCharCode(65+i):String.fromCharCode(65+i)+': '+v,{choice:i}));}
 if(m==='pulse')button('TAP ON BEAT',{kind:'tap'});if(m==='mines')button(d.flag_mode?'Flag on: next tile':'Flag next tile',{kind:'flag_mode'});
 if(m==='party'&&d.stage===2&&d.show_until<=0){['🟢 Green','🟣 Purple','🟡 Yellow','🔵 Blue'].forEach((v,i)=>button(v,{button:i}))}
 if(m==='mystery'&&d.voting&&!d.voted)S.players.forEach(p=>button('Vote '+p.name,{vote:p.id}));
 if(['draw','relay'].includes(m)){
  if(d.drawer===S.you){
   const colors=['#243349','#ef6262','#f3bd31','#3aab7d','#397fe8','#9b60e5','#ffffff'];
   colors.forEach(c=>{let b=document.createElement('button');b.className='swatch'+(penColor===c?' selected':'');b.style.setProperty('--swatch',c);b.setAttribute('aria-label','Pen color '+c);b.onclick=()=>{penColor=c;box.querySelectorAll('.swatch').forEach(x=>x.classList.remove('selected'));b.classList.add('selected')};box.append(b)});
   let size=document.createElement('button');size.textContent='Pen: '+penWidth;size.onclick=()=>{penWidth=penWidth===3?6:penWidth===6?12:penWidth===12?20:3;size.textContent='Pen: '+penWidth};box.append(size);button('Clear canvas',{clear:true});
  }else{let input=document.createElement('input'),b=document.createElement('button');input.placeholder='Type your guess';b.textContent='Guess';function submit(){send({op:'action',guess:input.value});input.value=''}b.onclick=submit;input.onkeydown=e=>{if(e.key==='Enter')submit()};box.append(input,b)}
 }
}
function drawCursors(){
 if(!S?.display||S.layout!=='shared'||S.phase!=='playing')return;
 if(catalog[S.mode]?.[5]!=='tap'&&!['draw','relay'].includes(S.mode))return;
 for(const p of S.players){
  if(!p.cursor_visible||(['draw','relay'].includes(S.mode)&&p.id!==S.data.drawer))continue;
  const x=Math.max(13,Math.min(W-13,p.cursor_x)),y=Math.max(13,Math.min(H-13,p.cursor_y));
  ctx.save();ctx.strokeStyle=p.color;ctx.lineWidth=3;ctx.beginPath();ctx.arc(x,y,15,0,Math.PI*2);ctx.stroke();ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(x-23,y);ctx.lineTo(x-8,y);ctx.moveTo(x+8,y);ctx.lineTo(x+23,y);ctx.moveTo(x,y-23);ctx.lineTo(x,y-8);ctx.moveTo(x,y+8);ctx.lineTo(x,y+23);ctx.stroke();
  ctx.fillStyle='#10182be0';ctx.font='bold 13px system-ui';let text=p.name.slice(0,16),w=ctx.measureText(text).width+14,xx=Math.max(1,Math.min(W-w-1,x-w/2)),yy=Math.max(1,y-42);ctx.beginPath();ctx.roundRect(xx,yy,w,19,6);ctx.fill();ctx.fillStyle=p.color;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(text,xx+w/2,yy+10);ctx.restore();
 }
}
function drawBoard(t=performance.now()){
 if(!S||S.phase==='lobby'||$('game').hidden||cv.hidden||document.hidden)return;
 const dt=Math.min(.1,Math.max(0,(t-lastFrame)/1000));lastFrame=t;
 const signature=S.round_id+':'+S.mode+':'+S.phase+':'+(S.data.stage??'')+':'+(S.tournament?.round??0);if(boardSignature!==signature){displayPositions={};objectPositions={};renderKey='';boardSignature=signature}
 for(const p of S.players){
  let q=displayPositions[p.id];if(!q||Math.hypot(p.x-q.x,p.y-q.y)>160||S.phase==='results')displayPositions[p.id]={x:p.x,y:p.y,speed:0};
  else{let vx=p.x-q.x,vy=p.y-q.y,f=1-Math.exp(-dt*21);q.x+=vx*f;q.y+=vy*f;q.speed=Math.hypot(vx,vy)*21}
 }
 // Smooth independent sports objects as well as players, without changing server-authoritative positions.
 const ease=1-Math.exp(-dt*23);
 function interp(obj,key){if(!obj)return obj;let q=objectPositions[key];if(!q||Math.hypot(obj.x-q.x,obj.y-q.y)>170)q=objectPositions[key]={x:obj.x,y:obj.y};else{q.x+=(obj.x-q.x)*ease;q.y+=(obj.y-q.y)*ease}return {...obj,x:q.x,y:q.y}}
 let scene=S;
 if(S.mode==='soccer')scene={...S,data:{...S.data,ball:interp(S.data.ball,'football')}};
 if(S.mode==='hockey')scene={...S,data:{...S.data,puck:interp(S.data.puck,'puck')}};
 if(S.mode==='pool')scene={...S,data:{...S.data,balls:(S.data.balls||[]).map(b=>b.pocketed?b:interp(b,'ball-'+b.n))}};
 // Don't repaint a static chess board or completed sketch hundreds of times per second.
 if(['chess','cards','bingo','ludo','draw','relay'].includes(S.mode)||S.phase==='results'){
   const cursors=S.display?S.players.map(p=>[p.cursor_visible,p.cursor_x,p.cursor_y]).join('|'):'';
   const revision=['draw','relay'].includes(S.mode)?JSON.stringify([S.phase,S.data.lines?.length,S.data.lines?.at(-1),localLines.length,localLines.at(-1),cursors,S.data.word,S.players.map(p=>p.score)]):JSON.stringify([S.mode,S.phase,{...S.data,card_turn_left:Math.ceil(S.data.card_turn_left||0),bingo_turn_left:Math.ceil(S.data.bingo_turn_left||0),ludo_turn_left:Math.ceil(S.data.ludo_turn_left||0)},S.players.map(p=>[p.id,p.score,p.alive]),cursors,localCursor]);
   if(renderKey===revision)return;renderKey=revision;
 }
 const ext=extension(S.mode);scene={...scene,localCursor};if(S.mode==='tag'||(S.mode==='party'&&S.data.stage===0))PlatformArt.draw(ctx,scene,displayPositions,t/1000);else if(ext?.draw)ext.draw(ctx,scene,displayPositions,t/1000,localLines);else PartyArt.draw(ctx,scene,displayPositions,t/1000,localLines);drawCursors();
}
let perfAvg=0,perfFrames=0,replayFrames=[],replayRound='',replayStart=0;function rememberReplay(data){if(data.controller)return;if(data.round_id!==replayRound){replayRound=data.round_id;replayFrames=[];replayStart=0}if(data.phase==='playing'){replayFrames.push({at:performance.now(),state:data});while(replayFrames.length>1&&performance.now()-replayFrames[0].at>5500)replayFrames.shift()}}$('replay').onclick=()=>{if(replayFrames.length>1){replayStart=performance.now();$('postgame').hidden=true}};function frame(t){if(t-lastDraw>=targetMs){lastDraw=t;const begin=performance.now();try{if(replayStart&&S?.phase==='results'){const live=S,elapsed=t-replayStart,first=replayFrames[0]?.at||0,chosen=[...replayFrames].reverse().find(f=>f.at-first<=elapsed)||replayFrames[0];if(elapsed>5500||!chosen){replayStart=0;render()}else{S=chosen.state;try{drawBoard(t);ctx.save();ctx.fillStyle='#15243b';ctx.fillRect(8,8,110,26);ctx.fillStyle='#fff';ctx.font='bold 16px Arial';ctx.fillText('REPLAY',17,27);ctx.restore()}finally{S=live}}}else drawBoard(t)}catch(e){console.error(e)}if(S?.phase==='playing'&&!S.controller){perfAvg=perfAvg*.9+(performance.now()-begin)*.1;perfFrames++;if(quality==='auto'&&perfFrames%90===0&&perfAvg>targetMs*.7&&ratio>.5){ratio=Math.max(.5,ratio*.8);targetMs=Math.min(40,targetMs+5);cv.width=Math.round(W*ratio);cv.height=Math.round(H*ratio);ctx.setTransform(ratio,0,0,ratio,0,0);renderKey=''}}}requestAnimationFrame(frame)}requestAnimationFrame(frame);
async function flushInput(){if(inputBusy||!inputQueue||!session)return;inputBusy=true;try{while(inputQueue&&session){let a=inputQueue;inputQueue=null;try{await req(a)}catch{}}}finally{inputBusy=false}}
function input(){if(!S||S.display||S.phase!=='playing'||!['move','moveAction'].includes(catalog[S.mode]?.[5]))return;
 let gp=navigator.getGamepads?.()?.[0],has=(...list)=>list.some(k=>keys.has(k)||direction.has(k)),dx=+has('d','ArrowRight','right')- +has('a','ArrowLeft','left')+joystick.x+(Math.abs(gp?.axes?.[0]||0)>.15?gp.axes[0]:0),dy=+has('s','ArrowDown','down')- +has('w','ArrowUp','up')+joystick.y+(Math.abs(gp?.axes?.[1]||0)>.15?gp.axes[1]:0);dx=Math.max(-1,Math.min(1,dx));dy=Math.max(-1,Math.min(1,dy));
 const k=dx.toFixed(2)+':'+dy.toFixed(2);
 const t=performance.now(),period=session?.local?100:location.protocol==='https:'?180:liveReady?140:90;if(k!==lastInput||((dx||dy)&&t-lastInputSend>=period)){lastInput=k;lastInputSend=t;inputQueue={op:'input',dx,dy,seq:++inputSequence};flushInput()}
}
let gpAction=false,gpJump=false;setInterval(()=>{input();const g=navigator.getGamepads?.()?.[0];if(!g||!S||S.display||S.phase!=='playing')return;let a=!!g.buttons?.[1]?.pressed,j=!!g.buttons?.[0]?.pressed;if(a&&!gpAction)send({op:'action',kind:platformMode()?'dash':'action'});if(j&&!gpJump)send({op:'action',kind:platformMode()?'jump':'action'});gpAction=a;gpJump=j},55);
window.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT'||!S||S.display||S.phase!=='playing')return;if(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight',' '].includes(e.key))e.preventDefault();keys.add(e.key.length===1?e.key.toLowerCase():e.key);if(e.key===' '&&!e.repeat&&catalog[S.mode]?.[5]==='moveAction')send({op:'action',kind:(S.mode==='tag'||(S.mode==='party'&&S.data.stage===0))?'jump':'action'});if(e.key==='Shift'&&!e.repeat&&(S.mode==='tag'||(S.mode==='party'&&S.data.stage===0)))send({op:'action',kind:'dash'})});
window.addEventListener('keydown',e=>{if(S?.phase==='playing'&&S.mode==='stack'&&!S.display&&e.key==='Shift'&&!e.repeat&&e.target.tagName!=='INPUT')send({op:'action',kind:'drop'})});$('stack-drop').onpointerdown=e=>{e.preventDefault();send({op:'action',kind:'drop'})};$('stack-drop').onclick=e=>{if(e.detail===0)send({op:'action',kind:'drop'})};
window.addEventListener('keyup',e=>keys.delete(e.key.length===1?e.key.toLowerCase():e.key));
function releaseControls(){keys.clear();direction.clear();joystick={x:0,y:0};$('stick').style.transform='translate(-50%,-50%)';drawing=null;input()}
window.addEventListener('blur',releaseControls);document.addEventListener('visibilitychange',()=>{if(document.hidden)releaseControls()});
document.querySelectorAll('[data-dir]').forEach(b=>{b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);direction.add(b.dataset.dir);input()};b.onpointerup=b.onpointercancel=b.onlostpointercapture=()=>{direction.delete(b.dataset.dir);input()}});
function platformMode(){return S?.mode==='tag'||(S?.mode==='party'&&S?.data.stage===0)}
$('action').onpointerdown=e=>{e.preventDefault();if(!$('action').disabled)send({op:'action',kind:platformMode()?'dash':'action'})};$('action').onkeydown=e=>{if(e.key==='Enter'&&!e.repeat)send({op:'action',kind:platformMode()?'dash':'action'})};
$('jump').onpointerdown=e=>{e.preventDefault();if(!$('jump').disabled)send({op:'action',kind:'jump'})};$('jump').onkeydown=e=>{if(e.key==='Enter'&&!e.repeat)send({op:'action',kind:'jump'})};

const joy=$('joystick'),stick=$('stick');
function moveJoystick(e){const b=joy.getBoundingClientRect();let x=(e.clientX-(b.left+b.width/2))/(b.width*.33),y=(e.clientY-(b.top+b.height/2))/(b.height*.33),n=Math.max(1,Math.hypot(x,y));x/=n;y/=n;const sens=Number(store.get('pg-sensitivity'))||1;x=Math.max(-1,Math.min(1,x*sens));y=Math.max(-1,Math.min(1,y*sens));joystick={x:Math.abs(x)<.11?0:x,y:Math.abs(y)<.11?0:y};stick.style.transform='translate(calc(-50% + '+(x*b.width*.29)+'px),calc(-50% + '+(y*b.height*.29)+'px))';input()}
joy.onpointerdown=e=>{e.preventDefault();joy.setPointerCapture(e.pointerId);moveJoystick(e)};joy.onpointermove=e=>{if(joy.hasPointerCapture(e.pointerId))moveJoystick(e)};joy.onpointerup=joy.onpointercancel=joy.onlostpointercapture=()=>{joystick={x:0,y:0};stick.style.transform='translate(-50%,-50%)';input()};
function coords(e,el){const b=el.getBoundingClientRect();return [Math.max(0,Math.min(W,(e.clientX-b.left)/Math.max(1,b.width)*W)),Math.max(0,Math.min(H,(e.clientY-b.top)/Math.max(1,b.height)*H))]}
function addLine(x,y,local){
 if(!drawing)return;const l=[...drawing,x,y,penColor,penWidth];drawing=[x,y];
 if(local)localLines.push(l);drawPending.push(l);if(drawPending.length>350)drawPending.splice(0,drawPending.length-350);flushDraw();
}
cv.onpointerdown=e=>{if(!S||S.display||S.layout==='shared'||S.phase!=='playing')return;const [x,y]=coords(e,cv);localCursor={x,y};
 if(catalog[S.mode]?.[5]==='tap'){if(['pool','golf'].includes(S.mode)){aiming=true;cv.setPointerCapture(e.pointerId)}else send({op:'action',x,y})}
 if(['draw','relay'].includes(S.mode)&&S.data.drawer===S.you){drawing=[x,y];cv.setPointerCapture(e.pointerId)}};
cv.onpointermove=e=>{if(!S||S.layout==='shared')return;const [x,y]=coords(e,cv);localCursor={x,y};if(drawing)addLine(x,y,true)};
cv.onpointerup=e=>{if(aiming&&S?.phase==='playing'){let [x,y]=coords(e,cv);localCursor={x,y};send({op:'action',x,y})}aiming=false;drawing=null};
cv.onpointercancel=cv.onlostpointercapture=()=>{aiming=false;drawing=null};
cv.onpointerleave=()=>{if(!aiming)localCursor=null};
const pad=$('touchpad');
function updatePadPointer(){$('padpointer').style.left=(cursor.x/W*100)+'%';$('padpointer').style.top=(cursor.y/H*100)+'%'}
function padAt(e,draw){
 const [x,y]=coords(e,pad);cursor={x,y};cursorDirty=true;updatePadPointer();
 if(draw&&drawing)addLine(x,y,false)
}
pad.onpointerdown=e=>{if(!S?.controller||S.phase!=='playing')return;e.preventDefault();pad.setPointerCapture(e.pointerId);padAt(e,false);if(['draw','relay'].includes(S.mode)&&S.data.drawer===S.you)drawing=[cursor.x,cursor.y]};
pad.onpointermove=e=>{if(pad.hasPointerCapture(e.pointerId))padAt(e,true)};
pad.onpointerup=pad.onpointercancel=pad.onlostpointercapture=()=>{drawing=null};
$('padconfirm').onclick=()=>{if(S?.controller&&S.phase==='playing')send({op:'action',x:cursor.x,y:cursor.y})};
async function flushCursor(){
 if(cursorBusy||!cursorDirty||!S?.controller||S.phase!=='playing')return;
 cursorBusy=true;cursorDirty=false;try{await req({op:'cursor',x:cursor.x,y:cursor.y})}catch{}finally{cursorBusy=false}
}
setInterval(flushCursor,65);
async function flushDraw(){
 if(drawBusy||!drawPending.length)return;drawBusy=true;
 while(drawPending.length&&S?.phase==='playing'&&['draw','relay'].includes(S.mode)){
  const segs=drawPending.splice(0,24);try{await req({op:'draw_batch',segments:segs})}catch{}
  if(!S.controller)localLines.splice(0,segs.length)
 }
 drawBusy=false;
}

try{const saved=JSON.parse(sessionStorage.getItem('pg-session')||'null');if(saved&&(!params.get('room')||params.get('room')===saved.code)){restoreSession(saved,sessionStorage.getItem('pg-seq'))}
 else {const ticket=resumeTicket();if(ticket&&!params.get('room')){$('resume-last').hidden=false;$('resume-last').onclick=()=>{const v=resumeTicket();if(v){$('resume-last').hidden=true;restoreSession(v.session,v.seq)}else notice('Last room expired')}}}
}catch{}
setInterval(()=>{if(session)saveSession()},2000);
if(!window.PartyLocal&&$('network-modes'))$('network-modes').hidden=true;
window.PARTYGRID_READY=true;
