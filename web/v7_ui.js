/* PartyGrid V7 client enhancements. Local preferences never leave device. */
(function(){
'use strict';
Object.assign(categories,{prop:'quick',freeze:'quick',delivery:'quick',musical:'quick',memory:'table',trivia:'table',mines:'table',relay:'table',pulse:'quick',volley:'sports',cards:'table',bingo:'table',ludo:'table',stack:'quick',bump:'quick'});
Object.assign(icons,{prop:'🪴',freeze:'❄️',delivery:'📦',musical:'🎵',memory:'🧠',trivia:'❔',mines:'🧩',relay:'✏️',pulse:'🎵',volley:'🏐',cards:'🃏',bingo:'🔢',ludo:'🎲',stack:'🧱',bump:'🛸'});
const maps={"tag":["classic","moon","garden","neon","ice","cloud","candy","random","rotation"],"golf":["classic","zigzag","garden","crossing","beach","castle","space","neon","tour","random"],"color":["classic","islands","checker","factory","garden","portal","random"],"kitchen":["classic","market","island","truck","ship","split","random"],"gravity":["classic","tunnel","switchback","lab","cave","space","random"],"party":["classic","sky","lava","candy"],"mystery":["classic","manor","train","station"],"clash":["classic","rapid","wide","ice","rotating","posts","random"],"trails":["classic","pillars","cross","warp","city","random"],"gems":["rotation","classic","mirrored","inverted","reverse","ruins","ice","jungle","bank","random"],"stack":["classic","breeze","frost","sunset","city","moon","random"],"bump":["nebula","candy","orbit","belt","moon","random"],"race":["classic","night","coast","city","desert","snow","neon","random"],"turbo":["classic","cross","open","stadium","ice","construction","random"],"soccer":["classic","street","wide","ice","random"],"volley":["beach","garden","space","rooftop","snow","random"],"cards":["classic","neon","felt"],"bingo":["classic","carnival","night"],"ludo":["classic","night","mithai"],"prop":["classic","toy_room","kitchen","garage","garden","candy"],"freeze":["rink","glacier","frost","crystal"],"delivery":["downtown","village","harbour"],"pool":["classic","emerald","sapphire","ruby"],"chess":["classic","wood","marble","midnight"],"hockey":["classic","neon","ice","space"]};
const advancedRules={"cards":{"stackDraw":["Stack draw cards",false],"sortHand":["Sort hand",false]},"bingo":{"turnTime":["Turn seconds",13,[8,13,20,30]]},"ludo":{"captureBonus":["Capture bonus roll",false],"autoSingle":["Auto move sole legal pawn",false],"turnTime":["Turn seconds",15,[8,15,20,30]],"animationSpeed":["Animation speed","normal",["normal","fast","off"]]},"pool":{"turnTime":["Shot timer (0 = off)",0,[0,8,15,20,30]],"hints":["Aim guide",true]},"chess":{"chessClock":["Clock per player (seconds, 0 = off)",0,[0,60,120,180]],"hints":["Legal move dots",true]},"race":{"steeringAssist":["Steering assist",false]},"turbo":{"bankSpark":["Bank spark points",false],"turboTarget":["Spark target (0 = timer)",0,[0,15,25,40]]},"soccer":{"ballSpeed":["Ball speed","normal",["slow","normal","fast"]]},"volley":{"gravity":["Gravity","normal",["low","normal","high"]],"ballSize":["Ball size","normal",["small","normal","large"]]},"trivia":{"questions":["Questions",8,[5,8,12]],"answer_seconds":["Answer seconds (0 = difficulty)",0,[0,7,9,12,15]],"category":["Category","general",["general","science","cricket","cinema"]],"lifeline":["One-use hint",true],"catchup":["Catch-up points",true]},"memory":{"grid":["Grid size",4,[4,6]],"turn_seconds":["Turn seconds",9,[6,9,12]],"theme":["Card theme","animals",["animals","space","food"]]},"relay":{"turn_seconds":["Turn seconds",22,[15,22,30]],"one_line":["One-line challenge",false]},"musical":{"tempo":["Tempo BPM",112,[92,112,132]],"theme":["Visual theme","disco",["disco","festival"]]},"delivery":{"traffic":["Traffic","normal",["low","normal","high"]]},"mines":{"theme":["Board theme","field",["field","snow","moon"]],"lives":["Team mistake budget (0 = score mode)",0,[0,3,5]]},"pulse":{"tempo":["Beat tempo","normal",["slow","normal","fast"]],"lanes":["Lanes",1,[1,4]]},"mystery":{"turnTime":["Discussion seconds",15,[8,15,20,30]]},"prop":{"hide_seconds":["Hide time (0 = default)",0,[0,4,6,8]],"scans":["Scan limit (0 = unlimited)",0,[0,10,16,24]],"decoys":["Allow decoys",true]},"clash":{"ringSpeed":["Ring shrink speed","normal",["slow","normal","fast"]]},"trails":{"trailSpeed":["Trail speed","normal",["slow","normal","fast"]]},"gems":{"bankGems":["Enable deposit mechanic",false]},"stack":{"targetHeight":["Target height (0 = map default)",0,[0,260,323,342]],"piecePreview":["Next piece preview",true]}};
const defaults={quality:'auto','visual-style':'redesigned','menu-theme':'neon','game-effects':'true','arena-fit':'fit','reduced-motion':String(matchMedia('(prefers-reduced-motion: reduce)').matches),sensitivity:'1','left-handed':'false',colorblind:'false',vibration:'false',sfx:'.35',music:'0',language:'en'};
let audio=null,lastRound='',lastPhase='',lastScore=0,lastChat='',lastPlayers='',lastCatalog='',lastBeat='',lastCheer='',cheerTimeout=null,installPrompt=null,stats=JSON.parse(store.get('pg-stats')||'{"matches":0,"wins":0,"streak":0,"best":0,"recent":[],"day":"","daily":0}');
if(stats.losses==null){stats.losses=0;stats.draws=0;stats.legacyUnknown=Math.max(0,(stats.matches||0)-(stats.wins||0))}
const get=k=>store.get('pg-'+k)??defaults[k];
const checkbox=['left-handed','colorblind','vibration','reduced-motion','game-effects'];
function applySettings(){
 for(const key of Object.keys(defaults)){
  const el=$(key);if(checkbox.includes(key))el.checked=get(key)==='true';else el.value=get(key);
 }
 document.body.classList.toggle('left-handed',get('left-handed')==='true');
 document.body.classList.toggle('high-contrast',get('colorblind')==='true');document.body.classList.toggle('arcade-neon',get('menu-theme')==='neon');document.body.classList.toggle('reduced-motion',get('reduced-motion')==='true');window.PG_REDUCED_MOTION=get('reduced-motion')==='true';if(get('game-effects')==='false'||window.PG_REDUCED_MOTION){window.V12FX?.cleanup();window.V13Juice?.reset()}
 const hi=get('language')==='hi';
 $('settings-close').textContent=hi?'Ho gaya':'Done';$('ready-toggle').textContent=hi?'Tayyar':'READY';
 $('homebrand').title=hi?'Home screen par wapas':'Home';
}
function saveSetting(k){const e=$(k);store.set('pg-'+k,checkbox.includes(k)?String(e.checked):e.value);if(k==='quality')setQuality(e.value);if(k==='arena-fit')requestAnimationFrame(fitCanvas);if(k==='visual-style'){renderKey='';staticSource='';interactionVersion++;requestAnimationFrame(fitCanvas)}applySettings()}
for(const k of Object.keys(defaults))$(k).onchange=()=>saveSetting(k);
$('settings-toggle').onclick=()=>{$('settings-dialog').showModal?.();if(!$('settings-dialog').open)$('settings-dialog').setAttribute('open','')};
$('settings-close').onclick=()=>{$('settings-dialog').close?.();$('settings-dialog').removeAttribute('open')};applySettings();
let lastSfxAt=0;
function sound(kind){
 const level=Number(get('sfx'));if(!audio||audio.state!=='running'||!level||document.hidden)return;
 const t=performance.now();if(kind==='score'&&t-lastSfxAt<180)return;lastSfxAt=t;
 // Short synthetic feedback cues, not songs; use existing user-controlled WebAudio workflow.
 const mode=S?.mode,base=({color:560,kitchen:470,golf:420,stack:330,race:260,trivia:680,pulse:610,cards:520,bingo:715,ludo:490})[mode]||550;
 const tones=kind==='win'?[440,554,659,880]:kind==='start'?[330,440,660]:kind==='countdown'?[740]:kind==='buzzer'?[220,155]:[base,base*1.33];
 tones.forEach((f,i)=>tone(f,audio.currentTime+i*.065,.10,level*.10,'triangle'));
}
function tone(f,t,d,vol,type){
 try{const o=audio.createOscillator(),g=audio.createGain();o.type=type||'sine';o.frequency.value=f;g.gain.setValueAtTime(Math.max(.001,vol),t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g);g.connect(audio.destination);o.start(t);o.stop(t+d+.02)}catch{}
}
// Optional procedural original ambient loop; no recorded or external music.
let beat=0;
setInterval(()=>{if(!audio||audio.state!=='running'||document.hidden||!S||!Number(get('music')))return;const roots=[130.81,146.83,110,164.81],r=roots[Math.floor(beat/8)%4],steps=[1,1.5,2,1.25,1.5,2.5,2,1.5];tone(r*steps[beat%8],audio.currentTime,.32,Number(get('music'))*.045,'sine');if(beat%4===0)tone(r/2,audio.currentTime,.7,Number(get('music'))*.035,'triangle');beat++},330);
document.addEventListener('pointerdown',()=>{try{if(!audio){const A=window.AudioContext||window.webkitAudioContext;if(A)audio=new A()}if(audio?.state==='suspended')audio.resume()}catch{}},{passive:true});
function vibrate(ms){if(get('vibration')==='true')navigator.vibrate?.(ms)}
function localStats(){
 const day=new Date().toLocaleDateString(),week=Math.floor((Date.now()+3*86400000)/604800000);if(stats.week!==week){stats.week=week;stats.weekly=0}if(stats.day!==day){stats.day=day;stats.daily=0}
 putHTML('profile-stats','<b>YOUR ARCADE PROFILE</b> · '+stats.matches+' matches · '+stats.wins+' wins · '+stats.losses+' losses · '+(stats.draws||0)+' draws'+(stats.legacyUnknown?' · '+stats.legacyUnknown+' unclassified older matches':'')+' · Best streak '+stats.best+'<br>Daily challenge: play 3 matches ('+Math.min(3,stats.daily)+'/3) '+(stats.daily>=3?'🏅 Complete!':'')+' · Weekly: '+Math.min(10,stats.weekly||0)+'/10 matches · '+(stats.wins>=3?'🏆 Rising star':stats.matches>=1?'⭐ First match':'Play to earn achievements.'));
}
localStats();
function recentFriends(){const names=JSON.parse(store.get('pg-friends')||'[]');putText('recent-friends',names.length?'Recently played with: '+names.join(' · '):'Recently played with: Your friends will appear here after a match.')}recentFriends();
function tutorial(id){const m=catalog[id];if(!m)return;putText('tutorial-title',m[0]);$('tutorial-thumb').src='/thumb-'+id+'.png';putText('tutorial-info',m[4]);putText('tutorial-controls',id==='cards'?'Match the top color or rank. Select your card, or DRAW. Pick a color before playing a wild. On TV only your phone has your hand.':id==='bingo'?'Each player has a private 5×5 board. On your turn select an unused number. Every called number marks on all boards. First five completed lines wins.':id==='ludo'?'Roll dice, then choose a legal pawn. Six to leave home; exact roll to finish. Phones show roll and pawn controls in shared mode.':id==='stack'?'Move left/right to position the falling block, rotate with action/Up, use Down for soft drop and DROP/Shift for fast drop. Balance the tower.':m[5]==='tap'?'Individual: tap the board. Shared TV: move the colored cursor with your touchpad or choose the on-phone buttons, then confirm.':m[5]==='draw'?'Draw with finger or mouse; shared players draw on the controller touchpad. Guess using the text box.':'Move with WASD, arrows or joystick; use action/jump buttons. For the TV, keep eyes on the big screen.');$('tutorial-dialog').showModal?.()}$('tutorial-close').onclick=()=>$('tutorial-dialog').close?.();
function renderAdvanced(mode,config){
 const pane=$('v13-advanced'),list=$('v13-rule-list'),fields=advancedRules[mode]||{};
 pane.hidden=!Object.keys(fields).length;list.replaceChildren();
 for(const [key,spec] of Object.entries(fields)){
  const label=document.createElement('label'),el=document.createElement(spec.length===2?'input':'select');
  el.dataset.ruleKey=key;
  if(spec.length===2){el.type='checkbox';el.checked=typeof config[key]==='boolean'?config[key]:spec[1];label.append(el,document.createTextNode(' '+spec[0]));}
  else{label.textContent=spec[0]+' ';el.dataset.ruleType=typeof spec[1];for(const v of spec[2]){const item=document.createElement('option');item.value=String(v);item.textContent=String(v);el.append(item)}el.value=String(spec[2].includes(config[key])?config[key]:spec[1]);label.append(el)}
  list.append(label);
 }
}
function readAdvanced(){const result={};$('v13-rule-list').querySelectorAll('[data-rule-key]').forEach(e=>{result[e.dataset.ruleKey]=e.type==='checkbox'?e.checked:e.dataset.ruleType==='number'?Number(e.value):e.value});return result}
function rules(){
 const m=$('rule-game').value,opts=maps[m]||['classic'];$('rule-map').innerHTML=opts.map(v=>'<option value="'+v+'">'+v+'</option>').join('');
 const c=S?.game_config?.[m]||{};renderAdvanced(m,c);$('rule-map').value=opts.includes(c.map)?c.map:opts[0];$('rule-powerups').checked=c.powerups!==false;$('rule-laps').innerHTML=(m==='race'?[1,2,3,5]:[2,3,5]).map(v=>'<option>'+v+'</option>').join('');$('rule-laps').value=String(c.laps||3);$('rule-goals').innerHTML=(m==='volley'?[3,5,7,11]:[3,5,7]).map(v=>'<option>'+v+'</option>').join('');$('rule-goals').value=String(c.goalLimit||(m==='hockey'?7:5));$('rule-duration').value=String(c.duration||0);
 const usePack=['trivia','relay','draw','mystery'].includes(m);$('pack-label').hidden=!usePack;$('pack-upload-label').hidden=!usePack;$('rule-pack').value=c.pack||'general';
 $('rule-difficulty-label').hidden=!['trivia','mines','pulse','hockey','kitchen'].includes(m);$('rule-difficulty').value=c.difficulty||'normal';$('rule-card-rounds-label').hidden=m!=='cards';$('rule-card-rounds').value=String(c.rounds||1);$('rule-pattern-label').hidden=m!=='bingo';$('rule-pattern').value=c.pattern||'lines';$('rule-quick-label').hidden=m!=='ludo';$('rule-quick').checked=c.quick===true;
 $('rule-duration').disabled=['tag','party','volley','race','soccer','turbo','trivia','pulse','relay','memory','musical','prop','freeze','delivery','mines','cards','bingo','ludo'].includes(m);
}
$('rule-game').onchange=rules;
$('save-rules').onclick=async()=>{const mode=$('rule-game').value,settings={map:$('rule-map').value,powerups:$('rule-powerups').checked,laps:Number($('rule-laps').value),goalLimit:Number($('rule-goals').value),duration:Number($('rule-duration').value),...readAdvanced()};if(['trivia','relay','draw','mystery'].includes(mode))settings.pack=$('rule-pack').value;if(['trivia','mines','pulse','hockey','kitchen'].includes(mode))settings.difficulty=$('rule-difficulty').value;if(mode==='cards')settings.rounds=Number($('rule-card-rounds').value);if(mode==='bingo')settings.pattern=$('rule-pattern').value;if(mode==='ludo')settings.quick=$('rule-quick').checked;try{await req({op:'room_settings',game:mode,settings});notice('Game rules applied')}catch(e){notice(e.message)}};
$('pack-upload').onchange=async e=>{const f=e.target.files?.[0];if(!f)return;try{if(f.size>65536)throw Error('Custom pack must be smaller than 64 KiB');const pack=JSON.parse(await f.text());await req({op:'content_pack',mode:$('rule-game').value,pack});$('rule-pack').value='custom';notice('Custom pack uploaded privately for this room')}catch(e){notice(e.message||'Invalid JSON pack')}finally{e.target.value=''}};
$('afk-skip').onchange=()=>send({op:'room_settings',afk_skip:$('afk-skip').checked});
$('lock-room').onclick=$('game-lock').onclick=()=>send({op:'lock_room',locked:!S?.locked});
document.querySelectorAll('[data-cheer]').forEach(b=>b.onclick=()=>send({op:'cheer',reaction:b.dataset.cheer}));
$('shuffle-teams').onchange=()=>send({op:'room_settings',team_shuffle:$('shuffle-teams').checked});
$('require-ready').onchange=()=>send({op:'room_settings',ready_required:$('require-ready').checked});
$('add-bot').onclick=()=>send({op:'add_bot'});$('bot-level').onchange=()=>send({op:'room_settings',bot_level:$('bot-level').value});
$('random-game').onclick=()=>{requestMobileFullscreen();send({op:'start',mode:'random'})};
$('marathon').onclick=async()=>{requestMobileFullscreen();try{await req({op:'configure',format:'tournament',round_count:10});await req({op:'start',mode:'random'})}catch(e){notice(e.message)}};
$('ready-toggle').onclick=$('ready-general').onclick=()=>{const p=S?.players.find(p=>p.id===S.you);send({op:'ready',ready:!p?.ready})};$('result-gg').onclick=()=>{send({op:'chat',text:'👏 GG!'});$('result-gg').textContent='GG sent ✓'};
function chat(){const e=$('chat-input');if(e.value.trim()){send({op:'chat',text:e.value});e.value=''}}
$('chat-send').onclick=chat;$('chat-input').onkeydown=e=>{if(e.key==='Enter')chat()};
document.querySelectorAll('[data-react]').forEach(b=>b.onclick=()=>send({op:'chat',text:b.dataset.react}));
function renderModeration(s,host){
 const list=s.players.filter(p=>p.id!==s.host).concat((s.spectators||[]).filter(p=>p.id!==s.host).map(p=>({...p,spectator:true})));
 const key=JSON.stringify([s.phase,host,s.locked,s.muted,list.map(p=>[p.id,p.name,p.ready,p.bot,p.spectator])]);if(lastPlayers===key)return;lastPlayers=key;
 if(!host){putHTML('manage-players','');putHTML('game-manage-players','');return}
 const html=list.map(p=>{let muted=(s.muted||[]).includes(p.id),id=esc(p.id);return '<div class="manage-player"><span>'+esc(p.name)+(p.spectator?' · Audience':p.bot?' · BOT':p.ready===false?' · Not ready':' · Ready')+'</span><button data-kick="'+id+'" data-audience="'+!!p.spectator+'">Remove</button>'+(!p.bot?'<button data-mute="'+id+'" data-muted="'+muted+'">'+(muted?'Unmute':'Mute')+'</button>':'')+(!s.display&&!p.bot&&!p.spectator&&s.phase==='lobby'?'<button data-transfer="'+id+'">Make host</button>':'')+'</div>'}).join('');
 const box=$(s.phase==='lobby'?'manage-players':'game-manage-players');putHTML(box.id,html);
 box.querySelectorAll('[data-kick]').forEach(b=>b.onclick=()=>{if(s.phase==='playing'&&b.dataset.audience!=='true'&&!window.confirm('Remove this player and return to lobby?'))return;send({op:'kick',player:b.dataset.kick})});
 box.querySelectorAll('[data-mute]').forEach(b=>b.onclick=()=>send({op:'mute',player:b.dataset.mute,muted:b.dataset.muted!=='true'}));
 box.querySelectorAll('[data-transfer]').forEach(b=>b.onclick=()=>send({op:'transfer',player:b.dataset.transfer}));
}
function update(s){
 const me=s.players.find(p=>p.id===s.you),host=s.host===s.you,mode=s.mode;
 $('match-moderation').hidden=!host||s.phase!=='playing';$('cheerbar').hidden=!s.spectator||s.phase!=='playing';
 putText('lock-room',s.locked?'Unlock room':'Lock room');putText('game-lock',s.locked?'Unlock room':'Lock room');$('afk-skip').checked=!!s.afk_skip;
 const cheer=(s.cheers||[]).slice(-1)[0];if(cheer&&cheer.id!==lastCheer){lastCheer=cheer.id;putText('audience-reaction',cheer.name+' '+cheer.reaction);$('audience-reaction').hidden=false;clearTimeout(cheerTimeout);cheerTimeout=setTimeout(()=>$('audience-reaction').hidden=true,2400)}
 if(s.phase!=='lobby')renderModeration(s,host);
 if(s.phase==='lobby'){
  $('v7-hosttools').hidden=!host;$('shuffle-teams').checked=!!s.team_shuffle;$('require-ready').checked=!!s.ready_required;
  $('bot-level').value=s.bot_level||'normal';$('ready-general').hidden=s.display||s.controller;$('ready-general').textContent=me?.ready===false?'Not ready':'Ready ✓';$('ready-toggle').textContent=me?.ready===false?'NOT READY · Tap to ready':'READY · Tap to unready';
  const ck=Object.keys(catalog).join(',');if(ck!==lastCatalog){lastCatalog=ck;$('rule-game').innerHTML=Object.entries(catalog).map(([id,m])=>'<option value="'+id+'">'+esc(m[0])+'</option>').join('');rules()}
  renderModeration(s,host);
  let key=JSON.stringify(s.chat||[]);if(key!==lastChat){lastChat=key;putHTML('chat-log',(s.chat||[]).map(c=>'<div><b>'+esc(c.name)+':</b> '+esc(c.text)+'</div>').join(''));$('chat-log').scrollTop=$('chat-log').scrollHeight}
  document.querySelectorAll('[data-vote]').forEach(b=>{const n=Object.values(s.votes||{}).filter(m=>m===b.dataset.vote).length;b.textContent='Vote'+(n?' ('+n+')':'')});
 }else{
  if(s.round_id!==lastRound){lastRound=s.round_id;lastScore=0;lastPhase='';sound('start');const recent=JSON.parse(store.get('pg-recent')||'[]');store.set('pg-recent',JSON.stringify([mode,...recent.filter(m=>m!==mode)].slice(0,10)))}
  const sec=Math.ceil(mode==='tag'?(s.data.boom||0):s.seconds),beat=s.round_id+':'+(s.data.round||0)+':'+sec;if(s.phase==='playing'&&sec>=1&&sec<=5&&beat!==lastBeat){lastBeat=beat;sound('countdown')}if(me&&me.score>lastScore){sound('score');vibrate(25)}lastScore=me?.score||0;
  if(s.phase==='results'&&lastPhase!=='results'){sound('win');vibrate([30,20,50]);if(me&&!s.display&&!me.bot&&stats.lastRound!==s.round_id){stats.lastRound=s.round_id;stats.matches++;stats.daily++;stats.weekly=(stats.weekly||0)+1;let names=JSON.parse(store.get('pg-friends')||'[]');names=[...new Set([...s.players.filter(p=>p.id!==me.id&&!p.bot).map(p=>p.name),...names])].slice(0,12);store.set('pg-friends',JSON.stringify(names));recentFriends();const teamResult=s.team_result,won=Array.isArray(teamResult)?teamResult[me.team]>teamResult[1-me.team]:(s.mvp||[]).length===1&&s.mvp[0]===me.id,tied=Array.isArray(teamResult)?teamResult[0]===teamResult[1]:(s.mvp||[]).length>1&&(s.mvp||[]).includes(me.id);if(won){stats.wins++;stats.streak++;stats.best=Math.max(stats.best,stats.streak)}else{stats.streak=0;if(tied)stats.draws=(stats.draws||0)+1;else stats.losses=(stats.losses||0)+1;}store.set('pg-stats',JSON.stringify(stats));localStats();selectAvatar(avatar)}}
  putText('mvp',(s.mvp||[]).length?'⭐ MVP: '+s.players.filter(p=>s.mvp.includes(p.id)).map(p=>p.name).join(' / '):'')
 }
 lastPhase=s.phase;
}
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();installPrompt=e;$('install-app').hidden=false});
$('install-app').onclick=async()=>{if(installPrompt){await installPrompt.prompt();installPrompt=null;$('install-app').hidden=true}};
if('serviceWorker'in navigator&&window.isSecureContext)navigator.serviceWorker.register('/sw.js').catch(()=>{});
window.V7UI={update,tutorial,tapFeedback(){sound('tap');if(mobile)vibrate(10)}};
})();
