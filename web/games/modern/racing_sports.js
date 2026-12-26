/* Original vector arenas: NEON CIRCUIT, TURBO TAG and SOCCER SHUFFLE. */
(function(root){
'use strict';
const W=960,H=540,CX=480,CY=270,RX=351,RY=176,TAU=Math.PI*2;
const TEAM=['#54c9ff','#ff7788'];
const modeIds=['race','turbo','soccer'];
let staticLayer=null,staticKey='';
function draw(ctx,S,positions={},time=0){
 const d=S.data||{},mode=S.mode,players=S.players||[],me=players.find(p=>p.id===S.you),fx=root.PG_EFFECT_BUDGET!==false&&!root.PG_REDUCED_MOTION;
 if(root.PG_REDUCED_MOTION)time=0;
 function staticPaint(key,render){
   // Canvas backgrounds are static per map. Keep a single logical-size layer
   // to reduce gradients/paths per frame; server snapshots are never cached.
   if(!ctx.drawImage||(!root.OffscreenCanvas&&!root.document)){render();return}
   if(staticKey!==key||!staticLayer){
     const prev=ctx;
     try{
       const layer=root.OffscreenCanvas?new root.OffscreenCanvas(W,H):root.document.createElement('canvas');
       layer.width=W;layer.height=H;ctx=layer.getContext('2d');if(!ctx)throw Error('canvas');
       render();ctx=prev;staticLayer=layer;staticKey=key;
     }catch(e){ctx=prev;staticLayer=null;staticKey='';render();return}
   }
   ctx.drawImage(staticLayer,0,0,W,H)
 }
 function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
 function rr(x,y,w,h,r,c,s,n=1){ctx.beginPath();ctx.roundRect(x,y,w,h,r);if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=n;ctx.stroke()}}
 function dot(x,y,r,c,s,n=1){ctx.beginPath();ctx.arc(x,y,r,0,TAU);if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=n;ctx.stroke()}}
 function ell(x,y,rx,ry,c,s,n=1){ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,TAU);if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=n;ctx.stroke()}}
 function line(points,c,n=1,dashes=[]){ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]));ctx.strokeStyle=c;ctx.lineWidth=n;ctx.lineCap='round';ctx.lineJoin='round';ctx.setLineDash(dashes);ctx.stroke();ctx.setLineDash([])}
 function poly(points,c,s,n=1){ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();ctx.fillStyle=c;ctx.fill();if(s){ctx.strokeStyle=s;ctx.lineWidth=n;ctx.stroke()}}
 function label(t,x,y,size=16,c='#f4f8ff',align='center',weight=800){ctx.fillStyle=c;ctx.font=weight+' '+size+'px system-ui,sans-serif';ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillText(t,x,y)}
 function gradient(x,y,x2,y2,stops){let g=ctx.createLinearGradient(x,y,x2,y2);for(const [a,c] of stops)g.addColorStop(a,c);return g}
 function glow(x,y,r,c){if(!fx)return;let g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,c);g.addColorStop(1,'rgba(0,0,0,0)');dot(x,y,r,g)}
 function chip(text,x,y,w,color='#badcff'){rr(x-w/2,y-15,w,31,9,'#0c1425ed',color+'b0',1.8);label(text,x,y,16,color)}
 function boostStatus(me){return (me.boostCooldown||0)>.1?'BOOST '+Math.ceil(me.boostCooldown)+'s':'BOOST READY'}
 function meter(x,y,w,h,progress,color){rr(x,y,w,h,h/2,'#091526',null);rr(x,y,Math.max(h,Math.min(w,w*Math.max(0,progress))),h,h/2,color);rr(x,y,w,h,h/2,null,'#d9f1ff55',1)}
 function rechargePad(p,shared=false){
   const active=!shared||!p.wait,r=active?25:19,x=p.x,y=p.y,bob=active?1+Math.sin(time*6)*.08:1;
   ell(x,y+6,r+2,11,'#071a36c0');
   if(active){glow(x,y,50,'#6fffd65b');dot(x,y,r*bob,null,'#65f6df9a',4)}
   dot(x,y,r,active?'#254d60':'#22344d',active?'#92ffe9':'#658499',3);
   dot(x,y,r-6,active?'#6ef4d9':'#35495c',active?'#c6fff7':'#556f7f',2);
   const v=active?'#103452':'#7293a4';
   poly([[x-1,y-12],[x+10,y-12],[x+1,y-3],[x+8,y-3],[x-5,y+13],[x-2,y+2],[x-9,y+2]],v);
   if(shared&&!active){dot(x,y,r+5,null,'#263854',3);ctx.beginPath();ctx.arc(x,y,r+5,-Math.PI/2,-Math.PI/2+TAU*(1-p.wait/4));ctx.strokeStyle='#74e8d4';ctx.lineWidth=3;ctx.stroke();}
 }
 function feedback(p,x,y){if(!(p.feedbackTime>0)||!p.feedback)return;
   let alpha=Math.min(1,p.feedbackTime*3),dy=8*(1-alpha);
   ctx.save();ctx.globalAlpha=alpha;
   const col=p.feedback==='TAGGED!'?'#ff91a1':p.feedback==='SPARK CLAIMED!'?'#ffe19a':'#cafff0';
   const text=String(p.feedback),tx=Math.max(75,Math.min(885,x)),ty=Math.max(28,Math.min(504,y-dy));
   rr(tx-72,ty-12,144,24,8,'#102236e6',col+'95',1.2);
   label(text,tx,ty,14,col,'center',800);ctx.restore();
 }
 function confetti(target){
   if(!fx)return;
   let a=target===0?'#73dcff':'#ff8fba';
   for(let i=0;i<22;i++){
      let theta=i*2.399,rad=34+(1-Math.min(1,(d.pause||0)/1.3))*195+(i%7)*8;
      let x=CX+Math.cos(theta)*rad,y=270+Math.sin(theta)*rad*.45;
      if(x<15||x>945||y<58||y>523)continue;
      ctx.save();ctx.translate(x,y);ctx.rotate(theta+time*4);rect(-4,-2,8,4,i%3?'#fff0ad':a);ctx.restore();
   }
 }
 function checker(x,y,w,h,size=9){for(let j=0;j<h;j+=size)for(let i=0;i<w;i+=size)rect(x+i,y+j,Math.min(size,w-i),Math.min(size,h-j),((i/size+j/size)%2)?'#1e2436':'#edf3fd')}
 function get(p){const q=positions[p.id];return {x:q&&Number.isFinite(q.x)?q.x:p.x,y:q&&Number.isFinite(q.y)?q.y:p.y}}
 function name(p,x,y){
   let str=String(p.name||'Player').slice(0,16);
   ctx.font='700 13px system-ui,sans-serif';let w=Math.min(132,Math.max(50,ctx.measureText(str).width+16));
   let tx=Math.max(w/2+5,Math.min(W-w/2-5,x));let ty=Math.max(18,Math.min(H-16,y));
   rr(tx-w/2,ty-11,w,20,7,'#14223ce8',p.id===S.you?'#ffffff':'#c6d8f433',1);
   label(str,tx,ty,13,p.id===S.you?'#ffffff':'#d8e6f7','center',700);
 }
 function car(p,scale=1.12){
   let {x,y}=get(p),a=Number.isFinite(p.heading)?p.heading:0,own=p.id===S.you;
   let color=mode==='turbo'&&d.teamMode?TEAM[p.team]||p.color:p.color||'#58d6ff';
   ell(x+3,y+5,24*scale,14*scale,'#070b17a8');
   if(p.drifting||p.drafting)dot(x,y,29,null,p.drafting?'#b5ffdf':'#ffe48e',2);
   if(p.itemShield>0)dot(x,y,34*scale,null,'#91e9ff',3);
   if(p.slickTime>0)line([[x-28,y],[x-20,y-8],[x-12,y+4]],'#edb5ff',3);
   if(p.boostTime>0){
     glow(x-Math.cos(a)*26,y-Math.sin(a)*26,45,'#fa8b4e66');
     const ax=-Math.cos(a),ay=-Math.sin(a),f=.78+.22*Math.sin(time*23);line([[x+ax*18,y+ay*18],[x+ax*42*f,y+ay*42*f]],'#fff1acaa',7);
   }
   if(mode==='turbo'&&p.id===d.holder){glow(x,y,60,'#ffe69255');dot(x,y,32+Math.sin(time*6)*2,null,'#ffe486',3)}
   if(own){dot(x,y,31*scale,null,'#f7fffbd9',3);poly([[x,y-32*scale],[x-6,y-43*scale],[x+6,y-43*scale]],'#fff3a5','#263047',1.8)}
   // A compact meter under each car shows who is ready on the shared display.
   if(S.phase==='playing')meter(x-17,y+18,34,5,1-Math.min(1,(p.boostCooldown||0)/3.4),(p.boostCooldown||0)>.10?'#79c6f0':'#81f6d8');
   ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.scale(scale,scale);
   // the proportions are deliberately toy-like: wide wheels, glossy colorful shell, central glass canopy
   for(let u of [-17,15])for(let v of [-12,12])rr(u-5,v-4,10,8,3,'#070b15','#59647b',.8);
   rr(-25,-13,49,26,9,gradient(-25,-10,24,10,[[0,'#152438'],[.17,color],[.72,color],[1,'#dff9ff']]),'#10182b',2);
   rr(-8,-9,19,18,5,gradient(-8,-9,11,9,[[0,'#152739'],[1,'#537c9e']]),'#c7e8fa88',1.1);
   rr(13,-5,5,10,2,'#f0f8ff66');rr(-12,-5,4,10,2,'#d9f7ff99');
   line([[-2,-8],[-2,8]],'#d0e8ff55',1.2);
   rr(15,-10,7,5,2,'#eefaff');rr(15,5,7,5,2,'#eefaff');
   rr(-24,-10,6,5,1,'#ff566c');rr(-24,5,6,5,1,'#ff566c');
   line([[-11,-11],[12,-11]],'#ffffff80',1.5);
   line([[-11,11],[12,11]],'#20334c99',1.5);
   ctx.restore();
   if(mode==='turbo'&&p.id===d.holder){
      let y2=y-45+Math.sin(time*6)*4;
      glow(x,y2,29,'#ffed9b88');
      poly([[x,y2-12],[x+7,y2-2],[x+3,y2-2],[x+5,y2+10],[x-8,y2-2],[x-2,y2-2]],'#fff1a9','#e4a640',1.6);
   }
   name(p,x,y+33);
   feedback(p,x,y-(mode==='turbo'&&p.id===d.holder?66:34));
 }
 function cityBuilding(x,y,w,h,color,seed){
   rr(x+5,y+6,w,h,5,'#050a1aaf');
   rr(x,y,w,h,5,gradient(x,y,x+w,y+h,[[0,color],[1,'#10152a']]),'#324263',1.7);
   for(let j=8;j<h-4;j+=10)for(let i=8;i<w-6;i+=11){
     if((i*31+j*13+seed)%5===0)rect(x+i,y+j,5,4,'#27344e');
     else rect(x+i,y+j,5,4,(i*2+j+seed)%7<3?'#52bee68a':'#dcb8659e');
   }
   rr(x+4,y+3,w-8,2,1,'#c6daff3e');
 }
 function race(){
  const tr=d.track||{},rx=tr.rx||RX,ry=tr.ry||RY,inner=tr.inner||.72,outer=tr.outer||1.20,total=d.totalGates||(d.laps||3)*4,lapTarget=d.laps||me?.lapTarget||3,coast=d.map==='coast',night=d.map==='night',desert=d.map==='desert',snow=d.map==='snow',neon=d.map==='neon',city=d.map==='city';
  const trackPoint=(a,lane)=>{const f=lane*(1+(tr.shape||0)*Math.cos((tr.lobes||0)*a+(tr.phase||0)));return [CX+rx*f*Math.cos(a),CY+ry*f*Math.sin(a)]};
  function ring(lane,fill,stroke,n=1,dashes=[]){
    ctx.beginPath();
    if(!tr.shape)ctx.ellipse(CX,CY,rx*lane,ry*lane,0,0,TAU);
    else {for(let i=0;i<=100;i++){const q=trackPoint(TAU*i/100,lane);i?ctx.lineTo(...q):ctx.moveTo(...q)}ctx.closePath()}
    if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=n;ctx.setLineDash(dashes);ctx.stroke();ctx.setLineDash([])}
  }
  const sky=desert?[[0,'#c97b50'],[.6,'#f0d299'],[1,'#885d55']]:snow?[[0,'#b2d5e6'],[.55,'#8eacd5'],[1,'#5a7897']]:coast?[[0,'#79bad1'],[.55,'#f6c297'],[1,'#507d88']]:night?[[0,'#160e2d'],[.55,'#35204b'],[1,'#101827']]:neon?[[0,'#170728'],[.55,'#31244b'],[1,'#082d38']]:[[0,'#060b1b'],[.55,'#202343'],[1,'#171123']];
  staticPaint('race:'+d.map+':'+JSON.stringify(tr),()=>{
  rect(0,0,W,H,gradient(0,0,W,H,sky));
  // Distant block city corners and infield; colored roof windows and tiny boulevards.
  if(!coast&&!desert&&!snow){
    for(let i=0;i<14;i++){
      let left=i<7,x=(left?14:780)+(i%7%3)*54,y=(Math.floor((i%7)/3))*40+8;
      cityBuilding(x,y,38+(i%2)*7,28+(i%3)*7,i%3===1?'#283957':'#31304d',i);
      cityBuilding(x,H-y-32,44,27,'#273954',i+31);
    }
  }else if(desert||snow){
    const ground=snow?'#e3f3fa':'#e5b475',shade=snow?'#779cb6':'#a66b46';dot(860,64,38,snow?'#f1f8ff':'#ffd880');
    for(let i=0;i<18;i++){let x=(i*77+21)%W,y=i%2?38:486;poly([[x-30,y+12],[x-1,y-26],[x+30,y+12]],ground,shade,1.5)}
  }else{
    dot(865,64,48,'#fff0bc');
    for(let i=0;i<12;i++){let x=(i*97+12)%W,y=i%2?37:495;ell(x,y,33,14,'#73998a');line([[x,y],[x+2,y-27]],'#765f48',5);for(let j=0;j<5;j++)line([[x+2,y-27],[x+2+Math.cos(j+.3)*18,y-27+Math.sin(j+.3)*8]],'#39795b',7)}
  }
  for(let i=0;i<8;i++)line([[i*125,0],[i*125+25,90]],'#7483c02a');
  // Track ring matches server's ellipse, with glossy road, outer/infield rails and lane markings.
  ring(outer+.040,coast?'#976d64':desert?'#a16945':snow?'#e5eff7':'#151f39',coast?'#eedeb5':'#2a3b59',7);
  ring(outer,'#233047',coast?'#ffd3a1':night?'#df7fff':neon?'#e495ff':snow?'#e4f4ff':'#8e56e4',4);
  ring(outer-.025,gradient(300,80,660,440,coast?[[0,'#78858a'],[.55,'#475961'],[1,'#5e747c']]:snow?[[0,'#7993b0'],[.55,'#526a85'],[1,'#879aac']]:[[0,'#58637e'],[.55,'#303b50'],[1,'#495d78']]));
  for(let i=0;i<95;i++){
    let a=TAU*i/95,r=(inner+outer)/2+.08*Math.sin(i*117);
    let [x,y]=trackPoint(a,r);
    dot(x,y,.7,'#d4defa33');
  }
  let middle=(inner+outer)/2;
  ring(middle,null,'#e2eefcaa',3,[18,14]);
  ring(inner,coast?'#75b6a8':desert?'#d7a36d':snow?'#9bbbd4':'#0d142a',coast?'#ffddab':'#4ce1da',4);
  ring(inner-.04,gradient(320,150,620,360,coast?[[0,'#92c2ac'],[.5,'#699e9d'],[1,'#427c84']]:desert?[[0,'#d9ac7e'],[1,'#9b694d']]:snow?[[0,'#e5edf3'],[1,'#9db8ca']]:[[0,'#142039'],[.5,'#1b2035'],[1,'#102c37']]));
  // Red/white racing kerbs follow the same curved rails.
  for(let i=0;i<56;i++){
    const a=i*TAU/56,b=(i+1)*TAU/56,colour=i%2?'#fff2e4':'#ef6479';
    line([trackPoint(a,outer-.018),trackPoint(b,outer-.018)],colour,5);
    line([trackPoint(a,inner+.015),trackPoint(b,inner+.015)],colour,4)
  }
  // Compact vector grandstands; no image assets.
  for(let side of [64,476]){
    rr(370,side,220,22,5,'#152b45dd','#acc5dc99');
    for(let i=0;i<18;i++)rect(380+i*11,side+6,7,7,['#f8d7a0','#7ce4ff','#f193af'][i%3]);
  }
  });
  // Clean infield race HUD is easier to read than decorative clutter.
  rr(331,187,298,165,18,'#101d34ef','#77cee8b0',2);
  label(String(d.mapName||'Neon Circuit').toUpperCase(),480,208,21,'#b2f2ff');
  label(me?'LAST '+(me.lastLap||0).toFixed(1)+'s · BEST '+(me.bestLap||0).toFixed(1)+'s':'RACE FOR '+total+' CHECKPOINTS',480,230,13,'#a7c2d3');
  const leaders=[...players].sort((a,b)=>(b.score||0)-(a.score||0)).slice(0,3);
  for(let i=0;i<leaders.length;i++){
    let p=leaders[i],y=252+i*30;dot(349,y,6,p.color||'#72ddff');label(String(p.name||'Player').slice(0,11),362,y,13,'#eff8ff','left');
    meter(472,y-5,106,10,(p.score||0)/total,p.color||'#72ddff');label(Math.min(total,p.score||0)+'/'+total,616,y,12,'#d7f1ff','right');
  }
  // Arrows communicate the direction of the race without needing written instructions.
  for(let a of [-2.4,-.70,.70,2.40]){
    const q=outer-.09,[x,y]=trackPoint(a,q),ang=Math.atan2(ry*Math.cos(a),-rx*Math.sin(a));
    ctx.save();ctx.translate(x,y);ctx.rotate(ang);line([[-9,-7],[2,0],[-9,7]],'#e0f6ffbd',3);line([[2,-7],[13,0],[2,7]],'#e0f6ffbd',3);ctx.restore();
  }
  (d.boostPads||[]).forEach(p=>rechargePad(p));
  const gates=d.gates||[];
  gates.forEach((g,i)=>{
    let a=Number.isFinite(g.angle)?g.angle:[-Math.PI/2,0,Math.PI/2,Math.PI][i],r1=inner+.015,r2=outer-.02;
    let [x1,y1]=trackPoint(a,r1),[x2,y2]=trackPoint(a,r2);
    const target=me&&me.gate===i;
    line([[x1,y1],[x2,y2]],target?'#fff18f':'#65d6c99a',target?8:4,[9,5]);
    dot(g.x,g.y,target?13:10,target?'#fff2ab':'#0e1a2f',target?'#ffcd53':'#67d7d0',2);
    label(i+1,g.x,g.y,13,target?'#2c2740':'#c2f7f6');
    if(i===3)checker(Math.min(x1,x2)+2,265,Math.max(4,Math.abs(x2-x1)-4),9,9);
  });
  if(me){chip('LAP '+Math.min(lapTarget,(me.lap||0)+1)+' / '+lapTarget,104,24,178,'#ffe0a4');chip(boostStatus(me),480,24,202,(me.boostCooldown||0)>.1?'#9bd3ff':'#9bffe6');chip('NEXT GATE '+((me.gate||0)+1),855,24,184,'#98f9eb');}
  else chip(d.powerups===false?'CLASSIC BOOST ONLY':'CYAN PADS REFILL BOOST',480,24,260,'#9bffe6');
  (d.slicks||[]).forEach(s=>{if(s.time>0){ell(s.x,s.y,24,11,'#785abf99','#f4b9ff',2);label('SLICK',s.x,s.y,9,'#fff3ff')}});
  (d.items||[]).forEach(item=>{
    const col=item.kind==='shield'?'#90e9ff':item.kind==='nitro'?'#a7ffbf':'#f9bbff';
    rr(item.x-13,item.y-13,26,26,6,item.wait>0?'#293a4e99':col,item.wait>0?'#90a7bb': '#fffbe9',2);
    label(item.kind==='shield'?'S':item.kind==='nitro'?'N':'~',item.x,item.y,16,item.wait>0?'#b0c4d4':'#23384a')
  });
  // Small overview + concise drift indicator.
  rr(30,340,124,86,12,'#0e1729d8','#b7e9f2a0');
  let overview=[];for(let i=0;i<=44;i++){let [x,y]=trackPoint(TAU*i/44,1);overview.push([92+(x-CX)*.12,375+(y-CY)*.12])}
  line(overview,'#a9e7f4',6);
  players.forEach(p=>dot(92+(p.x-CX)*.12,375+(p.y-CY)*.12,3.5,p.color||'#fff'));
  label('CIRCUIT',92,413,11,'#b1d9f0');
  if(me){chip(me.drafting?'DRAFTING':('DRIFT '+Math.round((me.drift||0)*100)+'%'),480,369,160,'#ffe39d');meter(411,385,138,6,me.drift||0,'#ffe39d')}
  if(fx)players.forEach(p=>(p.trail||[]).forEach((q,i)=>{
    ctx.save();ctx.globalAlpha=.14+.05*i;ctx.translate(q[0],q[1]);ctx.rotate(q[2]||0);
    rect(-13,-11,14,3,'#121a29');rect(-13,8,14,3,'#121a29');ctx.restore();
  }));
  players.forEach(p=>car(p,1.12));
  if(me&&me.feedback==='FINAL LAP!'&&me.feedbackTime>0)chip('FINAL LAP · GO!',480,83,240,'#ffe19b');
 }
 function turbo(){
   staticPaint('turbo:'+d.map,()=>{
   rect(0,0,W,H,gradient(0,0,W,H,d.map==='ice'?[[0,'#5685ac'],[1,'#294969']]:d.map==='construction'?[[0,'#675044'],[1,'#3a4053']]:d.map==='cross'?[[0,'#33294c'],[1,'#1d334b']]:d.map==='open'?[[0,'#174b53'],[1,'#183752']]:[[0,'#18253f'],[1,'#261b43']]));
   for(let ix=0;ix<W;ix+=48)for(let iy=0;iy<H;iy+=48){
     rect(ix,iy,47,47,d.map==='ice'?(((ix+iy)/48)%2?'#466984':'#385876'):d.map==='construction'?(((ix+iy)/48)%2?'#514856':'#443e4d'):d.map==='cross'?(((ix+iy)/48)%2?'#2e2f4a':'#252c46'):d.map==='open'?(((ix+iy)/48)%2?'#1b3f4d':'#1b3547'):(((ix+iy)/48)%2?'#1a2640':'#18233a'));
     dot(ix+23,iy+23,1,'#91bcdd32');
   }
   rr(14,49,W-28,H-64,35,'#0d122477','#8174eb',4);
   rr(23,58,W-46,H-82,26,null,'#43d6de96',3);
   for(let x=49;x<W-30;x+=53){rr(x,59,23,4,2,'#bfc0ffb3');rr(x,H-29,23,4,2,'#bfc0ffb3')}
   glow(CX,CY,180,'#7869ee34');
   for(const r of [45,90,140,190])dot(CX,CY,r,null,'#9ca1f21b',2);
   dot(CX,CY,48,null,'#80f3e5a8',3);
   label(String(d.mapName||'Turbo Tag').toUpperCase(),CX,105,22,'#8fe5eeb6');
   (d.blocks||[]).forEach((b,i)=>{
    rr(b.x+5,b.y+7,b.w,b.h,15,'#030a1788');
    rr(b.x,b.y,b.w,b.h,12,gradient(b.x,b.y,b.x+b.w,b.y+b.h,[[0,'#7967ab'],[1,'#353b62']]),'#d6bfff',2);
    rr(b.x+8,b.y+8,b.w-16,b.h-16,8,'#28314e','#9a8ed3',2);
    for(let x=b.x+18;x<b.x+b.w-12;x+=19)line([[x,b.y+17],[x-6,b.y+b.h-17]],'#decaff66',3)
   });
   });
   if(d.bankSpark&&d.bankZone){
     const z=d.bankZone;dot(z.x,z.y,z.r,'#2b8e7566','#b5ffe0',3);label('SPARK BANK',z.x,z.y,15,'#d1ffde')
   }
   (d.chargePads||[]).forEach(p=>rechargePad(p,true));
   (d.portals||[]).forEach((g,i)=>{dot(g.x,g.y,27,'#3f1b74','#cf9bff',3);dot(g.x,g.y,17,null,'#aff9f5',4);line([[g.x-7,g.y+7],[g.x+7,g.y-7],[g.x+7,g.y+1]],'#fff',3);line([[g.x+7,g.y-7],[g.x-1,g.y-7]],'#fff',3);label('WARP',g.x,g.y+36,12,'#e9d5ff')});
   const holder=players.find(p=>p.id===d.holder),leader=[...players].sort((a,b)=>(b.score||0)-(a.score||0))[0];
   chip(holder?'⚡ '+String(holder.name).slice(0,18)+' HAS IT':'TURBO TAG',480,24,296,'#ffe59e');
   if(leader)chip(d.teamMode?'TEAM '+((d.teamTotal||[0,0])[0]/10).toFixed(0)+' : '+((d.teamTotal||[0,0])[1]/10).toFixed(0):'LEAD '+(leader.score/10).toFixed(1)+'s',108,24,180,'#c9b9ff');
   if(me)chip(boostStatus(me),852,24,186,(me.boostCooldown||0)>.1?'#9bd3ff':'#9bffe6');
   if(holder&&me&&holder.id!==me.id){const a=get(me),b=get(holder),ang=Math.atan2(b.y-a.y,b.x-a.x);ctx.save();ctx.translate(a.x,a.y);ctx.rotate(ang);poly([[45,0],[34,-8],[34,8]],'#ffdf8b');ctx.restore()}
   if(holder){
      const q=get(holder);dot(q.x,q.y,37,null,'#fff2a4',3);
      if(fx){poly([[q.x-12,q.y-25],[q.x+12,q.y-25],[q.x+4,52],[q.x-4,52]],'#ffeaa13b')}
      if(d.bankSpark)chip('CARRY '+(holder.sparkCarry||0).toFixed(1)+'s',480,48,158,'#b3ffe1');
   }
   players.forEach(p=>car(p,1.14));
 }
 function soccerPlayer(p){
   let {x,y}=get(p),a=Number.isFinite(p.heading)?p.heading:0,team=Number.isInteger(p.team)?p.team:0,color=TEAM[team]||p.color||TEAM[0];
   const moving=Math.hypot(p.vx||0,p.vy||0)>25;
   let stride=moving?Math.sin(time*17+(p.x||0))*.9:0;
   ell(x+3,y+6,19,13,'#09251f99');
   if(p.id===S.you){dot(x,y,27,null,'#fff4a3',3);poly([[x,y-31],[x-6,y-42],[x+6,y-42]],'#fff3a5','#355163',1.5)}
   if(p.goalieDive>0)ell(x,y,34,24,null,'#aeeaff',3);
   if(p.kickNear&&!(p.kickCooldown>.1)){meter(x-16,y+18,32,4,p.shotCharge||0,'#ffef95');dot(x,y,27+Math.sin(time*8)*1.8,null,'#aeffd996',2);}
   ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.scale(1.15,1.15);
   line([[-5,-8],[-11-stride*5,-9]],'#edecf4',5);line([[-5,8],[-11+stride*5,9]],'#edecf4',5);
   dot(-12-stride*5,-9,4,'#182438');dot(-12+stride*5,9,4,'#182438');
   rr(-9,-12,20,24,8,color,'#133447',2);
   rr(-7,-4,16,8,2,'#f8fcff55');
   dot(8,0,9,'#e8bc91','#8f644d',1.4);
   dot(11,-3,1.7,'#1e293d');dot(11,3,1.7,'#1e293d');
   if(p.kickCooldown>.47){line([[13,0],[28,0]],'#ffeeb8',6);line([[16,-5],[25,-10]],'#ffeeb899',2);line([[16,5],[25,10]],'#ffeeb899',2)}
   ctx.restore();
   name(p,x,y-29);
   feedback(p,x,y+30);
 }
 function soccer(){
   staticPaint('soccer:'+d.map+':'+d.goalMin+':'+d.goalMax,()=>{
   rect(0,0,W,H,'#163248');
   // stadium seats surround a striped, bounded miniature pitch.
   rect(0,49,W,H-48,'#101f31');
   for(let x=0;x<W;x+=18){rect(x,52,15,9,x%54===0?'#e3c17a':'#5a88a4');rect(x,H-11,15,8,x%36===0?'#f3d2a9':'#6b86a1')}
   let street=d.map==='street',wide=d.map==='wide',ice=d.map==='ice',field=gradient(24,74,W-24,H-24,ice?[[0,'#b1d4e6'],[.62,'#6999bb'],[1,'#456f96']]:street?[[0,'#566981'],[.62,'#3e536b'],[1,'#243b52']]:wide?[[0,'#50a96b'],[.62,'#3c985e'],[1,'#23734f']]:[[0,'#278652'],[.62,'#247449'],[1,'#155d41']]);
   rr(17,63,W-34,H-80,16,field,'#6bc09b',3);
   for(let x=19;x<W-24;x+=104)rect(x,67,51,H-88,'#e3ffdc0c');
   ctx.strokeStyle='#e0f8dfc9';ctx.lineWidth=3;ctx.strokeRect(28,79,W-56,H-106);
   line([[480,79],[480,H-27]],'#e1f8e0ca',3);
   dot(480,270,67,null,'#e1f8dfac',3);dot(480,270,4,'#e1f8dfb0');
   for(let i=0;i<85;i++){
     let x=30+(i*139)%900,y=84+(i*107)%415;
     line([[x,y],[x+1,y-3]],'#ebffe522',1);
   }
   // Goal areas use accurate server boundaries; net grid and white posts.
   const gmin=d.goalMin||198,gmax=d.goalMax||342;
   for(let side of [0,1]){
     let x=side?W-54:12,inside=side?W-28:28;
     ctx.strokeStyle='#e1f7dfac';ctx.lineWidth=3;ctx.strokeRect(side?W-156:28,gmin-38,128,gmax-gmin+76);
     ctx.strokeRect(side?W-81:28,gmin,53,gmax-gmin);
     rr(x,gmin,42,gmax-gmin,8,'#d7f2eb29',TEAM[side],3);
     for(let gy=gmin+4;gy<gmax;gy+=12)line([[x+4,gy],[x+37,gy]],'#e5f1f351',1);
     for(let gx=x+4;gx<x+40;gx+=9)line([[gx,gmin+5],[gx,gmax-4]],'#e5f1f351',1);
     dot(inside,gmin,5,'#ffffff');dot(inside,gmax,5,'#ffffff');
   }
   });
   if(d.pause>0&&d.lastTeam>=0){
     const gx=d.lastTeam===0?W-42:42,gy=(d.goalMin+d.goalMax)/2||270;
     const spread=fx?(1-Math.min(1,d.pause/1.3))*27:0;
     ell(gx,gy,21+spread,55+spread,null,d.lastTeam===0?'#a8f0ff':'#ffd0db',4)
   }
   rr(306,7,348,40,11,'#10182bee','#809fbd',2);
   label('BLUE',359,27,17,TEAM[0]);label(d.goals?.[0]||0,428,27,28,TEAM[0]);
   label('–',480,27,23,'#a7b8c9');label(d.goals?.[1]||0,532,27,28,TEAM[1]);label('PINK',601,27,17,TEAM[1]);
   chip(d.goldenGoal?'GOLDEN GOAL':'FIRST TO '+(d.goalLimit||me?.goalLimit||5),111,26,190,'#e9f7db');
   if(me)chip(me.kickCooldown>.10?'KICK '+me.kickCooldown.toFixed(1)+'s':me.kickNear?(me.powerups&&(me.kicks%3===2||me.shotCharge>=.85)?'POWER KICK!':'KICK NOW!'):'GET TO THE BALL',849,26,190,me.kickNear?'#b9ffe3':'#dbe8ed');
   players.forEach(soccerPlayer);
   const b=d.ball;
   if(b){const x=b.x,y=b.y,speed=Math.hypot(b.vx||0,b.vy||0);
      if(fx&&speed>180){let ux=(b.vx||0)/speed,uy=(b.vy||0)/speed;for(let i=3;i>0;i--){let l=i*13;dot(x-ux*l,y-uy*l,12-i*2,b.flash>0?'#fff5b08a':'#d0f4ef55')}}
      if(b.flash>0)glow(x,y,39,'#fff1a980');
      ell(x+3,y+6,17,10,'#173342aa');dot(x,y,14,null,'#f9ffe4aa',2);dot(x,y,12,'#f5f7f4','#203e46',2);
      let a=fx?time*1.4+Math.hypot(b.vx||0,b.vy||0)*.005:0;
      for(let i=0;i<5;i++){let q=a+i*TAU/5;dot(x+7*Math.cos(q),y+7*Math.sin(q),2.6,'#334f5a')}dot(x,y,3.6,'#2a4653')}
   if(d.pause>0){let txt=d.lastTeam===0?'BLUE GOAL!':d.lastTeam===1?'PINK GOAL!':'KICK OFF!';
     if(d.lastTeam>=0)confetti(d.lastTeam);
     rr(315,249,330,62,18,'#182638f3','#eff8f5',2);label(txt,480,280,32,d.lastTeam>=0?TEAM[d.lastTeam]:'#e8f8f0');}
 }
 ctx.save();ctx.clearRect(0,0,W,H);
 if(mode==='race')race();else if(mode==='turbo')turbo();else if(mode==='soccer')soccer();
 ctx.restore();
}
function hint(S){
 const me=(S.players||[]).find(p=>p.id===S.you),d=S.data||{};
 if(S.phase==='results')return S.message||'Round finished!';
 const fx=me?.feedbackTime>.1&&me.feedback?' · '+me.feedback:'';
 if(S.mode==='race'){let target=d.laps||me?.lapTarget||3;return me?'Gate '+((me.gate||0)+1)+' · Lap '+Math.min(target,(me.lap||0)+1)+'/'+target+' · '+(me.drafting?'Slipstream · ':'')+'Drift '+Math.round((me.drift||0)*100)+'%'+(me.powerups===false?'':' · Cyan pads refill boost')+fx:'Race through numbered gates · '+target+' laps'}
 if(S.mode==='turbo')return me?(d.holder===me.id?'YOU HAVE THE SPARK!':'Catch the glowing car!')+(d.bankSpark?' · Bank '+((me.score||0)/10).toFixed(1)+'s · Carry '+(me.sparkCarry||0).toFixed(1)+'s':' · Held '+((me.score||0)/10).toFixed(1)+'s')+(d.targetScore?' · Target '+d.targetScore+'s':'')+fx:(d.bankSpark?'Bring the spark to the bank':'Longest spark holder wins')+(d.powerups===false?'':' · Recharge at cyan pads');
 if(S.mode==='soccer'){
   let limit=d.goalLimit||me?.goalLimit||5;
   if(d.pause>0)return d.lastTeam>=0?(d.lastTeam===0?'BLUE':'PINK')+' GOAL!':'Kickoff!';
   if(d.goldenGoal)return 'GOLDEN GOAL! Next score wins!'+fx;
   return me?(me.team===0?'Blue':'Pink')+' team · '+(me.kickNear?'TAP KICK!':'Move to ball · Defend + tap to dive')+' · First to '+limit+fx:d.goldenGoal?'Golden goal: next score wins!':'Blue vs Pink · First to '+limit+' goals';
 }
 return '';
}
function actionLabel(S){
 const p=(S.players||[]).find(x=>x.id===S.you);
 if(S.mode==='soccer')return p?.kickCooldown>.1?'KICK '+p.kickCooldown.toFixed(1)+'s':p?.powerups&&(p.kicks%3===2||p.shotCharge>=.85)?'POWER KICK':'KICK';
 return p?.boostCooldown>.1?'BOOST '+Math.ceil(p.boostCooldown)+'s':'BOOST';
}
root.ExtraDrive={draw,hint,actionLabel,modeIds};
if(typeof module!=='undefined'&&module.exports)module.exports=root.ExtraDrive;
})(typeof globalThis==='undefined'?this:globalThis);
