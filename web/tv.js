/* ES5-only TV host: no optional chaining, promises, fetch, modern array methods, or roundRect. */
(function(){
'use strict';
var W=960,H=540,session=null,S=null,catalog={},loading=false,closed=false,positions={},lastMode='',lastTick=0,lastLobby='',base=location.protocol+'//'+location.host;
var $=function(id){return document.getElementById(id);},cv=$('board'),ctx=cv&&cv.getContext?cv.getContext('2d'):null;
function text(id,v){var e=$(id),s=String(v==null?'':v);if(e.textContent!==s)e.textContent=s}
function show(id,on){var e=$(id),v=on?'':'none';if(e.style.display!==v)e.style.display=v}
function esc(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function error(v){text('error',v||'')}
function copy(target,src){var k;for(k in src)if(Object.prototype.hasOwnProperty.call(src,k))target[k]=src[k];return target}
var quality='auto',scaleFactor=.67,frameDelay=33,avg=0,frameCount=0,fpsStart=Date.now(),lastScoreHTML='',lastRosterHTML='',lastRendered='',lastFit='',lastPoll=0;
function qualitySet(v){quality=v;scaleFactor=v==='potato' ? .5 : v==='low' ? .67:v==='high'?1:.67;frameDelay=v==='potato'?50:v==='high'?25:33;cv.width=Math.round(W*scaleFactor);cv.height=Math.round(H*scaleFactor);if(ctx.setTransform)ctx.setTransform(scaleFactor,0,0,scaleFactor,0,0);else ctx.scale(scaleFactor,scaleFactor);lastRendered='';try{localStorage.setItem('pg-tv-quality',v)}catch(e){}}
function request(method,path,body,cb){
 var x=new XMLHttpRequest();x.open(method,path,true);if(method==='POST')x.setRequestHeader('Content-Type','application/json');if(session&&method==='GET')x.setRequestHeader('X-Party-Token',session.token);
 x.onreadystatechange=function(){if(x.readyState!==4)return;var data;try{data=JSON.parse(x.responseText)}catch(e){data={error:'TV connection interrupted'}};if(x.status>=200&&x.status<300&&!data.error)cb(null,data);else cb(data.error||'Connection error')};
 x.onerror=function(){cb('Connection interrupted')};
 try{x.send(body?JSON.stringify(body):null)}catch(e){cb('TV browser could not connect')}
}
function post(a,cb){request('POST','/api',copy(copy({},session||{}),a),function(err,data){if(err)error(err);if(cb)cb(err,data)})}
function create(){
 if(session||loading)return;loading=true;error('');$('create').disabled=true;text('setupstatus','Creating your private TV room…');
 post({op:'create',name:'TV Host',layout:'shared',avatar:'robot',password:$('tv-password').value},function(err,data){
  loading=false;$('create').disabled=false;if(err){text('setupstatus','Could not create room. Try again.');return}
  session=data;closed=false;lastLobby='';tvRetryAt=0;show('setup',false);show('lobby',true);text('room',data.code);
  var url=base+'/?room='+data.code+'&controller=1';$('qr').src='/api/qr?url='+encodeURIComponent(url);text('invite',url);text('connection','TV connected');poll();
 })
}
function hasBots(ps){for(var j=0;j<ps.length;j++)if(ps[j].bot)return true;return false}
function catalogOptions(){
 var sel=$('games'),old=sel.value||'tag',mode,keys=[],i,o,m,eligible,n=S?S.players.length:0,format=S?S.format:'casual';
 for(mode in catalog)if(Object.prototype.hasOwnProperty.call(catalog,mode))keys.push(mode);
 keys.sort(function(a,b){return a==='tag'?-1:b==='tag'?1:catalog[a][0].localeCompare(catalog[b][0])});
 sel.innerHTML='';for(i=0;i<keys.length;i++){mode=keys[i];m=catalog[mode];eligible=n>=m[2]&&n<=m[3]&&(format!=='teams'||(m[6]&&n%2===0))&&(!S||!hasBots(S.players)||botModes.indexOf(mode)>=0);o=document.createElement('option');o.value=mode;o.text=m[0]+' ('+m[2]+(m[2]!==m[3]?'-'+m[3]:'')+')';o.disabled=!eligible;sel.appendChild(o)}
 var valid=catalog[old]&&(!S||!hasBots(S.players)||botModes.indexOf(old)>=0)&&n>=catalog[old][2]&&n<=catalog[old][3]&&(format!=='teams'||(catalog[old][6]&&n%2===0));
 if(valid)sel.value=old;else{for(i=0;i<sel.options.length;i++)if(!sel.options[i].disabled){sel.selectedIndex=i;break}}
 updateDesc()
}
var mapOptions={tag:['classic','moon','garden','neon','ice','cloud','candy','random','rotation'],golf:['classic','zigzag','garden','crossing','random'],color:['classic','islands','checker','random'],kitchen:['classic','market','island','random'],gravity:['classic','tunnel','switchback','random'],race:['classic','night','coast','random'],turbo:['classic','cross','open','random'],soccer:['classic','street','wide','random'],volley:['beach','garden','space','random'],clash:['classic','rapid','wide','random'],trails:['classic','pillars','cross','random'],gems:['rotation','classic','mirrored','inverted','reverse','random'],stack:['classic','breeze','frost','sunset','random'],bump:['nebula','candy','orbit','random']};
var botModes=['tag','color','kitchen','gravity','party','race','turbo','soccer','clash','gems','trails','golf','hockey','freeze','delivery','musical','volley','prop','memory','stack','bump','cards','bingo','ludo'];
function updateMap(){var mode=$('games').value,opts=mapOptions[mode]||['classic'],sel=$('tv-map'),i,o;sel.innerHTML='';for(i=0;i<opts.length;i++){o=document.createElement('option');o.value=opts[i];o.text=opts[i];sel.appendChild(o)}var c=S&&S.game_config&&S.game_config[mode]||{};sel.value=opts.indexOf(c.map)>=0?c.map:opts[0];$('tv-power').checked=c.powerups!==false;$('tv-pack').disabled=['trivia','relay','draw','mystery'].indexOf(mode)<0;$('tv-pack').value=c.pack||'general'}
function updateDesc(){
 var m=catalog[$('games').value],n=S?S.players.length:0,ok=m&&n>=m[2]&&n<=m[3]&&(!S||S.format!=='teams'||(m[6]&&n%2===0))&&(!S||!hasBots(S.players)||botModes.indexOf($('games').value)>=0);
 $('start').disabled=!ok;text('desc',m?m[4]:('Choose a game when friends join.'));updateMap()
}
function configure(){post({op:'configure',format:$('format').value,round_count:Number($('rounds').value)})}
function roster(ps,score){
 var a=[],i,p,muted=S&&S.muted||[];for(i=0;i<ps.length;i++){p=ps[i];a.push('<span style="border-color:'+esc(p.color)+'">'+esc(p.name)+(score?' · '+p.score:'')+(p.alive===false&&score?' OUT':'')+(!score&&p.id!==S.host?'<button data-remove="'+esc(p.id)+'">Remove</button> '+(!p.bot?'<button data-mute="'+esc(p.id)+'" data-muted="'+(muted.indexOf(p.id)>=0?'1':'0')+'">'+(muted.indexOf(p.id)>=0?'Unmute':'Mute')+'</button>':''):'')+'</span>')}return a.join('')
}
function rosterButtons(){var e=$('roster');if(!e.getElementsByTagName)return;var bs=e.getElementsByTagName('button'),i;for(i=0;i<bs.length;i++)bs[i].onclick=function(){var id=this.getAttribute('data-remove');if(id)post({op:'kick',player:id});else post({op:'mute',player:this.getAttribute('data-mute'),muted:this.getAttribute('data-muted')!=='1'})}}

function fit(){
 if($('game').style.display==='none')return;
 var w=Math.max(100,(window.innerWidth||document.documentElement.clientWidth)-52),h=Math.max(90,(window.innerHeight||document.documentElement.clientHeight)-132),scale=Math.min(w/W,h/H);
 var key=Math.floor(W*scale)+':'+Math.floor(H*scale);if(key!==lastFit){lastFit=key;cv.style.width=Math.floor(W*scale)+'px';cv.style.height=Math.floor(H*scale)+'px'}
}
var tvAudio=null,tvSfx=true,tvLastBeat='',tvLastRound='',tvLastPhase='';
function initTVAudio(){try{var A=window.AudioContext||window.webkitAudioContext;if(A&&!tvAudio)tvAudio=new A();if(tvAudio&&tvAudio.state==='suspended'&&tvAudio.resume)tvAudio.resume()}catch(e){}}
function tvTone(f,t,d){try{if(!tvAudio||!tvSfx)return;var o=tvAudio.createOscillator(),g=tvAudio.createGain();o.type='triangle';o.frequency.value=f;g.gain.setValueAtTime(.08,t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g);g.connect(tvAudio.destination);o.start(t);o.stop(t+d+.01)}catch(e){}}
function tvSound(){if(!S||!tvAudio||!tvSfx)return;var sec=Math.ceil(S.mode==='tag'?(S.data.boom||0):S.seconds),key=S.round_id+':'+(S.data.round||0)+':'+sec,t=tvAudio.currentTime;
 if(S.phase==='playing'&&S.round_id!==tvLastRound){tvLastRound=S.round_id;tvTone(330,t,.12);tvTone(500,t+.13,.13)}
 if(S.phase==='playing'&&sec>0&&sec<=5&&key!==tvLastBeat){tvLastBeat=key;tvTone(740,t,.12)}
 if(S.phase==='results'&&tvLastPhase!=='results'){tvTone(440,t,.13);tvTone(554,t+.13,.13);tvTone(659,t+.26,.22)}
 tvLastPhase=S.phase
}
$('tv-sfx').onclick=function(){initTVAudio();tvSfx=!tvSfx;text('tv-sfx',tvSfx?'SFX ON':'SFX OFF')};
if(document.addEventListener)document.addEventListener('click',initTVAudio,false);
function render(){
 if(!S)return;tvSound();var i,p,n=S.players.length,d=S.data||{},isLobby=S.phase==='lobby';
 show('lobby',isLobby);show('game',!isLobby);text('connection','Room '+S.code+' · TV display');
 if(isLobby){if((location.hostname==='localhost'||location.hostname==='127.0.0.1')&&S.lan_urls&&S.lan_urls.length){var phoneURL=S.lan_urls[0]+'/?room='+S.code+'&controller=1';if($('invite').textContent!==phoneURL){text('invite',phoneURL);$('qr').src='/api/qr?url='+encodeURIComponent(phoneURL)}}var key=n+':'+S.format+':'+S.round_count;var html=roster(S.players,false)+roster(S.spectators||[],false);if(lastRosterHTML!==html){$('roster').innerHTML=html;lastRosterHTML=html;rosterButtons()}text('tv-lock',S.locked?'UNLOCK ROOM':'LOCK ROOM');$('tv-afk').checked=!!S.afk_skip;text('num',n+'/8 phones connected');$('format').value=S.format;$('rounds').value=String(S.round_count);if(key!==lastLobby){lastLobby=key;catalogOptions()}return}
 lastLobby='';text('gamename',catalog[S.mode]?catalog[S.mode][0]+' · Room '+S.code:S.mode);text('timer',S.phase==='results'?'ROUND OVER':Math.ceil(S.mode==='tag'?(d.boom||0):S.seconds)+'s');var scores=roster(S.players,true);if(lastScoreHTML!==scores){$('scores').innerHTML=scores;lastScoreHTML=scores}
 var ch=S.cheers||[];text('tv-cheer',ch.length?ch[ch.length-1].name+' '+ch[ch.length-1].reaction:'');show('results',S.phase==='results');if(S.phase==='results'){text('resultname',S.message||'Round complete');var names=[];for(i=0;i<S.players.length;i++)if((S.mvp||[]).indexOf(S.players[i].id)>=0)names.push(S.players[i].name);text('tv-mvp',names.length?'MVP: '+names.join(' / '):'');show('next',!!S.tournament&&!S.tournament.winner);text('restart',S.tournament?'RESTART TOURNAMENT':'RESTART')}
 fit()
}
var tvSocket=null,tvStreamTried=false,tvRetryAt=0;
function tvStream(){
 var sock,finished=false,established=false,timer=null,pingTimer=null;
 function fallback(){if(finished)return;finished=true;clearTimeout(timer);clearInterval(pingTimer);if(tvSocket===sock)tvSocket=null;tvRetryAt=established?Date.now()+3500:Number.POSITIVE_INFINITY;if(session&&!closed)window.setTimeout(poll,200)}
 try{sock=new WebSocket((location.protocol==='https:'?'wss:':'ws:')+'//'+location.host+'/ws');tvSocket=sock}catch(e){fallback();return}
 timer=window.setTimeout(function(){try{sock.close()}catch(e){}fallback()},10000);
 sock.onopen=function(){sock.send(JSON.stringify({type:'auth',code:session.code,token:session.token,view:'tv'}));pingTimer=window.setInterval(function(){if(sock.readyState===1)sock.send(JSON.stringify({type:'ping',stamp:Date.now()}))},2000)};
 sock.onmessage=function(e){if(!session||closed){sock.close();return}try{var m=JSON.parse(e.data);if(m.type==='state'){established=true;clearTimeout(timer);S=m.state;if(S.catalog)catalog=S.catalog;error('');render()}else if(m.type==='pong'){lastPoll=Date.now()-Number(m.stamp||0)}else if(m.type==='error')sock.close()}catch(e){error('Stream interrupted')}};
 sock.onerror=function(){try{sock.close()}catch(e){}fallback()};sock.onclose=fallback
}
function poll(){
 if(!session||closed)return;
 if(window.WebSocket&&location.protocol==='https:'&&Date.now()>=tvRetryAt){tvStream();return}
 var began=Date.now();request('GET','/api/state?view=tv&code='+encodeURIComponent(session.code),null,function(err,data){
  if(!session||closed)return;if(err){error(err);window.setTimeout(poll,800);return}
  error('');S=data;if(data.catalog)catalog=data.catalog;render();lastPoll=Date.now()-began;window.setTimeout(poll,S.phase==='playing'?(('cards bingo ludo chess'.indexOf(S.mode)>=0)?Math.max(90,180-lastPoll):Math.max(45,100-lastPoll)):250)
 })
}
$('tv-random').onclick=function(){post({op:'start',mode:'random'})};$('tv-bot').onclick=function(){post({op:'add_bot'})};$('tv-lock').onclick=function(){post({op:'lock_room',locked:!(S&&S.locked)})};$('tv-afk').onchange=function(){post({op:'room_settings',afk_skip:!!this.checked})};$('create').onclick=create;$('start').onclick=function(){var mode=$('games').value;post({op:'room_settings',game:mode,settings:{map:$('tv-map').value,powerups:!!$('tv-power').checked,pack:$('tv-pack').disabled?undefined:$('tv-pack').value}},function(err){if(!err)post({op:'start',mode:mode})})};$('games').onchange=updateDesc;$('format').onchange=configure;$('rounds').onchange=configure;
$('back').onclick=function(){post({op:'lobby'})};$('another').onclick=function(){post({op:'lobby'},function(){window.setTimeout(function(){$('games').focus()},250)})};$('restart').onclick=function(){post({op:'restart'})};$('next').onclick=function(){post({op:'next'})};
$('leave').onclick=function(){post({op:'leave'});closed=true;if(tvSocket)try{tvSocket.close()}catch(e){}session=null;S=null;show('lobby',false);show('game',false);show('setup',true);text('setupstatus','Start a new room.');lastLobby=''};
$('full').onclick=function(){var e=document.documentElement,f=e.requestFullscreen||e.webkitRequestFullscreen||e.mozRequestFullScreen||e.msRequestFullscreen;if(f){try{f.call(e)}catch(err){error('Use the TV browser fullscreen option')}}else error('Use the TV browser fullscreen option')};
window.onresize=fit;document.onkeydown=function(e){e=e||window.event;var k=e.keyCode,active=document.activeElement;if((k!==37&&k!==38&&k!==39&&k!==40)||!active||active.tagName==='SELECT'||active.tagName==='INPUT')return;var elements=document.getElementsByTagName('button'),list=[],i,at=-1;for(i=0;i<elements.length;i++){if(!elements[i].disabled&&elements[i].offsetWidth>0&&elements[i].offsetHeight>0){if(elements[i]===active)at=list.length;list.push(elements[i])}}if(list.length){list[(at+(k===37||k===38?-1:1)+list.length)%list.length].focus();if(e.preventDefault)e.preventDefault();return false}};
if(!ctx){error('This TV browser has no Canvas support. Connect laptop to TV over HDMI instead.');$('create').disabled=true;return}
function rect(x,y,w,h,col){ctx.fillStyle=col;ctx.fillRect(x,y,w,h)}
function box(x,y,w,h,col,stroke){if(col)rect(x,y,w,h,col);if(stroke&&scaleFactor>.5){ctx.strokeStyle=stroke;ctx.lineWidth=1.5;ctx.strokeRect(x,y,w,h)}}
function circle(x,y,r,col,stroke,w){ctx.beginPath();ctx.arc(x,y,Math.max(0.1,r),0,Math.PI*2);if(col){ctx.fillStyle=col;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=w||2;ctx.stroke()}}
function ell(x,y,rx,ry,col,stroke,w){ctx.save();ctx.translate(x,y);ctx.scale(1,ry/rx);circle(0,0,rx,col,stroke,w);ctx.restore()}
function line(x,y,a,b,col,w){ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(a,b);ctx.strokeStyle=col;ctx.lineWidth=w||2;ctx.lineCap='round';ctx.stroke()}
function label(v,x,y,size,col,align){ctx.fillStyle=col||'#fff';ctx.font='bold '+Math.round(size||16)+'px Arial';ctx.textAlign=align||'center';ctx.textBaseline='middle';ctx.fillText(String(v),x,y)}
function star(x,y,r,col){var i,a,k;ctx.beginPath();for(i=0;i<10;i++){a=i*Math.PI/5-Math.PI/2;k=i%2?r*.42:r;if(i===0)ctx.moveTo(x+Math.cos(a)*k,y+Math.sin(a)*k);else ctx.lineTo(x+Math.cos(a)*k,y+Math.sin(a)*k)}ctx.closePath();ctx.fillStyle=col;ctx.fill()}
function bg(a,b){if(scaleFactor<=.5){rect(0,0,W,H,a);return}var g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,a);g.addColorStop(1,b);rect(0,0,W,H,g)}
function each(a,fn){if(!a)return;for(var i=0;i<a.length;i++)fn(a[i],i)}
function nametag(p,x,y){var w=Math.min(145,p.name.length*8+20);box(Math.max(1,Math.min(W-w-1,x-w/2)),Math.max(1,y-10),w,20,'#15243b',p.color);label(p.name,Math.max(w/2,Math.min(W-w/2,x)),Math.max(y,11),13,'#edf7ff')}
function at(p){return positions[p.id]||p}
function avatar(p,marked){if(!p.alive)return;var q=at(p),x=q.x,y=q.y,co=p.color;
 if(marked)circle(x,y,29,null,'#ffe29c',3);ell(x,y+17,18,5,'#10192b');circle(x,y-3,18,co,'#10182c',3);circle(x,y-3,14,'#334567');circle(x-6,y-8,6,'#fff4e3');circle(x+7,y-8,6,'#fff4e3');circle(x-4,y-7,2.8,'#17283c');circle(x+9,y-7,2.8,'#17283c');box(x-13,y+11,11,7,'#24334d');box(x+2,y+11,11,7,'#24334d');line(x-15,y,x-22,y+4,co,4);line(x+15,y,x+22,y+4,co,4);if(marked){star(x,y-39,12,'#ffc76f');label(Math.ceil(S.data.boom||0),x,y-39,12,'#18253c')}nametag(p,x,y-(marked?60:30))
}
function platform(d){var theme={classic:['#203352','#78aeb0'],moon:['#30254f','#9e91c5'],garden:['#254b46','#91bc86'],neon:['#24244f','#a45e91'],ice:['#375e88','#b0e1e7'],cloud:['#4d7aad','#c4e8ef'],candy:['#794d8b','#f3c1b9']}[d.map]||['#203352','#78aeb0'];bg(theme[0],theme[1]);var i;for(i=0;i<(scaleFactor<=.5?8:24);i++)star((i*173)%960,20+(i*67)%270,1.5,'#dae4e1');circle(790,85,29,'#dbe8ec');circle(800,79,28,'#334a68');each(d.platforms,function(b){box(b.x,b.y,b.w,b.kind==='ground'?H-b.y:18,'#344963','#17263d');rect(b.x+2,b.y,b.w-4,5,b.kind==='lift'?'#f7d083':'#a4decf');for(var j=b.x+9;j<b.x+b.w-10;j+=scaleFactor<=.5?90:37)rect(j,b.y+9,23,4,'#617e93')});each(d.pads,function(b){box(b.x-25,b.y-7,50,8,b.kind==='spring'?'#ffe07d':'#70efed');label('+',b.x,b.y-13,12,'#fff5cc')});each(d.pickups,function(q){circle(q.x,q.y,13,'#243c57',q.kind==='speed'?'#a5f3aa':q.kind==='dash'?'#8bedff':'#ffd88b',2);label(q.kind==='speed'?'S':q.kind==='dash'?'D':'J',q.x,q.y,12)});if(d.finish_line){line(d.finish_line,319,d.finish_line,250,'#fff1b0',4);box(d.finish_line,250,45,22,'#f5e4bb','#5c6c82');label('GOAL',d.finish_line+22,260,11,'#24354a')}each(S.players,function(p){avatar(p,d.holder===p.id&&S.mode==='tag')});label(S.mode==='tag'?(d.map_title||'BOMB TAG')+'  ·  ROUND '+(d.round||1):'PLATFORM SPRINT',480,27,22,'#ecf9ff')}
function color(d){bg('#242d44','#17263b');each(d.tiles,function(id,i){var co='#303e56',j;if((d.blocked||[]).indexOf(i)>=0){box((i%18)*W/18+2,Math.floor(i/18)*45+2,W/18-4,41,'#182036','#93a5c2');return}for(j=0;j<S.players.length;j++)if(S.players[j].id===id)co=S.players[j].color;box((i%18)*W/18+2,Math.floor(i/18)*45+2,W/18-4,41,co,'#203045')});each(S.players,function(p){avatar(p,false)})}
function kitchen(d){for(var y=0;y<H;y+=60)for(var x=0;x<W;x+=60)rect(x,y,60,60,(x/60+y/60)%2?'#e3caaa':'#f0dfc4');each(d.items,function(f){box(f.x-40,f.y-36,80,72,'#416865');circle(f.x,f.y-6,18,({tomato:'#e45d54',cheese:'#f4c94c',lettuce:'#77b66c',bread:'#d59b59'})[f.kind]||'#ddd');label(f.kind,f.x,f.y+23,12)});box(433,221,94,98,'#567c7d');circle(480,270,38,'#f5eed8','#40545c');label('SERVE',480,270,12,'#2f4055');label((d.recipe||[]).join(' > ')+' · '+(d.delivered||0)+' orders',480,28,18,'#213f45');each(S.players,function(p){avatar(p,false)})}
function miniGolf(d){bg('#448558','#20644b');for(var x=0;x<W;x+=90)rect(x,0,45,H,'rgba(225,249,211,0.05)');each(d.walls,function(b){box(b.x,b.y,b.w,b.h,'#c99a68','#67482f')});if(d.hole){circle(d.hole.x,d.hole.y,21,'#0e2828','#d2eabb');line(d.hole.x,d.hole.y,d.hole.x,d.hole.y-61,'#f9efd9',3);box(d.hole.x,d.hole.y-60,36,18,'#ef6f70')}each(S.players,function(p){var q=at(p);circle(q.x,q.y,10,'#fff7db',p.color,3);nametag(p,q.x,q.y-24)})}
function party(d){if(d.stage===0){platform(d);return}bg('#33476b','#202a47');if(d.stage===1){each(d.falling,function(b){box(b.x+3,b.y+3,b.w-6,b.h-6,b.open?'#0d162d':'#687fae','#9bacc9')});each(S.players,function(p){avatar(p,false)})}else{label(d.show_until>0?'MEMORIZE':'REPEAT PATTERN ON PHONE',480,110,34);each(d.memory,function(v,i){circle(240+i*120,270,40,['#83df88','#b69aff','#ffdb68','#6adbfa'][v])})}}
function mystery(d){bg('#694e42','#33283d');box(180,56,600,428,'#573448','#b99267');box(202,75,556,389,'#754957','#b99267');each(d.clues,function(c){box(c.x-9,c.y-12,18,25,'#f5d698','#83633c');label('?',c.x,c.y,14,'#5c4230')});each(S.players,function(p){avatar(p,false)});if(d.voting)label('VOTE ON YOUR PHONES',480,30,22,'#f9d5a9')}
function drawing(d){rect(0,0,W,H,'#fffdf2');each(d.lines,function(l){line(l[0],l[1],l[2],l[3],l[4]||'#23324a',l[5]||6)})}
function gravity(d){bg('#19324a','#101e30');rect(0,0,W,10,'#74e0e8');rect(0,H-10,W,10,'#74e0e8');each(d.obstacles,function(b){box(b.x,b.y,b.w,b.h,'#6387a3','#c0e4ef')});rect(d.finish||900,0,9,H,'#b0f8ba');each(S.players,function(p){avatar(p,false)})}
function car(p){var q=at(p);ctx.save();ctx.translate(q.x,q.y);ctx.rotate(p.heading||0);box(-22,-13,44,26,p.color,'#0b1529');box(-8,-8,16,16,'#1e3554','#d4e6f5');box(-25,-13,8,4,'#f76e74');box(-25,9,8,4,'#f76e74');ctx.restore();nametag(p,q.x,q.y-28)}
function driving(d){bg('#25364e','#11223b');if(S.mode==='race'){var tr=d.track||{rx:351,ry:176,inner:.72,outer:1.2};ell(480,270,tr.rx*tr.outer,tr.ry*tr.outer,'#526178','#b8e6f1',3);ell(480,270,tr.rx*tr.inner,tr.ry*tr.inner,'#172e43','#92c4e9',3);each(d.gates,function(g,i){circle(g.x,g.y,11,'#d5e7f8');label(i+1,g.x,g.y,12,'#20324c')});each(d.boostPads,function(b){circle(b.x,b.y,14,'#66dce1','#d0fbfc',2);label('+',b.x,b.y,18,'#18364c')})}else{each(d.blocks,function(b){box(b.x,b.y,b.w,b.h,'#666991','#adbedc')});each(d.chargePads,function(b){circle(b.x,b.y,15,b.wait>0?'#36455d':'#6ff2d6','#bdeae5')})}each(S.players,function(p){car(p);if(d.holder===p.id)star(at(p).x,at(p).y-40,10,'#ffdb7e')})}
function soccer(d){bg('#3c9869','#1d6347');box(42,50,876,440,null,'#eef7dc');line(480,50,480,490,'#e4f7e6',3);circle(480,270,70,null,'#ecffe7',3);var ymin=d.goalMin||198,ymax=d.goalMax||342;box(0,ymin,43,ymax-ymin,'#5db8e7','#ecf7fd');box(917,ymin,43,ymax-ymin,'#e68c85','#ecf7fd');each(S.players,function(p){avatar(p,false)});if(d.ball){circle(d.ball.x,d.ball.y,12,'#f9faf3','#23354c',2);circle(d.ball.x,d.ball.y,4,'#253044')}label((d.goals||[0,0]).join(' : '),480,27,22,'#f9fff1')}
function pool(d){bg('#21323a','#172431');box(92,67,776,406,'#785237','#d5b47f');box(118,94,724,352,'#268263','#c4dfc2');each([[118,94],[480,94],[842,94],[118,446],[480,446],[842,446]],function(q){circle(q[0],q[1],22,'#141d2b','#5b4739')});var colors=['#fff7e2','#ebbd3e','#4387cf','#d95156','#a36ac1','#ef914e','#57a379','#9b4d64','#222832'];each(d.balls,function(b){if(b.pocketed)return;circle(b.x,b.y,11,colors[b.n>8?b.n-8:b.n]||'#eee','#152c3a',1);if(b.n){circle(b.x,b.y,5,'#fff8e7');label(b.n,b.x,b.y,8,'#182a3a')}});label(d.notice||'Tap on the phone touchpad to aim',480,498,17,'#f5e9d5')}
function chess(d){bg('#47352f','#251f31');box(253,43,454,454,'#8b664c','#d9c199');each(d.board,function(b,i){var x=264+(i%8)*54,y=54+Math.floor(i/8)*54;box(x,y,54,54,(i+Math.floor(i/8))%2?'#9d7255':'#f0d6ad');if(d.selected===i)box(x,y,54,54,'#74a697');var legal=false,j;for(j=0;j<(d.legal||[]).length;j++)if(d.legal[j]===i)legal=true;if(legal)circle(x+27,y+27,10,'#1d694e');if(b&&b!==' '){circle(x+27,y+27,19,b===b.toUpperCase()?'#f9ecd0':'#28364d','#776b5b',2);label(b.toUpperCase(),x+27,y+27,23,b===b.toUpperCase()?'#26324a':'#fff0cd')}});label('CHESS',480,25,22,'#ffdeb0');label(d.notice||'Choose a piece and a square',480,516,15,'#f7e4cb')}
function hockey(d){bg('#23425c','#15263b');box(68,76,824,388,'#d9eff7','#659fbf');line(480,76,480,464,'#dc6e7c',3);circle(480,270,60,null,'#cd7283',3);box(47,166,26,208,'#599ad5','#e1f1fb');box(887,166,26,208,'#d57488','#ffe5ea');each(S.players,function(p){var q=at(p);circle(q.x,q.y,26,p.color,'#24405b',3);circle(q.x,q.y,13,'#27475c');nametag(p,q.x,q.y-35)});if(d.puck)circle(d.puck.x,d.puck.y,13,'#17283c','#8eabc1',2);label(d.notice||'First to 7',480,500,18,'#e6f6ff')}
function clash(d){bg('#315780','#1e354f');circle(d.cx||480,d.cy||270,d.radius||230,'#567a9b','#e2f4ff',3);each(d.charges,function(b){star(b.x,b.y,11,'#f6d57e')});each(S.players,function(p){avatar(p,false)})}
function trails(d){bg('#1b2b46','#0e192d');var cols=d.cols||48,rows=d.rows||27,sz=W/cols;for(var x=0;x<W;x+=sz)line(x,0,x,H,'#2b3d55',1);for(var y=0;y<H;y+=H/rows)line(0,y,W,y,'#2b3d55',1);each(d.grid,function(v,i){if(v)box((i%cols)*sz+1,Math.floor(i/cols)*(H/rows)+1,sz-2,H/rows-2,v)});each(S.players,function(p){if(p.alive)car(p)})}
function gems(d){bg('#213b4c','#142c3d');each(d.walls,function(b){box(b.x,b.y,b.w,b.h,'#638694','#c7e0e1')});each(d.gems,function(g){star(g.x,g.y,10,g.val===7?'#f2a2e6':g.val===3?'#ffe48c':'#a6eee2')});each(S.players,function(p){avatar(p,false)})}
function cursors(){if(S.phase!=='playing')return;each(S.players,function(p){if(!p.cursor_visible)return;if((S.mode==='draw'||S.mode==='relay')&&S.data.drawer!==p.id)return;var x=p.cursor_x,y=p.cursor_y;if(typeof x!=='number'||typeof y!=='number')return;circle(x,y,13,null,p.color,3);line(x-20,y,x+20,y,p.color,1);line(x,y-20,x,y+20,p.color,1);nametag(p,x,y-32)})}
function frame(){
 if(!S||S.phase==='lobby'||!ctx)return;
 var key=S.mode+':'+S.phase+':'+(S.round_id||'')+':'+(S.data.stage==null?'':S.data.stage),d=S.data||{};
 if(key!==lastMode){lastMode=key;positions={};lastRendered=''}
 if(S.phase==='results'||S.mode==='chess'||S.mode==='draw'||S.mode==='relay'||S.mode==='cards'||S.mode==='bingo'||S.mode==='ludo'){var dd=copy({},S.data);if(dd.card_turn_left!=null)dd.card_turn_left=Math.ceil(dd.card_turn_left);if(dd.bingo_turn_left!=null)dd.bingo_turn_left=Math.ceil(dd.bingo_turn_left);if(dd.ludo_turn_left!=null)dd.ludo_turn_left=Math.ceil(dd.ludo_turn_left);var rev=JSON.stringify([key,dd,S.players]);if(rev===lastRendered)return;lastRendered=rev;}
 each(S.players,function(p){var q=positions[p.id];if(!q||Math.abs(p.x-q.x)+Math.abs(p.y-q.y)>185)positions[p.id]={x:p.x,y:p.y};else{q.x+=(p.x-q.x)*.55;q.y+=(p.y-q.y)*.55}});
 try{ctx.clearRect(0,0,W,H);switch(S.mode){case 'tag':platform(d);break;case 'color':color(d);break;case 'kitchen':kitchen(d);break;case 'golf':miniGolf(d);break;case 'party':party(d);break;case 'mystery':mystery(d);break;case 'draw':drawing(d);break;case 'gravity':gravity(d);break;case 'race':case 'turbo':driving(d);break;case 'soccer':soccer(d);break;case 'pool':pool(d);break;case 'chess':chess(d);break;case 'hockey':hockey(d);break;case 'clash':clash(d);break;case 'trails':trails(d);break;case 'gems':gems(d);break;case 'prop':case 'freeze':case 'delivery':case 'musical':case 'memory':if(window.V7Party){V7Party.draw(ctx,S,positions,Date.now()/1000);break}case 'trivia':case 'mines':case 'relay':case 'pulse':if(window.V7Table){V7Table.draw(ctx,S,positions,Date.now()/1000);break}case 'volley':if(window.V7Sports){V7Sports.draw(ctx,S,positions,Date.now()/1000);break}case 'cards':case 'bingo':case 'ludo':if(window.V8Table){V8Table.draw(ctx,S,positions,Date.now()/1000);break}case 'stack':if(window.V8Stack){V8Stack.draw(ctx,S,positions,Date.now()/1000);break}case 'bump':if(window.V8Bump){V8Bump.draw(ctx,S,positions,Date.now()/1000);break}default:var renderer=window.PartyGridRenderers&&window.PartyGridRenderers[S.mode];if(renderer&&renderer.draw)renderer.draw(ctx,S,positions,Date.now()/1000);else{bg('#26354c','#152337');each(S.players,function(p){avatar(p,false)})}}cursors()}catch(e){error('Drawing error: '+e.message)}
}
function animate(){var start=Date.now();frame();if(S&&S.phase==='playing'){var used=Date.now()-start;avg=avg*.9+used*.1;frameCount++;if(start-fpsStart>=2000){text('tv-fps',Math.round(frameCount*1000/(start-fpsStart))+' FPS · '+lastPoll+'ms');frameCount=0;fpsStart=start;if(quality==='auto'&&avg>frameDelay*.55&&scaleFactor>.5){scaleFactor=.5;frameDelay=40;cv.width=W*scaleFactor;cv.height=H*scaleFactor;if(ctx.setTransform)ctx.setTransform(scaleFactor,0,0,scaleFactor,0,0);else ctx.scale(scaleFactor,scaleFactor);lastRendered=''}}}else{fpsStart=start;frameCount=0}window.setTimeout(animate,Math.max(5,frameDelay-(Date.now()-start)))}
try{quality=localStorage.getItem('pg-tv-quality')||'auto'}catch(e){}$('tv-quality').value=quality;qualitySet(quality);$('tv-quality').onchange=function(){qualitySet(this.value)};animate();
text('connection','TV mode ready');text('setupstatus','Press START TV ROOM to create a room, then scan the QR.');
})();
