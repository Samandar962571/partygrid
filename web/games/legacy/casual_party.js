/* Five original casual V7 games. ES5 Canvas renderer usable on older TV browsers. */
(function(root){
'use strict';
var W=960,H=540,PI=Math.PI,TW=PI*2;
var memoryFlip={round:null,cards:{}};
function player(S){var ps=S.players||[],i;for(i=0;i<ps.length;i++)if(ps[i].id===S.you)return ps[i];return null}
function hint(S){
 var d=S.data||{},p=player(S),who,i;
 if(S.mode==='prop')return d.notice||'Scan props or hide in the toy room. Move or swap on your phone!';
 if(S.mode==='freeze'){if(p&&p.frozen)return 'FROZEN! A nearby skater can melt the ice. Touch to rescue instantly.';if(p&&p.id===d.holder)return 'You are the tagger! Touch skaters to freeze them.';return 'Skate away from the tagger; touch a frozen friend to rescue them.'}
 if(S.mode==='delivery'){if(!p)return 'Pick up the matching package, race to its shop. Every third delivery earns 3 points.';return 'Your parcel: '+['Berry','Lime','Sky','Sun'][p.delivery_target]+' · '+(p.delivery_has?'deliver to matching shop':'collect at depot')+'. '+(p.parcel_kind==='urgent'?'Urgent bonus — '+Math.ceil(p.parcel_timer||0)+'s':p.parcel_kind==='fragile'?'Fragile bonus: do not dash.':'Dash to save time!')}
 if(S.mode==='musical')return d.stage===0?(d.timer<.8?'GET READY!':'DANCE! Watch for the tiles to light up.'):d.stage===1?'CLAIM! Stand on an illuminated tile before the beat stops.':'Dance tiles scored. Get ready!';
 if(S.mode==='memory'){for(i=0;i<(S.players||[]).length;i++)if(S.players[i].id===d.turn)who=S.players[i].name;return (S.you===d.turn?'YOUR TURN! ':((who||'Friend')+'’s turn · '))+(d.notice||'Flip matching cards.');}
 return '';
}
function actionLabel(S){var p=player(S),m=S.mode,d=S.data||{},n=p?(m==='freeze'?p.dash_timer:p.v7_cd)||0:0,l=m==='prop'?(p&&p.id===d.holder?'SCAN':'SWAP'):'DASH';return n>0?l+' '+n.toFixed(1)+'s':l+'!';}
function draw(ctx,S,positions,time){
 positions=positions||{};time=time||0;
 var ps=S.players||[],d=S.data||{},mode=S.mode,lowFx=root.PG_EFFECT_BUDGET===false,reduced=false;try{reduced=!!(root.PG_REDUCED_MOTION||(root.matchMedia&&root.matchMedia('(prefers-reduced-motion: reduce)').matches))}catch(e){}
 var palette=['#f59eab','#8cdaad','#83d5f6','#f5d27e'];
 function rr(x,y,w,h,r,c,s,l){if(w<=0||h<=0)return;r=Math.max(0,Math.min(r,w/2,h/2));ctx.beginPath();ctx.moveTo(x+r,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w,y+r);ctx.lineTo(x+w,y+h-r);ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x,y+h-r);ctx.lineTo(x,y+r);ctx.quadraticCurveTo(x,y,x+r,y);ctx.closePath();if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l||1;ctx.stroke()}}
 function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
 function circle(x,y,r,c,s,l){ctx.beginPath();ctx.arc(x,y,Math.max(.1,r),0,TW);if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l||1;ctx.stroke()}}
 function ell(x,y,rx,ry,c,s,l){ctx.save();ctx.translate(x,y);ctx.scale(1,ry/Math.max(.01,rx));circle(0,0,rx,c,s,l);ctx.restore()}
 function poly(points,c,s,l){var i;ctx.beginPath();for(i=0;i<points.length;i++)i?ctx.lineTo(points[i][0],points[i][1]):ctx.moveTo(points[i][0],points[i][1]);ctx.closePath();if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l||1;ctx.stroke()}}
 function line(pts,c,w){var i;ctx.beginPath();for(i=0;i<pts.length;i++)i?ctx.lineTo(pts[i][0],pts[i][1]):ctx.moveTo(pts[i][0],pts[i][1]);ctx.strokeStyle=c;ctx.lineWidth=w||2;ctx.lineCap='round';ctx.lineJoin='round';ctx.stroke()}
 function text(v,x,y,size,col,align){ctx.font='bold '+size+'px Arial,sans-serif';ctx.textAlign=align||'center';ctx.textBaseline='middle';ctx.fillStyle=col||'#eaf6ff';ctx.fillText(v==null?'':String(v),x,y)}
 function grad(x1,y1,x2,y2,a,b){var g=ctx.createLinearGradient(x1,y1,x2,y2);g.addColorStop(0,a);g.addColorStop(1,b);return g}
 function bg(a,b){rect(0,0,W,H,grad(0,0,W,H,a,b))}
 function each(a,fn){var i;for(i=0;i<(a||[]).length;i++)fn(a[i],i)}
 function at(p){return positions[p.id]||p}
 function glow(x,y,r,c){if(lowFx||reduced){circle(x,y,r*.75,c);return}var g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,c);g.addColorStop(1,'rgba(0,0,0,0)');circle(x,y,r,g)}
 function rgba(hex,a){var v=parseInt(String(hex||'#fafafa').slice(1),16);return 'rgba('+((v>>16)&255)+','+((v>>8)&255)+','+(v&255)+','+Math.max(0,Math.min(1,a))+')'}
 function star(x,y,r,c,s){var i,a,n,pts=[];for(i=0;i<10;i++){a=i*PI/5-PI/2;n=i%2?r*.47:r;pts.push([x+Math.cos(a)*n,y+Math.sin(a)*n])}poly(pts,c,s,1.4)}
 function sparkle(x,y,r,c){poly([[x,y-r],[x+r*.22,y-r*.22],[x+r,y],[x+r*.22,y+r*.22],[x,y+r],[x-r*.22,y+r*.22],[x-r,y],[x-r*.22,y-r*.22]],c)}
 function badge(v,x,y,w,c){rr(x-w/2,y-15,w,30,8,'#203550',c||'#a2cbe8',1.4);text(v,x,y,13,c||'#d8f4ff')}
 function name(p,x,y,offset){
   var v=(p.id===S.you?'YOU · ':'')+String(p.name||'Player').slice(0,12),w;ctx.font='bold 12px Arial';w=Math.min(150,ctx.measureText(v).width+16);x=Math.max(w/2+3,Math.min(W-w/2-3,x));y=Math.max(12,y-(offset||39));rr(x-w/2,y-10,w,20,7,'rgba(25,51,79,.91)',p.id===S.you?'#fff5dc':p.color,1.2);text(v,x,y,12,'#fff')
 }
 function face(x,y,r,c,dx,oh){
   circle(x,y,r,c,'#1f3958',2.4);ell(x-r*.3,y-r*.17,r*.21,r*.25,'#fff9ea','#263e59',1.2);ell(x+r*.3,y-r*.17,r*.21,r*.25,'#fff9ea','#263e59',1.2);
   circle(x-r*.3+(dx||0)*1.2,y-r*.15,r*.10,'#193551');circle(x+r*.3+(dx||0)*1.2,y-r*.15,r*.10,'#193551');
   circle(x-r*.34+(dx||0)*1.2,y-r*.20,1,'#fff');circle(x+r*.26+(dx||0)*1.2,y-r*.20,1,'#fff');ell(x-r*.59,y+r*.18,r*.15,r*.09,'#ffb5c3');ell(x+r*.59,y+r*.18,r*.15,r*.09,'#ffb5c3');
   if(oh)ell(x,y+r*.30,3,4,'#253a54');else{ctx.beginPath();ctx.arc(x,y+r*.05,r*.32,.26,PI-.26);ctx.strokeStyle='#253a54';ctx.lineWidth=1.7;ctx.stroke()}ell(x-5,y-r+5,4,1.9,'rgba(255,255,255,.46)');
 }
 function avatar(p,style){
   var q=at(p),x=q.x,y=q.y,c=p.color,move=p.v7_move,step=move&&!reduced&&!lowFx?Math.sin(time*12+x*.04)*3:0,bob=reduced||lowFx?0:Math.sin(time*5+x*.04)*1.4,yy=y+bob,tag=style==='tagger';
   if(p.finished&&mode==='prop')return;
   ell(x,y+15,17,7,'rgba(14,33,57,.3)');
   if(p.frozen&&mode==='freeze'){
     rr(x-27,y-30,54,56,10,grad(x-27,y-30,x+27,y+20,'#d2f4ff','#73cdec'),'#eafbff',2.5);
     poly([[x-23,y-21],[x-9,y-27],[x+12,y+15],[x+1,y+20]],'rgba(255,255,255,.42)');face(x,y-3,15,c,0,true);text('ICE',x,y+19,10,'#317ca2');
     if(p.rescue>0){ctx.beginPath();ctx.arc(x,y,32,-PI/2,-PI/2+TW*Math.min(1,p.rescue));ctx.strokeStyle='#ffe9ac';ctx.lineWidth=4;ctx.stroke()}name(p,x,y,43);return;
   }
   if(mode==='freeze'&&!tag&&p.freeze_grace>0)circle(x,y,27,null,'#d7fcff',3);
   if(tag){circle(x,y,27,null,'#ffe38d',3);glow(x,y,36,'rgba(255,214,109,.37)')}
   if(p.v7_dash>0&&!reduced&&!lowFx)for(var i=3;i>0;i--)circle(x-(p.v7_fx||0)*i*10,y-(p.v7_fy||0)*i*10,12-i*2,rgba(c,.20));
   line([[x-6,yy+7],[x-11,yy+13+step]],'#1f3957',7);line([[x+6,yy+7],[x+11,yy+13-step]],'#1f3957',7);circle(x-11,yy+13+step,4,c);circle(x+11,yy+13-step,4,c);
   rr(x-12,yy-7,24,21,8,c,'#1f3957',2);circle(x-14,yy+3+step,5,'#fff2df','#203850',1.2);circle(x+14,yy+3-step,5,'#fff2df','#203850',1.2);
   face(x,yy-14,16,c,p.v7_fx||0,p.v7_pop>0);if(tag){star(x,yy-33,9,'#ffe084','#94622d');rr(x-9,yy+1,18,5,2,'#ffd77c')}
   if(mode==='delivery'&&p.delivery_has){rr(x+9,yy+2,20,19,3,palette[p.delivery_target]||'#d7cb8d','#5b5361',1.5);rect(x+17,yy+2,4,19,'#fff8d9');if(p.delivery_combo>=5)text('EXPRESS',x,y+28,11,'#fbffdd')}
   if(p.id===S.you)ell(x,y+13,22,9,null,'#fff9e8',2.6);
   name(p,x,yy,tag?48:38);
 }
 function bursts(){each(d.bursts,function(b){var f=Math.max(0,Math.min(1,(b.life||0)/(b.maxlife||.6))),n=1-f;for(var i=0;i<(lowFx||reduced?2:6);i++){var a=i*TW/6;star(b.x+Math.cos(a)*(12+n*31),b.y+Math.sin(a)*(12+n*31),2+f*5,rgba(b.color,f))}if(b.label)text(b.label,b.x,Math.max(14,b.y-14-n*24),17,rgba('#fff8de',f))})}

 function propShape(p,selected){
   var x=p.x,y=p.y,k=p.kind,col=palette[k%4];
   ell(x,y+25,34,9,'rgba(72,78,106,.25)');
   if(selected){circle(x,y,43,null,'#fff9e1',3);glow(x,y,50,'rgba(255,218,103,.48)')}
   if(k===0){ // Tiny succulent
     rr(x-20,y+4,40,28,7,'#eea884','#925d64',2);rect(x-20,y+7,40,4,'#ffe3ba');
     ell(x,y-5,8,24,'#7dcb96','#4e8c79',1.5);ell(x-15,y-9,13,10,'#a5dc9a','#4e8c79',1.5);ell(x+15,y-13,13,9,'#8ee0ac','#4e8c79',1.5);circle(x+1,y-28,5,'#ffd083');
   }else if(k===1){ // Toy bear
     circle(x-14,y-17,9,'#edca91','#ac856b',2);circle(x+14,y-17,9,'#edca91','#ac856b',2);rr(x-19,y-1,38,33,12,'#e5af7d','#a97965',2);face(x,y-9,18,'#f2c890',0,false);circle(x-13,y+18,7,'#fff0b9');circle(x+13,y+18,7,'#fff0b9');
   }else if(k===2){ // Cushion
     rr(x-30,y-20,60,45,14,'#86c6eb','#5b88ac',2);rr(x-24,y-14,48,32,10,'#b5e9ff','#e7ffff',2);star(x,y+2,10,'#f8d884','#bf976e');line([[x-28,y-13],[x-33,y-22]],'#6a9dc3',3);line([[x+27,y+15],[x+33,y+23]],'#6a9dc3',3);
   }else if(k===3){ // Toy box with a ribbon
     rr(x-26,y-11,52,40,5,'#e992aa','#9e6482',2);rr(x-29,y-17,58,13,4,'#ffc3c9','#9e6482',1.5);rect(x-5,y-18,10,45,'#ffeba6');ell(x-8,y-19,9,5,'#fff0bc','#b68b61');ell(x+8,y-19,9,5,'#fff0bc','#b68b61');
   }else if(k===4){ // Mushroom stool
     rr(x-9,y-6,18,35,6,'#fce3bf','#9d847d',1.5);ell(x,y-9,31,21,'#b49bdf','#7869a8',2);circle(x-12,y-14,5,'#f2e6fe');circle(x+9,y-18,5,'#f2e6fe');circle(x+18,y-3,4,'#f2e6fe');
   }else{ // Table lamp
     rr(x-5,y-2,10,33,3,'#e6a46f','#a47467',1.2);ell(x,y+28,19,6,'#e8b586','#976c65');poly([[x-16,y-25],[x+16,y-25],[x+28,y+5],[x-28,y+5]],'#f6dc80','#b69765',2);line([[x-19,y-20],[x-24,y]],'#fff3cd',3);circle(x,y-29,3,'#b69765');
   }
   if(selected)star(x+35,y-26,9,'#ffdd79','#816648');
   text(String.fromCharCode(65+p.id%6)+(Math.floor(p.id/6)+1),x,y+43,11,'#5c6584');
 }
 function prop(){
   var themes={'toy room':['#eed9c9','#d8c5e5','#f3e7d7','#d5b4aa'],'kitchen':['#e7cbaf','#9ebdcc','#faf0d9','#b6c9c4'],'garage':['#abb9cd','#8299ac','#d7e2e4','#b2bdc3'],'garden':['#d5ebcb','#a6d9d4','#e8f3d1','#c3ddac'],'candy':['#f1d1e2','#e2bddc','#fff0dd','#dcb7d7']},th=themes[d.theme]||themes['toy room'];
   bg(th[0],th[1]);rr(11,58,938,474,18,th[2],'#9c88af',3);
   for(var y=63;y<531;y+=78){line([[16,y],[944,y]],th[3],1.5);for(var x=16+((y-63)/78%2)*72;x<944;x+=144)line([[x,y],[x,y+78]],th[3],1.5)}
   for(var f=0;f<3;f++){var yy=75+f*158;rr(10,yy,34,128,8,th[3],'#958ca8',1.2);rr(916,yy,34,128,8,th[3],'#958ca8',1.2)}
   if(d.theme==='kitchen'){rr(300,64,360,35,9,'#c7d9c9','#827c96',2);for(var z=0;z<4;z++)circle(350+z*86,81,12,'#9dafb4','#fff0cc',2)}
   if(d.theme==='garage'){for(var q=0;q<5;q++)rr(280+q*90,63,72,23,4,'#9aaab6','#657789',1)}
   for(var i=0;i<9;i++){rr(25+i*104,9,76,33,8,i%2?'#dfadd0':'#b8d9dd','#9b8fb0',1.5);star(63+i*104,25,9,'#fff0ad')}
   each(d.props,function(p){
      var found=(d.found||[]).indexOf(p.id)>=0,empty=false;each(d.searched,function(a){if(a.id===p.id)empty=true});
      propShape(p,p.id===d.own_prop||(d.reveals||[]).indexOf(p.id)>=0);
      if(found){circle(p.x+31,p.y-27,12,'#fce39a','#af8b56',2);star(p.x+31,p.y-27,7,'#fff6c4')}
      else if(empty){circle(p.x+31,p.y-27,11,'#d1e9ef','#728a9d',1.5);text('–',p.x+31,p.y-27,18,'#5e7895')}
   });
   var hunter=null;each(ps,function(p){if(p.id===d.holder)hunter=p});
   if(hunter&&d.stage!==0){var q=at(hunter),angle=Math.atan2(hunter.v7_fy||0,hunter.v7_fx||1);ctx.beginPath();ctx.moveTo(q.x,q.y);ctx.arc(q.x,q.y,61,angle-.65,angle+.65);ctx.closePath();ctx.fillStyle='rgba(134,122,198,.18)';ctx.fill();circle(q.x,q.y,61,null,'rgba(134,122,198,.6)',2);avatar(hunter,'tagger')}
   badge(d.stage===0?'HIDE PHASE':d.stage===2?'REVEAL!':'SCAN PHASE',135,24,190,'#fff2d4');badge('ROUND '+(d.round||1)+'  ·  '+Math.ceil(d.timer||0)+'s',480,24,230,'#e4f5ff');
   badge(String(d.theme||'toy room').toUpperCase()+' · '+(d.remaining!=null?d.remaining:'?')+(d.scans_remaining!=null?' / '+d.scans_remaining+' SCAN':''),826,24,223,'#fff0a9');
   bursts();
 }
 function freeze(){
   bg('#dceedf','#b5d9ef');rr(12,57,936,475,26,grad(12,57,946,530,'#e1f8fa','#b6dcee'),'#75a7c5',4);
   rr(26,72,908,445,18,null,'#f6feff',3);
   for(var i=0;i<12;i++){var x=54+i*78;line([[x,72],[x+47,514]],'rgba(114,180,208,.19)',2)}
   circle(480,284,91,null,'#8ac2d6',3);line([[480,74],[480,516]],'#f7feff',4);circle(480,284,12,'#daecf6','#8ac2d6',2);
   for(i=0;i<8;i++){var xx=57+i*124,yy=72+((i*61)%420);sparkle(xx,yy,5,'#f8fdff')}
   each(d.walls,function(b){rr(b.x+3,b.y+4,b.w,b.h,8,'#7aaac2');rr(b.x,b.y,b.w,b.h,8,grad(b.x,b.y,b.x+b.w,b.y+b.h,'#efffff','#99ddef'),'#fff',2);line([[b.x+5,b.y+8],[b.x+b.w-5,b.y+b.h-12]],'#b1dfea',3)});
   each(ps,function(p){var q=at(p);if(!p.frozen&&(Math.abs(p.ice_vx||0)+Math.abs(p.ice_vy||0)>18)&&!lowFx&&!reduced){line([[q.x-(p.ice_vx||0)*.09-5,q.y-(p.ice_vy||0)*.09],[q.x-5,q.y]],'#c2eaf9',3);line([[q.x-(p.ice_vx||0)*.09+5,q.y-(p.ice_vy||0)*.09],[q.x+5,q.y]],'#e8faff',3)}avatar(p,p.id===d.holder?'tagger':'skater')});bursts();
   var frozen=0;each(ps,function(p){if(p.frozen)frozen++});
   badge((d.theme==='glacier'||d.theme==='crystal'||d.theme==='frost'?'GLACIER MAZE':'FREEZE RINK'),143,24,195,'#ddf9ff');badge('ROUND '+(d.round||1)+'  ·  '+Math.ceil(d.timer||0)+'s',480,24,224,'#fff3cb');badge(frozen+' ON ICE',822,24,160,'#d5efff');
 }
 function packageBox(x,y,c){rr(x-12,y-11,24,23,4,c,'#826d6a',1.4);rect(x-3,y-11,6,23,'#fff3c1');line([[x-12,y-2],[x+12,y-2]],'#fff1c6',1)}
 function shop(x,y,pick,drop){
   var c=palette[pick],v=palette[drop];ell(x,y+24,45,12,'rgba(42,73,80,.25)');
   rr(x-49,y-28,98,60,9,'#fff1db','#917a83',2);
   rr(x-53,y-32,106,17,5,c,'#917a83',2);for(var i=0;i<5;i++)rect(x-50+i*21,y-30,10,13,'rgba(255,255,255,.42)');
   rr(x-42,y-11,37,33,6,c,'#887786');rr(x+4,y-11,37,33,6,v,'#887786');
   packageBox(x-23,y+4,c);circle(x+23,y+4,13,'#fff3c9','#9b8277',1.2);text('✓',x+23,y+4,19,'#376e67');
   text('PICK',x-23,y+42,10,'#254b61');text('DROP',x+23,y+42,10,'#254b61');
 }
 function delivery(){
   var town=d.theme==='harbour'?['#b7ddea','#6caec1','#88c3c7']:d.theme==='village'?['#f6e0b5','#abc78e','#c6db9c']:['#d4e8c4','#97c8b7','#b5d0a2'];bg(town[0],town[1]);rr(8,56,944,477,26,town[2],'#83ad9a',3);
   for(var y=91;y<535;y+=86){rr(17,y,926,52,15,'#cbd6d5');line([[23,y+26],[937,y+26]],'#f6efd7',3)}
   rr(451,58,87,474,12,'#bcced1');line([[495,60],[495,530]],'#fff1d9',3);
   each(d.walls,function(b){rr(b.x+4,b.y+5,b.w,b.h,8,'rgba(64,83,91,.24)');rr(b.x,b.y,b.w,b.h,8,'#6fb89a','#447e74',2);for(var y=b.y+10;y<b.y+b.h-5;y+=24){circle(b.x+b.w/2,y,12,'#90d3a2','#54977d',1.3);circle(b.x+b.w/2-4,y-3,4,'#c0e8b7')}});
   each(d.traffic_zones,function(z){var red=d.traffic_red;rr(z.x,z.y,z.w,z.h,7,red?'#c4777048':'#c0edc745',red?'#aa625b':'#4c9379',2);for(var k=0;k<3;k++)line([[z.x+8,z.y+16+k*25],[z.x+z.w-8,z.y+16+k*25]],red?'#f2ddc7':'#f4f9cf',2);rr(z.x+z.w+3,z.y+4,15,35,6,'#354d59');circle(z.x+z.w+10.5,z.y+13,5,red?'#ffb0a3':'#8c7278');circle(z.x+z.w+10.5,z.y+30,5,red?'#718f81':'#caf9ba');});
   each(d.depots,function(p,i){var target=0;each(d.destinations,function(q,j){if(q.x===p.x&&q.y===p.y)target=j});shop(p.x,p.y,p.key,target)});
   var p=player(S);if(p){var order=(p.delivery_has?d.destinations:d.depots)||[],q=order[p.delivery_target];if(q){
     circle(q.x,q.y,53,null,'#fffbd6',4);sparkle(q.x+38,q.y-32,9,'#fffbea');
     var own=at(p),dx=q.x-own.x,dy=q.y-own.y,n=Math.sqrt(dx*dx+dy*dy);
     if(n>64){ctx.save();ctx.translate(own.x+dx/n*40,own.y+dy/n*40);ctx.rotate(Math.atan2(dy,dx));poly([[10,0],[-7,-6],[-4,0],[-7,6]],'#fff4a2','#46535e',1.5);ctx.restore()}
   }}
   each(ps,function(p){avatar(p,'courier')});bursts();
   badge(String(d.theme||'delivery town').toUpperCase()+(d.traffic_red?' · SLOW':''),136,24,222,'#d5f5d1');badge((d.delivered||0)+' ORDERS DELIVERED',480,24,215,'#fff2bb');
   badge(p?(p.parcel_kind==='urgent'?'URGENT '+(p.delivery_has?Math.ceil(p.parcel_timer||0)+'s':'ORDER'):p.parcel_kind==='fragile'?'FRAGILE · NO DASH':'COMBO '+(p.delivery_combo||0)):'3RD ORDER = 3!',826,24,204,'#fde1ae');
 }
 function musical(){
   var festival=d.theme==='festival';bg(festival?'#374b50':'#243456',festival?'#806756':'#485484');rr(8,55,944,478,18,festival?'#494c5e':'#30385e','#8bbbd6',3);
   var safe=d.safe||[],claimed=d.claimed||{},colors=['#f39ebc','#a8dff1','#fee2a2','#bee7b2','#d0b8ef'];
   for(var i=0;i<12;i++){var x=35+i*81;rr(x,59,51,6,3,colors[i%5]);rr(x,522,51,5,3,colors[(i+2)%5])}
   each(d.tiles,function(tile,i){
     var yes=safe.indexOf(i)>=0,cc=colors[i%5],pulse=reduced||lowFx ? .45:.5+.5*Math.cos(TW*(d.beat||0)+i*.3),col=d.stage===0?rgba(cc,.32+pulse*.13):yes?cc:'#41496c',rad=d.stage===1||d.stage===2?(d.tile_radius||58):58;
     rr(tile.x-rad-5,tile.y-rad+1,2*rad+10,2*rad,16,'#182d4c');
     rr(tile.x-rad,tile.y-rad,2*rad,2*rad-3,15,col,yes?'#fffbe7':'#94b8df',yes?4:1.2);
     rr(tile.x-rad+7,tile.y-rad+7,2*rad-14,8,4,yes?'#fff8d4':rgba(cc,.55));
     if(yes){glow(tile.x,tile.y,74,rgba(cc,.28));star(tile.x,tile.y,22,'#fff3d2','#7597b1');if(claimed[String(i)])circle(tile.x,tile.y+40,10,'#fff5c6')}
     else if(d.stage!==0)text('·',tile.x,tile.y,22,'#8b9fbd');
     else sparkle(tile.x,tile.y,8,rgba(cc,.6+pulse*.4));
   });
   each(ps,function(p){avatar(p,'dancer')});bursts();
   badge('BEAT '+(d.tempo||112)+' BPM',145,24,197,'#e4f4ff');badge((d.stage===0?(d.timer<.8?'READY!':'DANCE'):d.stage===1?'CLAIM A TILE':'SCORE')+'  ·  '+Math.ceil(d.timer||0)+'s',480,24,236,'#fff2c5');
   badge('ROUND '+(d.round||1)+' / '+(d.target||8),819,24,190,'#f7d7f7');
 }
 function icon(k,x,y,c){
   if(k===0)star(x,y,32,'#f4ca67','#9d805a');
   else if(k===1){circle(x-12,y-7,16,'#f297a9','#ae667e',2);circle(x+12,y-7,16,'#f297a9','#ae667e',2);poly([[x-27,y-3],[x+27,y-3],[x,y+30]],'#f297a9','#ae667e',2)}
   else if(k===2){circle(x,y,30,'#a8cde9','#688bb5',2);circle(x+11,y-9,25,'#fff4df');star(x-8,y-4,9,'#fff1bb')}
   else if(k===3){for(var i=0;i<5;i++){var a=i*TW/5;circle(x+Math.cos(a)*17,y+Math.sin(a)*17,15,'#cdb2e9','#9a87ca',1.4)}circle(x,y,13,'#ffe39b','#b99162',1.3)}
   else if(k===4){ell(x,y,22,31,'#92d9a4','#5c9e80',2);line([[x,y-25],[x,y+27]],'#f0f7c9',3);line([[x,y-5],[x+14,y-15]],'#f0f7c9',2);line([[x,y+5],[x-14,y-4]],'#f0f7c9',2)}
   else if(k===5){poly([[x,y-33],[x+28,y-10],[x+19,y+21],[x,y+32],[x-20,y+21],[x-28,y-10]],'#8dd9e6','#5b9bb7',2);poly([[x,y-33],[x+28,y-10],[x,y],[x-28,y-10]],'#d8fbf9');poly([[x,y],[x+28,y-10],[x+19,y+21],[x,y+32]],'#5da7ca')}
   else if(k===6){circle(x-15,y+7,18,'#bdb8e7','#8b83bd',2);circle(x+15,y+7,18,'#bdb8e7','#8b83bd',2);circle(x,y-9,22,'#d8d4f2','#a8a1cd',2);rr(x-33,y+5,66,25,13,'#c7c1e9')}
   else {circle(x-12,y+9,18,'#ed9cbd','#a66d93',2);circle(x+12,y+9,18,'#ed9cbd','#a66d93',2);line([[x-12,y-7],[x,y-23],[x+12,y-7]],'#77a982',4);ell(x+12,y-24,13,7,'#a8d8a1','#6b9b80',1)}
   sparkle(x-19,y-18,4,'#fff9e9')
 }
 function themeIcon(k,x,y,theme,scale){
   var words=theme==='space'?['ORBIT','COMET','MOON','STAR','NOVA','RING','ROVER','DUST','SUN','CRATER','ROCKET','METEOR','PROBE','GALAXY','NEBULA','PLANET','SATELLITE','ECLIPSE']:theme==='food'?['APPLE','BERRY','MELON','CAKE','PEAR','TACO','RICE','ROLL','LEMON','BEANS','PIZZA','SOUP','CORN','MANGO','BREAD','KIWI','NOODLE','PEACH']:['FOX','BEAR','CAT','FROG','BIRD','SEAL','FISH','HARE','DEER','OWL','LION','MOUSE','PANDA','TURTLE','OTTER','KOALA','MOTH','YAK'];
   var col=['#f5ba8d','#84cadd','#b8d0a1','#e7a3bc','#c5b8df','#f7d67d'][k%6];
   ctx.save();ctx.translate(x,y-7*scale);ctx.scale(scale,scale);
   if(theme==='animals'){if(k%2===0){poly([[-22,-8],[-20,-26],[-7,-13]],col,'#51697c',1.8);poly([[22,-8],[20,-26],[7,-13]],col,'#51697c',1.8)}else{circle(-17,-15,9,col,'#51697c',1.8);circle(17,-15,9,col,'#51697c',1.8)}face(0,3,23,col,(k%3)-1,false)}
   else if(theme==='space'){circle(0,0,22,col,'#5a6d85',2);if(k%3===0)ell(0,0,31,8,null,'#687b9b',3);else if(k%3===1)circle(7,-8,6,'#e9f3f4');else star(0,0,13,'#f9f1c2','#6c7390')}
   else{rr(-24,-21,48,43,13,col,'#8b777b',2);line([[-13,-8],[13,-8]],'#fff4cd',3);line([[-10,6],[10,6]],'#fff4cd',3);ell(5,-25,9,4,'#96c28e','#68987d',1)}
   ctx.restore();text(words[k]||String(k+1),x,y+23*scale,Math.max(7,11*scale),'#38485b');
 }
 function memory(){
   var n=d.memory_grid||4,gx=n===6?243:248,gy=n===6?68:69,sx=n===6?79:116,sy=n===6?76:113,cw=n===6?71:104,ch=n===6?68:101;
   bg(d.theme==='space'?'#4b638a':d.theme==='food'?'#c5ad9a':'#7b9aa8',d.theme==='space'?'#303557':d.theme==='food'?'#987f95':'#667fa6');rr(226,54,508,478,24,'#496984','#b4d9de',3);rr(238,63,484,460,16,'#557b8e','#81a9b6',1.5);
   var round=(S.round_id||'')+':'+n;if(memoryFlip.round!==round)memoryFlip={round:round,cards:{}};
   each(d.cards,function(val,i){
     var x=gx+(i%n)*sx,y=gy+Math.floor(i/n)*sy,owner=d.matched&&d.matched[String(i)],c=null,cache=memoryFlip.cards[i],scale=1;
     each(ps,function(p){if(p.id===owner)c=p.color});
     if(!cache||cache.val!==val){cache={val:val,t:time};memoryFlip.cards[i]=cache}
     if(!reduced&&!lowFx&&val>=0)scale=Math.max(.18,Math.min(1,(time-cache.t)/.24));
     ctx.save();ctx.translate(x+cw/2,y);ctx.scale(scale,1);x=-cw/2;y=0;
     rr(x+2,y+4,cw,ch,10,'rgba(23,43,66,.42)');
     if(val>=0){
       rr(x,y,cw,ch,10,'#fff4df',c||'#e7c682',2.5);rr(x+5,y+5,cw-10,ch-10,7,'#fff0d4','#dfd6bd',1);themeIcon(val,x+cw/2,y+ch/2,d.theme||'animals',n===6 ? .70 : 1);
       if(c){circle(x+cw-10,y+10,8,c,'#42627a');text('✓',x+cw-10,y+10,11,'#fff')}
       if(d.peek_card&&d.peek_card.cell===i){rr(x+3,y+ch-18,cw-6,16,5,'#355774');text('PRIVATE PEEK',x+cw/2,y+ch-10,n===6?8:10,'#ffedac')}
     }else{
       rr(x,y,cw,ch,10,grad(x,y,x+cw,y+ch,'#b4cae8','#8f9fce'),'#e5edff',2);
       rr(x+6,y+6,cw-12,ch-12,7,'#9aafe0','#d8e5fc',1);poly([[x+cw/2,y+ch*.17],[x+cw*.84,y+ch/2],[x+cw/2,y+ch*.83],[x+cw*.16,y+ch/2]],'#b9c9ed','#d1ddfa',2);text('?',x+cw/2,y+ch/2,n===6?29:43,'#fbf1e4');
     }ctx.restore();
   });
   var aidx=0,bidx=0;each(ps,function(p,i){var left=i%2===0,x=left?111:849,y=95+(left?aidx++:bidx++)*115,c=p.id===d.turn?'#ffe5a3':'#c1d9e1';rr(x-89,y-39,178,76,12,'#355774',c,2);face(x-60,y-5,19,p.color,0,false);text(String(p.name).slice(0,12),x+13,y-19,14,'#eff9ff');text(p.score+' pts',x+13,y+10,19,c);if(p.id===d.turn)text('TURN',x+65,y+27,10,c);if(p.memory_streak>1)text('STREAK ×'+p.memory_streak,x,y+28,10,'#fff2ad')});
   badge(d.peek_available?'PEEK · ONCE':'MEMORY DUEL',128,24,195,d.peek_available?'#fff0a5':'#fcdfaa');badge((d.pairs||0)+' / '+(d.memory_pairs_total||8)+' PAIRS  ·  '+Math.ceil(d.timer||0)+'s',480,24,252,'#fff1c0');badge(String(d.theme||'animals').toUpperCase()+' '+n+'×'+n,827,24,196,'#dff3ff');
   bursts();
 }

 function clash(){
   bg(d.map==='ice'?'#abddeb':'#87c9ec',d.map==='posts'?'#689e92':'#788ab4');circle(480,270,(d.radius||235)+7,'#546c9a','#ffe3a0',5);circle(480,270,d.radius||235,'#a7c9e9','#fff2c6',3);
   each(d.posts,function(b){circle(b.x,b.y,b.r,'#edc56d','#705c65',2);circle(b.x,b.y,b.r*.66,'#89d9d5','#fff0c3',2)});
   each(d.charges,function(g){star(g.x,g.y,15,'#ffdc76','#94693c')});
   each(ps,function(p){if(p.alive){var q=at(p);avatar(p);if(p.party_charge>0)rr(q.x-18,q.y+22,36*p.party_charge,4,2,'#ffe39b');if(p.party_boost||p.party_charge>=.95)star(q.x,q.y-44,10,'#ffdb78');if(p.party_dodge>0)circle(q.x,q.y,29,null,'#fff8ca',3)}});
   badge(({ice:'ICE RING',rotating:'ROTATING RING',posts:'BUMPER POSTS'})[d.map]||'CLASH RING',115,24,176,'#fff0b9');badge('RING '+Math.round(d.radius||235),480,24,185,'#e2f6ff');
 }
 function trails(){
   bg('#203657','#101b32');var cols=d.cols||48,sz=W/cols,i,n=d.inset||0;
   each(d.grid,function(v,j){if(v)rr(j%cols*sz+1,Math.floor(j/cols)*sz+1,sz-2,sz-2,3,v,'#dae9ff',1)});
   if(n)rr(n*sz,n*sz,W-2*n*sz,H-2*n*sz,2,null,'#fbc5d7',3);
   each(d.trail_items,function(item){var x=item.cell%cols*sz+sz/2,y=Math.floor(item.cell/cols)*sz+sz/2;circle(x,y,8,item.kind==='shield'?'#88f5fc':item.kind==='eraser'?'#d3a4ff':'#ffe591','#fff',1);text(item.kind==='shield'?'S':item.kind==='eraser'?'E':'H',x,y,10,'#203653')});
   each(ps,function(p){if(p.alive){var q=at(p);circle(q.x,q.y,12,p.color,'#fff',2);if(p.trail_shield)circle(q.x,q.y,18,null,'#99f9fd',3);name(p,q.x,q.y,27)}});
   badge(d.map==='warp'?'WARP CIRCUIT':d.map==='city'?'OBSTACLE CITY':'LIGHT TRAILS',127,24,186,'#c2f4ff');
 }
 function gems(){
   var palettes={ruins:['#baaa76','#6b654c'],ice:['#a1d9f2','#4d7599'],jungle:['#88be8b','#365b47'],bank:['#9c90bc','#584b81']},palette=palettes[d.map]||['#80aab3','#435b90'];bg(palette[0],palette[1]);
   if(d.bank_zone){var z=d.bank_zone;circle(z.x,z.y,z.r,'#303c6d','#ffe383',3);text('BANK',z.x,z.y,16,'#fff4be')}
   each(d.walls,function(b){rr(b.x,b.y,b.w,b.h,5,'#8cb6c1','#365673',2)});
   each(d.gems,function(g){star(g.x,g.y,g.value===7?15:11,g.value===7?'#ffc0e8':g.value===3?'#ffe177':'#a5fff0','#45677a')});
   each(ps,function(p){if(p.alive){var q=at(p);avatar(p);if(d.bank_mode)text('CARRY '+(p.gem_wallet||0),q.x,q.y+27,13,'#fff4c4');else if(p.gem_combo>1)text('×'+p.gem_combo,q.x,q.y+27,13,'#fff4c4')}});
   badge(d.bank_mode?'CRYSTAL BANK':'GEM DASH',126,24,165,'#d6fff4');badge('GOLD 3 · PINK 7',810,24,200,'#ffedb8');
 }
 
 ctx.save();
 if(mode==='prop')prop();else if(mode==='freeze')freeze();else if(mode==='delivery')delivery();else if(mode==='musical')musical();else if(mode==='memory')memory();else if(mode==='clash')clash();else if(mode==='trails')trails();else if(mode==='gems')gems();
 ctx.restore();
}
var api={draw:draw,hint:hint,actionLabel:actionLabel};
root.V7Party=api;if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:typeof global!=='undefined'?global:this);
