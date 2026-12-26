/* PartyGrid V14 illustrated arena renderers. Geometry comes from game state;
   visuals are view-only, ES5, and use the same code on phones, desktop and TVs. */
(function(root){
'use strict';
var W=960,H=540,PI=Math.PI,TAU=PI*2,R=root.PGVisualRenderers=root.PGVisualRenderers||{};
var SHAPES={puff:[[0,0]],bean:[[0,0],[1,0]],beam:[[0,0],[1,0],[2,0]],square:[[0,0],[1,0],[0,1],[1,1]],corner:[[0,0],[0,1],[1,1]],stairs:[[0,0],[1,0],[1,1],[2,1]],bridge:[[0,0],[1,0],[2,0],[0,1],[2,1]],flower:[[1,0],[0,1],[1,1],[2,1]]};
function clamp(v,a,b){return Math.max(a,Math.min(b,v))}
function rgba(color,a){var n=/^#[a-f0-9]{6}$/i.test(color)?parseInt(color.slice(1),16):0xffffff;return 'rgba('+((n>>16)&255)+','+((n>>8)&255)+','+(n&255)+','+clamp(a,0,1)+')'}
function each(a,fn){for(var i=0;i<(a||[]).length;i++)fn(a[i],i)}
function draw(c,S,P,t){
 var d=S.data||{},ps=S.players||[],m=S.mode,low=root.PG_EFFECT_BUDGET===false||!!root.PG_REDUCED_MOTION,me=null;
 try {low=low||!!(root.matchMedia&&root.matchMedia('(prefers-reduced-motion: reduce)').matches)} catch(e){}
 t=low?0:(t||0);P=P||{};
 each(ps,function(p){if(p.id===S.you)me=p});
 function rect(x,y,w,h,col){if(w>0&&h>0){c.fillStyle=col;c.fillRect(x,y,w,h)}}
 function rr(x,y,w,h,r,col,edge,l){if(w<=0||h<=0)return;r=Math.max(0,Math.min(r,w/2,h/2));c.beginPath();c.moveTo(x+r,y);c.lineTo(x+w-r,y);c.quadraticCurveTo(x+w,y,x+w,y+r);c.lineTo(x+w,y+h-r);c.quadraticCurveTo(x+w,y+h,x+w-r,y+h);c.lineTo(x+r,y+h);c.quadraticCurveTo(x,y+h,x,y+h-r);c.lineTo(x,y+r);c.quadraticCurveTo(x,y,x+r,y);c.closePath();paint(col,edge,l)}
 function paint(col,edge,l){if(col){c.fillStyle=col;c.fill()}if(edge){c.strokeStyle=edge;c.lineWidth=l||1;c.stroke()}}
 function circ(x,y,r,col,edge,l){c.beginPath();c.arc(x,y,Math.max(.01,r),0,TAU);paint(col,edge,l)}
 function ell(x,y,rx,ry,col){if(rx<=0||ry<=0)return;c.save();c.translate(x,y);c.scale(1,ry/rx);circ(0,0,rx,col);c.restore()}
 function path(a,col,w){c.beginPath();each(a,function(p,i){if(i)c.lineTo(p[0],p[1]);else c.moveTo(p[0],p[1])});c.lineWidth=w||2;c.lineJoin='round';c.lineCap='round';c.strokeStyle=col;c.stroke()}
 function poly(a,col,edge,l){c.beginPath();each(a,function(p,i){if(i)c.lineTo(p[0],p[1]);else c.moveTo(p[0],p[1])});c.closePath();paint(col,edge,l)}
 function grad(x,y,x2,y2,a,b){var g=c.createLinearGradient(x,y,x2,y2);g.addColorStop(0,a);g.addColorStop(1,b);return g}
 function text(s,x,y,n,col,align){c.font='bold '+n+'px Arial,sans-serif';c.textAlign=align||'center';c.textBaseline='middle';c.fillStyle=col||'#fff';c.fillText(String(s),x,y)}
 function glow(x,y,r,col,a){if(low)return;var g=c.createRadialGradient(x,y,1,x,y,r);g.addColorStop(0,rgba(col,a||.4));g.addColorStop(1,rgba(col,0));circ(x,y,r,g)}
 function star(x,y,r,col){var a=[],i,z,b;for(i=0;i<8;i++){z=i*PI/4-PI/2;b=i%2?r*.37:r;a.push([x+Math.cos(z)*b,y+Math.sin(z)*b])}poly(a,col)}
 function chip(str,x,y,col,bg,max){c.font='bold 17px Arial';var w=Math.min(max||460,c.measureText(str).width+28);x=clamp(x,w/2+5,W-w/2-5);rr(x-w/2,y-14,w,28,13,bg||'#152139',rgba(col||'#fff',.5),1.2);text(str,x,y,17,col||'#fff')}
 function at(p){var q=P[p.id]||p;return {x:typeof q.x==='number'?q.x:p.x,y:typeof q.y==='number'?q.y:p.y}}
 function name(p,x,y){var str=(p.id===S.you?'YOU · ':'')+String(p.name||'Player').slice(0,12);c.font='bold 14px Arial';var w=clamp(c.measureText(str).width+10,42,140);x=clamp(x,w/2+3,W-w/2-3);y=clamp(y,15,H-15);rr(x-w/2,y-10,w,20,7,'rgba(16,28,53,0.788)');text(str,x,y,14,'#fff')}
 function mascot(x,y,r,col,p,hit){r=Math.max(7,Math.min(r,x-1,W-x-1,y-1,H-y-1));var own=p&&p.id===S.you,edge='#f7fcff';ell(x,y+r+6,r*.95,r*.27,'rgba(0,0,0,.31)');
   rr(x-r-2,y-r+3,2*r+4,2*r+3,r*.43,'#133349');rr(x-r,y-r,2*r,2*r,r*.43,col,edge,2.8);
   rr(x-r+4,y-r+3,2*r-8,5,r*.18,'rgba(255,255,255,.47)');
   var ex=r*.37,ey=y-r*.16,er=r*.21;circ(x-ex,ey,er,'#fff');circ(x+ex,ey,er,'#fff');circ(x-ex+1,ey+1,er*.61,'#16263e');circ(x+ex+1,ey+1,er*.61,'#16263e');circ(x-ex,ey-.8,er*.24,'#fff');circ(x+ex,ey-.8,er*.24,'#fff');
   ell(x-r*.68,y+r*.25,r*.12,r*.08,'#ff9db3');ell(x+r*.68,y+r*.25,r*.12,r*.08,'#ff9db3');if(hit)circ(x,y+r*.36,r*.13,'#173148');else{c.beginPath();c.arc(x,y+r*.16,r*.30,.15,PI-.15);c.lineWidth=2.1;c.strokeStyle='#14243a';c.stroke()}
   if(own)circ(x,y,r+6,null,'#fff2a7',2.5);
 }
 function meter(x,y,w,v,col){rr(x-w/2,y,w,5,2.5,'#14223b');rr(x-w/2,y,w*clamp(v,0,1),5,2.5,col)}
 function effect(b){var f=clamp((b.life||0)/(b.maxlife||.6),0,1);if(f<=0)return;var kind=b.kind||'gem',radius=kind==='bump'?(b.radius||70):32,n=low?3:7,i,a,rrr=12+(1-f)*radius,col=b.color||'#ffe26c';c.save();c.globalAlpha=f;
 if(kind==='bump'||kind==='pop')circ(b.x,b.y,rrr,null,col,4);
 for(i=0;i<n;i++){a=i*TAU/n+.4;star(b.x+Math.cos(a)*rrr,b.y+Math.sin(a)*rrr,5+f*3,i%2?'#ffdc65':col)}
 var label=b.value?'+'+b.value:kind==='bump'?'BAM!':kind==='charge'?'SUPER!':kind==='recover'?'SAFE!':kind==='out'?'OUT!':null;
 if(label)chip(label,b.x,clamp(b.y-40-(1-f)*12,20,H-20),'#34293a','#ffdc62',160);c.restore()}
 function clash(){
   var cx=d.cx||480,cy=d.cy||270,r=d.radius||235,map=d.map||'classic',top=map==='posts'?'#2e5d90':map==='rotating'?'#344c9f':'#395da8',bot=map==='posts'?'#7a68aa':'#9976c6';
   rect(0,0,W,H,grad(0,0,0,H,top,bot));ell(cx,cy+r+8,r*.87,18,'rgba(40,28,95,.30)');circ(cx,cy+6,r,'#5f8baa','#e5f8ff',3);
   circ(cx,cy,r,grad(cx-r,cy-r,cx+r,cy+r,'#d7f8ff','#a7ddf1'),'#fff',6);
   // Frost cracks are cosmetic; solid boundary remains precisely the live radius.
   c.save();c.beginPath();c.arc(cx,cy,r-3,0,TAU);c.clip();
   path([[cx,cy-r],[cx+16,cy-r*.64],[cx-7,cy-r*.42],[cx-18,cy-r*.19]],'#6babc6',3);
   path([[cx-r,cy+r*.35],[cx-r*.70,cy+r*.16],[cx-r*.52,cy+r*.27]],'#97cde0',2);
   path([[cx+r*.65,cy+r*.76],[cx+r*.5,cy+r*.48],[cx+r*.63,cy+r*.22]],'#9ed0e0',2);
   if(map==='rotating')for(var i=0;i<4;i++){var a=(d.ring_angle||0)+i*PI/2;path([[cx+Math.cos(a)*r*.8,cy+Math.sin(a)*r*.8],[cx+Math.cos(a)*r*.95,cy+Math.sin(a)*r*.95]],'#fff',5)}
   c.restore();
   each(d.posts,function(b){circ(b.x,b.y,b.r+2,'#b9a4e9','#fff',2);circ(b.x,b.y,b.r-3,'#8366c7')});
   each(d.charges,function(g){glow(g.x,g.y,42,'#ffe158',.5);star(g.x,g.y,15,'#ffd45e');star(g.x-3,g.y-3,8,'#fff5bf')});
   each(ps,function(p){if(!p.alive)return;var q=at(p),boost=p.party_boost||p.party_charge>=.95; if(boost){glow(q.x,q.y,60,'#ffd95a',.58);circ(q.x,q.y,33,null,'#ffd75f',6)}if(p.party_dodge>0)circ(q.x,q.y,34,null,'#fff',3);mascot(q.x,q.y,25,p.color,p,p.party_hit>0);name(p,q.x,q.y-42);meter(q.x,q.y+34,40,1-(p.party_cd||0)/1.45,p.color);if(p.party_charge>0)meter(q.x,q.y+41,40,p.party_charge,'#ffd151')});
   each(d.bursts,effect);
   var alive=0;each(ps,function(p){if(p.alive)alive++});var labels={ice:'ICE RING',posts:'BUMPER POSTS',rotating:'ROTATING RING',rapid:'RAPID RING',wide:'WIDE RING',classic:'SKY RING'};
   chip((labels[map]||'ICE RING')+'  •  '+alive+' / '+ps.length+' STILL IN',480,17,'#fff','#152343');
   meter(480,523,168,r/(map==='wide'?245:235),r<145?'#ff9b86':'#d5f7ff');text(r<234?'RING SHRINKING':'RING STABLE',480,509,12,'#fff');
 }
 function trails(){
   var cols=d.cols||48,rows=d.rows||27,sx=W/cols,sy=H/rows,grid=d.grid||[],i,k,x,y,col,groups={},g,owners=[],inset=d.inset||0;
   rect(0,0,W,H,grad(0,0,0,H,'#0e102a','#080b19'));
   for(x=0;x<W;x+=sx*2)path([[x,0],[x,H]],'#23243b',.75);
   for(y=0;y<H;y+=sy*2)path([[0,y],[W,y]],'#23243b',.75);
   // Group same-color segments by ownership, connecting only adjacent live cells.
   for(i=0;i<grid.length;i++)if(grid[i]){col=grid[i];if(!groups[col]){groups[col]=[];owners.push(col)}groups[col].push(i)}
   function ribbon(col,width,alpha){
     c.beginPath();g=groups[col];for(var j=0;j<g.length;j++){var ix=g[j],xx=(ix%cols+.5)*sx,yy=(Math.floor(ix/cols)+.5)*sy;c.moveTo(xx-.1,yy);c.lineTo(xx+.1,yy);if(ix%cols!==cols-1&&grid[ix+1]===col){c.moveTo(xx,yy);c.lineTo(xx+sx,yy)}if(grid[ix+cols]===col){c.moveTo(xx,yy);c.lineTo(xx,yy+sy)}}
     c.strokeStyle=rgba(col,alpha);c.lineWidth=width;c.lineCap='square';c.lineJoin='round';c.stroke()
   }
   for(k=0;k<owners.length;k++){col=owners[k];if(col==='#8b9cae'){each(groups[col],function(ix){rr(ix%cols*sx+1,Math.floor(ix/cols)*sy+1,sx-2,sy-2,2,'#4b5369','#adb3cc',1)});continue}if(!low)ribbon(col,sx*.93,.18);ribbon(col,sx*.60,.95);ribbon(col,sx*.20,.98)}
   if(inset){rect(0,0,W,inset*sy,'rgba(94,36,68,0.400)');rect(0,H-inset*sy,W,inset*sy,'rgba(94,36,68,0.400)');rect(0,inset*sy,inset*sx,H-2*inset*sy,'rgba(94,36,68,0.400)');rect(W-inset*sx,inset*sy,inset*sx,H-2*inset*sy,'rgba(94,36,68,0.400)');rr(inset*sx,inset*sy,W-2*inset*sx,H-2*inset*sy,4,null,'#ff88ac',2)}
   if(d.map==='warp'){path([[2,62],[2,H-15]],'#83f3ff',3);path([[W-2,62],[W-2,H-15]],'#83f3ff',3)}
   each(d.trail_items,function(item){var x=(item.cell%cols+.5)*sx,y=(Math.floor(item.cell/cols)+.5)*sy,col=item.kind==='shield'?'#41c8ff':item.kind==='eraser'?'#b997ff':'#a6eb67';glow(x,y,24,col,.4);circ(x,y,sx*.45,col,'#fff',1.7);text(item.kind==='shield'?'S':item.kind==='eraser'?'E':'B',x,y,11,'#182c42')});
   each(ps,function(p){if(!p.alive)return;var q=at(p),x=q.x,y=q.y;glow(x,y,37,p.color,.36);if(p.trail_shield)circ(x,y,22,null,'#8dffff',3);mascot(x,y,13.5,p.color,p,false);name(p,x,y-29);if(p.party_cd>0)meter(x,y+20,27,1-p.party_cd/6,p.color)});
   each(d.bursts,effect);
   var live=ps.filter(function(p){return p.alive}).length;chip((d.map==='warp'?'WARP EDGES':d.map==='city'?'OBSTACLE CITY':'NEON CIRCUIT')+'  •  '+live+' / '+ps.length+' ACTIVE',480,17,'#fff','#10172c');
 }
 function gems(){
   var map=d.map||'rotation',theme=map==='ice'?['#234b61','#102d4a','#84acc4','#c7e8e9']:map==='bank'?['#263d48','#122b33','#a28a61','#d6c18f']:['#254737','#102a33','#958265','#d4c69a'];
   rect(0,0,W,H,grad(0,0,0,H,theme[0],theme[1]));
   each(d.walls,function(b){rr(b.x+2,b.y+5,b.w,b.h,8,'rgba(9,29,45,0.533)');rr(b.x,b.y,b.w,b.h,7,theme[2],theme[3],2.2);rr(b.x+4,b.y+3,b.w-8,3,1.5,'rgba(255,255,255,0.212)')});
   if(d.bank_zone){var z=d.bank_zone;circ(z.x,z.y,z.r,'#4d59a4','#ffebaa',3);circ(z.x,z.y,z.r-6,null,'#b8c5f7',2);text('BANK',z.x,z.y-6,18,'#fff');text('DEPOSIT',z.x,z.y+13,11,'#fff2cc')}
   var jackpot=false;each(d.gems,function(g,i){var v=g.value||1,r=v===7?22:v===3?18:10,col=v===7?'#ff739e':v===3?'#ffdf73':['#48d2e2','#92e56b','#ed8db3'][i%3];if(v===7)jackpot=true;if(v>1)glow(g.x,g.y,r*2.8,col,.5);poly([[g.x,g.y-r],[g.x+r,g.y],[g.x,g.y+r],[g.x-r,g.y]],col,v>1?'#fff0b7':null,2);poly([[g.x,g.y-r],[g.x,g.y],[g.x-r,g.y]],rgba('#ffffff',.32));if(v>1){text(v,g.x,g.y,15,'#573f42');if(v===7&&g.ttl!=null){c.beginPath();c.arc(g.x,g.y,r+4,-PI/2,-PI/2+TAU*clamp(g.ttl/7,0,1));c.strokeStyle='#ffb9eb';c.lineWidth=3;c.stroke()}star(g.x+r,g.y-r,5,'#fff7bb')}});
   each(ps,function(p){if(!p.alive)return;var q=at(p);if(p.party_dash_left>0&&!low){for(var j=3;j>0;j--)circ(q.x-(p.party_fx||0)*j*10,q.y-(p.party_fy||0)*j*10,19-j*3,rgba(p.color,.22))}mascot(q.x,q.y,23,p.color,p,false);name(p,q.x,q.y<60?q.y+36:q.y-37);meter(q.x,clamp(q.y+33,9,H-7),40,1-(p.party_cd||0)/2.5,p.color);if(d.bank_mode||p.gem_combo>1)text(d.bank_mode?'CARRY '+(p.gem_wallet||0):'×'+p.gem_combo,clamp(q.x,42,W-42),clamp(q.y+47,18,H-12),14,'#f8eeb4')});
   each(d.bursts,effect);
   var nm={ruins:'RUINS',ice:'ICE MINE',jungle:'JUNGLE',bank:'CRYSTAL BANK',rotation:'CRYSTAL GARDEN'}[map]||'RUINS';
   chip(nm+'  •  '+(jackpot?'JACKPOT LIVE!':'JACKPOT IN '+Math.ceil(d.jackpot_clock||0)+'s'),480,17,'#fff','#142438');
 }
 function bump(){
   var cols=d.cols||20,rows=d.rows||10,cw=d.cw||46,ch=d.ch||42,x0=d.x0||20,y0=d.y0||68,by={},blocked={},tiles=d.tiles||[],teams=['#50d7e9','#ff799d'],map=d.map||'nebula',i;
   function color(p){return d.teamMode&&p&&p.team!==undefined?teams[p.team]:p&&p.color||'#5263a6'}
   each(ps,function(p){by[p.id]=p});each(d.blocked,function(k){blocked[k]=true});
   rect(0,0,W,H,grad(0,0,0,H,map==='candy'?'#582f63':'#281543','#090d27'));
   for(i=0;i<26;i++)circ((i*163+41)%W,(i*97+13)%H,i%5===0?1.8:.8,'rgba(220,225,255,0.400)');
   rr(x0-5,y0-5,cols*cw+10,rows*ch+10,12,'#242043','#8f86c2',2);
   for(i=0;i<cols*rows;i++){var x=x0+i%cols*cw,y=y0+Math.floor(i/cols)*ch,p=by[tiles[i]],cc=p?color(p):'#46517e';if(blocked[i])continue;rr(x+2,y+2,cw-4,ch-4,5,p?rgba(cc,.73):'#354069',p?rgba(cc,1):'#7183bc',1.3);if(p)rr(x+5,y+5,cw-10,4,2,rgba('#ffffff',.30))}
   each(d.zones,function(z){circ(z.x,z.y,z.r,'rgba(76,60,113,0.267)',z.cooldown>0?'#92a0bd':'#ffe58b',3);if(z.charge>0){c.beginPath();c.arc(z.x,z.y,z.r+4,-PI/2,-PI/2+TAU*clamp(z.charge/1.4,0,1));c.strokeStyle=color(by[z.owner]);c.lineWidth=5;c.stroke()}text(z.cooldown>0?'RECHARGE':'ZONE +4',z.x,z.y-z.r-11,12,'#ffdca0')});
   each(d.wells,function(z){circ(z.x,z.y,z.r,'rgba(154,110,243,0.149)','rgba(186,163,255,0.533)',2);circ(z.x,z.y,z.r*.69,null,'rgba(177,155,230,0.667)',2);circ(z.x,z.y,z.r*.36,'#8660d9','#e2cbff',2);text('DRIFT',z.x,z.y,12,'#fff')});
   each(d.walls,function(b){rr(b.x,b.y,b.w,b.h,7,'#655287','#c4b6ee',2);rr(b.x+4,b.y+4,b.w-8,4,2,'rgba(220,203,251,0.533)')});
   each(d.bumpers,function(b){if(b.ampX)path([[b.baseX-b.ampX,b.baseY],[b.baseX+b.ampX,b.baseY]],'rgba(175,158,214,0.302)',2);else if(b.ampY)path([[b.baseX,b.baseY-b.ampY],[b.baseX,b.baseY+b.ampY]],'rgba(175,158,214,0.302)',2);circ(b.x,b.y,b.r||27,'#9871d8','#eee1ff',3);circ(b.x,b.y,(b.r||27)*.53,'#55428b','#baace0',2)});
   each(d.pickups,function(p){var col=p.kind==='battery'?'#8df6b4':p.kind==='rainbow'?'#f292d7':'#ffe194';circ(p.x,p.y,14,col,'#fff',1.5);if(p.kind==='battery')poly([[p.x+2,p.y-8],[p.x-6,p.y+2],[p.x,p.y+2],[p.x-2,p.y+10],[p.x+8,p.y-3],[p.x+2,p.y-3]],'#27645a');else if(p.kind==='rainbow'){path([[p.x-7,p.y-5],[p.x+7,p.y-5]],'#ff536a',3);path([[p.x-7,p.y],[p.x+7,p.y]],'#fff4a5',3);path([[p.x-7,p.y+5],[p.x+7,p.y+5]],'#5bf0da',3)}else star(p.x,p.y,11,'#fff4bc')});
   each(d.effects,effect);
   each(ps,function(p){var q=at(p),col=color(p);if(!low)each(p.trail,function(v,j){circ(v[0],v[1],5+j*.7,rgba(col,.13+j*.035))});if(p.wideTime>0)circ(q.x,q.y,32,null,'#ffe5a7',3);if(p.zoomTime>0)glow(q.x,q.y,42,col,.5);if(p.popFlash>0)circ(q.x,q.y,31+(1-p.popFlash/.6)*58,null,'rgba(255,245,206,0.533)',3);mascot(q.x,q.y,24,col,p,p.bumpFlash>0);name(p,q.x,q.y-39);meter(q.x,q.y+33,40,1-(p.popCooldown||0)/3,col);if(p.feedbackTime>0&&p.feedback)chip(String(p.feedback),q.x,q.y-61,'#44273a','#ffdd74',155)});
   var leader=ps.slice().sort(function(a,b){return (b.score||0)-(a.score||0)})[0];chip(String(d.mapName||'COSMIC BUMPERS').toUpperCase()+'  •  '+(me&&me.popChain>1?'COMBO ×'+me.popChain:d.teamMode?'TEAM PAINT':'PAINT + TAGS'),480,23,'#fff','#161d38');
   if(d.teamMode){var totals=[0,0];each(ps,function(p){totals[p.team||0]+=p.score||0});text('TEAM '+totals[0],31,518,15,teams[0],'left');text(totals[1]+' TEAM',929,518,15,teams[1],'right')}else if(me){text('TILES '+(me.painted||0)+'  •  TAGS '+(me.tags||0),26,518,13,'#cfe6ff','left');text('ZONE +'+(me.zonePoints||0),934,518,13,'#ffdca0','right')}text(me?'POP '+(me.popCooldown>0.1?Math.ceil(me.popCooldown)+'s':'READY')+'  •  '+me.score+' PTS':leader?'LEAD · '+leader.name+' '+leader.score:'ROLL TO PAINT',480,518,17,'#e5ddff');
 }
 function stack(){
   var n=Math.max(2,ps.length),width=W/n,floor=d.floor||493,target=d.target||342,wind=d.wind||0,U=19,lanes=d.lanes||{},map=d.map||'classic',a=map==='sunset'?'#533b82':'#181a46',b=map==='sunset'?'#ef9fbb':map==='moon'?'#8392bf':'#95beed';
   rect(0,0,W,H,grad(0,0,0,H,a,b));
   for(var i=0;i<(low?22:48);i++){var x=(i*193+47)%W,y=(i*79+62)%H;circ(x,y,i%6===0?2.1:1.0,'rgba(255,255,255,.60)')}
   function cloud(x,y,r){ell(x-r*.55,y,r*.64,r*.6,'rgba(246,252,255,0.733)');ell(x,y-r*.18,r*.76,r*.75,'rgba(246,252,255,0.733)');ell(x+r*.65,y,r*.63,r*.60,'rgba(246,252,255,0.733)')}
   cloud(104,390,35);cloud(850,104,37);cloud(830,345,34);cloud(370,204,24);
   if(d.wind_strength){for(i=0;i<3;i++)path([[25,112+i*31],[94+Math.abs(wind)*7,112+i*31]],'rgba(255,255,255,0.522)',3)}
   var gy=floor-target;for(x=0;x<W;x+=18)path([[x,gy],[x+9,gy]],'rgba(247,252,255,0.612)',1.5);
   chip('GOAL',36,gy-13,'#eafaff','#273958',90);
   function offsets(shape,rot){var a=SHAPES[shape]||SHAPES.puff,w=0,h=0,out=[];each(a,function(v){w=Math.max(w,v[0]+1);h=Math.max(h,v[1]+1)});each(a,function(v){var x=(v[0]-(w-1)/2)*U,y=(v[1]-(h-1)/2)*U;for(var z=0;z<(rot||0)%4;z++){var k=x;x=-y;y=k}out.push([x,y])});return out}
   function cell(x,y,col,ghost){col=({'#f6b6d6':'#ff7197','#81d9f0':'#36d7e8','#f9d378':'#ffd459','#b7b0ef':'#a58bfb','#a5dfa8':'#91e55f','#f2a7a3':'#fd8a7f','#93c7f8':'#65b5fa','#f4c4a2':'#f4a676'})[col]||col;if(ghost){rr(x-U/2+.3,y-U/2+.3,U-.6,U-.6,3,'rgba(243,247,255,0.125)','#eaf7ff',1.1);return}rr(x-U/2+.6,y-U/2+1.5,U-1.2,U-1,3,'#263c72');rr(x-U/2+.4,y-U/2+.2,U-.8,U-1.5,3,col,'#f7fbff',1.15);rr(x-U/2+2,y-U/2+2,U-4,3,1,'rgba(255,255,255,0.333)')}
   function piece(q,ghost,rot){if(!q)return;c.save();c.translate(q.x,q.y);if(rot)c.rotate(rot);var off=offsets(q.shape,q.rot);each(off,function(v){cell(v[0],v[1],q.color||'#ffcf78',ghost)});if(!ghost&&q.kind==='glue')star(off[0][0],off[0][1],4,'#eaff98');if(!ghost&&q.kind==='heavy')circ(off[0][0],off[0][1],3,'#50608e','#eaf8ff',1);c.restore()}
   chip('SKY STACK  •  WIND '+(wind>.7?'>>':wind<-.7?'<<':'CALM'),480,17,'#fff','#141e3a');
   each(ps,function(p,i){var l=lanes[p.id];if(!l)return;var left=i*width,center=left+width/2,col=p.color||'#5ad9dc',scale=Math.min(3.35,(width-20)/120),own=p.id===S.you;
   rr(left+3,42,width-6,H-48,12,own?'rgba(208,239,255,0.078)':'rgba(204,228,255,0.047)',own?'#fff3bb':'rgba(216,237,255,0.333)',own?2.5:1);
   c.save();c.beginPath();c.rect(left+5,44,width-10,H-49);c.clip();c.translate(center-60*scale,0);c.scale(scale,1);
   rr(60-(d.base||84)/2,floor,(d.base||84),12,5,'#d5b7dc','#f9fdff',1.3);
   if(l.active&&l.ghost_y!=null){path([[l.active.x,l.active.y],[l.active.x,l.ghost_y]],'rgba(220,236,255,0.447)',1);piece({x:l.active.x,y:l.ghost_y,shape:l.active.shape,rot:l.active.rot,color:l.active.color},true)}
   each(l.stack,function(q){var wob=l.unstable&&(l.unstable.ids||[]).indexOf(q.id)>=0;piece(q,false,wob&&!low?Math.sin(t*22+q.id)*.055:0)});
   each(l.debris,function(q){c.save();c.globalAlpha=clamp(q.life*2,0,1);piece(q,false,q.angle||0);c.restore()});if(l.active){path([[l.active.x-8,l.active.y-15],[l.active.x-8,l.active.y-30]],'rgba(239,252,255,0.502)',1.5);piece(l.active,false,0)}c.restore();
   // Avatar lives in the HUD strip, never over the falling piece/solid blocks.
   var rad=width>250?22:width>145?17:14,hx=left+rad+13;
   mascot(hx,57,rad,col,p,false);
   var title=String(p.name||'Player').slice(0,Math.max(4,Math.min(14,Math.floor((width-2*rad-29)/8))));
   text((own?'YOU ': '')+title,left+2*rad+20,50,width>200?15:12,'#fff','left');
   text(width>180?'HEIGHT '+(p.stack_height||0)+' / '+(p.score||0)+'pts':'H '+(p.stack_height||0),left+2*rad+20,66,width>200?14:10,'#e0f4ff','left');
   if(l.next&&d.preview!==false){var nx=width>180?left+width-34:left+15,ny=width>180?67:104;text('NEXT',nx,ny-12,width>180?10:8,'#e6f4ff');c.save();c.translate(nx,ny);c.scale(width>180 ? .42 : .28,width>180 ? .42 : .28);each(offsets(l.next,0),function(v){cell(v[0],v[1],'#ffd36e',false)});c.restore()}
   meter(center,518,width-35,(p.stack_height||0)/target,col);var status=l.unstable?'WOBBLE!':p.finished?'SKY HIGH!':l.milestoneFlash>0?'▲ '+(l.milestone*25)+'% HIGH':l.flash>0?l.status||'':'';if(width<=180)text((p.score||0)+'pts '+status,center,531,10,'#fff3aa');else if(status)text(status,center,531,12,'#fff3aa');
   });
 }
 c.save();if(m==='clash')clash();else if(m==='trails')trails();else if(m==='gems')gems();else if(m==='bump')bump();else if(m==='stack')stack();c.restore();
}
each(['clash','trails','gems','bump','stack'],function(m){R[m]={draw:draw}});
})(typeof globalThis==='undefined'?this:globalThis);
