/* Original V14 picture-book arcade renderer; same 960x540 game geometry. ES5. */
(function(root){
'use strict';
var R=root.PGVisualRenderers||(root.PGVisualRenderers={}),W=960,H=540,TAU=Math.PI*2;
function draw(ctx,S,pos,t,localLines){
var d=S.data||{},ps=S.players||[],m=S.mode,low=root.PG_EFFECT_BUDGET===false||root.PG_REDUCED_MOTION===true;
pos=pos||{};t=t||0;localLines=localLines||[];
function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h);}
function rr(x,y,w,h,r,c,s,n){if(w<=0||h<=0)return;r=Math.max(0,Math.min(r,w/2,h/2));ctx.beginPath();ctx.moveTo(x+r,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w,y+r);ctx.lineTo(x+w,y+h-r);ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x,y+h-r);ctx.lineTo(x,y+r);ctx.quadraticCurveTo(x,y,x+r,y);ctx.closePath();if(c){ctx.fillStyle=c;ctx.fill();}if(s){ctx.strokeStyle=s;ctx.lineWidth=n||1;ctx.stroke();}}
function circ(x,y,r,c,s,n){ctx.beginPath();ctx.arc(x,y,Math.max(.1,r),0,TAU);if(c){ctx.fillStyle=c;ctx.fill();}if(s){ctx.strokeStyle=s;ctx.lineWidth=n||1;ctx.stroke();}}
function ell(x,y,rx,ry,c){ctx.save();ctx.translate(x,y);ctx.scale(rx,ry);circ(0,0,1,c);ctx.restore();}
function line(a,c,n){ctx.beginPath();a.forEach(function(p,i){if(i)ctx.lineTo(p[0],p[1]);else ctx.moveTo(p[0],p[1]);});ctx.lineCap='round';ctx.lineJoin='round';ctx.strokeStyle=c;ctx.lineWidth=n||2;ctx.stroke();}
function poly(a,c){ctx.beginPath();a.forEach(function(p,i){if(i)ctx.lineTo(p[0],p[1]);else ctx.moveTo(p[0],p[1]);});ctx.closePath();ctx.fillStyle=c;ctx.fill();}
function label(s,x,y,n,c,align){ctx.font='bold '+(n||17)+'px system-ui,sans-serif';ctx.textAlign=align||'center';ctx.textBaseline='middle';ctx.fillStyle=c||'#fff';ctx.fillText(String(s),x,y);}
function pill(s,x,y,w,c,fg){rr(x-w/2,y-17,w,34,16,c||'#111a33');label(s,x,y,17,fg||'#fff');}
function grad(a,b){var g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,a);g.addColorStop(1,b);rect(0,0,W,H,g);}
function glow(x,y,r,c){if(low)return;var g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,c);g.addColorStop(1,'rgba(0,0,0,0)');circ(x,y,r,g);}
function clamp(v,a,b){return Math.max(a,Math.min(b,v));}
function own(){return ps.filter(function(p){return p.id===S.you;})[0];}
function mascot(p,opt){opt=opt||{};var q=pos[p.id]||p,x=q.x,y=q.y,col=p.color||'#45cfe2',my=p.id===S.you,step=low?0:Math.sin(t*12+x)*Math.min(3,Math.abs(p.vx||q.speed||0)*.02);
if(typeof x!=='number'||typeof y!=='number')return;
if(p.alive===false){if(m==='tag'){ctx.save();ctx.globalAlpha=.38;circ(x,y,20,'#c6c3f1');label('OUT',x,y,12,'#1e2546');ctx.restore();}return;}
ell(x,y+18,24,7,'rgba(24,20,45,.24)');
if(my)circ(x,y,28,null,'#fff',2);
if(opt.holder){glow(x,y,76,'rgba(255,85,87,.65)');circ(x,y,34,null,'#ffba68',4);}
if(p.shield>0)circ(x,y,35,null,'#bbffe0',3);
if(p.frozen>0)rr(x-25,y-25,50,50,13,'rgba(134,216,255,.35)','#c5f6ff',3);
if(p.speed_boost>0||p.dash>0||m==='gravity'&&Math.abs(p.vx||0)>40){for(var k=1;k<=3;k++)circ(x-(p.facing||1)*k*15,y+8,5-k,col);}
ctx.save();ctx.translate(x,y);if(m==='gravity'&&p.g===-1)ctx.rotate(Math.PI);
rr(-19,12+step,17,9,4,'#192742');rr(3,12-step,17,9,4,'#192742');
rr(-23,-24,46,45,13,'#243148');rr(-21,-25,42,44,12,col,'#fffbf0',2.5);rr(-17,-20,34,8,4,'rgba(255,255,255,.35)');
circ(-8,-5,8,'#fff');circ(8,-5,8,'#fff');circ(-6,-4,3.5,'#16233a');circ(9,-4,3.5,'#16233a');circ(-7,-6,1.2,'#fff');circ(8,-6,1.2,'#fff');
ctx.beginPath();ctx.arc(0,5,7,0,Math.PI);ctx.lineWidth=2.5;ctx.strokeStyle='#18233d';ctx.stroke();
circ(-14,6,2.5,'#ff9aab');circ(14,6,2.5,'#ff9aab');
if(m==='kitchen'){rr(-15,-32,30,9,4,'#fff7df','#996d58',1);circ(-9,-34,7,'#fff');circ(0,-37,8,'#fff');circ(9,-34,7,'#fff');}
if(m==='mystery')rr(-19,-29,38,8,3,'#b18c61','#292138',2);
ctx.restore();
if(p.carry){food(p.carry,x+28,y-10,11);if(p.prepared)label('✓',x+34,y-24,15,'#318a4e');}
var nm=String(p.name||'Player').slice(0,16)+(opt.holder?' • IT':''),ny=clamp(y-(m==='kitchen'?52:39),13,520),nw=Math.max(45,Math.min(160,nm.length*8+14)),nx=clamp(x,nw/2+3,W-nw/2-3);
rr(nx-nw/2,ny-10,nw,20,9,'rgba(20,26,48,.83)');label(nm,nx,ny,13,'#fff');if(p.finished)label('✓',x,y+33,18,'#fff');
}
function food(k,x,y,r){if(k==='tomato'){circ(x,y,r,'#ee4954','#b83c35',2);poly([[x-2,y-r],[x-7,y-r-4],[x,y-r-2],[x+7,y-r-4],[x+4,y-r]],'#4ba269');circ(x-r*.35,y-r*.3,r*.22,'#ffa29b');}
else if(k==='cheese'){poly([[x-r,y+r*.6],[x+r,y+r*.6],[x+r,y-r*.8],[x-r,y-r*.15]],'#ffd34f');circ(x+4,y+3,r*.22,'#df9a26');circ(x-r*.4,y+r*.2,r*.15,'#df9a26');}
else if(k==='lettuce'){for(var i=0;i<6;i++)circ(x+Math.cos(i*TAU/6)*r*.45,y+Math.sin(i*TAU/6)*r*.45,r*.58,i%2?'#67b866':'#489e55');line([[x,y-r*.6],[x,y+r*.65]],'#c3e49e',2);}
else {rr(x-r,y-r*.7,r*2,r*1.5,7,'#c68144','#925431',2);rr(x-r*.75,y-r*.45,r*1.5,r,5,'#f8d49c');}}
function cabinet(x,y,w,h,c,word){rr(x-w/2,y-h/2+8,w,h,12,'#b48968');rr(x-w/2,y-h/2,w,h,12,c,'#fff9eb',3);rr(x-w/2+8,y-h/2+7,w-16,8,4,'rgba(255,255,255,.24)');label(word,x,y+h/2-14,15,'#fff');}
function kitchen(){var theme={ship:['#c2e1e8','#e7f1ee'],truck:['#dddcb4','#f6e7c5'],split:['#e5c4df','#f6e6dc']}[d.map]||['#f2cda1','#ffe5bf'];
for(var y=0;y<H;y+=67.5)for(var x=0;x<W;x+=67.5)rect(x,y,67.5,67.5,((x+y)/67.5)%2?theme[0]:theme[1]);
(d.items||[]).forEach(function(f){var c={tomato:'#dd665d',cheese:'#d4a34c',lettuce:'#4e9c77',bread:'#9d7457'}[f.kind]||'#b58259';cabinet(f.x,f.y,105,100,c,f.kind.toUpperCase());food(f.kind,f.x,f.y-10,23);});
var stations=d.kitchen_stations||[];stations.forEach(function(z){if(z.kind==='cook')return;var prep=z.kind==='prep';cabinet(z.x,z.y,144,62,prep?'#c28955':'#81b5cf',prep?'CHOP':'SERVE / PLATES');if(prep){rr(z.x-36,z.y-23,72,21,5,'#f1c28d');line([[z.x-12,z.y-17],[z.x+13,z.y-8]],'#fff',5);}else circ(z.x,z.y-13,15,'#fff9eb','#b2c7c7',2);});
cabinet(480,270,stations.length?152:292,stations.length?92:110,'#ac7855',stations.length?'STOVE':'PASS COUNTER');
circ(480,252,29,'#414b55','#f8d9ac',3);
if(d.cook_remaining>0||d.plate_remaining>0)food((d.recipe||[])[Math.min(2,d.progress||0)]||'bread',480,250,18);
var recipe=d.recipe||[],prog=d.progress||0;
for(var i=0;i<recipe.length;i++){var xx=155+i*78;rr(xx,9,72,56,8,'#fffaf0');label(recipe[i].toUpperCase(),xx+36,22,11,'#483b33');food(recipe[i],xx+36,42,11);rr(xx+8,56,56,5,2,i<prog?'#75c94d':'#e3c6a3');if(i<prog)label('✓',xx+58,42,18,'#3e8f4b');}
pill('ORDERS '+(d.delivered||0)+'  •  ×'+(d.combo||0),740,29,238);
var rem=d.plate_remaining||d.cook_remaining||d.order_remaining||0,den=d.plate_remaining?9:d.cook_remaining?(d.cook_total||2):(d.order_total||24);
var text=d.plate_remaining?'PLATE READY':d.cook_remaining?'COOKING':'ORDER TIME';rr(376,8,212,47,10,'#fffaf0');rr(388,38,188*clamp(rem/den,0,1),6,3,d.plate_remaining?'#58bd70':'#ecaa4d');label(text+' '+Math.ceil(rem)+'s',482,23,15,'#503b33');
if(d.missed_orders)pill('MISSED '+d.missed_orders,740,67,160,'#a65542');
if(d.order_flash>0)pill('ORDER COMPLETE!',480,350,230,'#348e5a');
}
function golf(){var c={space:['#5b669e','#343d74'],neon:['#43bdad','#167a70'],castle:['#83bc60','#478747'],beach:['#6cc77b','#369e60']}[d.course||d.map]||['#57b85a','#228244'];grad(c[0],c[1]);
for(var i=0;i<8;i++)rect(i*120,0,60,H,'rgba(255,255,255,.035)');
(d.sand||[]).forEach(function(b){rr(b.x,b.y,b.w,b.h,Math.min(b.w,b.h)/2,'#efd28b','#ffedb4',3);label('SAND',b.x+b.w/2,b.y+b.h/2,15,'#a28347');});
(d.walls||[]).forEach(function(b){rr(b.x+4,b.y+6,b.w,b.h,6,'#28583f');rr(b.x,b.y,b.w,b.h,6,'#b97c46','#f7d69d',3);rr(b.x+4,b.y+4,Math.max(2,b.w-8),Math.max(3,b.h-8),3,null,'#d59f63',2);});
if(d.hole){var h=d.hole;circ(h.x,h.y,43,'rgba(179,236,143,.34)');circ(h.x,h.y,14,'#142f2a');line([[h.x,h.y],[h.x,h.y-83]],'#fff8e3',4);poly([[h.x+2,h.y-83],[h.x+62,h.y-68],[h.x+2,h.y-55]],'#fc6877');}
var me=own();pill('HOLE '+(d.hole_number||1)+'/'+(d.hole_total||1)+'  •  PAR '+(d.par||5)+(me?'  •  SHOT '+((me.strokes||0)+1):''),480,26,410);
ps.forEach(function(p){var q=pos[p.id]||p,x=q.x,y=q.y;if(p.alive===false||typeof x!=='number'||typeof y!=='number')return;
if(S.phase==='playing'&&!p.finished&&(p.id===S.you||S.display&&p.cursor_visible)&&Math.sqrt((p.vx||0)*(p.vx||0)+(p.vy||0)*(p.vy||0))<20){var cursor=S.display?{x:p.cursor_x,y:p.cursor_y}:S.localCursor||{x:p.x+100,y:p.y},dx=cursor.x-p.x,dy=cursor.y-p.y,len=Math.max(1,Math.sqrt(dx*dx+dy*dy)),speed=clamp(len*2.7,90,720),vx=dx/len*speed,vy=dy/len*speed,xx=p.x,yy=p.y;
function blocked(a,b){return(d.walls||[]).some(function(w){return w.x-10<a&&a<w.x+w.w+10&&w.y-10<b&&b<w.y+w.h+10;});}
function sandAt(a,b){return(d.sand||[]).some(function(w){return w.x<=a&&a<=w.x+w.w&&w.y<=b&&b<=w.y+w.h;});}
for(var k=0;k<44;k++){var nx=xx+vx/60,ny=yy+vy/60;if(nx<15||nx>945){vx*=-.68;nx=clamp(nx,15,945);}if(blocked(nx,yy)){vx*=-.7;nx=xx;}xx=nx;if(ny<15||ny>525){vy*=-.68;ny=clamp(ny,15,525);}if(blocked(xx,ny)){vy*=-.7;ny=yy;}yy=ny;var drag=Math.pow(sandAt(xx,yy) ? .86 : .95,1/3);vx*=drag;vy*=drag;if(k%4===0)circ(xx,yy,Math.max(2,5-k*.07),'rgba(255,255,255,.8)');}
rr(25,500,198,19,9,'#245f3d');rr(28,503,192*speed/720,13,6,'#ffe078');label('POWER '+Math.round(speed/720*100)+'%',125,487,15,'#fff');}
ell(x,y+6,14,8,'#255c3c');circ(x,y,11,'#fffaf0',p.color,3);circ(x-4,y-4,2,'#d8e0d9');label(String(p.name||'Player').slice(0,12),x,Math.max(14,y-23),14,'#fff');if(p.finished)label('✓',x,y+29,19,'#fff');});
}
function platform(b,race){var h=b.kind==='ground'?H-b.y:20,col=race?'#885fba':'#7287df';if(b.kind==='ground'&&race){rect(b.x,b.y,b.w,h,'#ff8248');rect(b.x,b.y,b.w,5,'#ffc37b');}else{rr(b.x,b.y+7,b.w,h,7,race?'#734f9b':'#4657a1');rr(b.x,b.y,b.w,h,7,b.kind==='lift'?'#d198e5':col,'#f4ecff',2);rr(b.x+3,b.y+3,b.w-6,4,2,'#b6c5ff');}if(race&&b.cp){line([[b.x+12,b.y],[b.x+12,b.y-38]],'#fff',3);poly([[b.x+13,b.y-38],[b.x+46,b.y-30],[b.x+13,b.y-21]],'#a3ef68');}}
function platforms(race){(d.platforms||[]).forEach(function(b){platform(b,race);});(d.pads||[]).forEach(function(q){rr(q.x-29,q.y-7,58,10,5,'#ffe276');label(q.kind==='spring'?'↑':'»',q.x,q.y-15,16,'#fff');});(d.portals||[]).forEach(function(q){circ(q.x,q.y-8,23,'#5a3e9c','#eacaff',3);label('↔',q.x,q.y-8,20);});(d.pickups||[]).forEach(function(q){var c={speed:'#abff9d',dash:'#8be3ff',spring:'#ffe18b',shield:'#b3ffd9',freeze:'#b5e8ff'}[q.kind]||'#ffe18b';circ(q.x,q.y,15,c,'#fff',2);label(({speed:'S',dash:'D',spring:'J',shield:'+',freeze:'*'})[q.kind]||'+',q.x,q.y,15,'#283757');});}
function party(){grad(d.map==='candy'?'#f8afd8':d.map==='sky'?'#ffb9d7':'#f7a0c2','#624694');var stage=d.stage||0;
if(stage===0){platforms(true);if(d.finish_line){var x=d.finish_line;line([[x,319],[x,246]],'#fff',4);poly([[x+1,247],[x+66,263],[x+1,280]],'#b9f77a');}}
else if(stage===1){(d.falling||[]).forEach(function(b){rr(b.x+3,b.y+4,b.w-6,b.h-8,12,b.open?'#38325f':b.warn?'#f7b14d':'#ac85db',b.open?'#5a4589':'#f3e2ff',2);if(b.warn)label('!',b.x+b.w/2,b.y+b.h/2,40,'#fff');if(b.open)label('×',b.x+b.w/2,b.y+b.h/2,30,'#67538e');});}
else{label(d.show_until>0?'WATCH THE PATTERN':d.mirror_memory?'REPEAT BACKWARDS':'REPEAT THE PATTERN',480,140,35);var colors=['#8bd98a','#bc8df2','#ffe071','#7bdff5'];for(var i=0;i<5;i++){var x=240+i*120,shown=(d.memory||[])[i];rr(x-45,210,90,100,16,shown===undefined?'#4f3f79':colors[shown],'#fff',3);if(shown===undefined)label(i<(d.memory_progress||0)?'✓':'?',x,258,42);}label(d.show_until>0?'Watch: '+Math.ceil(d.show_until)+'s':'Progress '+(d.memory_progress||0)+'/5',480,365,25);}
pill('STAGE '+(stage+1)+'/3  •  '+(d.stage_title||'PLATFORM SPRINT').toUpperCase(),480,25,420);if(stage===0)pill(ps.filter(function(p){return p.finished;}).length+'/'+ps.length+' FINISHED',853,25,190);
if(stage!==2){var me=own();if(me&&stage===0)pill('CHECKPOINT '+(me.checkpoint||0)+'/3',123,26,210);if(d.stage_intro>0)pill(d.stage_rule||'Get ready!',480,65,390);}
}
function tag(){grad('#191b48','#3b205f');glow(799,91,180,'rgba(163,181,245,.48)');platforms(false);pill(Math.ceil(d.boom||0)+'s  •  '+((d.boom||0)<12?'PASS IT!':'BOMB TAG'),480,24,260,'#d74363');pill('ALIVE '+ps.filter(function(p){return p.alive!==false;}).length+'/'+ps.length,856,24,178);if(d.last_event)pill(d.last_event,480,65,250);}
function mystery(){rect(0,0,W,H,'#171321');var roomNames=d.map==='train'?['CARRIAGE A','CARRIAGE B','CARRIAGE C','PASSAGE A','PASSAGE B','PASSAGE C']:d.map==='station'?['OBSERVATION','CENTRAL HUB','WORKSHOP','WEST WING','SOUTH HUB','EAST WING']:['LIBRARY','HALL','STUDY','KITCHEN','CELLAR','GARDEN'];
for(var i=0;i<6;i++){var x=35+(i%3)*311,y=74+Math.floor(i/3)*225;rr(x,y,268,195,13,'#382640','#977757',2);label(roomNames[i],x+134,y+21,16,'#efd2a2');}
(d.walls||[]).forEach(function(b){rr(b.x,b.y,b.w,b.h,5,'#765f56','#e1bf84',2);});(d.clues||[]).forEach(function(q){circ(q.x,q.y,13,'#ffdc70','#fff4d5',3);label('?',q.x,q.y,14,'#77532f');});var p=own();if(p){var q=pos[p.id]||p;if(typeof q.x==='number'&&typeof q.y==='number')glow(q.x,q.y,125,'rgba(255,218,156,.35)');}
pill(d.voting?'VOTE NOW  •  '+Math.ceil(d.vote_remaining||0)+'s':'CLUES '+(d.collected||0)+'/'+(d.required||8)+'  •  '+(d.role||'INVESTIGATE').toUpperCase(),480,24,410);label(d.case_title||'Mystery Manor',480,516,17,'#f3d6a1');}
function gravity(){var c=d.gravity_tone==='cave'?['#352e40','#151827']:d.gravity_tone==='lab'?['#15334c','#0a202d']:['#101f3b','#080c20'];grad(c[0],c[1]);for(var i=0;i<10;i++)line([[i*110+68,30],[i*110-10,510]],'#203c60',3);
[0,524].forEach(function(y){rr(1,y,W-2,15,7,'#459cae','#d2fcff',2);});(d.obstacles||[]).forEach(function(b){rr(b.x,b.y,b.w,b.h,9,'#556693','#e3e4fe',3);rr(b.x+4,b.y+6,Math.max(3,b.w-8),b.h-12,4,'#687da8');});(d.speed_pads||[]).forEach(function(p){rr(p.x-22,p.y-5,44,10,5,'#a6e573','#e7ffa2',2);label('>>>',p.x,p.y,11,'#244f45');});(d.checkpoints||[]).forEach(function(x,i){if(!i)return;for(var y=33;y<520;y+=28)line([[x,y],[x,y+10]],'#45758a',1);label('CP '+i,x,43,12,'#a0d9df');});if(d.finish){rect(d.finish,0,W-d.finish,H,'rgba(143,244,170,.17)');for(var y=0;y<H;y+=16)rect(d.finish,y,12,16,y%32?'#fff':'#173d45');label('FINISH',d.finish+30,270,14,'#b2ffd2');}var p=own();pill((d.gravity_tone||d.map||'GRAVITY').toUpperCase()+'  •  '+(p?'CP '+(p.gravity_checkpoint||0)+' / '+Math.max(0,(d.checkpoints||[]).length-1):'RACE'),480,25,350);if(p)pill('REBOUNDS '+(p.gravity_hits||0),480,503,180);}
function drawing(){// Transform original logical ink onto a framed paper; inverse input mapping lives in PGDrawFrame.
grad('#493685','#24234b');var f=root.PGDrawFrame;rr(f.x-5,f.y-5,f.w+10,f.h+10,18,'#b28cf5','#fbd884',2);rr(f.x,f.y,f.w,f.h,12,'#fff8e7','#fff2d4',2);
pill((S.seconds==null?'':Math.ceil(S.seconds)+'s  •  ')+(d.word&&d.drawer===S.you?'DRAW: '+String(d.word).toUpperCase():d.hint_text?'HINT: '+d.hint_text:'DRAW & DECODE'),480,30,450);
ctx.save();ctx.beginPath();ctx.rect(f.x,f.y,f.w,f.h);ctx.clip();ctx.translate(f.x,f.y);ctx.scale(f.w/W,f.h/H);(d.lines||[]).concat(localLines).forEach(function(l){if(l.length>=4)line([[l[0],l[1]],[l[2],l[3]]],l[4]||'#293653',l[5]||6);});ctx.restore();
var last=(d.guesses||[]).slice(-1)[0];if(last)label(String(last.name||'')+': '+String(last.text||'').slice(0,50),480,521,15,'#ffe3a5');else label(d.drawer===S.you?'Draw on the paper · choose your tools below':'Guess the secret sketch!',480,521,15,'#eee5ff');}

