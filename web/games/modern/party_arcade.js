/* PartyGrid V6 original lightweight cartoon arenas; browser and CommonJS renderer. */
(function(root){
'use strict';
const W=960,H=540,PI=Math.PI,TW=PI*2,cos=Math.cos,sin=Math.sin;
const me=S=>S.players?.find(p=>p.id===S.you);
function hint(S){
 const p=me(S),out=p&&!p.alive;
 if(S.mode==='clash')return out?'Out of the ring! Watch the final.':(p?.party_boost||p?.party_charge>=.95)?'CHARGED! Your next bump is a super pulse.': 'Stay on the ring. Stand still to charge; tap BUMP. DODGE can rescue you at the edge once!';
 if(S.mode==='trails')return out?'Cycle out! Watch the finish.': 'Steer your moving cycle. Avoid all glowing trails. HOP jumps one tile. Pick up shields, boosts and purple erasers!';
 if(S.data?.bank_mode)return 'Carry crystals to the bright BANK zone to score. Carrying '+(p?.gem_wallet||0)+'!';
 if(S.data?.gems?.some(g=>g.value===7))return 'JACKPOT CRYSTAL IS HERE! Grab it quickly for 7 points!';
 return 'Collect crystals. Gold = 3, pink jackpot = 7. Chain 3 for a combo bonus!';
}
function actionLabel(S){const p=me(S),label=S.mode==='clash'?((p?.party_boost||p?.party_charge>=.95)?'SUPER!':'BUMP'):S.mode==='trails'?'HOP':'DASH';return p?.party_cd>0?label+' '+p.party_cd.toFixed(1)+'s':label+'!';}
function draw(ctx,S,positions={},time=0){
  const d=S.data||{},ps=S.players||[],mode=S.mode,low=root.PG_EFFECT_BUDGET===false||!!root.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  if(low)time=0;
  const playerAt=p=>({x:positions[p.id]?.x??p.x,y:positions[p.id]?.y??p.y});
  const rgba=(color,a)=>{if(typeof color==='string'&&/^#[\da-fA-F]{6}$/.test(color))return color+Math.round(Math.max(0,Math.min(1,a))*255).toString(16).padStart(2,'0');return color||'#79d8f3'};
  function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
  function rr(x,y,w,h,r,c,s,l=1){if(w<=0||h<=0)return;ctx.beginPath();ctx.roundRect(x,y,w,h,Math.max(0,Math.min(r,w/2,h/2)));if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l;ctx.stroke()}}
  function circle(x,y,r,c,s,l=1){ctx.beginPath();ctx.arc(x,y,Math.max(.1,r),0,TW);if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l;ctx.stroke()}}
  function ellipse(x,y,rx,ry,c,s,l=1){ctx.beginPath();ctx.ellipse(x,y,Math.max(.1,rx),Math.max(.1,ry),0,0,TW);if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l;ctx.stroke()}}
  function poly(points,c,s,l=1){ctx.beginPath();points.forEach((v,i)=>i?ctx.lineTo(...v):ctx.moveTo(...v));ctx.closePath();if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l;ctx.stroke()}}
  function line(points,c,w=2){ctx.beginPath();points.forEach((v,i)=>i?ctx.lineTo(...v):ctx.moveTo(...v));ctx.lineCap='round';ctx.lineJoin='round';ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke()}
  function grad(x1,y1,x2,y2,stops){let g=ctx.createLinearGradient(x1,y1,x2,y2);for(const [i,c] of stops)g.addColorStop(i,c);return g}
  function glow(x,y,r,c){if(low)return;let g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,c);g.addColorStop(1,'#0000');circle(x,y,r,g)}
  function text(v,x,y,size=15,color='#e8f6ff',align='center',weight=800){ctx.font=weight+' '+size+'px system-ui,sans-serif';ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillStyle=color;ctx.fillText(v??'',x,y)}
  function badge(v,x,y,c='#9aeaff',w=140){rr(x-w/2,y-15,w,30,10,'#183152','#101d3d',2);rr(x-w/2+3,y-13,w-6,25,8,rgba(c,.13));text(v,x,y,13,c)}
  function name(p,x,y){
    if(!p.alive)return;
    const v=(p.id===S.you?'YOU · ':'')+String(p.name||'Player').slice(0,12),color=p.id===S.you?'#fff':p.color;
    ctx.font='800 13px system-ui';const w=Math.min(151,ctx.measureText(v).width+16);x=Math.max(w/2+3,Math.min(W-w/2-3,x));y=Math.max(12,Math.min(H-12,y));
    rr(x-w/2,y-10,w,20,8,'#0b223ee9',rgba(color,.85),1.4);
    text(v,x,y,13,'#f9fdff');
  }
  function base(top,bottom){rect(0,0,W,H,grad(0,0,W,H,[[0,top],[1,bottom]]))}
  function star(x,y,r,c,s){const pts=[];for(let i=0;i<10;i++){const a=i*PI/5-PI/2,rad=i%2?r*.47:r;pts.push([x+cos(a)*rad,y+sin(a)*rad])}poly(pts,c,s,1.5)}
  function shine(x,y,r,c){poly([[x,y-r],[x+r*.24,y-r*.2],[x+r,y],[x+r*.24,y+r*.2],[x,y+r],[x-r*.24,y+r*.2],[x-r,y],[x-r*.24,y-r*.2]],c)}
  function meter(p,x,y,width=32,max=2.5,c=p.color){rr(x-width/2,y,width,5,2.5,'#1c293f',rgba(c,.7),.8);rr(x-width/2+1,y+1,(width-2)*Math.max(0,1-(p.party_cd||0)/max),3,1.5,c)}
  // Shared big-eyed face: original cartoon expression, eyelid, eye direction, and smile.
  function face(x,y,r,c,dx=0,blink=false,surprise=false){
    circle(x,y,r,'#132540');circle(x,y-1,r-2,grad(x,y-r,x,y+r,[[0,'#fff7ed'],[.45,c],[1,rgba(c,.94)]]));
    ellipse(x-r*.31,y-r*.18,r*.19,r*.24,'#faffff','#132540',1.4);
    ellipse(x+r*.31,y-r*.18,r*.19,r*.24,'#faffff','#132540',1.4);
    if(blink){line([[x-r*.44,y-r*.12],[x-r*.18,y-r*.12]],'#132540',2);line([[x+r*.18,y-r*.12],[x+r*.44,y-r*.12]],'#132540',2)}
    else{
      circle(x-r*.31+dx*1.8,y-r*.16,Math.max(2,r*.105),'#10243a');circle(x+r*.31+dx*1.8,y-r*.16,Math.max(2,r*.105),'#10243a');
      circle(x-r*.31+dx*1.8-.8,y-r*.20,1,'#fff');circle(x+r*.31+dx*1.8-.8,y-r*.20,1,'#fff');
    }
    ellipse(x-r*.59,y+r*.20,r*.17,r*.085,'#ffa3b898');ellipse(x+r*.59,y+r*.20,r*.17,r*.085,'#ffa3b898');
    if(surprise)ellipse(x,y+r*.28,2.6,3.5,'#132540');
    else{ctx.beginPath();ctx.arc(x,y+r*.01,r*.32,.28,PI-.28);ctx.strokeStyle='#132540';ctx.lineWidth=1.8;ctx.stroke()}
    ellipse(x-r*.22,y-r*.71,r*.25,r*.09,'#ffffff7a');
  }
  function particles(){
    for(const b of (d.bursts||[]).slice(low?-5:-18)){
      const life=b.life||0,full=b.maxlife||.55,n=Math.max(0,Math.min(1,1-life/full)),a=1-n,kind=b.kind||'gem',c=b.color||'#ffd56f';
      if(kind==='bump'){const rad=12+n*(b.radius||80);circle(b.x,b.y,rad,null,rgba(c,a),3+4*a);circle(b.x,b.y,rad*.74,null,rgba('#f8fdff',a*.8),2)}
      if(kind==='hop'||kind==='dash')circle(b.x,b.y,8+n*31,null,rgba(c,a),3);
      const count=low?0:kind==='out'?10:kind==='charge'?6:kind==='bump'?5:4;
      for(let i=0;i<count;i++){const ang=TW*i/count+time*.15,nr=9+n*(kind==='out'?60:kind==='bump'?(b.radius||80):27);const x=b.x+cos(ang)*nr,y=b.y+sin(ang)*nr;shine(x,y,2+a*(kind==='charge'?7:5),rgba(i%2?c:'#fff9da',a))}
      if(b.value)text('+'+b.value,b.x,Math.max(14,b.y-15-n*25),18+(b.value===7?5:0),rgba('#fff7cf',a));
      if(kind==='charge')badge('SUPER!',Math.max(45,Math.min(W-45,b.x)),Math.max(22,b.y-22-n*10),'#ffe398',78);
      if(kind==='recover')text('SAFE!',b.x,Math.max(14,b.y-20),15,rgba('#e6ffff',a));
      if(kind==='out')text('POP!',b.x,Math.max(12,b.y-n*30),20,rgba('#fff4e0',a));
    }
  }
  function cloud(x,y,w,c){ellipse(x,y,w*.45,13,c);ellipse(x-w*.24,y-9,w*.27,19,c);ellipse(x+w*.03,y-12,w*.3,25,c);ellipse(x+w*.24,y-4,w*.2,14,c)}
  function bumpAvatar(p,x,y){
    const c=p.color,walk=p.party_move,step=walk?sin(time*12+p.x*.045)*3.3:0,hit=(p.party_hit||0)>0,pop=(p.party_pop||0)>0,bob=sin(time*6+p.y*.07)*1.4;
    ellipse(x,y+15,17,7,'#15284045');
    // Cartoon limbs with dimensional light outline and rounded tips.
    const off=pop?-3:0,yy=y+bob+off;
    line([[x,yy-1],[x-8,yy+10+step],[x-14,yy+11+step]],'#203b5b',9);
    line([[x,yy-1],[x+8,yy+10-step],[x+14,yy+11-step]],'#203b5b',9);
    line([[x,yy-1],[x-8,yy+10+step],[x-14,yy+11+step]],c,5.5);
    line([[x,yy-1],[x+8,yy+10-step],[x+14,yy+11-step]],c,5.5);
    rr(x-8,yy-16,16,23,7,c,'#1a3150',2.4);
    const arm=pop?21:14;line([[x-arm,yy+step],[x-11,yy-10],[x,yy-12],[x+11,yy-10],[x+arm,yy-step]],'#203b5b',8);
    line([[x-arm,yy+step],[x-11,yy-10],[x,yy-12],[x+11,yy-10],[x+arm,yy-step]],c,4.5);
    circle(x-arm,yy+step,5,'#fff5de','#203b5b',1.5);circle(x+arm,yy-step,5,'#fff5de','#203b5b',1.5);
    face(x,yy-21,16,c,p.party_fx||0, sin(time*3.1+p.x*.08)>.996,hit);
    if((p.party_dodge||0)>0)circle(x,y,28,null,'#e7fcff',3);
    if(p.party_boost||p.party_charge>=.95){glow(x,yy-40,25,'#ffd56a88');star(x,yy-40,11,'#ffdc6e','#653f2e')}
    if(hit){for(let n=0;n<3;n++){const a=time*7+n*TW/3;star(x+cos(a)*22,yy-31+sin(a)*7,4,'#ffe190','#9d6239')}}
    if(p.id===S.you)ellipse(x,y+12,23,9,null,'#fffce9',2.5);
    meter(p,x,y+22,34,1.45,p.party_boost?'#ffce6b':c);if(p.party_charge>0&&!p.party_boost)rr(x-17,y+28,34*p.party_charge,4,2,'#ffe299');name(p,x,yy-((p.party_boost||p.party_charge>=.95)?55:43));
  }
  function clash(){
    const map=d.map||'classic';base(map==='ice'?'#acddeb':map==='posts'?'#5ba8b7':'#87c9ec',map==='ice'?'#d5f5ff':map==='posts'?'#b7dcbb':'#edb7dc');
    glow(766,95,160,'#fff4bd99');circle(766,84,48,'#ffe6a7');circle(756,74,34,'#fff0b5');
    for(let i=0;i<(low?3:9);i++){let x=((i*163+time*(5+i%3))%(W+120))-60,y=66+(i%3)*65;cloud(x,y,100+i%3*15,'#fff8ed9c')}
    // Receding toy skyscrapers add friendly scale.
    for(let i=0;i<(low?0:18);i++){let x=i*59-18,w=37+(i*7)%20,h=70+(i*37)%82,c=i%2?'#778dc7':'#a1a2d1';rr(x,H-h,w,h,9,c);rr(x+6,H-h+6,w-12,4,2,'#d5d8ef');for(let j=0;j<3;j++){rr(x+8,H-h+20+j*15,9,7,3,'#f6dba6b9');rr(x+22,H-h+20+j*15,9,7,3,'#daf4f3a6')}}
    const r=Math.max(80,d.radius||235),cx=480,cy=270;
    ellipse(cx,cy+r*.94+13,r*.84,22,'#49547f3a');
    circle(cx,cy+11,r+4,'#536a9c','#394f86',4);circle(cx,cy,r+3,'#f4c277','#4b5c8e',4);
    circle(cx,cy,r-4,grad(cx-r,cy-r,cx+r,cy+r,[[0,'#cbeaf8'],[.55,'#98c3eb'],[1,'#76a0d4']]),'#e8f5ff',3);
    ctx.save();ctx.beginPath();ctx.arc(cx,cy,r-8,0,TW);ctx.clip();
    for(let x=cx-r;x<cx+r;x+=40)for(let y=cy-r;y<cy+r;y+=40)if(!low&&(Math.round((x-cx+r)/40)+Math.round((y-cy+r)/40))%2===0)rect(x,y,40,40,'#eff7ff27');
    circle(cx,cy,r*.67,null,'#f4f6ff8c',3);circle(cx,cy,r*.25,null,'#f4f6ffab',3);
    for(let i=0;i<4;i++){let a=i*PI/2+(d.ring_angle||0);star(cx+cos(a)*r*.37,cy+sin(a)*r*.37,10,'#effcffaa')}
    ctx.restore();
    circle(cx,cy,r-10,null,'#f8a45c',4);circle(cx,cy,r-15,null,'#fff8df',1.8);
    for(let i=0;i<24;i++){const a=i*TW/24;circle(cx+cos(a)*r,cy+sin(a)*r,4,'#fff0b1','#8b724f',1)}
    for(const b of d.posts||[]){circle(b.x,b.y+4,b.r,'#315979','#2a4166',2);circle(b.x,b.y,b.r,'#edc56d','#705c65',2);circle(b.x,b.y,b.r*.66,'#89d9d5','#fff0c3',2)}
    // Charge stars bob individually; their shadows show the actual pickup position.
    for(const g of d.charges||[]){let yy=g.y+sin(time*5+g.id)*3;ellipse(g.x,g.y+12,13,5,'#46639340');glow(g.x,yy,32,'#ffdc726a');star(g.x,yy,17,'#ffcb55','#8d6534');star(g.x-1,yy-1,12,'#ffed8f');circle(g.x-4,yy-2,2,'#533e38');circle(g.x+4,yy-2,2,'#533e38');shine(g.x+17,yy-12,4,'#fff')}
    particles();
    for(const p of ps){const q=playerAt(p);if(p.alive)bumpAvatar(p,q.x,q.y)}
    badge(({ice:'ICE RING',rotating:'ROTATING RING',posts:'BUMPER POSTS'})[map]||'CANDY SKY RING',98,23,'#ffefbc',174);badge(ps.filter(p=>p.alive).length+' STILL IN',860,23,'#dbf7ff',166);
    const warn=(d.elapsed||0)>7,frac=r/235;
    rr(374,510,212,17,8,'#556986');rr(377,513,206*Math.max(0,Math.min(1,frac)),11,5,frac<.62?'#ff876f':'#f6c56d');text(warn?'RING SHRINKING!':'RING STABLE',480,500,12,'#172e53');
  }
  function trails(){
    base('#152d56','#162141');
    for(let i=0;i<9;i++){const x=(i*207)%W,y=(i*111)%H;glow(x,y,147,i%2?'#f993f320':'#54d9f323')}
    const cols=d.cols||48,rows=d.rows||27,size=W/cols;
    for(let x=0;x<W;x+=size)line([[x,0],[x,H]],'#7fb7d82a',1);
    for(let y=0;y<H;y+=size)line([[0,y],[W,y]],'#7fb7d82a',1);
    const grid=d.grid||[];
    for(let i=0;i<grid.length;i++)if(grid[i]){
      const x=i%cols*size,y=Math.floor(i/cols)*size,c=grid[i],right=i%cols<cols-1&&grid[i+1]===c,below=grid[i+cols]===c;
      if(low){rect(x+2,y+2,size-4,size-4,c);continue}
      // Continuous glowing ribbon with a bright square bead in each occupied tile.
      if(right)rect(x+13,y+size*.26,size*.63,size*.48,rgba(c,.58));
      if(below)rect(x+size*.26,y+13,size*.48,size*.63,rgba(c,.58));
      rect(x+1,y+1,size-2,size-2,rgba(c,.22));rr(x+3,y+3,size-6,size-6,4,rgba(c,.8),'#f7ffff78',1);
      rr(x+6,y+5,size-12,3,2,'#ffffff8c');
    }
    const inset=(d.inset||0)*size;
    if(d.map==='warp'){line([[3,80],[3,H-80]],'#98f3ff',4);line([[W-3,80],[W-3,H-80]],'#98f3ff',4);text('WARP',24,48,10,'#a8f6ff');text('WARP',W-24,H-48,10,'#a8f6ff')}
    if(inset){rect(0,0,W,inset,'#31244699');rect(0,H-inset,W,inset,'#31244699');rect(0,inset,inset,H-2*inset,'#31244699');rect(W-inset,inset,inset,H-2*inset,'#31244699');rr(inset,inset,W-2*inset,H-2*inset,6,null,'#f7adcd',3);}
    for(const item of d.trail_items||[]){const x=item.cell%cols*size+size/2,y=Math.floor(item.cell/cols)*size+size/2;
      circle(x,y,size*.42,item.kind==='shield'?'#8eefff':item.kind==='eraser'?'#d3a4ff':'#ffe393','#effbff',1.5);text(item.kind==='shield'?'S':item.kind==='eraser'?'E':'H',x,y,11,'#223650');}
    rr(3,3,W-6,H-6,13,null,'#9bd8ef',4);
    for(let i=0;i<12;i++){let x=12+i*85;rr(x,3,33,4,2,i%2?'#f29ed5':'#53e6e8');rr(x,H-6,33,3,2,i%2?'#53e6e8':'#f29ed5')}
    particles();badge((d.map==='warp'?'WARP CIRCUIT':d.map==='city'?'OBSTACLE CITY':'LIGHT CIRCUIT')+'  ·  '+ps.filter(p=>p.alive).length+' / '+ps.length,480,23,'#b3ebfd',223);
    for(const p of ps){
      if(!p.alive)continue;
      const q=playerAt(p),x=q.x,y=q.y,c=p.color,jump=Math.max(0,(p.party_pop||0)/.4),yy=y-9*sin(jump*PI);
      ellipse(x,y+9,15,7,'#050f22ba');glow(x,yy,31,rgba(c,.40));
      ctx.save();ctx.translate(x,yy);ctx.rotate(Math.atan2(p.trail_dy??0,p.trail_dx??1));
      // A chubby hover-scooter: dark wheels, colored deck, front light and fins.
      rr(-15,-12,29,24,9,'#10213a','#b9d7ec',1.5);
      rr(-14,-10,25,20,8,grad(-13,-9,13,11,[[0,'#f8fff7'],[.3,c],[1,c]]),'#1d304b',2);
      rr(-10,-12,12,5,2,'#14243d');rr(-10,7,12,5,2,'#14243d');
      poly([[6,-9],[16,-4],[16,4],[6,9]],c,'#17334e',1.5);
      rr(12,-5,5,10,3,'#f1ffff');rr(-16,-5,4,10,2,'#ffcabd');
      ctx.restore();
      // Tiny pilot visible on top of the steering deck.
      face(x-2,yy-8,9,c,p.trail_dx||0,sin(time*2.9+x*.07)>.996);
      if(p.id===S.you)rr(x-21,yy-22,42,43,10,null,'#fffce9',2);
      if(p.trail_shield)circle(x,yy,20,null,'#8cffff',2.5);meter(p,x,y+17,28,6,c);name(p,x,yy-30);
    }
  }
  function crystal(x,y,val,t,ttl){
    const bob=sin(t*4+x*.03)*3,yy=y+bob,jack=val===7,c=jack?'#ff87da':val===3?'#ffd46f':'#8ff4e1',deep=jack?'#a638ad':val===3?'#e69637':'#289cae',bright=jack?'#ffd9f6':val===3?'#fff6c5':'#edfffa',r=jack?17:13;
    glow(x,yy,r*2.8,rgba(c,jack?.43:.27));ellipse(x,yy+r,r*.95,5,'#102b455c');
    const q=[[x,yy-r],[x+r*.84,yy-r*.39],[x+r*.65,yy+r*.60],[x,yy+r],[x-r*.65,yy+r*.60],[x-r*.84,yy-r*.39]];
    poly(q,c,'#42647b',1.5);poly([[x,yy-r],[x+r*.84,yy-r*.39],[x,yy+1],[x-r*.84,yy-r*.39]],bright);
    poly([[x,yy+1],[x+r*.84,yy-r*.39],[x+r*.65,yy+r*.60],[x,yy+r]],deep);
    poly([[x,yy+1],[x-r*.84,yy-r*.39],[x-r*.65,yy+r*.60],[x,yy+r]],c);shine(x-r*.22,yy-r*.4,r*.25,'#fff');
    if(val>1){text(String(val),x,yy+5,13,jack?'#601979':'#613e25');shine(x+r,yy-r,r*.40,'#fff6d5')}
    if(jack){circle(x,yy,r+8,null,'#ffd3f2',2);ctx.beginPath();ctx.arc(x,yy,r+10,-PI/2,-PI/2+TW*Math.max(0,Math.min(1,(ttl||0)/7)));ctx.strokeStyle='#ff85cd';ctx.lineWidth=4;ctx.stroke()}
  }
  function gemAvatar(p,x,y){
    const c=p.color,step=p.party_move?sin(time*12+p.x*.07)*2:0,pop=(p.party_pop||0)>0,yy=y+(pop?-2:sin(time*6+p.x*.03)*1.4);
    ellipse(x,y+11,17,7,'#0d2e4b4a');
    if((p.party_dash_left||0)>0){let n=Math.hypot(p.party_fx||0,p.party_fy||0)||1;for(let i=3;i>0;i--)circle(x-(p.party_fx||0)/n*i*12,yy-(p.party_fy||0)/n*i*12,13-i*2,rgba(c,.32-i*.05))}
    line([[x-6,yy+6],[x-10,yy+13+step]],'#183b58',7);line([[x+6,yy+6],[x+10,yy+13-step]],'#183b58',7);
    circle(x-10,yy+12+step,4,c,'#183b58',1);circle(x+10,yy+12-step,4,c,'#183b58',1);
    rr(x-13,yy-7,26,19,8,c,'#183b58',2.3);
    circle(x-15,yy+4+step,5,'#fff5e7','#193b5a',1.5);circle(x+15,yy+4-step,5,'#fff5e7','#193b5a',1.5);
    // Big round explorer helmet and visible face.
    circle(x,yy-12,17,'#163957');circle(x,yy-12,14.7,c,'#edfaff',2);
    face(x,yy-12,11.8,c,p.party_fx||0,sin(time*3.7+x*.09)>.997,pop);
    rr(x-6,yy+5,12,5,2.5,'#fff6de','#365166',1);
    if(p.id===S.you)ellipse(x,y+12,22,8,null,'#fffce7',2.4);if(d.bank_mode)text('CARRY '+(p.gem_wallet||0),x,y+32,12,'#fff2c1');else if((p.gem_combo||0)>1)text('×'+p.gem_combo,x,y+31,12,'#fff2c1');meter(p,x,y+21,34,2.5,c);name(p,x,yy<80?yy+51:yy-35);
  }
  function gems(){
    const map=d.map||'rotation',theme=({ruins:['#baaa76','#6b654c'],ice:['#a1d9f2','#4d7599'],jungle:['#88be8b','#365b47'],bank:['#9c90bc','#584b81']})[map]||['#80aab3','#455d99'];base(...theme);
    if(!low)for(let x=0;x<W;x+=48)for(let y=0;y<H;y+=48){if((x/48+y/48)%2===0)rr(x+1,y+1,46,46,7,'#f3f4ed0c');circle(x+24,y+24,1.2,'#f2eed92d')}
    for(let i=0;i<6;i++){const x=(i*239+53)%W,y=(i*113+29)%H;glow(x,y,175,'#84f5be20')}
    // Softly lit rounded rock barriers are visibly solid at phone size.
    for(const b of d.walls||[]){
      rr(b.x+4,b.y+7,b.w,b.h,7,'#18314b82');rr(b.x,b.y,b.w,b.h,6,grad(b.x,b.y,b.x+b.w,b.y+b.h,[[0,'#d2dbed'],[.30,'#9dc5cb'],[1,'#637d9f']]),'#31516e',2.2);
      if(b.h>b.w){rr(b.x+3,b.y+4,5,b.h-8,2.5,'#f9f8e2aa');for(let y=b.y+26;y<b.y+b.h-5;y+=26)line([[b.x+5,y],[b.x+b.w-4,y]],'#56728f',2)}
      else{rr(b.x+5,b.y+3,b.w-10,5,2.5,'#f9f8e2aa');for(let x=b.x+26;x<b.x+b.w-5;x+=26)line([[x,b.y+5],[x,b.y+b.h-4]],'#56728f',2)}
    }
    if(d.bank_zone){const z=d.bank_zone;circle(z.x,z.y,z.r,'#303c6d','#ffe383',4);circle(z.x,z.y,z.r-7,null,'#ace9d0',2);text('BANK',z.x,z.y-4,16,'#fff3c3');text('DEPOSIT',z.x,z.y+12,10,'#b6eef1')}
    rr(5,5,W-10,H-10,14,null,'#d9f0dc',3);
    badge(({ruins:'ANCIENT RUINS',ice:'ICE MINE',jungle:'JUNGLE',bank:'CRYSTAL BANK'})[map]||'CRYSTAL GARDEN '+((d.variant||0)+1),480,25,'#d7fff4',205);badge('GOLD = 3  ·  PINK = 7',846,25,'#ffedbd',200);
    if(d.jackpot_clock!=null&&!d.gems?.some(g=>g.value===7))badge('JACKPOT '+Math.ceil(d.jackpot_clock)+'s',107,25,'#ffbbdf',174);
    if(d.gems?.some(g=>g.value===7))badge('JACKPOT LIVE!',107,25,'#ffabd9',174);
    for(const g of d.gems||[])crystal(g.x,g.y,g.value,time,g.ttl);particles();
    for(const p of ps)if(p.alive){const v=playerAt(p);gemAvatar(p,v.x,v.y)}
  }
  ctx.save();
  if(mode==='clash')clash();else if(mode==='trails')trails();else if(mode==='gems')gems();
  ctx.restore();
}
const api={draw,hint,actionLabel};root.ExtraParty=api;if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);
