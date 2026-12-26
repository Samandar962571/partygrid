/* Color Clash: original rounded paint arcade presentation from the owner's visual brief.
 * Rendering only: authoritative ownership, collisions, time and score stay unchanged.
 * ES5 + bounded paint cache. Works with modern individual players and shared TV. */
(function(root){
 'use strict';
 var W=960,H=540,TW=W/18,TH=45,TAU=Math.PI*2,cache=null,cacheKey='';
 var PALETTE=['#2ed6e6','#fa6384','#a3e86b','#ffd064','#b49aff','#ff90d6','#75acff','#f5f8ff'];
 function circle(c,x,y,r,fill,stroke,w){c.beginPath();c.arc(x,y,r,0,TAU);if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=w||1;c.stroke()}}
 function rounded(c,x,y,w,h,r,fill,stroke,sw){r=Math.max(0,Math.min(r,w/2,h/2));c.beginPath();c.moveTo(x+r,y);c.lineTo(x+w-r,y);c.quadraticCurveTo(x+w,y,x+w,y+r);c.lineTo(x+w,y+h-r);c.quadraticCurveTo(x+w,y+h,x+w-r,y+h);c.lineTo(x+r,y+h);c.quadraticCurveTo(x,y+h,x,y+h-r);c.lineTo(x,y+r);c.quadraticCurveTo(x,y,x+r,y);c.closePath();if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=sw||1;c.stroke()}}
 function text(c,t,x,y,size,col,weight,align){c.font=(weight||800)+' '+size+'px Arial,sans-serif';c.textAlign=align||'center';c.textBaseline='middle';c.fillStyle=col;c.fillText(String(t),x,y)}
 function line(c,pts,col,w){c.beginPath();for(var i=0;i<pts.length;i++){if(i)c.lineTo(pts[i][0],pts[i][1]);else c.moveTo(pts[i][0],pts[i][1])}c.strokeStyle=col;c.lineWidth=w||2;c.lineJoin='round';c.lineCap='round';c.stroke()}
 function tone(p,i){return PALETTE[i%PALETTE.length]||p.color}
 function makeSurface(){try{if(typeof OffscreenCanvas!=='undefined')return new OffscreenCanvas(W,H);if(root.document&&root.document.createElement){var a=root.document.createElement('canvas');if(a&&a.getContext){a.width=W;a.height=H;return a}}}catch(e){}return null}
 function paintFloor(c,s,d,players,low,contrast){
  var theme=d.map||'classic',g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,theme==='garden'?'#173a3a':theme==='factory'?'#242840':theme==='portal'?'#29204a':'#1b173c');g.addColorStop(1,'#101429');c.fillStyle=g;c.fillRect(0,0,W,H);
  // Unpainted cells are intentionally quiet, not a dominant dark checkerboard.
  var blocked=d.blocked||[],ids={},tiles=d.tiles||[],i,x,y,owner;
  for(i=0;i<players.length;i++)ids[players[i].id]={col:tone(players[i],i),n:i+1};
  // Paint each owner's contiguous mass with an exact cell-union clip, rather than 216 separate clipped tiles.
  // A small decorative lobe can enter an unclaimed neighbour but never another player's tile or wall.
  function open(k){return k>=0&&k<216&&!tiles[k]&&blocked.indexOf(k)===-1}
  for(i=0;i<216;i++){x=(i%18)*TW;y=Math.floor(i/18)*TH;if(!tiles[i]&&blocked.indexOf(i)===-1)circle(c,x+TW/2,y+TH/2,1.1,'#a5a4e013')}
  for(var ownerIndex=0;ownerIndex<players.length;ownerIndex++){
   var id=players[ownerIndex].id,paint=tone(players[ownerIndex],ownerIndex),owned=[];
   for(i=0;i<216;i++)if(tiles[i]===id&&blocked.indexOf(i)===-1)owned.push(i);
   if(!owned.length)continue;c.save();c.beginPath();
   for(var j=0;j<owned.length;j++){i=owned[j];x=(i%18)*TW;y=Math.floor(i/18)*TH;var l=!contrast&&i%18>0&&open(i-1)?9:0,r=!contrast&&i%18<17&&open(i+1)?9:0,u=!contrast&&open(i-18)?9:0,b=!contrast&&open(i+18)?9:0;c.rect(x-l,y-u,TW+l+r,TH+u+b)}c.clip();
   for(j=0;j<owned.length;j++){i=owned[j];x=(i%18)*TW;y=Math.floor(i/18)*TH;var cx=x+TW/2+(i%3-1)*3,cy=y+TH/2+(i%5-2)*2;
    if(contrast){rounded(c,x+1,y+1,TW-2,TH-2,4,paint,null);text(c,ownerIndex+1,cx,cy,15,'#14192d',900);continue}
    circle(c,cx,cy,29+(i*13)%9,paint);circle(c,cx-14+(i*11)%13,cy-7+(i*7)%9,19+(i%4),paint);
    if(!low){c.save();c.globalAlpha=.15;circle(c,cx-6,cy-2,22+(i%5),'#ffffff');c.globalAlpha=.32;circle(c,cx-11+(i%4),cy-11+(i%6),5+(i%3),'#ffffff');circle(c,cx+12,cy+12,3,'#ffffff');c.restore()}
   }c.restore();
  }
  for(i=0;i<blocked.length;i++){var bi=blocked[i];x=(bi%18)*TW;y=Math.floor(bi/18)*TH;rounded(c,x+2,y+2,TW-4,TH-4,10,theme==='garden'?'#537865':'#444862','#b5bfd0',1.4);line(c,[[x+13,y+14],[x+TW-13,y+TH-14]],'#e0e9ee77',2)}
  for(i=0;i<(d.belts||[]).length;i++){var yy=d.belts[i]*TH+TH/2;for(x=12;x<W;x+=76)line(c,[[x-5,yy-7],[x+5,yy],[x-5,yy+7]],'#fff9',2.5)}
  for(i=0;i<(d.portals||[]).length;i++){var p=d.portals[i];circle(c,p.x,p.y,25,'#222143','#d4aaff',3);circle(c,p.x,p.y,14,null,'#6cecf3',3);text(c,'↔',p.x,p.y,18,'#fff')}
  // Claim pins remain visible for map navigation, with no overdraw on player sprites.
  rounded(c,3,3,W-6,H-6,16,null,'#746eac55',1.3);
 }
 function player(c,p,position,col,you,t,low,n){
  if(p.alive===false)return;var x=Math.max(17,Math.min(W-17,position.x)),y=Math.max(23,Math.min(H-23,position.y));var size=n>5?42:52,r=size/2;
  var bob=low?0:Math.sin(t*7+(p.id||'a').charCodeAt(0))*1.8; y-=bob;
  c.save();c.globalAlpha=.28;circle(c,x,y+16,r*.92,'#090f25');c.restore();
  if(you)rounded(c,x-r-5,y-r-5,size+10,size+10,18,null,'#fff9b4',3.5);
  rounded(c,x-r,y-r,size,size,15,col,'#f6fcff',3.5);
  rounded(c,x-r+6,y-r+5,size-12,8,4,'#ffffff50');
  circle(c,x-r*.35,y-5,size*.14,'#fff');circle(c,x+r*.35,y-5,size*.14,'#fff');circle(c,x-r*.32,y-4,size*.066,'#182441');circle(c,x+r*.38,y-4,size*.066,'#182441');
  line(c,[[x-8,y+9],[x-3,y+13],[x+4,y+13],[x+9,y+9]],'#182441',3.5);
  circle(c,x-r*.62,y+5,4,'#ffffff50');circle(c,x+r*.62,y+5,4,'#ffffff50');
  if(p.brush_boost>0||p.speed_boost>0){circle(c,x,y,r+7,null,p.brush_boost>0?'#ffe489':'#adffba',2.5)}
  var name=String(p.name||'Player').slice(0,13);c.font='bold 15px Arial';var w=Math.max(50,Math.min(142,c.measureText(name).width+18));var nx=Math.min(W-w/2-4,Math.max(w/2+4,x)),ny=Math.max(15,y-r-17);rounded(c,nx-w/2,ny-11,w,22,10,'#17182fd6');text(c,(you?'YOU · ':'')+name,nx,ny,13,'#fff',800);
 }
 function draw(c,S,positions,t){
  var d=S.data||{},ps=S.players||[],low=root.PG_EFFECT_BUDGET===false||root.PG_REDUCED_MOTION===true,contrast=!!(root.document&&root.document.body&&root.document.body.classList&&root.document.body.classList.contains&&root.document.body.classList.contains('high-contrast'));positions=positions||{};t=t||0;
  var key=JSON.stringify([d.map,d.tiles,d.blocked,d.portals,d.belts,ps.map(function(p,i){return [p.id,tone(p,i)]}),low,contrast]);if(key!==cacheKey){cacheKey=key;if(!cache)cache=makeSurface();if(cache)paintFloor(cache.getContext('2d'),S,d,ps,low,contrast)}
  c.clearRect(0,0,W,H);if(cache)c.drawImage(cache,0,0,W,H);else paintFloor(c,S,d,ps,low,contrast);
  var i,j,p,q,col,age,a,x,y;
  for(i=0;i<(d.pickups||[]).length;i++){q=d.pickups[i];col=q.kind==='splat'?'#ffe36d':q.kind==='brush'?'#e2a0ff':'#a9ffae';var yy=q.y+(low?0:Math.sin(t*5+i)*4);circle(c,q.x,yy,19,'#25223a',col,2.8);text(c,q.kind==='splat'?'✦':q.kind==='brush'?'B':'»',q.x,yy,20,col);}
  // Only recent, server-authoritative paint events create a small burst; never simulate score on the client.
  for(i=Math.max(0,(d.splashes||[]).length-4);i<(d.splashes||[]).length;i++){q=d.splashes[i];age=Math.max(0,Math.min(.85,q.age||0));if(age>.78)continue;var rad=24+age*95;circle(c,q.x,q.y,rad,null,q.color||'#ffdc70',Math.max(2,7-age*6));if(!low){c.save();c.globalAlpha=1-age/.85;for(j=0;j<10;j++){a=(j*TAU/10)+i*.4;x=q.x+Math.cos(a)*rad;y=q.y+Math.sin(a)*rad;circle(c,x,y,Math.max(2,6-age*4),'#ffe782')}c.restore()}if(q.kind==='splat'||q.kind==='enclose'){var label=q.kind==='splat'?'PAINT BOMB!':'ENCLOSED +'+(q.count||0);rounded(c,Math.max(4,Math.min(782,q.x-86)),Math.max(48,q.y-55),174,35,16,'#ffe47d','#fff4bb',2);text(c,label,Math.max(91,Math.min(869,q.x)),Math.max(65,q.y-37),17,'#372831')}}
  for(i=0;i<ps.length;i++){p=ps[i];player(c,p,positions[p.id]||p,tone(p,i),p.id===S.you,t,low,ps.length)}
  // Dominant readable percentage share of painted cells; total claimed shown separately.
  var barX=115,barY=14,barW=730,barH=33,total=Math.max(1,d.paintable||216),left=barX+4,available=barW-8,claimed=Math.max(1,d.claimed||0);
  rounded(c,barX,barY,barW,barH,17,'#343551','#d9d7fa66',1.4);c.save();c.beginPath();c.rect(barX+4,barY+4,available,barH-8);c.clip();
  for(i=0;i<ps.length;i++){p=ps[i];var val=(d.territory||{})[p.id]||0,w=available*val/claimed;if(w>0){rounded(c,left,barY+4,w,barH-8,11,tone(p,i));if(w>62)text(c,(ps.length<=3?String(p.name||'').slice(0,9)+' ':'')+Math.round(val*100/claimed)+'%',left+w/2,barY+barH/2,ps.length<=3?15:12,'#15213b',900);left+=w}}
  c.restore();
  if(d.frenzy){rounded(c,342,H-43,276,34,17,'#fa6384','#fff1f7',2);text(c,'FINAL 10s · PAINT FRENZY!',480,H-26,17,'#fff',900);text(c,(d.claimed||0)+'/'+total+' tiles painted',135,H-20,12,'#e2ecff',800)}else{text(c,String((d.claimed||0))+' / '+total+' painted · '+String(d.map||'classic').toUpperCase(),480,H-20,13,'#b5c5e6',700)}
 }
 root.PGColorSplash={draw:draw};root.PGVisualRenderers=root.PGVisualRenderers||{};root.PGVisualRenderers.color=root.PGColorSplash;
})(typeof globalThis!=='undefined'?globalThis:this);
