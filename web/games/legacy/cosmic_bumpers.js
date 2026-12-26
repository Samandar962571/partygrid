/* Original Cosmic Bumpers vector paint party — ES5/TV-safe animation. */
(function(root){
'use strict';
var W=960,H=540,TAU=Math.PI*2,TEAMS=['#5bd9ec','#ff8797'];
var THEMES={
 nebula:{sky:['#232053','#111b39'],bed:'#1e2a54',base:['#28345a','#303c64'],edge:'#6e90df',wall:['#7778b7','#586cb1','#8b70b5'],bumper:'#b695fa',ink:'#e8f0ff',panel:'#1d264a'},
 candy:{sky:['#f3afc7','#b477a8'],bed:'#915d90',base:['#c887a8','#d391b0'],edge:'#ffe1bf',wall:['#ef9f88','#f8bc76','#a88dd2'],bumper:'#ffda9b',ink:'#fff5dd',panel:'#74496e'},
 belt:{sky:['#131d39','#342948'],bed:'#363850',base:['#4b4a67','#3d3f58'],edge:'#b8afe7',wall:['#9887b2','#697d9f','#c1a595'],bumper:'#d7bdff',ink:'#fff5d9',panel:'#302c4b'},
 moon:{sky:['#424975','#181b35'],bed:'#64718d',base:['#8993ac','#7d87a4'],edge:'#c7e5f5',wall:['#a2bed2','#9bafc2','#c5cbd8'],bumper:'#e9f2ff',ink:'#effaff',panel:'#283551'},
 orbit:{sky:['#176167','#173652'],bed:'#244966',base:['#2d5d72','#346779'],edge:'#8addd5',wall:['#62a9bc','#76c3ac','#698dc1'],bumper:'#8be2d6',ink:'#e2faff',panel:'#1c455e'}
};
function draw(ctx,S,positions,time){
 positions=positions||{};time=time||0;var low=root.PG_EFFECT_BUDGET===false||(root.matchMedia&&root.matchMedia('(prefers-reduced-motion: reduce)').matches);if(low)time=0;
 var d=S.data||{},ps=S.players||[],theme=THEMES[d.map]||THEMES.nebula,me=null,pBy={},i,j;
 var cols=d.cols||20,rows=d.rows||10,cw=d.cw||46,ch=d.ch||42,x0=d.x0||20,y0=d.y0||68;
 for(i=0;i<ps.length;i++){pBy[ps[i].id]=ps[i];if(ps[i].id===S.you)me=ps[i]}
 function rect(x,y,w,h,col){ctx.fillStyle=col;ctx.fillRect(x,y,w,h)}
 function rr(x,y,w,h,r,col,stroke,n){r=Math.max(0,Math.min(r,w/2,h/2));ctx.beginPath();ctx.moveTo(x+r,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w,y+r);ctx.lineTo(x+w,y+h-r);ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x,y+h-r);ctx.lineTo(x,y+r);ctx.quadraticCurveTo(x,y,x+r,y);ctx.closePath();if(col){ctx.fillStyle=col;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=n||1;ctx.stroke()}}
 function dot(x,y,r,col,stroke,n){ctx.beginPath();ctx.arc(x,y,Math.max(.1,r),0,TAU);if(col){ctx.fillStyle=col;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=n||1;ctx.stroke()}}
 function ell(x,y,rx,ry,col,stroke,n){ctx.save();ctx.translate(x,y);ctx.scale(1,ry/Math.max(.1,rx));dot(0,0,rx,col,stroke,n);ctx.restore()}
 function line(pts,col,n){var k;ctx.beginPath();for(k=0;k<pts.length;k++){if(k)ctx.lineTo(pts[k][0],pts[k][1]);else ctx.moveTo(pts[k][0],pts[k][1])}ctx.strokeStyle=col;ctx.lineWidth=n||1;ctx.lineCap='round';ctx.lineJoin='round';ctx.stroke()}
 function poly(pts,col,stroke,n){var k;ctx.beginPath();for(k=0;k<pts.length;k++){if(k)ctx.lineTo(pts[k][0],pts[k][1]);else ctx.moveTo(pts[k][0],pts[k][1])}ctx.closePath();ctx.fillStyle=col;ctx.fill();if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=n||1;ctx.stroke()}}
 function label(t,x,y,size,col,align){ctx.fillStyle=col||'#fff5e4';ctx.font='bold '+Math.round(size||16)+'px Arial,sans-serif';ctx.textAlign=align||'center';ctx.textBaseline='middle';ctx.fillText(String(t),x,y)}
 function grad(x,y,x2,y2,a,b){var g=ctx.createLinearGradient(x,y,x2,y2);g.addColorStop(0,a);g.addColorStop(1,b);return g}
 function star(x,y,r,col,stroke){var pts=[],k,a,rad;for(k=0;k<10;k++){a=k*Math.PI/5-Math.PI/2;rad=k%2?r*.46:r;pts.push([x+Math.cos(a)*rad,y+Math.sin(a)*rad])}poly(pts,col,stroke,1.4)}
 function colorFor(p){return d.teamMode&&p&&p.team!==undefined?TEAMS[p.team]:(p&&p.color)||'#92adcf'}
 function at(p){var q=positions[p.id]||p;return{x:typeof q.x==='number'?q.x:p.x,y:typeof q.y==='number'?q.y:p.y}}
 function chip(t,x,y,w,col){rr(x-w/2,y-15,w,30,8,theme.panel,col||theme.edge,1.5);label(t,x,y,16,col||theme.ink)}
 function meter(x,y,w,h,v,col){rr(x,y,w,h,h/2,'#172742');if(v>0)rr(x,y,Math.min(w,Math.max(2,w*v)),h,h/2,col);rr(x,y,w,h,h/2,null,'rgba(238,255,255,.35)',1)}
 function background(){
   rect(0,0,W,H,grad(0,0,0,H,theme.sky[0],theme.sky[1]));
   for(var k=0;k<28;k++){var x=(k*169+19)%W,y=(k*83+13)%H;dot(x,y,k%5===0?2.2:1.2,'rgba(250,244,255,.32)')}
   rr(x0-8,y0-8,cols*cw+16,rows*ch+16,16,theme.bed,theme.edge,4);
   rr(x0-3,y0-3,cols*cw+6,rows*ch+6,8,null,'rgba(255,255,255,.25)',1.2);
 }
 function floor(){
   var k,x,y,owner,p,col,b={},tiles=d.tiles||[];
   for(k=0;k<(d.blocked||[]).length;k++)b[d.blocked[k]]=1;
   for(k=0;k<cols*rows;k++){
     x=x0+(k%cols)*cw;y=y0+Math.floor(k/cols)*ch;
     if(b[k]){rect(x+1,y+1,cw-2,ch-2,theme.bed);continue}
     owner=tiles[k];p=owner!==null&&owner!==undefined?pBy[owner]:null;col=p?colorFor(p):theme.base[(k+Math.floor(k/cols))%2];
     rect(x+1,y+1,cw-2,ch-2,col);
     rect(x+2,y+2,cw-4,3,p?'rgba(255,255,255,.23)':'rgba(255,255,255,.06)');
     rect(x+2,y+ch-4,cw-4,2,'rgba(10,22,47,.12)');
     if(p){dot(x+cw-10,y+9,2.4,'rgba(255,255,255,.57)');if((k%3)===0)line([[x+8,y+ch-10],[x+14,y+ch-10]],'rgba(255,255,255,.27)',1.5)}
     else dot(x+cw/2,y+ch/2,1.3,'rgba(255,255,255,.19)');
   }
 }
 function zones(){
   var a=d.zones||[],z,k,p;
   for(k=0;k<a.length;k++){
     z=a[k];p=pBy[z.owner];dot(z.x,z.y,z.r,'rgba(14,23,53,.28)',z.cooldown>0?'#8699b4':'#fff0a3',3);
     if(z.charge>0){ctx.beginPath();ctx.arc(z.x,z.y,z.r+4,-Math.PI/2,-Math.PI/2+TAU*Math.min(1,z.charge/1.4));ctx.strokeStyle=p?colorFor(p):'#fff0a3';ctx.lineWidth=6;ctx.stroke()}
     rr(z.x-39,z.y-z.r-17,78,20,5,theme.panel);label(z.cooldown>0?'RECHARGE':'ZONE +4',z.x,z.y-z.r-7,12,theme.ink);
   }
 }
 function walls(){
   var a=d.walls||[],k,b,col,u,v;
   for(k=0;k<a.length;k++){
      b=a[k];col=theme.wall[b.style%3]||theme.wall[0];
      rr(b.x+3,b.y+4,b.w-5,b.h-3,9,'rgba(15,22,42,.38)');
      rr(b.x+2,b.y+1,b.w-4,b.h-5,9,col,'#35466a',2.5);
      rr(b.x+7,b.y+5,b.w-14,b.h-14,6,'rgba(255,255,255,.18)','rgba(255,255,255,.22)',1.5);
      for(u=b.x+14;u<b.x+b.w-10;u+=26){dot(u,b.y+12,3.4,'rgba(255,255,255,.44)');dot(u,b.y+b.h-15,3.3,'rgba(28,35,71,.25)')}
      for(v=b.y+24;v<b.y+b.h-18;v+=17)line([[b.x+10,v],[b.x+b.w-11,v]],'rgba(28,35,71,.13)',1.3);
   }
 }
 function bumpers(){
   var a=d.bumpers||[],k,b,x,y,r,ang,u;
   for(k=0;k<a.length;k++){
     b=a[k];x=b.x;y=b.y;r=b.r||27;
     // Motion guide: a soft dashed lane shows where the rubber puck slides.
     if(b.ampX)line([[b.baseX-b.ampX,b.baseY],[b.baseX+b.ampX,b.baseY]],'rgba(225,245,255,.17)',2);
     else if(b.ampY)line([[b.baseX,b.baseY-b.ampY],[b.baseX,b.baseY+b.ampY]],'rgba(225,245,255,.17)',2);
     ell(x+4,y+8,r+3,10,'rgba(15,24,52,.42)');
     dot(x,y,r+2,'#354e70',theme.edge,2);
     dot(x,y,r-3,theme.bumper,'#e9f7fd',2);
     dot(x,y,r-11,theme.panel,'#b0e8ec',2);
     for(u=0;u<6;u++){ang=u*TAU/6+time*.9;dot(x+Math.cos(ang)*(r-6),y+Math.sin(ang)*(r-6),2.7,'rgba(255,255,255,.83)')}
     dot(x,y,7,'#f0fbff');label('•',x,y-1,18,'#324e72');
   }
 }
 function pickups(){
   var a=d.pickups||[],k,p,x,y,bob;
   for(k=0;k<a.length;k++){p=a[k];x=p.x;bob=Math.sin(time*4+k*1.9)*3;y=p.y+bob;
      ell(x,p.y+13,16,5,'rgba(15,27,48,.36)');dot(x,y,19,'rgba(245,250,239,.22)','#e4ffe7',1.3);
      if(p.kind==='rainbow'){
        dot(x,y,14,'#ffe5aa','#384d78',1.8);line([[x-8,y-6],[x+8,y-6]],'#ff91a5',4);line([[x-9,y],[x+9,y]],'#70ebcd',4);line([[x-8,y+6],[x+8,y+6]],'#89b9f5',4);
      }else if(p.kind==='battery'){
        rr(x-10,y-14,20,28,4,'#aff7d7','#365573',1.8);rr(x-5,y-17,10,4,1,'#ebffdf');poly([[x+2,y-10],[x-6,y+1],[x,y+1],[x-2,y+10],[x+8,y-2],[x+2,y-2]],'#386c70');
      }else star(x,y,15,'#ffe49b','#ac795b');
   }
 }
 function toy(p){
   var q=at(p),x=q.x,y=q.y,a=p.heading||0,col=colorFor(p),own=p.id===S.you,k,shift=p.bumpFlash>0?Math.sin(time*35)*1.5:0;
   ell(x+3,y+8,26,12,'rgba(10,22,44,.45)');
   if(own)dot(x,y,31,null,'#fff6bd',3);
   if(p.wideTime>0)dot(x,y,34+Math.sin(time*6)*2,null,'#f5ecab',2.5);
   if(p.zoomTime>0){line([[x-Math.cos(a)*22,y-Math.sin(a)*22],[x-Math.cos(a)*41,y-Math.sin(a)*41]],'#a4f8fb',6)}
   if(p.popFlash>0)dot(x,y,31+(1-p.popFlash/.6)*58,null,'rgba(255,247,220,.6)',3);
   ctx.save();ctx.translate(x,y);ctx.rotate(a);
   // A friendly circular toy with wide rubber roller wheels and a paint tub,
   // not a real vehicle or weapon. Bright front smile and rounded bumper rim.
   rr(-24,-20,48,40,13,'#263d5c','#1a2d50',2.5);
   rr(-19,-15,38,30,10,grad(-14,-15,16,15,col,'#446887'),'#f9fbef',1.8);
   for(k=0;k<4;k++){var xx=k%2?12:-12,yy=k<2?-20:15;rr(xx-7,yy,14,6,3,'#243951','#708ba6',1.4)}
   // Soft rear floor roller leaves a paint-mark trail on the tiles.
   rr(-27,-12,9,24,4,col,'#eafff5',1.2);line([[-24,-9],[-24,9]],'rgba(255,255,255,.45)',2.2);
   dot(0,0,13,col,'#24415e',2);ell(0,-5,7,3,'rgba(255,255,255,.53)');
   rr(11,-10,9,20,4,'#eff9ec','#496c81',1.2);dot(15,-5+shift,2.2,'#253a56');dot(15,5+shift,2.2,'#253a56');
   ctx.restore();
   var name=String(p.name||'Player').slice(0,13),w=Math.min(127,Math.max(48,name.length*7+16)),tx=Math.max(w/2+3,Math.min(W-w/2-3,x)),ty=Math.max(y0+9,Math.min(y0+rows*ch-7,y-31));
   rr(tx-w/2,ty-10,w,20,7,'#24354e',own?'#fff2bd':col,1.4);label(name,tx,ty,12,'#ffffff');
   meter(x-15,y+25,30,5,1-Math.min(1,(p.popCooldown||0)/3.0),(p.popCooldown||0)>.1?'#82bddc':'#a5f9da');
   if(p.feedbackTime>.05&&p.feedback){
      var text=String(p.feedback),fy=Math.max(52,ty-24),fw=Math.max(79,Math.min(144,text.length*7+13));
      ctx.save();ctx.globalAlpha=Math.min(1,p.feedbackTime*3.5);rr(tx-fw/2,fy-11,fw,23,8,'#21354f','#d8fff0',1.1);label(text,tx,fy,13,'#fff5c3');ctx.restore();
   }
 }
 function effects(){
   var a=(d.effects||[]).slice(low?-5:-14),k,e,life,r,g,ang,x,y,n;
   for(k=0;k<a.length;k++){
     e=a[k];life=Math.max(0,Math.min(1,e.life/(e.maxlife||.65)));r=20+(1-life)*(e.kind==='pop'?78:44);
     ctx.save();ctx.globalAlpha=life*.8;
     if(e.kind==='star'){for(g=0;g<5;g++){ang=g*TAU/5+time*1.5;star(e.x+Math.cos(ang)*r,e.y+Math.sin(ang)*r,8*life+2,'#fff4b8')}}
     else{
       // Paint drops are local decorative splats, no travel or hit simulation.
       dot(e.x,e.y,r,null,e.color||'#b3f9d6',4);
       n=low?0:e.kind==='pop'?6:4;
       for(g=0;g<n;g++){ang=g*TAU/n+(e.x%11)*.2;x=e.x+Math.cos(ang)*r;y=e.y+Math.sin(ang)*r;ell(x,y,5+life*3,4+life*2,e.color||'#d8fff2')}
       if(e.kind==='tag')star(e.x,e.y,16*life+3,'#fff0af','#7a6685');
     }
     ctx.restore();
   }
 }
 function hud(){
   var sorted=ps.slice().sort(function(a,b){return(b.score||0)-(a.score||0)}),lead=sorted[0],goal=d.teamMode?'TEAM PAINT':'PAINT + TAGS';
   rr(13,8,240,40,10,theme.panel,theme.edge,1.8);label(String(d.mapName||'Cosmic Bumpers').toUpperCase(),133,28,16,theme.ink);
   rr(316,8,328,40,10,theme.panel,theme.edge,1.8);
   if(d.teamMode){
      var totals=[0,0],k;for(k=0;k<ps.length;k++)totals[ps[k].team] += ps[k].score||0;
      label('ELECTRIC '+totals[0],406,28,18,TEAMS[0]);label(':',480,28,19,theme.ink);label(totals[1]+' SUNSET',555,28,18,TEAMS[1]);
   }else{label(lead?'LEAD · '+String(lead.name).slice(0,15)+'  '+lead.score+' pts':'ROLL THE TILES!',480,28,18,lead?colorFor(lead):theme.ink)}
   rr(707,8,240,40,10,theme.panel,theme.edge,1.8);
   if(me)label('POP '+(me.popCooldown>.1?Math.ceil(me.popCooldown)+'s':'READY')+' · '+me.score+' pts',827,28,16,theme.ink);
   else label(goal,827,28,16,theme.ink);
   var help=me?'TILES '+(me.painted||0)+'   TAGS '+(me.tags||0)+'   ZONE +'+(me.zonePoints||0):'ROLL TO PAINT · POP A RING · SOFT BUMP TAGS';
   label(help,260,519,15,theme.ink);
   if(d.powerups===false)label('CLASSIC MODE · NO PICKUPS',748,519,15,theme.ink);
   else label('RAINBOW = wider paint   BATTERY = refill   STAR = zoom',729,519,14,theme.ink);
 }
 ctx.save();ctx.clearRect(0,0,W,H);background();floor();zones();
 for(var w=0;w<(d.wells||[]).length;w++){var z=d.wells[w];dot(z.x,z.y,z.r,'rgba(160,180,255,.11)','#d3ccff',2);dot(z.x,z.y,z.r*.68,null,'#bbbde9',1.5);dot(z.x,z.y,z.r*.34,null,'#d4d6fa',1.5);label('DRIFT',z.x,z.y,12,theme.ink)}
 for(i=0;i<ps.length;i++){var trail=ps[i].trail||[];for(var j=0;j<trail.length;j++){ctx.save();ctx.globalAlpha=.13+j*.09;dot(trail[j][0],trail[j][1],7+j,colorFor(ps[i]));ctx.restore()}}
 walls();bumpers();pickups();effects();
 for(i=0;i<ps.length;i++)toy(ps[i]);
 hud();ctx.restore();
}
function hint(S){
 var d=S.data||{},ps=S.players||[],me=null,k;
 for(k=0;k<ps.length;k++)if(ps[k].id===S.you)me=ps[k];
 if(S.phase==='results')return S.message||'Color party complete!';
 if(!me)return 'Roll tiles · Pop a ring · Hold the central zone for bonus points';
 return 'Tiles '+(me.painted||0)+' · Zone +'+(me.zonePoints||0)+' · Tags '+(me.tags||0)+(me.popChain>1?' · Chain '+me.popChain:'')+' · '+(me.popCooldown>.1?'Pop '+Math.ceil(me.popCooldown)+'s':'POP READY!')+(me.feedbackTime>.1&&me.feedback?' · '+me.feedback:'');
}
function actionLabel(S){
 var ps=S.players||[],i,p;
 for(i=0;i<ps.length;i++)if(ps[i].id===S.you)p=ps[i];
 return p&&p.popCooldown>.1?'POP '+Math.ceil(p.popCooldown)+'s':'PAINT POP';
}
root.V8Bump={draw:draw,hint:hint,actionLabel:actionLabel,modeIds:['bump']};
if(typeof module!=='undefined'&&module.exports)module.exports=root.V8Bump;
})(typeof globalThis==='undefined'?this:globalThis);