ctx.save();ctx.clearRect(0,0,W,H);
({kitchen:kitchen,golf:golf,party:party,tag:tag,mystery:mystery,gravity:gravity,draw:drawing}[m])();
if(m!=='draw'&&m!=='golf'&&!(m==='party'&&d.stage===2)){ps.slice().sort(function(a,b){return (pos[a.id]||a).y-(pos[b.id]||b).y;}).forEach(function(p){mascot(p,{holder:m==='tag'&&p.id===d.holder&&S.phase==='playing'});});}
if(m==='tag'||m==='party'){(d.events||[]).forEach(function(e){var age=clamp(e.age||0,0,.9);if(age<.9){ctx.save();ctx.globalAlpha=1-age/.9;circ(e.x,e.y,12+age*45,null,e.color||'#fff4b1',2);ctx.restore();}});}
if(S.phase==='results'){rect(0,0,W,H,'rgba(18,23,43,.76)');rr(220,92,520,360,24,'#292c53','#e4d8ff',3);label('ROUND COMPLETE',480,135,26,'#fff1b2');ps.slice().sort(function(a,b){return b.score-a.score;}).slice(0,5).forEach(function(p,i){var y=193+i*44;rr(268,y-17,424,36,15,'#454670');circ(292,y,8,p.color);label((i+1)+'. '+String(p.name||'Player').slice(0,20),312,y,17,'#fff','left');label(p.score||0,667,y,19,'#ffdba5','right');});}
ctx.restore();
}
root.PGDrawFrame={x:100,y:68,w:760,h:427.5,contains:function(x,y){return x>=this.x&&x<=this.x+this.w&&y>=this.y&&y<=this.y+this.h},fromCanvas:function(x,y){return [Math.max(0,Math.min(W,(x-this.x)*W/this.w)),Math.max(0,Math.min(H,(y-this.y)*H/this.h))]},toCanvas:function(x,y){return [this.x+x*this.w/W,this.y+y*this.h/H]}};
['kitchen','golf','party','mystery','draw','gravity','tag'].forEach(function(m){R[m]={draw:draw};});
})(typeof globalThis==='undefined'?this:globalThis);
