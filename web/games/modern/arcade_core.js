/* PartyGrid Arcade: vector artwork and animated characters. No external assets. */
(function(root){
'use strict';
const W=960,H=540, tau=Math.PI*2;
function draw(ctx,S,positions={},time=0,localLines=[]){
  const d=S.data||{},m=S.mode,low=root.PG_EFFECT_BUDGET===false||root.PG_REDUCED_MOTION===true,contrast=typeof document!=='undefined'&&document.body?.classList?.contains?.('high-contrast'),palette={tag:['#1f3757','#101728','#65d0f6'],color:['#252d49','#131a2f','#b2a1ff'],kitchen:['#e5dac5','#726853','#ffa76b'],golf:['#276d50','#144936','#f2d68d'],party:['#2f395e','#171c35','#a590ff'],mystery:['#513b49','#251e2e','#e0bd75'],draw:['#faf0dc','#c7b99e','#f7bb6a'],gravity:['#243c54','#111e2c','#68e6ec']}[m]||['#222d42','#152131','#86e8f5'];
  function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
  function rr(x,y,w,h,r,c,stroke,line=1){ctx.beginPath();ctx.roundRect(x,y,w,h,r);if(c){ctx.fillStyle=c;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=line;ctx.stroke()}}
  function circ(x,y,r,c,stroke,line=1){ctx.beginPath();ctx.arc(x,y,r,0,tau);if(c){ctx.fillStyle=c;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=line;ctx.stroke()}}
  function ell(x,y,rx,ry,c){ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,tau);ctx.fillStyle=c;ctx.fill()}
  function path(points,c,w=2){ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.lineCap='round';ctx.lineJoin='round';ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke()}
  function poly(points,c){ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();ctx.fillStyle=c;ctx.fill()}
  function label(t,x,y,size=17,c='#f9fafc',align='center',weight=800){ctx.fillStyle=c;ctx.font=weight+' '+size+'px system-ui,sans-serif';ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillText(t,x,y)}
  function gradient(x1,y1,x2,y2,stops){let g=ctx.createLinearGradient(x1,y1,x2,y2);for(const [p,c] of stops)g.addColorStop(p,c);return g}
  function glow(x,y,r,c){let g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,c);g.addColorStop(1,'rgba(0,0,0,0)');circ(x,y,r,g)}
  function hex(color,alpha){return color.length===7?color+alpha:color}
  function base(){
    rect(0,0,W,H,gradient(0,0,W,H,[[0,palette[0]],[1,palette[1]]]));
    for(let x=0;x<W;x+=48)for(let y=0;y<H;y+=48)if(((x+y)/48)%2===0)rect(x,y,48,48,'rgba(0,0,0,.06)');
    for(let i=0;i<60;i++){let x=(i*173+19)%W,y=(i*103+17)%H;circ(x,y,1.2,'rgba(255,255,255,.12)')}
    rr(7,7,W-14,H-14,20,null,hex(palette[2],'55'),2);
  }
  function plate(text,x,y,w=130,color=palette[2]){
    rr(x-w/2,y-13,w,26,7,'#101827d9',hex(color,'80'),1);label(text,x,y,13,color,'center',900);
  }
  function crate(b,c='#5a8b9f'){
    rr(b.x+4,b.y+7,b.w,b.h,10,'#0005');
    rr(b.x,b.y,b.w,b.h,9,gradient(b.x,b.y,b.x+b.w,b.y+b.h,[[0,c],[1,'#314763']]),'#d8ecff44',2);
    rr(b.x+7,b.y+7,b.w-14,b.h-14,5,null,'#0004',2);
    for(let j=0;j<4;j++){let x=b.x+10+(j%2)*(b.w-20),y=b.y+10+Math.floor(j/2)*(b.h-20);circ(x,y,2.2,'#d0ddea')}
  }
  function checker(x,y,w,h,n=12){for(let iy=0;iy<h;iy+=n)for(let ix=0;ix<w;ix+=n)rect(x+ix,y+iy,Math.min(n,w-ix),Math.min(n,h-iy),(iy/n+ix/n)%2?'#1e2635':'#f7e8ce')}
  function star(x,y,r,c){const pts=[];for(let i=0;i<10;i++){let a=i*Math.PI/5-Math.PI/2,k=i%2?r*.48:r;pts.push([x+Math.cos(a)*k,y+Math.sin(a)*k])}poly(pts,c)}
  function tag(){
    base();
    glow(480,270,230,'#5bd4ff21');
    for(let r of [74,122,180])circ(480,270,r,null,'#a1d8ff11',2);
    path([[480,0],[480,H]],'#99ceff25',2);path([[0,270],[W,270]],'#99ceff25',2);
    plate('NEON TAG ARENA',480,28,190);
    (d.blocks||[]).forEach((b,i)=>{crate(b,i?'#605e91':'#467b8f');rr(b.x+11,b.y+20,5,b.h-40,2,'#abeafa77')});
    for(let x of [32,W-32])for(let y of [32,H-32]){circ(x,y,4,'#5dd1ea');circ(x,y,10,null,'#5dd1ea55',2)}
    if(S.phase==='playing'){rr(W/2-75,H-27,150,17,8,'#0c1525');rr(W/2-72,H-24,144*Math.max(0,(d.boom||0)/10),11,5,(d.boom||0)<3?'#ff6c80':'#f9ba55')}
  }
  function color(){
    rect(0,0,W,H,d.map==='garden'?'#153c35':d.map==='factory'?'#263343':'#19243b');
    const tw=W/18,th=45,owners=new Map((S.players||[]).map((p,i)=>[p.id,{color:p.color,index:i}])),blocked=new Set(d.blocked||[]);
    (d.tiles||[]).forEach((id,i)=>{const p=owners.get(id),x=i%18*tw,y=Math.floor(i/18)*th,c=p?.color;
      if(blocked.has(i)){rr(x+3,y+3,tw-6,th-6,7,d.map==='garden'?'#355e43':'#19273b','#93a5c2',1.5);path([[x+12,y+12],[x+tw-12,y+th-12]],'#71829b',2);path([[x+tw-12,y+12],[x+12,y+th-12]],'#71829b',2);return}
      // Flat bevel is cheaper than a separate live gradient per tile.
      rr(x+2,y+3,tw-4,th-6,7,c||'#303953','#080f2355',1);
      if(c){rect(x+5,y+th-10,tw-10,6,'#0003');rr(x+6,y+6,tw-12,5,2,'#fff5');if(!low)circ(x+tw-11,y+th-13,3,'#fff5');if(contrast){label(String(p.index+1),x+tw/2,y+th/2,15,'#13263b')}}
      else circ(x+tw/2,y+th/2,2,'#7b86a844');
    });
    for(const row of d.belts||[]){for(let x=8;x<W;x+=80){const y=row*45+22,dir=row===4?1:-1;path([[x-dir*7,y-5],[x,y],[x-dir*7,y+5]],'#fff9',2)}}
    for(const portal of d.portals||[]){circ(portal.x,portal.y,25,'#111c36','#e8b8ff',3);circ(portal.x,portal.y,13,null,'#7bd5ff',3);label('↔',portal.x,portal.y,18,'#fff')}
    for(const q of d.pickups||[]){let yy=q.y+(low?0:Math.sin(time*4+q.tile)*3),col=q.kind==='brush'?'#f8cf9f':q.kind==='splat'?'#f3a2ed':'#a2ffc4';circ(q.x,yy,16,'#27344c',col,2);if(!low)glow(q.x,yy,25,hex(col,'36'));if(q.kind==='splat'){star(q.x,yy,10,col);label('+',q.x,yy,13,'#24243a')}else if(q.kind==='brush'){path([[q.x-7,yy+7],[q.x+6,yy-7]],col,5);rr(q.x+3,yy-11,9,10,3,col)}else poly([[q.x-3,yy-11],[q.x+8,yy-3],[q.x+1,yy-3],[q.x+4,yy+11],[q.x-9,yy+1],[q.x-2,yy+1]],col)}
    for(const v of (d.splashes||[]).slice(-8)){const age=Math.max(0,Math.min(.85,v.age||0)),r=low?35:25+age*110;circ(v.x,v.y,r,null,hex(v.color,'aa'),low?2:Math.max(2,12*(1-age)));if(!low)glow(v.x,v.y,r,hex(v.color,'26'));if(v.kind&&v.kind!=='splash')label(v.kind==='enclose'?'LOOP +'+(v.count||0):v.kind.toUpperCase(),v.x,Math.max(43,v.y-24-(low?0:age*32)),17,'#fff3d4')}
    if(d.frenzy)plate('PAINT FRENZY!  •  FAST SPLASH',480,57,288,'#ffe7a5');
    if(d.territory){const total=Math.max(1,d.paintable||216);rr(278,8,404,27,9,'#101d36e8','#b2c4e3',1.2);let x=284;rr(x,14,392,7,3,'#384864');for(const p of S.players){let w=392*(d.territory[p.id]||0)/total;if(w>0){rect(x,14,w,7,p.color);x+=w}}label('TERRITORY '+Math.round((d.claimed||0)*100/total)+'% CLAIMED',480,28,11,'#eff6ff')}
  }
  function food(kind,x,y,r=22){
    if(kind==='tomato'){circ(x,y,r,'#d94b4b','#9b3838',2);ell(x-r*.25,y-r*.32,r*.32,r*.19,'#ff9993');star(x,y-r*.65,r*.47,'#367c4b')}
    if(kind==='cheese'){poly([[x-r,y+r*.7],[x+r,y+r*.7],[x+r,y-r*.7],[x-r,y-r*.12]],'#ffc544');poly([[x-r,y-r*.12],[x+r,y-r*.7],[x+r*.95,y-r*.18]],'#ffe79a');for(let [a,b,k] of [[.3,.32,.18],[-.35,.28,.12],[.6,-.15,.12]])circ(x+a*r,y+b*r,k*r,'#cc8a23')}
    if(kind==='lettuce'){for(let i=0;i<7;i++){let a=i*tau/7;circ(x+Math.cos(a)*r*.47,y+Math.sin(a)*r*.47,r*.62,i%2?'#64bb65':'#82d081')}circ(x,y,r*.6,'#418752');path([[x,y+r*.45],[x,y-r*.55]],'#bbdea4',3)}
    if(kind==='bread'){rr(x-r,y-r*.68,2*r,1.65*r,r*.35,'#ca8243','#96502e',2);rr(x-r*.8,y-r*.53,1.6*r,1.32*r,r*.28,'#f4d89e');for(let i=0;i<5;i++)circ(x+Math.cos(i*5)*r*.5,y+Math.sin(i*4)*r*.45,1.4,'#c7a778')}
  }
  function kitchen(){
    const theme=d.map==='ship'?'#b5cdd6':d.map==='truck'?'#d1d4b5':d.map==='split'?'#d9c9e4':'#dec5a4';rect(0,0,W,H,theme);
    for(let y=0;y<H;y+=54)for(let x=0;x<W;x+=54)rect(x,y,54,54,(x/54+y/54)%2?(d.map==='market'?'#bacfc8':theme):(d.map==='island'?'#f8e1d1':'#f0ddc0'));
    for(let i=0;i<4;i++){let x=i*250+10;rr(x,-12,220,34,8,'#927659','#6b5440',2);rr(x,H-22,220,34,8,'#927659','#6b5440',2)}
    for(const f of d.items||[]){let x=f.x,y=f.y;rr(x-53,y-51,110,111,15,'#725a3b55');rr(x-54,y-57,108,110,14,'#495e60','#364a4d',2);rr(x-48,y-51,96,87,10,'#b7d2c9');rr(x-42,y-46,84,74,8,'#89a6a1');food(f.kind,x,y-7,25);plate(f.kind.toUpperCase(),x,y+44,100,'#fff3d1')}
    for(const station of d.kitchen_stations||[]){if(station.kind==='cook')continue;const x=station.x,y=station.y,prep=station.kind==='prep';rr(x-65,y-34,130,68,10,'#566d70','#f9f1dc',2);rr(x-55,y-25,110,48,7,prep?'#b58c57':'#d9eee5');if(prep){rr(x-33,y-14,66,28,6,'#e8c98c','#7f5a42',2);path([[x-15,y-8],[x+15,y+8]],'#f4ebcf',3)}else{circ(x,y,23,'#fffdf2','#8da99c',2);circ(x,y,15,'#d8efe3')}plate(prep?'CHOP':'SERVE',x,y+(prep?-37:37),104,prep?'#fff5c0':'#b7f5d8')}
    rr(408,201,144,148,17,'#80664888');rr(407,194,146,148,18,'#536a71','#344954',3);rr(417,204,126,127,14,'#dfd9bb');circ(480,263,40,'#fff7e2','#abb4a6',3);circ(480,263,31,'#e5e5d7',null);food((d.recipe||[])[d.progress]||'bread',480,264,20);plate((d.kitchen_stations||[]).length?'STOVE':'SERVE HERE',480,320,119,'#a0f1c5');
    for(let i=0;i<3;i++){let x=437+i*43;circ(x,176,17,'#354750');food(d.recipe?.[i]||'bread',x,176,10);if(i<d.progress)label('✓',x,176,23,'#d6fca7')}
    plate('ORDERS '+(d.delivered||0)+'  •  STREAK ×'+(d.combo||0),480,28,238,'#ffefd1');
    const cook=d.cook_remaining||0,remaining=d.order_remaining||0,plateTime=d.plate_remaining||0,ratio=plateTime>0?plateTime/9:cook>0?1-cook/(d.cook_total||2):remaining/(d.order_total||24);
    rr(366,43,228,27,8,'#243c49','#f8ebcf',1);rr(373,50,143,6,3,'#51606b');rr(373,50,143*Math.max(0,Math.min(1,ratio)),6,3,cook>0?'#b8f2bc':remaining<5?'#f38b80':'#f2cc8b');label(plateTime>0?'PLATE '+Math.ceil(plateTime)+'s':cook>0?'COOK '+cook.toFixed(1)+'s':'TICKET '+Math.ceil(remaining)+'s',554,56,12,'#fff6da');
    if(d.missed_orders)plate('MISSED '+d.missed_orders,808,28,123,'#ffd5b7');
    if(plateTime>0)plate('READY!  SERVE ↓',480,359,142,'#dafcd8');
    if(cook>0){for(let i=0;i<(low?0:4);i++){let yy=247-((time*24+i*13)%43);ell(465+i*10,yy,5+((time+i)%1)*4,9,'#fff7dc99')}plate('COOKING…',480,363,135,'#d9ffd2')}
    if(d.order_flash>0){if(!low)glow(480,270,98,'#ffcc8677');for(let i=0;i<(low?0:8);i++){let a=i*tau/8+time*.6;star(480+Math.cos(a)*75,264+Math.sin(a)*55,8,'#ffeca0',a)}label('ORDER COMPLETE!',480,376,19,'#fff2a0')}
  }
  function golf(){
    const course=d.course||d.map,tones={beach:['#6da879','#386c6f'],castle:['#809a69','#455a3d'],space:['#4d5482','#232947'],neon:['#327a77','#193d51']};
    const cols=tones[course]||[d.map==='garden'?'#70aa73':d.map==='zigzag'?'#3a898b':'#3f925e',d.map==='crossing'?'#405c77':'#215c43'];rect(0,0,W,H,gradient(0,0,W,H,[[0,cols[0]],[1,cols[1]]]));
    for(let x=0;x<W;x+=80)rect(x,0,40,H,'#d5face0b');
    for(let i=0;i<(low?40:100);i++){let x=(i*197+51)%W,y=(i*167+9)%H;path([[x,y],[x+2,y-3]],'#c0e8b328',1)}
    rr(14,14,W-28,H-28,22,null,'#b1d19777',5);
    for(let x=33;x<W-30;x+=54){rr(x,8,25,7,3,'#deb87a');rr(x,H-15,25,7,3,'#deb87a')}
    for(const b of d.sand||[]){rr(b.x,b.y,b.w,b.h,18,'#d6ba7d','#f4dca4',3);for(let j=0;j<(low?4:12);j++){let x=b.x+12+(j*27)%Math.max(1,b.w-24),y=b.y+10+(j*21)%Math.max(1,b.h-20);circ(x,y,2,'#b78c5c')}label('SAND',b.x+b.w/2,b.y+b.h/2,15,'#7f5a3b')}
    for(const b of d.walls||[]) {rr(b.x+4,b.y+5,b.w,b.h,8,'#122b23aa');rr(b.x,b.y,b.w,b.h,8,gradient(b.x,b.y,b.x+b.w,b.y,[[0,'#c58d56'],[.5,'#efd09a'],[1,'#987044']]),'#8d663a',2);for(let y=b.y+14;y<b.y+b.h;y+=30)path([[b.x+8,y],[b.x+b.w-7,y]],'#78553155',1)}
    if(d.hole){const h=d.hole;ell(h.x,h.y,61,54,'#82cc8488');ell(h.x,h.y,44,40,'#9ad69666');circ(h.x,h.y,22,'#0c2422','#e5e6b1',2);circ(h.x,h.y-2,15,'#091916');path([[h.x,h.y],[h.x,h.y-69]],'#f8e8cc',4);poly([[h.x,h.y-69],[h.x+40,h.y-61+(low?0:Math.sin(time*3)*3)],[h.x,h.y-47]],'#ed6561');label('HOLE',h.x,h.y+75,15,'#f4f9db')}
    plate((d.hole_total>1?'HOLE '+d.hole_number+'/'+d.hole_total+'  •  ':'')+'PAR '+(d.par||5)+' • AIM & POWER',480,22,290,'#e7ffe3');
    if(S.phase==='playing'){
      let available=S.display?S.players.filter(p=>p.cursor_visible):S.players.filter(p=>p.id===S.you);
      for(let p of available){if(p.finished||Math.hypot(p.vx,p.vy)>=20)continue;
        let cursor=S.display?{x:p.cursor_x,y:p.cursor_y}:S.localCursor||{x:p.x+100,y:p.y};
        let dx=cursor.x-p.x,dy=cursor.y-p.y,len=Math.max(1,Math.hypot(dx,dy)),speed=Math.min(720,Math.max(90,len*2.7)),power=speed/720;
        let x=p.x,y=p.y,vx=dx/len*speed,vy=dy/len*speed;
        const blocked=(a,b)=>(d.walls||[]).some(w=>w.x-10<a&&a<w.x+w.w+10&&w.y-10<b&&b<w.y+w.h+10),sandAt=(a,b)=>(d.sand||[]).some(w=>w.x<=a&&a<=w.x+w.w&&w.y<=b&&b<=w.y+w.h);
        circ(p.x,p.y,30,null,p.color+'aa',1.5);
        // Match the server's axis bounce and damping in a short predictive guide.
        for(let i=0;i<44;i++){let nx=x+vx/60,ny=y+vy/60;if(nx<15||nx>W-15){vx*=-.68;nx=Math.max(15,Math.min(W-15,nx))}if(blocked(nx,y)){vx*=-.7;nx=x}x=nx;if(ny<15||ny>H-15){vy*=-.68;ny=Math.max(15,Math.min(H-15,ny))}if(blocked(x,ny)){vy*=-.7;ny=y}y=ny;let drag=(sandAt(x,y) ? .86 : .95)**(1/3);vx*=drag;vy*=drag;if(i%4===0)circ(x,y,Math.max(1.4,3.1-i*.035),hex(p.color,'d9'))}
        rr(p.x-26,p.y+17,52,7,3,'#193029');rr(p.x-25,p.y+18,50*power,5,2,p.color);label(Math.round(power*100)+'%',p.x,p.y+30,11,'#fff8d9');
      }
    }
  }
  function party(){
    base();
    if(d.map==='lava')rect(0,0,W,H,'#9d3d3433');else if(d.map==='candy')rect(0,0,W,H,'#dba0e83b');
    if(d.stage===0){rect(0,0,W,45,'#446f62');checker(0,0,W,20,14);plate('FINISH LINE',480,32,180,'#dbffbb');rect(0,H-58,W,58,'#202c4c');for(let i=0;i<8;i++){path([[i*120,H-58],[i*120,H]],'#839fd344',2)};(d.hazards||[]).forEach(b=>{crate(b,'#d85870');for(let x=b.x+12;x<b.x+b.w-13;x+=20)path([[x,b.y+5],[x-7,b.y+24]],'#ffc4a989',3)})}
    if(d.stage===1){(d.falling||[]).forEach(b=>{if(b.open){rr(b.x+5,b.y+5,b.w-10,b.h-10,10,'#080e1e');path([[b.x+17,b.y+16],[b.x+b.w-16,b.y+b.h-16]],'#253653',2);path([[b.x+b.w-17,b.y+16],[b.x+16,b.y+b.h-16]],'#253653',2)}else{rr(b.x+4,b.y+5,b.w-8,b.h-9,12,'#131e37');rr(b.x+4,b.y+2,b.w-8,b.h-10,11,gradient(b.x,b.y,b.x+b.w,b.y+b.h,[[0,b.warn?'#f2c276':'#8197cb'],[1,b.warn?'#a36d49':'#40557d']]),b.warn?'#ffec9c':'#9ab5df66',2);rr(b.x+13,b.y+12,b.w-26,7,3,'#c1d4ff44');if(b.warn){for(let x=b.x+18;x<b.x+b.w-4;x+=22)path([[x,b.y+22],[x-12,b.y+b.h-18]],'#ffde9c88',3);label('!',b.x+b.w/2,b.y+b.h/2,36,'#fff2b6')}}})}
    if(d.stage===2){glow(480,260,290,'#a999ff25');label(d.show_until>0?'MEMORIZE THE PATTERN':d.mirror_memory?'REPEAT BACKWARDS':'REPEAT THE PATTERN',480,108,39,'#f6f4ff');const colors=['#83df88','#b69aff','#ffdb68','#6adbfa'];for(let i=0;i<5;i++){let x=240+i*120,c=colors[d.memory?.[i]];rr(x-42,215,84,100,18,'#131e35','#7586a377',2);if(c){glow(x,260,67,hex(c,'44'));rr(x-31,226,62,70,14,c);circ(x-11,244,7,'#fff6')}else {label(i<(d.memory_progress||0)?'✓':'?',x,257,36,i<(d.memory_progress||0)?'#b6fa82':'#8290b0')}}label(d.show_until>0?'You have '+Math.ceil(d.show_until)+' seconds':'Sequence progress: '+(d.memory_progress||0)+' / 5',480,375,22,'#becbea')}
  }
  function mystery(){
    rect(0,0,W,H,gradient(0,0,W,H,[[0,d.map==='train'?'#5b6675':d.map==='station'?'#293d62':'#654b45'],[1,d.map==='station'?'#182738':'#2b2434']]));
    for(let x=0;x<W;x+=40){rect(x,0,38,H,'#b7905d10');path([[x+7,0],[x+7,H]],'#19152a33',2)}
    rr(188,52,585,436,35,'#391d35','#b58a55',4);rr(207,70,547,400,28,'#533248','#bc996b88',2);
    for(let i=0;i<6;i++){let x=248+i*94;poly([[x,70],[x+22,99],[x,128],[x-22,99]],'#c6975d55');poly([[x,410],[x+22,439],[x,468],[x-22,439]],'#c6975d55')}
    circ(480,270,108,null,'#b58a5555',3);circ(480,270,88,null,'#b58a5544',1);
    for(let x of [48,912])for(let y of [44,496]){glow(x,y,90,'#ffd17b32');rr(x-12,y-19,24,38,7,'#6b4b33','#dcbd7d',2);circ(x,y,8,'#f6d08c')}
    for(const b of d.walls||[])crate(b,d.map==='station'?'#5d84a1':'#806e65');
    if(d.map==='train'){label('CARRIAGE A',160,64,16,'#d3e6f4');label('CARRIAGE B',480,64,16,'#d3e6f4');label('CARRIAGE C',800,64,16,'#d3e6f4')}
    if(d.map==='station'){label('OBSERVATION',480,76,16,'#d3e6f4');label('CENTRAL HUB',480,266,16,'#d3e6f4')}
    for(const c of d.clues||[]){let bob=low?0:Math.sin(time*3+c.id)*3;if(!low)glow(c.x,c.y,30,'#f8d17d33');rr(c.x-11,c.y-13+bob,22,27,4,'#eed09b','#7a583c',1.5);path([[c.x-6,c.y-5+bob],[c.x+5,c.y-5+bob],[c.x-5,c.y+1+bob],[c.x+6,c.y+1+bob]],'#846a4c',1.5);circ(c.x+5,c.y+7+bob,3,'#b44354')}
    rr(260,12,440,42,10,'#231c2ad9','#d9b57b',1.5);
    label(d.case_title||'Mystery Manor',480,24,18,'#ffe2a8');
    if(d.voting)label('VOTE NOW · '+Math.ceil(d.vote_remaining||0)+'s',480,43,14,'#ffdb9f');
    else label('CLUES '+(d.collected||0)+'/'+(d.required||8)+' · '+(d.role&&d.role!=='Audience'?d.role:'Investigate'),480,43,13,'#e7d9c3');
  }
  function gravity(){
    base();
    if(d.gravity_tone==='space')rect(0,0,W,H,'#6b4fa94d');else if(d.gravity_tone==='cave')rect(0,0,W,H,'#78533b45');else if(d.gravity_tone==='lab')rect(0,0,W,H,'#277f8c40');
    if(!low)glow(480,250,330,'#43d7de12');for(let i=0;i<28;i++){let x=(i*173)%W,y=45+(i*97)%(H-90);circ(x,y,1.6+Math.sin(time+i)*.7,'#b1edeb70')}
    for(let i=0;i<11;i++){let x=i*96+8;poly([[x,35],[x+16,35],[x+25,41],[x+16,47],[x,47],[x+8,41]],'#75d9e629');poly([[x,H-47],[x+16,H-47],[x+25,H-41],[x+16,H-35],[x,H-35],[x+8,H-41]],'#75d9e629')}
    for(let y of [0,H-12]){rect(0,y,W,12,'#5ad9e3');rect(0,y===0?12:H-17,W,5,'#167d8b');for(let x=0;x<W;x+=40)rect(x,y,16,12,'#b5f4ed')}
    for(let i=1;i<(d.checkpoints||[]).length;i++){let x=d.checkpoints[i];for(let y=22;y<H-22;y+=24)path([[x,y],[x,y+10]],'#9cf8d676',2);plate('CP '+i,x,32,55,'#b4f4e5')}
    for(const pad of d.speed_pads||[]){let y=pad.y;rr(pad.x-22,y-5,44,10,5,'#71ecae','#1c6457',1.2);for(let i=0;i<3;i++){let x=pad.x-12+i*11;path([[x-4,y-3],[x+1,y],[x-4,y+3]],'#f4ffce',2)}}
    for(const b of d.obstacles||[]){crate(b,'#536f92');rect(b.x,b.y+4,4,b.h-8,'#88e5e6');rect(b.x+b.w-5,b.y+4,4,b.h-8,'#c5e8ff55')}
    if(d.finish){rect(d.finish,0,W-d.finish,H,'#71efbc22');checker(d.finish,0,12,H,12);label('FINISH',d.finish+30,270,16,'#e9f9d6')}
  }
  function drawing(){
    rect(0,0,W,H,'#fffdf4');
    for(let y=24;y<H;y+=24)rect(8,y,W-16,1,'#cfdbd342');
    for(let y=25;y<H;y+=47)circ(17,y,3,'#d9d1af55');
    rr(4,4,W-8,H-8,12,null,'#e3d9bd',5);
    ctx.save();ctx.beginPath();ctx.rect(8,8,W-16,H-16);ctx.clip();
    for(const l of [...(d.lines||[]),...localLines])path([[l[0],l[1]],[l[2],l[3]]],l[4]||'#243349',l[5]||6);
    ctx.restore();
    if(d.hint_text)plate(d.hint_text,480,18,310,'#fff0c7');
  }
  function avatar(p){
    const q=positions[p.id]||p,x=q.x,y=q.y;
    if(!p.alive){if(m==='tag'){ell(x,y,12,6,'#ffffff15');star(x,y,9,'#b0b9d05a')}return}
    if(m==='golf'){
      if(!low&&Math.hypot(p.vx||0,p.vy||0)>30){for(let i=3;i>0;i--)circ(x-(p.vx||0)*i*.025,y-(p.vy||0)*i*.025,2+i,hex(p.color,'56'))}
      if(p.hole_in_one&&p.finished)plate('HOLE IN ONE!',x,Math.max(45,y-55),130,'#fef1a9');
      ell(x+2,y+4,11,7,'#0b221c88');circ(x,y,11,'#f9fae9',p.color,3);circ(x-3,y-3,2.2,'#dce0c9');circ(x+4,y+2,1.4,'#d8decd');if(p.id===S.you)circ(x,y,16,null,'#f7fef1cc',2);
    }else{
      const moving=!low&&(q.speed||0)>25, step=moving?Math.sin(time*15+p.id.charCodeAt(0))*4:0,bob=low?0:moving?Math.abs(Math.sin(time*14))*2:Math.sin(time*3+p.id.charCodeAt(1))*1.4;
      ell(x,y+14,16,7,'#080d2255');
      if(m==='color'&&p.brush_boost>0){glow(x,y,39,'#f8c99238');circ(x,y,27,null,'#f9ce94',2.5);star(x+22,y-19,7,'#f8deab')}
      if((m==='color'||m==='gravity')&&p.speed_boost>0){circ(x,y,24,null,'#adf9c8',2);for(let i=1;i<=3;i++)circ(x-i*13,y+2,5-i*.7,'#adf8c479')}
      if(m==='gravity'&&p.gravity_stun>0){star(x-17,y-18,6,'#ffe39b',time);star(x+17,y-25,5,'#ffe39b',-time)}
      if(m==='tag'&&p.id===d.holder&&S.phase==='playing'){
        glow(x,y,51,'#ff714955');circ(x,y,26+Math.sin(time*9)*1.8,null,'#ffbc5a',3);circ(x,y-33,13,'#362d43','#ffb769',2.5);star(x+7,y-42,6+Math.sin(time*12)*1,'#ffed95');label(Math.ceil(d.boom||0),x,y-33,13,'#ffd98b');
      }
      if(p.id===S.you){ell(x,y+15,20,8,'#f4fbff50');ctx.beginPath();ctx.ellipse(x,y+15,20,8,0,0,tau);ctx.strokeStyle='#ffffffbb';ctx.lineWidth=2;ctx.stroke()}
      if(m==='tag'&&p.dash>0){glow(x,y,48,hex(p.color,'50'));for(let i=0;i<4;i++)path([[x-28-i*5,y-8+i*4],[x-45-i*6,y-8+i*4]],hex(p.color,'99'),2)}
      ctx.save();ctx.translate(x,y-bob);ctx.scale(1.13,1.13);
      if(m==='gravity'&&p.g===-1)ctx.rotate(Math.PI);
      if(m==='party'){
        path([[0,-7],[0,7],[-9,15+step]],'#0c1728',7);
        path([[0,7],[9,15-step]],'#0c1728',7);
        path([[0,-4],[-13,3-step],[0,-2],[13,3+step]],p.color,5);
        path([[0,-6],[0,6],[-9,15+step]],p.color,4);
        path([[0,6],[9,15-step]],p.color,4);
        circ(0,-15,10,p.color,'#0d1b30',2);circ(-3,-16,1.5,'#122137');circ(3,-16,1.5,'#122137');
        ctx.restore();
      }else{
      path([[-7,7],[-9,15+step],[-13,17+step]],'#142033',6);
      path([[7,7],[9,15-step],[13,17-step]],'#142033',6);
      path([[-10,-2],[-15,6-step]],p.color,7);path([[10,-2],[15,6+step]],p.color,7);
      rr(-12,-8,24,23,9,gradient(-12,-8,12,15,[[0,p.color],[1,'#536684']]),'#111e32',2);
      rr(-14,-22,28,26,10,p.color,'#111b2b',2.4);
      rr(-10,-17,20,14,6,'#15243a');
      rr(-8,-15,16,3,2,'#aef8fd99');circ(-4,-10,2.1,'#effcff');circ(4,-10,2.1,'#effcff');
      circleBadge();
      function circleBadge(){circ(0,8,3.9,'#ffffff44')}
      if(m==='kitchen'){rr(-13,-26,26,8,3,'#f5e5c9','#a99575',1);circ(-8,-28,8,'#fff6e3');circ(0,-33,9,'#fff6e3');circ(8,-28,8,'#fff6e3')}
      if(m==='mystery'){rr(-18,-25,36,6,3,'#926c43','#422935',1);rr(-10,-36,20,13,3,'#a5845b','#322638',2);rr(-10,-27,20,5,2,'#523347')}
      ctx.restore();
      }
      if(p.carry){food(p.carry,x+23,y-10,10);if(p.prepared)label('✓',x+29,y-25,14,'#d5f6bc')}
      if(p.id===S.you){poly([[x-7,y+27],[x+7,y+27],[x,y+18]],'#fff7bd')}
      if(m==='gravity'&&moving){for(let i=1;i<=3;i++)circ(x-i*9,y+9-i,4-i*.75,hex(p.color,'80'))}
    }
    const safeName=String(p.name||'Player').slice(0,18);
    let nameY=(m==='tag'&&p.id===d.holder&&S.phase==='playing')?y-58:y-(m==='kitchen'||m==='mystery'?46:37);
    nameY=Math.max(11,nameY);ctx.font='700 13px system-ui';let w=Math.min(150,ctx.measureText(safeName).width+26);rr(Math.max(3,Math.min(W-w-3,x-w/2)),nameY-10,w,20,7,'#111a2bdc','#ffffff22',1);
    label((p.finished?'✓ ':'')+safeName,Math.max(w/2+3,Math.min(W-w/2-3,x)),nameY,13,p.id===S.you?'#f3ffc7':'#fff');
  }
  ctx.clearRect(0,0,W,H);
  ({tag,color,kitchen,golf,party,mystery,gravity,draw:drawing}[m]||base)();
  if(m!=='draw'&&!(m==='party'&&d.stage===2))for(const p of [...S.players].sort((a,b)=>(positions[a.id]?.y||a.y)-(positions[b.id]?.y||b.y)))avatar(p);
  if(m==='party'&&d.stage_intro>0&&S.phase==='playing'){rr(309,18,342,56,12,'#101c34e9','#c1e3ad',2);label(d.stage_title||'Next stage',480,35,22,'#fff2bf');label(d.stage_rule||'',480,57,14,'#e5f4ff')}
  if(m==='gravity'){const me=S.players.find(p=>p.id===S.you);if(me)plate('CP '+(me.gravity_checkpoint||0)+'/'+Math.max(0,(d.checkpoints||[]).length-1)+' • REBOUNDS '+(me.gravity_hits||0),480,507,235,'#d7f8e6')}
  if(S.phase==='results'){
    const leaders=[...S.players].sort((a,b)=>b.score-a.score),leader=leaders[0];rect(0,0,W,H,'#091427ad');rr(210,87,540,370,28,'#1b263c','#798faf',2);
    label('ROUND COMPLETE',480,135,19,'#b7f781');
    label(leader?'✦  '+leader.name:'Well played!',480,196,37,'#fff5cc');
    for(let i=0;i<Math.min(4,leaders.length);i++){let p=leaders[i],yy=254+i*42;rr(275,yy-17,410,34,9,'#303d56');circ(298,yy,8,p.color);label((i+1)+'. '+p.name,318,yy,18,'#eef5ff','left');label(String(p.score),655,yy,19,'#d5faa6','right')}
  }
}
root.PartyArt={draw};
if(typeof module!=='undefined')module.exports=root.PartyArt;
})(typeof globalThis==='undefined'?this:globalThis);
