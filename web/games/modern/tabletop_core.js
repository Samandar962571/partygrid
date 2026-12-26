/* Original tabletop artwork for PartyGrid. Rendering is canvas-only. */
(function(){
"use strict";
const W=960,H=540,PI=Math.PI;
const BALL_COLORS=['#f7f5ed','#ffd44f','#4994e6','#e7474e','#9a5ad0','#ff963d','#2ba77e','#692c3c','#212937','#ffd44f','#4994e6','#e7474e','#9a5ad0','#ff963d','#2ba77e','#692c3c'];
function fill(ctx,x,y,w,h,col){ctx.fillStyle=col;ctx.fillRect(x,y,w,h)}
function round(ctx,x,y,w,h,r,col,stroke=null,lw=1){ctx.beginPath();ctx.roundRect(x,y,w,h,r);if(col){ctx.fillStyle=col;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=lw;ctx.stroke()}}
function circle(ctx,x,y,r,col,stroke=null,lw=1){ctx.beginPath();ctx.arc(x,y,r,0,PI*2);if(col){ctx.fillStyle=col;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=lw;ctx.stroke()}}
function line(ctx,x,y,x1,y1,col,lw=1){ctx.strokeStyle=col;ctx.lineWidth=lw;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x1,y1);ctx.stroke()}
function txt(ctx,s,x,y,size=18,col='#ffffff',align='center',weight=700){ctx.fillStyle=col;ctx.font=weight+' '+size+'px system-ui,sans-serif';ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillText(String(s),x,y)}
function glow(ctx,x,y,r,col0,col1){const g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col0);g.addColorStop(1,col1);circle(ctx,x,y,r,g)}
function bg(ctx,base,accent1,accent2){fill(ctx,0,0,W,H,base);glow(ctx,160,70,500,accent1,'transparent');glow(ctx,800,480,530,accent2,'transparent');}
// Keep the expensive texture and board geometry off the hot render path where supported.
// Three logical-size layers cap memory; legacy/fake-canvas render tests use the direct fallback.
const staticLayers=new Map();
function staticLayer(ctx,key,painter){
  let layer=staticLayers.get(key);
  if(!layer){
    try{layer=typeof OffscreenCanvas==='function'?new OffscreenCanvas(W,H):typeof document!=='undefined'?document.createElement('canvas'):null;
      if(layer){layer.width=W;layer.height=H;painter(layer.getContext('2d'));if(staticLayers.size>=3)staticLayers.delete(staticLayers.keys().next().value);staticLayers.set(key,layer)}}catch{layer=null}
  }
  if(layer)ctx.drawImage(layer,0,0,W,H);else painter(ctx)
}
function motionOK(){return globalThis.PG_EFFECT_BUDGET!==false&&!globalThis.PG_REDUCED_MOTION&&!globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches}
function clockText(v){let t=Math.max(0,Math.ceil(Number(v)||0));return Math.floor(t/60)+':'+String(t%60).padStart(2,'0')}
function pname(S,id){return S.players.find(p=>p.id===id)?.name||'Player'}
function status(ctx,x,y,w,h,title,subtitle,col='#b5e8ff'){
  round(ctx,x,y,w,h,15,'#0d1725ed','#7192b94c',1.5);txt(ctx,title,x+w/2,y+h*.32,19,col);
  txt(ctx,subtitle,x+w/2,y+h*.72,13,'#e7e8ee', 'center',500)
}
function ball(ctx,b){
  const {x,y,n}=b,r=12;
  ctx.save();
  circle(ctx,x+2,y+3,r+1,'#051d19a8');
  ctx.beginPath();ctx.arc(x,y,r,0,PI*2);ctx.clip();
  const color=BALL_COLORS[n]||'#dedede';
  fill(ctx,x-r,y-r,2*r,2*r,n>8?'#f5f0df':color);
  if(n>8)fill(ctx,x-r,y-5,2*r,10,color);
  const fillLight=ctx.createRadialGradient(x-5,y-7,1,x+3,y+4,r+3);
  fillLight.addColorStop(0,'#ffffff91');fillLight.addColorStop(.4,'#ffffff0c');fillLight.addColorStop(1,'#00000072');
  circle(ctx,x,y,r,fillLight);
  ctx.restore();
  circle(ctx,x,y,r,null,'#ffffff25',.7);
  if(n!==0){circle(ctx,x,y,5.7,'#fffdf2');txt(ctx,n,x,y+.4,n>9?7.2:8.3,'#14212c')}
}
// The server alone resolves collisions; this helper previews the first
// cushion/ball contact and never determines a shot's result.
function aimPoint(S,id,fall){
  const p=S.players.find(q=>q.id===id);
  if(id===S.you&&!S.display&&S.localCursor&&Number.isFinite(S.localCursor.x)&&Number.isFinite(S.localCursor.y))return S.localCursor;
  if(p?.cursor_visible&&Number.isFinite(p.cursor_x)&&Number.isFinite(p.cursor_y))return {x:p.cursor_x,y:p.cursor_y};
  return fall;
}
function poolAim(cue,target,balls){
  let dx=target.x-cue.x,dy=target.y-cue.y,len=Math.hypot(dx,dy);
  if(len<10)return null;
  let ux=dx/len,uy=dy/len;
  let wall=Math.min(ux>0?(830-cue.x)/ux:ux<0?(130-cue.x)/ux:Infinity,uy>0?(434-cue.y)/uy:uy<0?(106-cue.y)/uy:Infinity);
  let hit=null,distance=Math.max(0,wall);
  for(const b of balls){if(!b.n||b.pocketed)continue;
    const px=b.x-cue.x,py=b.y-cue.y,proj=px*ux+py*uy,off=px*px+py*py-proj*proj;
    if(proj<=0||off>=576)continue;
    const at=proj-Math.sqrt(Math.max(0,576-off));
    if(at>=0&&at<distance){distance=at;hit=b}
  }
  return {ux,uy,distance,hit,power:Math.min(830,Math.max(130,len*2.25))/830};
}
function aimGraphic(ctx,S,cue,d){
  const target=aimPoint(S,d.turn,{x:620,y:270}),aim=poolAim(cue,target,d.balls||[]);
  if(!aim)return;
  const {ux,uy,distance,hit,power}=aim,x=cue.x,y=cue.y,ex=x+ux*distance,ey=y+uy*distance;
  const own=d.groups?.[d.turn],clear=!(d.balls||[]).some(b=>!b.pocketed&&(own==='solid'?b.n>=1&&b.n<=7:b.n>=9&&b.n<=15));
  const legalHit=hit&&(clear?hit.n===8:own==='solid'?hit.n>=1&&hit.n<=7:hit.n>=9&&hit.n<=15);
  const guide=legalHit?'#c8f5d6bc':hit?'#ffbd99cf':'#e4fff3a0';
  ctx.save();ctx.beginPath();ctx.roundRect(119,95,722,350,9);ctx.clip();
  ctx.lineCap='round';
  const cueLength=91+power*21;
  line(ctx,x-ux*cueLength,y-uy*cueLength,x-ux*(23+power*14),y-uy*(23+power*14),'#111b27',8);
  line(ctx,x-ux*cueLength,y-uy*cueLength,x-ux*32,y-uy*32,'#b3814b',6);
  line(ctx,x-ux*64,y-uy*64,x-ux*23,y-uy*23,'#e6d09e',4);
  line(ctx,x-ux*25,y-uy*25,x-ux*20,y-uy*20,'#e6f6ef',4);
  if(d.pool_hints!==false){
  ctx.setLineDash([5,8]);line(ctx,x+ux*14,y+uy*14,ex,ey,guide,2);ctx.setLineDash([]);
  circle(ctx,ex,ey,12,'#e5f8ec16',guide,2);
  if(hit){
    let nx=hit.x-ex,ny=hit.y-ey,n=Math.hypot(nx,ny)||1;
    ctx.setLineDash([4,5]);line(ctx,hit.x,hit.y,hit.x+nx/n*52,hit.y+ny/n*52,'#ffe1a8bd',2);ctx.setLineDash([]);
  }}
  ctx.restore();
  roundedPower(ctx,power);if(hit&&d.pool_hints!==false)txt(ctx,legalHit?'LEGAL FIRST BALL':'WRONG GROUP',480,467,11,legalHit?'#d6f8b9':'#ffb59d');
}
function roundedPower(ctx,power){
  round(ctx,382,478,196,13,6,'#0c1b22','#669b8460',1);
  const g=ctx.createLinearGradient(385,0,575,0);g.addColorStop(0,'#5fe3a2');g.addColorStop(.6,'#f5d267');g.addColorStop(1,'#f18879');
  round(ctx,385,481,Math.max(2,190*power),7,3.5,g);
  txt(ctx,'POWER',363,485,10,'#cadfd1','center',800);txt(ctx,Math.round(power*100)+'%',602,485,11,'#e6e9d5');
}
function pulseEvent(ctx,e,palette){
  if(!motionOK()||!e||!Number.isFinite(e.age)||e.age>1.35)return;
  const a=Math.max(0,1-e.age/1.35),x=e.x,y=e.y;
  if(Number.isFinite(x)&&Number.isFinite(y)){
    ctx.save();ctx.globalAlpha=a;circle(ctx,x,y,12+e.age*55,null,palette,2.4);
    for(let i=0;i<10;i++){const ang=i*Math.PI*.2;const r=16+e.age*(40+(i%3)*15);circle(ctx,x+Math.cos(ang)*r,y+Math.sin(ang)*r,2.5,palette)}
    ctx.restore();
  }
}
const POOL_SKINS={classic:['#298a64','#125a45','#83bf8a6e','#194c3e'],emerald:['#4fc6a8','#135e51','#9de5cb90','#215b46'],sapphire:['#378bca','#193f83','#acd2f790','#20396d'],ruby:['#bc5668','#682d46','#f3afba88','#5b293e']};
function poolBackground(ctx,theme){
  const palette=POOL_SKINS[theme]||POOL_SKINS.classic;bg(ctx,'#10202a','#205b406f','#143b537d');
  round(ctx,91,67,778,406,32,'#191012','#56382b',3);
  // grain, carved outer rim
  const wood=ctx.createLinearGradient(90,60,90,470);wood.addColorStop(0,'#bf8b50');wood.addColorStop(.23,'#784b2f');wood.addColorStop(.7,'#68412e');wood.addColorStop(1,'#b87940');
  round(ctx,99,75,762,390,27,wood,'#c2945e',1.5);
  for(let i=0;i<8;i++){line(ctx,104,79+i*3,856,79+i*3,'#eec08319',1);line(ctx,104,444+i*3,856,444+i*3,'#2a0e0e22',1);}
  round(ctx,113,89,734,362,18,palette[3],'#0c362c',3);
  const felt=ctx.createRadialGradient(420,235,15,470,270,435);felt.addColorStop(0,palette[0]);felt.addColorStop(1,palette[1]);round(ctx,118,94,724,352,10,felt,palette[2]);
  ctx.save();ctx.globalAlpha=.08;for(let i=0;i<100;i++){let x=124+(i*373)%709,y=98+(i*159)%342;line(ctx,x,y,x+9,y+3,'#eff5d5',.7)}ctx.restore();
  for(let x=209;x<840;x+=90){circle(ctx,x,84,2.5,'#ffe6bd');circle(ctx,x,456,2.5,'#ffe6bd')}
  [[118,94],[480,94],[842,94],[118,446],[480,446],[842,446]].forEach(([x,y])=>{circle(ctx,x,y,25,'#412c29','#98714b',2);circle(ctx,x,y,21,'#080c15');circle(ctx,x-3,y-3,15,'#101923')});
  line(ctx,270,120,270,420,'#d6ebc94a',1);circle(ctx,270,270,3,'#e8f2d5a0');circle(ctx,620,270,3,'#e8f2d5a0');
}
function pool(ctx,S){
  const d=S.data,theme=d.map||'classic';staticLayer(ctx,'pool-'+theme,q=>poolBackground(q,theme));
  for(const b of d.balls||[])if(!b.pocketed)ball(ctx,b);
  // The short falling-into-pocket animation is decorative; the server state owns pocket status.
  if(motionOK()&&d.event?.kind==='pocket'&&d.event.age<.32){const e=d.event,f=1-(e.age/.32);if(Number.isFinite(e.x)&&Number.isFinite(e.y)){ctx.save();ctx.globalAlpha=f;ctx.translate(e.x,e.y);ctx.scale(.4+.6*f,.4+.6*f);ball(ctx,{n:e.ball,x:0,y:0});ctx.restore()}}
  if(!d.moving&&S.phase==='playing'){
    const cue=d.balls?.find(b=>b.n===0);
    if(cue&&!cue.pocketed){
      const c=S.you===d.turn?'#f9d672':'#e7e9ee55';
      circle(ctx,cue.x,cue.y,18,null,c,1.8);
      ctx.save();ctx.setLineDash([5,6]);circle(ctx,cue.x,cue.y,23,null,c,1);ctx.restore();
      if(d.ball_in_hand){
        const q=aimPoint(S,d.turn,{x:cue.x,y:cue.y});
        const valid=q.x>=130&&q.x<=830&&q.y>=106&&q.y<=434&&![[118,94],[480,94],[842,94],[118,446],[480,446],[842,446]].some(([x,y])=>Math.hypot(q.x-x,q.y-y)<30)&&!(d.balls||[]).some(b=>b.n&&!b.pocketed&&Math.hypot(q.x-b.x,q.y-b.y)<25);
        circle(ctx,q.x,q.y,13,'#f7f1d977',valid?'#c5ffb0':'#ffad9b',2.7);
        txt(ctx,'BALL IN HAND · PLACE CUE',480,485,15,valid?'#cdf2b8':'#ffb59b');
      }else aimGraphic(ctx,S,cue,d);
    }
  }
  const ids=d.order||[];const remain=g=>(d.balls||[]).filter(b=>!b.pocketed&&(g==='solid'?b.n>=1&&b.n<=7:b.n>=9&&b.n<=15)).length;
  if(ids.length===2){
    status(ctx,16,10,245,49,pname(S,ids[0]),'SOLIDS · '+remain('solid')+' left',d.turn===ids[0]?'#ffd96b':'#adcadb');
    status(ctx,699,10,245,49,pname(S,ids[1]),'STRIPES · '+remain('stripe')+' left',d.turn===ids[1]?'#ffd96b':'#adcadb');
  }
  txt(ctx,'8 BALL CLUB',480,24,23,'#efe0b5');txt(ctx,d.moving?'BALLS ROLLING':d.ball_in_hand?pname(S,d.turn)+' TO PLACE CUE':S.you===d.turn?'YOUR TURN · AIM & SHOOT':pname(S,d.turn)+' TO SHOOT',480,47,13,'#b9d1c6','center',700);
  pulseEvent(ctx,d.event,d.event?.ball===0?'#f5a08d':'#e9d88e');
  if(d.event?.kind==='pocket'&&d.event.age<1.1){
    const e=d.event;ctx.save();ctx.globalAlpha=Math.max(0,1-e.age/1.1);round(ctx,401,82,158,24,12,'#122923ed');txt(ctx,e.ball?'POCKET!  +1':'SCRATCH',480,94,14,e.ball?'#9af6aa':'#f79d8c');ctx.restore();
  }
  if(!d.moving&&!d.ball_in_hand&&S.phase==='playing'){
    txt(ctx,'SIDE SPIN',216,465,11,'#b8decd');
    [-1,0,1].forEach((v,i)=>{const x=105+i*75,on=(d.pool_spin||0)===v;round(ctx,x+3,469,69,31,7,on?'#d9f5af':'#1a3437',on?'#edf9d2':'#658b88',1.5);txt(ctx,['LEFT','CENTER','RIGHT'][i],x+37,485,12,on?'#193b2c':'#d7eae2')});
  }
  if(d.pool_shot_limit&&!d.moving&&S.phase==='playing'){const remaining=Math.ceil(d.pool_shot_remaining||0);round(ctx,687,465,154,33,10,'#182e33',remaining<=5?'#ff9e80':'#9cc5ba',1.7);txt(ctx,'SHOT · '+remaining+'s',764,482,15,remaining<=5?'#ffb096':'#d4f8dd')}
  txt(ctx,d.notice||'',480,509,17,'#e5e7d5');
  txt(ctx,'First contact your group • Foul gives ball in hand • Early 8 loses',480,525,12,'#a6cfc4','center',500);
}
const PIECE_NAME={p:'Pawn',n:'Knight',b:'Bishop',r:'Rook',q:'Queen',k:'King'};
function piece(ctx,p,x,y,size){
  // Hand-drawn chess glyphs, robust to missing Unicode fonts.
  const white=p===p.toUpperCase(),k=p.toLowerCase(),ink=white?'#f5e3b1':'#28354a',edge=white?'#8c7448':'#0a1324',accent=white?'#fff7de':'#62798f';
  ctx.save();ctx.translate(x,y);ctx.scale(size/48,size/48);ctx.lineJoin='round';ctx.lineCap='round';
  const path=(pts,col=ink,st=edge,lw=2)=>{ctx.beginPath();pts.forEach(([a,b],i)=>i?ctx.lineTo(a,b):ctx.moveTo(a,b));ctx.closePath();ctx.fillStyle=col;ctx.fill();ctx.strokeStyle=st;ctx.lineWidth=lw;ctx.stroke()};
  round(ctx,-18,13,36,7,2,ink,edge,2);round(ctx,-16,8,32,8,2,ink,edge,2);
  let branch=[];
  if(k==='p'){path([[-12,10],[-7,4],[-5,-3],[5,-3],[7,4],[12,10]]);circle(ctx,0,-9,8.3,ink,edge,2)}
  else if(k==='r'){path([[-13,10],[-9,1],[-9,-9],[-14,-9],[-14,-19],[-8,-19],[-8,-14],[-3,-14],[-3,-19],[3,-19],[3,-14],[8,-14],[8,-19],[14,-19],[14,-9],[9,-9],[9,1],[13,10]]);line(ctx,-9,-8,9,-8,accent,2)}
  else if(k==='n'){path([[-13,10],[-9,3],[-7,-8],[-14,-6],[-11,-14],[0,-22],[8,-17],[13,-7],[13,10]]);circle(ctx,1,-13,2,accent);line(ctx,-13,-6,-6,-6,edge,1.5)}
  else if(k==='b'){path([[-14,10],[-8,1],[-9,-5],[-6,-14],[0,-20],[6,-14],[9,-5],[8,1],[14,10]]);circle(ctx,0,-20,2.5,accent,edge,1);line(ctx,3,-13,-2,-6,edge,2)}
  else if(k==='q'){path([[-15,10],[-11,2],[-15,-14],[-6,-5],[0,-18],[6,-5],[15,-14],[11,2],[15,10]]);[-15,0,15].forEach((q,i)=>circle(ctx,q,i===1?-20:-16,3.4,ink,edge,1.3));line(ctx,-10,1,10,1,accent,2)}
  else if(k==='k'){path([[-14,10],[-9,2],[-10,-10],[-6,-15],[6,-15],[10,-10],[9,2],[14,10]]);line(ctx,0,-22,0,-13,ink,4);line(ctx,-6,-19,6,-19,ink,4);line(ctx,-9,-5,9,-5,accent,2)}
  ctx.restore();
}
function chess(ctx,S){
  const d=S.data,b=d.board||[],bx=264,by=54,bs=54;
  const themes={classic:['#ecd1a2','#8f644b','#50352a','#d3a775'],wood:['#e1b77d','#79503b','#4a322b','#d5a064'],marble:['#e5ebeb','#6e898d','#41565a','#c5d7dc'],midnight:['#bdcde4','#314e77','#1d2b46','#9bb9de']},theme=themes[d.map]||themes.classic;
  staticLayer(ctx,'chess-'+(d.map||'classic'),q=>{bg(q,'#211a22','#6b493c7f','#172f426b');round(q,bx-13,by-13,458,458,15,theme[2],theme[3],3)});
  const [light,dark]=theme,turn=d.side==='w'?d.white:d.black,hover=aimPoint(S,turn,null);
  const hx=hover?Math.floor((hover.x-bx)/bs):-1,hy=hover?Math.floor((hover.y-by)/bs):-1;
  for(let r=0;r<8;r++)for(let c=0;c<8;c++){
    const i=r*8+c,x=bx+c*bs,y=by+r*bs;
    fill(ctx,x,y,bs,bs,(r+c)%2?dark:light);
    if(d.last?.includes(i))fill(ctx,x,y,bs,bs,'#eacb6681');
    if(i===d.selected){fill(ctx,x,y,bs,bs,'#78c4b7ae');round(ctx,x+2,y+2,bs-4,bs-4,5,null,'#215f57',3)}
    if(d.check&&b[i]===(d.side==='w'?'K':'k')){fill(ctx,x,y,bs,bs,'#db6670ab');round(ctx,x+2,y+2,bs-4,bs-4,5,null,'#fa8587',3)}
    if(d.chess_hints!==false&&d.legal?.includes(i)){if(b[i]===' ')circle(ctx,x+27,y+27,9,'#2655429b','#d9fcef6e',1);else circle(ctx,x+27,y+27,23,null,'#1f604daf',4)}
    if(c===hx&&r===hy&&S.phase==='playing')round(ctx,x+2,y+2,bs-4,bs-4,5,null,d.legal?.includes(i)?'#e7fff1':'#fff2cf',2.4);
    if(b[i]&&b[i]!==' ')piece(ctx,b[i],x+27,y+27,48)
    if(c===0)txt(ctx,8-r,x+6,y+7,9,(r+c)%2?'#f5ddb2':'#754d35','left',600);
    if(r===7)txt(ctx,'abcdefgh'[c],x+47,y+47,9,(r+c)%2?'#f5ddb2':'#754d35','right',600);
  }
  txt(ctx,'CHESS CLUB',480,18,24,'#ffe2ad');
  if(d.move_count)txt(ctx,'MOVE '+d.move_count,240,18,12,'#c9b48d');
  status(ctx,24,65,216,70,pname(S,d.white),'WHITE'+(d.side==='w'?' · TURN':'')+(d.chess_clock_limit?' · '+clockText(d.chess_clock?.w):''),d.side==='w'?'#ffef9c':'#c6b99d');
  status(ctx,24,143,216,70,pname(S,d.black),'BLACK'+(d.side==='b'?' · TURN':'')+(d.chess_clock_limit?' · '+clockText(d.chess_clock?.b):''),d.side==='b'?'#ffef9c':'#d3ddf3');
  round(ctx,24,226,216,196,16,'#251e26','#ab8a6255');txt(ctx,'CAPTURED',132,246,14,'#cbaa7e');
  (d.captured||[]).slice(0,30).forEach((p,i)=>piece(ctx,p,46+(i%6)*33,279+Math.floor(i/6)*32,28));
  round(ctx,723,65,216,148,16,'#251e26','#ab8a6255');
  if(d.chess_history?.length){
    txt(ctx,'RECENT MOVES',831,86,14,'#f6d3a1');
    d.chess_history.slice(-4).forEach((v,i)=>txt(ctx,Math.ceil(v.ply/2)+'. '+v.move,831,114+i*23,11,'#e7d9cd','center',500));
  }else{
    txt(ctx,'HOW TO PLAY',831,86,14,'#f6d3a1');
    ['Select your piece.','Tap a marked square.','Checkmate wins.','Choose promotion.'].forEach((s,i)=>txt(ctx,s,831,114+i*23,13,'#e7d9cd','center',500));
  }
  if(d.selected!==null&&d.selected!==undefined&&b[d.selected]){let p=b[d.selected];round(ctx,723,229,216,92,16,'#352b35','#93c4ac55');piece(ctx,p,760,275,48);txt(ctx,PIECE_NAME[p.toLowerCase()],804,261,16,'#f1e9d7','left');txt(ctx,d.legal.length+' legal moves',804,286,12,'#bfe3c9','left')}
  if(d.last_text){round(ctx,723,334,216,76,13,'#302832','#ab8a6255');txt(ctx,'LAST MOVE',831,352,12,'#d6b887');txt(ctx,d.last_text,831,373,13,'#eee3d6');txt(ctx,d.check?'CHECK!':(d.side==='w'?'White':'Black')+' to play',831,395,13,d.check?'#ff998e':'#b9d5c2')}
  if(d.promotion_pending){
    txt(ctx,'PROMOTE PAWN',831,416,13,'#e7f1ca');
    const choices=['q','r','b','n'];choices.forEach((ch,i)=>{let x=724+i*53;round(ctx,x,420,51,50,7,'#496255','#b9dab3',1.8);piece(ctx,d.side==='w'?ch.toUpperCase():ch,x+25.5,443,36);txt(ctx,ch.toUpperCase(),x+25,465,9,'#d5e8d0')});
  }
  if(d.draw_offer){round(ctx,22,440,216,45,10,'#4f4330','#edd9a3');txt(ctx,'DRAW OFFER',130,451,12,'#f7e4b0');txt(ctx,pname(S,d.draw_offer)+' offers',130,471,13,'#f5e9cf')}
  txt(ctx,d.notice||'',480,517,16,'#ffe7be');
}
const RINK_SKINS={classic:['#edfaff','#c8e9f5','#f3f2ff','#80b6cc'],neon:['#cee8ff','#98c4ea','#ffe8ef','#6f96e5'],ice:['#f5fcff','#c1eef7','#e8fbff','#9ae2f0'],space:['#ced5f6','#a8b5dd','#d4bdea','#8d9cde']};
function hockeyBackground(ctx,theme){
  const palette=RINK_SKINS[theme]||RINK_SKINS.classic;bg(ctx,'#102537','#144d7d7d','#481c5c7d');
  round(ctx,49,57,862,426,38,'#10182a','#71c9ec77',3);
  const ice=ctx.createLinearGradient(68,76,892,464);ice.addColorStop(0,palette[0]);ice.addColorStop(.52,palette[1]);ice.addColorStop(1,palette[2]);
  round(ctx,68,76,824,388,25,ice,palette[3],2);
  ctx.save();ctx.beginPath();ctx.roundRect(68,76,824,388,25);ctx.clip();
  let l=ctx.createLinearGradient(69,0,480,0);l.addColorStop(0,'#2375d128');l.addColorStop(1,'#2375d100');fill(ctx,68,76,412,388,l);
  let rr=ctx.createLinearGradient(480,0,892,0);rr.addColorStop(0,'#dc567500');rr.addColorStop(1,'#dc567528');fill(ctx,480,76,412,388,rr);ctx.restore();
  // Center face-off circle, lines and goal creases.
  line(ctx,480,77,480,463,'#d15b65a8',3);
  circle(ctx,480,270,59,null,'#ca637b91',3);circle(ctx,480,270,5,'#ca637b');
  [190,770].forEach(x=>{circle(ctx,x,177,31,null,'#4e8bb966',2);circle(ctx,x,363,31,null,'#4e8bb966',2)});
  ctx.save();ctx.strokeStyle='#507c9b52';ctx.lineWidth=2;
  for(let y=94;y<450;y+=35)for(let x=85;x<880;x+=35){ctx.beginPath();ctx.arc(x,y,.7,0,PI*2);ctx.stroke()}ctx.restore();
  round(ctx,47,166,26,208,9,'#5a8ad4','#e7f2ff',2);round(ctx,887,166,26,208,9,'#e17188','#fff1f4',2);
  for(let y=178;y<371;y+=13){line(ctx,51,y,71,y,'#f5ffff8c');line(ctx,889,y,909,y,'#fff4fa8c')}
  if(theme==='space'){for(let i=0;i<28;i++){let x=87+i*197%770,y=92+i*127%350;circle(ctx,x,y,i%3===0?2:1,'#ffffff7a')}}
  if(theme==='neon'){round(ctx,69,77,822,386,24,null,'#d990ff90',2)}
}
function hockey(ctx,S,positions){
  const d=S.data,theme=d.map||'classic',mr=d.mallet_radius||26,limit=d.goal_limit||7;
  staticLayer(ctx,'hockey-'+theme,q=>hockeyBackground(q,theme));
  for(const p of S.players){
    const v=positions?.[p.id]||p,x=v.x,y=v.y;if(!Number.isFinite(x)||!Number.isFinite(y))continue;
    const color=p.color||'#71c9ec',gr=ctx.createRadialGradient(x-mr*.27,y-mr*.31,2,x,y,mr+4);gr.addColorStop(0,'#ffffff');gr.addColorStop(.18,color);gr.addColorStop(1,'#172239');
    circle(ctx,x+3,y+5,mr+1,'#25435d55');circle(ctx,x,y,mr,gr,color,2);circle(ctx,x,y,mr*.58,'#26304c');circle(ctx,x,y,mr*.42,color,'#d0e7ee',.9);
    txt(ctx,p.name,x,y-mr-11,14,'#1b3553');
  }
  const b=d.puck;
  if(b){
    const speed=Math.hypot(b.vx||0,b.vy||0);
    if(motionOK()&&speed>180&&!d.serve_remaining){ctx.save();ctx.lineCap='round';const dx=(b.vx||0)/speed,dy=(b.vy||0)/speed;for(let i=5;i>0;i--){ctx.globalAlpha=(6-i)*.055;line(ctx,b.x-dx*i*8,b.y-dy*i*8,b.x-dx*i*6,b.y-dy*i*6,d.power_puck?'#d57625':'#355d83',13-i)}ctx.restore()}
    circle(ctx,b.x+2,b.y+4,14,'#243d5a65');circle(ctx,b.x,b.y,13,d.power_puck?'#b85626':'#17243c',d.power_puck?'#fff19c':'#6b82a0',1.5);circle(ctx,b.x-3,b.y-3,4.5,d.power_puck?'#ffd197':'#718ba5');circle(ctx,b.x,b.y,10,null,'#cedce433',1)}
  const ids=d.order||[],p1=S.players.find(p=>p.id===ids[0]),p2=S.players.find(p=>p.id===ids[1]);
  if(p1&&p2){
    status(ctx,53,6,245,47,p1.name,'GOALS · '+p1.score,p1.color);
    status(ctx,662,6,245,47,p2.name,'GOALS · '+p2.score,p2.color);
    txt(ctx,p1.score+' : '+p2.score,480,21,27,'#e4f6ff');const velocity=Math.hypot(b?.vx||0,b?.vy||0);txt(ctx,d.power_puck?'MATCH POINT · POWER PUCK':d.match_point?'MATCH POINT':velocity>550?'FAST RALLY':velocity>200?'RALLY':'FACE OFF',480,44,11,d.match_point||velocity>550?'#ffd1a0':'#b4deef');
  }
  if(d.event?.kind==='wall')pulseEvent(ctx,d.event,'#a2ecff');
  if(d.event?.kind==='goal'&&d.event.age<1.6){
    pulseEvent(ctx,d.event,d.event.color||'#6ab9dd');
    ctx.save();ctx.globalAlpha=Math.min(1,Math.max(.0,(1.6-d.event.age)*2));round(ctx,307,177,346,82,19,'#12253be8','#d0f1ff',2.5);txt(ctx,'GOAL!',480,202,30,'#e7fbff');txt(ctx,d.event.name+' scores',480,234,16,d.event.color||'#c2efff');ctx.restore();
  }
  if(d.serve_remaining>0){round(ctx,390,294,180,31,15,'#1a3256de');txt(ctx,'SERVE IN '+Math.ceil(d.serve_remaining),480,310,16,'#eef6ff');}
  txt(ctx,'AIR HOCKEY  /  FIRST TO '+limit+' · '+theme.toUpperCase(),480,503,21,'#dfeeff');
  txt(ctx,d.notice||'Move to hit the puck',480,524,13,'#a6c5de','center',500);
}
const ExtraTable={
 poolAim,
 draw(ctx,S,positions,time){if(S.mode==='pool')pool(ctx,S);else if(S.mode==='chess')chess(ctx,S);else if(S.mode==='hockey')hockey(ctx,S,positions)},
 hint(S){const d=S.data||{};if(S.mode==='pool')return d.moving?'Rolling…':d.ball_in_hand?(S.you===d.turn?'YOUR TURN · Place the cue ball on a free spot.':pname(S,d.turn)+' places the cue ball.'):S.you===d.turn?'YOUR TURN · Tap an aim point (farther = stronger), then pocket your group. Side spin is below the table.':pname(S,d.turn)+' to shoot · '+(d.notice||'');if(S.mode==='chess'){const turn=d.side==='w'?d.white:d.black;if(d.promotion_pending)return d.promotion_pending.player===S.you?'Choose your promotion piece.':'Waiting for promotion choice.';return (turn===S.you?(d.chess_hints===false?'YOUR TURN · Select piece, then target square.':'YOUR TURN · Select piece, then marked square.'):pname(S,turn)+' to move.')+(d.check?' Check!':'')}if(S.mode==='hockey')return d.match_point?'MATCH POINT · '+(d.power_puck?'Power puck!':'One more goal!'):d.notice?.startsWith('First to ')?'Move your mallet on your half. First to '+(d.goal_limit||7)+' goals!':(d.notice||'Move your mallet on your half. First to '+(d.goal_limit||7)+' goals!');return '';}
};
globalThis.ExtraTable=ExtraTable;if(typeof module!=='undefined')module.exports=ExtraTable;
})();
