/* Original 2D cartoon platformer artwork for Bomb Tag and Stickman Party. */
(function(root){
'use strict';
const W=960,H=540,PI=Math.PI,TAU=2*PI;let stageCache=null,stageKey="";
function draw(ctx,S,positions={},t=0){
 const d=S.data||{},theme=d?.map||'classic',race=S.mode==='party',ps=S.players||[],low=root.PG_EFFECT_BUDGET===false||root.PG_REDUCED_MOTION===true,accent=race?'#adf4bb':'#c6e9ff';
 const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
 function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
 function rr(x,y,w,h,r,c,stroke,n=1){ctx.beginPath();ctx.roundRect(x,y,w,h,Math.max(0,Math.min(r,w/2,h/2)));if(c){ctx.fillStyle=c;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=n;ctx.stroke()}}
 function ell(x,y,rx,ry,c,s,n=1){ctx.beginPath();ctx.ellipse(x,y,Math.max(.1,rx),Math.max(.1,ry),0,0,TAU);if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=n;ctx.stroke()}}
 function c(x,y,r,col,s,n=1){ell(x,y,r,r,col,s,n)}
 function poly(a,col,s,n=1){ctx.beginPath();a.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();if(col){ctx.fillStyle=col;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=n;ctx.stroke()}}
 function line(a,col,w=2){ctx.beginPath();a.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.lineJoin='round';ctx.lineCap='round';ctx.strokeStyle=col;ctx.lineWidth=w;ctx.stroke()}
 function gradient(x1,y1,x2,y2,stops){const g=ctx.createLinearGradient(x1,y1,x2,y2);for(const [p,v]of stops)g.addColorStop(p,v);return g}
 function glow(x,y,r,col){const g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,'#00000000');c(x,y,r,g)}
 function label(v,x,y,size=15,col='#fff',align='center',weight='bold'){ctx.font=weight+' '+Math.max(7,Math.round(size))+'px system-ui,sans-serif';ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillStyle=col;ctx.fillText(String(v),x,y)}
 function star(x,y,r,col,rot=0){const pts=[];for(let i=0;i<10;i++){const a=i*PI/5-PI/2+rot,k=i%2?r*.44:r;pts.push([x+Math.cos(a)*k,y+Math.sin(a)*k])}poly(pts,col)}
 function pill(x,y,w,h,text,color='#e4f7ff'){rr(x,y,w,h,10,'#17223ee9','#7ca2d36a',1.5);label(text,x+w/2,y+h/2,14,color)}
 function sky(){
   const palettes={garden:['#173c3f','#507d62','#b4d590'],moon:['#241735','#60518f','#c8acd8'],neon:['#171b38','#354276','#db65aa'],ice:['#315575','#80b3cb','#d9f4ec'],cloud:['#416fa6','#a0d2e5','#d9f6ef'],candy:['#593e7d','#c77fba','#ffd3b8'],classic:['#18213d','#34527f','#67c4b5']};
   const colors=race?(theme==='lava'?['#512e56','#ab5951','#efbe78']:theme==='candy'?['#8065ad','#d798cc','#ffe2ba']:['#315582','#6eb6bf','#b2e5ad']):palettes[theme]||palettes.classic;
   rect(0,0,W,H,gradient(0,0,0,H,[[0,colors[0]],[.53,colors[1]],[1,colors[2]]]));

   // Far mountains, soft mist and color beams. All shapes are original.
   const moonX=race?817:764,moonY=race?86:91;glow(moonX,moonY,170,race?'#fff5bf65':'#c2ddff50');c(moonX,moonY,race?38:32,race?'#ffe7a5':'#d8e6f6');
   if(!race){c(moonX+11,moonY-7,30,'#293a60');for(let i=0;i<36;i++){let x=(i*179+37)%960,y=25+(i*83)%240;star(x,y,1.6+(i%4)*.4,'#c5e7f099',i)}}
   const ridges=race?['#4d7998','#396b89','#327777']:({garden:['#285748','#3e795c','#59906d'],moon:['#392f5e','#514779','#765e8b'],neon:['#222e55','#41366a','#6d4c88'],ice:['#4d799a','#6098b0','#8cc4ce'],cloud:['#739fca','#92bcd6','#b3dce4'],candy:['#895d9b','#b075a2','#d7a4b7']})[theme]||['#263e64','#2f5076','#376a82'];
   for(let k=0;k<3;k++){const pts=[[0,H]];for(let i=0;i<=10;i++){let y=310+k*57+Math.sin(i*1.55+k)*38+(i%3)*18;pts.push([i*110-50,y])}pts.push([W,H]);poly(pts,ridges[k])}
   for(let i=0;i<8;i++){const x=(i*151+Math.sin(t*.15+i)*16)%W,y=142+i%3*108;ell(x,y,80,7,race?'#e8faff27':'#b3ecea17')}
   if(!race){
     for(let i=0;i<5;i++){const x=70+i*220;poly([[x-45,0],[x+12,0],[x+110,540],[x+40,540]],'#c2eeff09')}
     // Silhouettes of ruined arcade pillars and tiny floating lanterns.
     for(let i=0;i<9;i++){let x=(i*119+12)%W,h=65+(i*29)%100;rr(x,485-h,26,h,4,'#29465d80');rr(x-4,485-h-8,34,9,4,'#42678180');}
   }else{
     for(let i=0;i<7;i++){let x=(i*151+45)%W;poly([[x-17,465],[x,420],[x+15,465]],'#2d6e67');rect(x-3,465,6,22,'#365a54')}
   }
   if(theme==='neon'){for(let i=0;i<11;i++){let x=i*96,h=60+(i*73)%150;rect(x,470-h,61,h,'#202747bb');for(let y=480-h;y<465;y+=19)rect(x+9,y,3,8,'#88f2f055')}}
   else if(theme==='ice'){for(let i=0;i<8;i++){let x=60+i*123;poly([[x-22,493],[x,385-i%3*22],[x+28,493]],'#d5fbf073','#73c9d277',1)}}
   else if(theme==='cloud'){for(let i=0;i<8;i++){let x=25+i*139,y=90+(i*73)%270;ell(x,y,47,18,'#f5ffff75');ell(x+18,y-10,30,18,'#f3ffff83')}}
   else if(theme==='candy'){for(let i=0;i<8;i++){let x=45+i*130;line([[x,490],[x,370+(i%3)*22]],'#f7dec680',6);c(x,370+(i%3)*22,17,i%2?'#f0d0ef88':'#fff3b788')}}
   else if(theme==='garden'){for(let i=0;i<9;i++){let x=i*114+16;line([[x,490],[x,390]],'#735b5490',5);ell(x,393,32,37,'#55966b88')}}
   for(let i=0;i<32;i++){let x=(i*103+Math.sin(t*.7+i)*5)%960,y=80+(i*77)%394;c(x,y,1.3+i%2*.6,'#f1ffe955')}
 }
 function ledge(b){
   const isGround=b.kind==='ground',lift=b.kind==='lift',bonus=b.kind==='bonus',tone=({lava:'#9b6552',sky:'#4f716c',garden:'#647e58',moon:'#6d638d',neon:'#485b9b',ice:'#81b3c7',cloud:'#669fbb',candy:'#cc84a5'})[theme]||'#4a597d',h=isGround?H-b.y+18:18;
   rr(b.x+2,b.y+7,b.w,h,7,'#15253c99');rr(b.x,b.y,b.w,h,7,gradient(b.x,b.y,b.x,b.y+h,[[0,lift?'#6c6796':race&&(theme==='sky'||theme==='classic')?'#4f716c':tone],[1,'#1d3049']]),'#17283d',2);
   if(isGround){for(let y=b.y+15;y<H;y+=22)for(let x=b.x+8;x<b.x+b.w-12;x+=50)rr(x+(y%2?6:0),y,32,8,2,'#6c8c9e36')}
   else{for(let x=b.x+8;x<b.x+b.w-16;x+=39)rr(x,b.y+8,25,6,2,'#9cc7da37')}
   rr(b.x+2,b.y+1,b.w-4,5,2,lift?'#fdcf82':bonus?'#f4cd8a':race?'#a8eeb2':'#9fe0dd');
   if(lift){for(let x=b.x+14;x<b.x+b.w-10;x+=21)poly([[x,b.y+5],[x+7,b.y+9],[x,b.y+13]],'#ffe9b4bb');line([[b.x+12,b.y+23],[b.x+b.w-12,b.y+23]],'#ffd5965e',2)}
   else if(!isGround){c(b.x+11,b.y+11,2,'#c4dbeb');c(b.x+b.w-11,b.y+11,2,'#c4dbeb')}
   if(race&&b.cp){const x=b.x+12,y=b.y;line([[x,y],[x,y-28]],'#fff3c7',3);poly([[x+1,y-27],[x+24,y-22],[x+1,y-16]],'#f5be6c')}
 }
 function avatar(p){
   const g=positions[p.id]||p,x=g.x,y=g.y,color=p.color||'#91e4f1',own=p.id===S.you;
   if(!p.alive){
     // Non-interactive spectator sprite, never a target or an extra player.
     if(!race&&S.phase==='playing'){ctx.save();ctx.globalAlpha=.34;let yy=y-15+Math.sin(t*2+x)*3;ell(x,yy,17,20,'#d8edff','#3b6280',1.5);c(x-5,yy-3,2,'#31516d');c(x+5,yy-3,2,'#31516d');poly([[x-17,yy+8],[x-9,yy+22],[x,yy+14],[x+9,yy+22],[x+17,yy+8]],'#d8edff');label('OUT',x,yy-28,10,'#f6fbff');ctx.restore()}
     return;
   }
   const speed=Math.abs(p.vx||g.speed||0),air=!p.grounded,face=p.facing||1,bob=air||low?0:Math.sin(t*14+p.id.charCodeAt(0))*Math.min(2,speed*.015),step=low?0:Math.sin(t*17+p.id.charCodeAt(0))*Math.min(4,speed*.026);
   if(p.grounded)ell(x,y+17,20,5,'#131d3b88');
   if(p.dash>0&&!low){for(let j=1;j<5;j++){c(x-face*9*j,y+3*Math.sin(j),12-j*2.2,color+'4a');line([[x-face*12*j,y-10],[x-face*(12*j+15),y-10]],'#d6f5ff88',2)}}
   if(own){ell(x,y,28,30,null,'#e6ffef88',2);ell(x,y+17,20,6,null,'#e4fffbba',2)}
   if(p.speed_boost>0){c(x,y,24,null,'#99fdb8',2);for(let j=1;j<3;j++)c(x-(p.facing||1)*j*11,y,6-j,'#b1ffca88')}
   if(p.shield>0){glow(x,y,42,'#adffd34a');ell(x,y,29,31,null,'#b8ffd7',3);poly([[x+19,y-25],[x+28,y-25],[x+27,y-16],[x+24,y-10],[x+20,y-16]],'#a8ffcf','#457c71')}
   if(p.frozen>0){glow(x,y,45,'#bff5ff55');rr(x-24,y-25,48,52,10,'#bcefff40','#c2f8ff',2);for(let i=0;i<3;i++)line([[x-13+i*9,y-22],[x-19+i*9,y-8]],'#eaffffbb',2)}
   if(!race&&d.holder===p.id){if(!low)glow(x,y,53,'#fd6f7440');c(x,y,31+(low?0:Math.sin(t*8)*2),null,'#ff9c92',3.5)}
   ctx.save();ctx.translate(x,y+bob);ctx.scale(face*1.12,1.12);
   // Rounded expressive mascot: bright outline, big eyes, small bouncing feet.
   rr(-15,10+step,12,10,4,'#43344f','#211d32',1.5);rr(3,10-step,13,10,4,'#43344f','#211d32',1.5);
   line([[-13,1],[-21,-1+step*.7]],color,6);line([[13,2],[21,-2-step*.7]],color,6);
   ell(-21,-1+step*.7,4,4,'#f6edf6','#4c3f62',1);ell(21,-2-step*.7,4,4,'#f6edf6','#4c3f62',1);
   ell(0,-3,19,19,color,'#14233d',3);ell(1,-3,16,17,gradient(-15,-17,14,17,[[0,color],[.42,'#38436c'],[1,'#1c2848']]),'#131f34',1.7);
   const av=p.avatar||'robot';
   if(['cat','fox','tiger','rabbit'].includes(av)){poly([[-16,-14],[-11,-32],[-3,-17]],color,'#162641',2);poly([[7,-17],[15,-30],[17,-12]],color,'#162641',2)}
   else if(av==='alien'){line([[0,-18],[0,-26]],color,3);c(0,-28,4,'#eefdb8',color,1)}
   else if(av==='panda'||av==='bear'||av==='dog'){c(-13,-18,6,color,'#172641',2);c(13,-18,6,color,'#172641',2)}
   else{rr(-11,-24,22,6,3,color,'#182941',1.5);c(1,-23,2.4,'#e6fdff')}
   // Eyes and cheeks.
   ell(-6,-6,7,8.5,'#fff8e8','#21304e',1);ell(8,-6,7,8.5,'#fff8e8','#21304e',1);
   c(-3,-6,3.1,'#1f2941');c(11,-6,3.1,'#1f2941');c(-2.1,-7.1,1.1,'#fff');c(12,-7.1,1.1,'#fff');
   rr(-13,2,7,3,1.5,'#fb8eb56a');rr(12,2,6,3,1.5,'#fb8eb56a');line([[0,5],[3,7],[6,4]],'#f9d8db',1.7);
   ctx.restore();
   // The glowing fictional timer token sits above the tagged mascot.
   const marked=!race&&d.holder===p.id&&S.phase==='playing';
   if(marked){let sec=d.boom||0,urgent=sec<12,yy=y-48+(low?0:Math.sin(t*(urgent?11:6))*3);if(!low)glow(x,yy,urgent?39:30,urgent?'#ff839766':'#ffb25266');c(x,yy,urgent?16:13,'#28233c',urgent?'#ff839a':'#ffce7a',2);star(x,yy,urgent?13:10,urgent?'#ff9ca8':'#ffe7a0',t);c(x,yy,urgent?10:8,'#55384b');label(Math.ceil(sec),x,yy,urgent?14:11,'#fff9d4');ctx.beginPath();ctx.arc(x,yy,20,-PI/2,-PI/2+TAU*clamp(sec/(d.countdown||60),0,1));ctx.lineWidth=3;ctx.strokeStyle='#ffd891';ctx.stroke()}
   const nm=String(p.name).slice(0,16);ctx.font='bold 14px system-ui';let w=clamp(ctx.measureText(nm).width+18,42,140),cx=clamp(x,w/2+3,W-w/2-3),ny=Math.max(14,y-(marked?76:44));
   rr(cx-w/2,ny-9,w,18,6,'#122139e8',own?'#e2fff1':color+'66',own?1.5:1);label(nm,cx,ny,12,own?'#e4ffbf':'#fff6ea');
 }
 function particles(){
   for(const e of d.events||[]){
     let age=clamp(e.age||0,0,.9),alpha=1-age/.9,col=e.color||'#ffe3ad';
     ctx.save();ctx.globalAlpha=alpha;
     if(['swap','out','finish','checkpoint','shield','freeze','wall','portal'].includes(e.kind)){
       const n=low?0:e.kind==='out'?14:8;
       c(e.x,e.y,10+age*75,null,col,Math.max(1,4*(1-age)));
       for(let i=0;i<n;i++){let a=i*TAU/n+age*.4,rad=9+age*(55+(i%3)*19);star(e.x+Math.cos(a)*rad,e.y+Math.sin(a)*rad+age*age*28,Math.max(2,7*(1-age)),i%2?col:'#ffe8a6',a)}
       if(e.kind!=='checkpoint')label(({swap:'TAGGED!',finish:'FINISH!',out:'OUT!',shield:'SHIELD!',freeze:'FROST!',wall:'BOUNCE!',portal:'WARP!'})[e.kind],e.x,e.y-age*55-23,Math.max(13,23-age*6),'#fff5bb');
     }else{
       for(let i=0;i<(low?0:5);i++){let a=PI+i*PI/4,r=7+age*24;ell(e.x+Math.cos(a)*r,e.y+Math.sin(a)*r*.5,5*(1-age)+1,2.5,col+'99')}
     }
     ctx.restore();
   }
 }
 ctx.clearRect(0,0,W,H);
 // Cache static scenery and stationary ledges; only moving platforms, pickups
 // and characters are redrawn. Native test/older-browser fallback is immediate.
 const staticPlatforms=(d.platforms||[]).filter(b=>b.kind!=='lift');
 let cached=false;
 if(typeof document!=='undefined'&&typeof document.createElement==='function'&&ctx.canvas){
   const key=[race,theme,ctx.canvas.width,staticPlatforms.map(b=>[b.x,b.y,b.w,b.kind].join(',')).join(';')].join('|');
   try{
     if(!stageCache||stageKey!==key){const can=document.createElement('canvas'),w=Math.max(1,Math.min(960,ctx.canvas.width||960));can.width=w;can.height=Math.round(w*H/W);const old=ctx,oldT=t;let c2=can.getContext('2d');c2.scale(w/W,w/W);ctx=c2;t=0;try{sky();for(const b of staticPlatforms)ledge(b)}finally{ctx=old;t=oldT}stageCache=can;stageKey=key}
     ctx.drawImage(stageCache,0,0,W,H);cached=true
   }catch(e){stageCache=null;stageKey=''}
 }
 if(!cached){sky();for(const b of staticPlatforms)ledge(b)}
 for(const b of (d.platforms||[]).filter(b=>b.kind==='lift')){
   if(b.axis==='y'){for(let yy=b.base_y-b.amp;yy<=b.base_y+b.amp;yy+=12)line([[b.x+b.w/2,yy],[b.x+b.w/2,yy+5]],'#b4e0ee77',2)}
   ledge(b);
   if(b.axis==='y'){line([[b.x+13,b.y+10],[b.x+17,b.y+5],[b.x+21,b.y+10]],'#fff3ca',2);line([[b.x+b.w-21,b.y+8],[b.x+b.w-17,b.y+13],[b.x+b.w-13,b.y+8]],'#fff3ca',2)}
 }
 for(const pad of d.pads||[]){rr(pad.x-29,pad.y-6,58,8,4,pad.kind==='spring'?'#f7df75':'#84f4f1','#183d56');for(let j=0;j<3;j++)line([[pad.x-18+j*18,pad.y-4],[pad.x-13+j*18,pad.y-10],[pad.x-8+j*18,pad.y-4]],'#fff6d6',2)}
 for(const q of d.portals||[]){ell(q.x,q.y-7,23,31,'#191e37','#d4a5ff',3);ell(q.x,q.y-7,14,23,null,'#9bdffd',2);label('↔',q.x,q.y-7,15,'#ffdaed')}
 for(const q of d.pickups||[]){
   let yy=q.y+(low?0:Math.sin(t*4+q.x)*3),col=({speed:'#99f5a4',dash:'#80e4ff',spring:'#ffcf75',shield:'#b8ffd2',freeze:'#d4f9ff'})[q.kind]||'#ffcf75';
   c(q.x,yy,15,'#203b57',col,2);glow(q.x,yy,24,col+'30');
   if(q.kind==='shield'){poly([[q.x-8,yy-8],[q.x+8,yy-8],[q.x+7,yy+3],[q.x,yy+9],[q.x-7,yy+3]],col,'#31576b',1.2)}
   else if(q.kind==='freeze'){for(let i=0;i<3;i++){let a=i*PI/3;line([[q.x+Math.cos(a)*9,yy+Math.sin(a)*9],[q.x-Math.cos(a)*9,yy-Math.sin(a)*9]],col,2.5)}c(q.x,yy,2,'#fff')}
   else{star(q.x,yy,9,col,t);label(({speed:'S',dash:'D',spring:'J'})[q.kind]||'+',q.x,yy,11,'#18253a')}
 }

 if(race&&d.finish_line){let x=d.finish_line;line([[x,319],[x,249]],'#fff4d6',5);poly([[x,250],[x+54,264],[x,279]],'#fbf1da');for(let i=0;i<4;i++)for(let j=0;j<2;j++)rect(x+3+i*11,253+j*9,11,9,(i+j)%2?'#263b55':'#fff5dd');pill(x-10,224,80,24,'FINISH','#ffe9a4')}
 for(const p of [...ps].sort((a,b)=>a.y-b.y))avatar(p);particles();
 // Readable HUD integrated into the scene.
 if(!race){
   const sec=Math.max(0,d.boom||0),total=d.countdown||60,f=clamp(sec/total,0,1);
   rr(18,16,263,42,13,'#12213ce9','#9ad1ed77',1.5);c(42,37,14,'#372a45','#ffc77d',2);star(49,25,5,'#ffdf88',t);
   rr(64,27,168,13,6,'#263c58');rr(65,28,166*f,11,5,gradient(65,29,231,29,[[0,sec<10?'#ff7185':'#ffc477'],[1,'#ffecae']]));
   label(Math.ceil(sec)+'s',246,37,sec<12?23:18,sec<12?'#ff9d9d':'#fff2c7');
   if(sec<12&&S.phase==='playing'){const pulse=low ? .68 : .35+.3*Math.abs(Math.sin(t*8));rr(18,16,263,42,13,null,'rgba(255,120,148,'+pulse+')',3);pill(30,62,160,23,'PASS IT!', '#ffb8c0')}
   pill(W-173,17,155,36,'ALIVE '+ps.filter(p=>p.alive).length+'/'+ps.length,'#d8ffe7');
   label((d.map_title||'BOMB TAG').toUpperCase()+'  ·  ROUND '+(d.round||1),480,30,21,'#e5f7fe');
   if(d.last_event&&S.phase==='playing')label(d.last_event,480,57,14,'#ffe1a0');
 }else{
   pill(16,17,165,36,'STAGE 1 / SPRINT','#d8ffb3');label((theme==='lava'?'EMBER':theme==='candy'?'CANDY':'SKY')+' PLATFORM SPRINT',480,32,23,'#fff9d7');pill(W-185,17,169,36,ps.filter(p=>p.finished).length+'/'+ps.length+' FINISHED','#e3ffbb');
   const me=ps.find(p=>p.id===S.you);if(me)pill(18,58,155,25,'CHECKPOINT '+(me.checkpoint||0)+'/3','#fff1bb');
   if(d.stage_intro>0){rr(310,76,340,48,12,'#14233be8','#b6ebcc',1.5);label(d.stage_title||'Platform Sprint',480,91,21,'#f9ecb9');label(d.stage_rule||'Reach the flags!',480,111,13,'#d8f3ff')}
 }
 if(S.phase==='results'){rect(0,0,W,H,'#111c34b8');rr(225,150,510,216,23,'#263854','#b5f0c2',2);label('ROUND COMPLETE',480,201,22,'#b8ffbd');label(S.message||'Well played!',480,257,29,'#fff2b8');label('Choose the next game below.',480,318,17,'#cbe2ff','center','normal')}
}
const api={draw};root.PlatformArt=api;if(typeof module!=='undefined')module.exports=api;
})(typeof globalThis==='undefined'?this:globalThis);
