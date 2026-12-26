/* V12 classic-mode additions for the existing legacy TV board renderer.
 * ES5 only: no roundRect, ellipse, modern array methods, or browser-only assets.
 * Call after the classic base board is painted and before controller cursors.
 */
(function(root){
'use strict';
function draw(ctx,S,positions,t){
 if(!S||S.phase!=='playing')return;positions=positions||{};t=t||0;
 var d=S.data||{},ps=S.players||[],mode=S.mode,i,j,p,q,x,y,c,w;
 function rect(x,y,w,h,col){ctx.fillStyle=col;ctx.fillRect(x,y,w,h)}
 function line(x,y,a,b,col,width){ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(a,b);ctx.strokeStyle=col;ctx.lineWidth=width||2;ctx.lineCap='round';ctx.stroke()}
 function circle(x,y,r,col,s,width){ctx.beginPath();ctx.arc(x,y,Math.max(.1,r),0,Math.PI*2);if(col){ctx.fillStyle=col;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=width||1;ctx.stroke()}}
 function badge(v,x,y,w,col){rect(x-w/2,y-13,w,26,'rgba(15,29,52,.92)');ctx.strokeStyle=col||'#dce7f5';ctx.lineWidth=1;ctx.strokeRect(x-w/2,y-13,w,26);label(v,x,y,13,col||'#edf5ff')}
 function label(v,x,y,size,col){ctx.font='bold '+size+'px Arial,sans-serif';ctx.fillStyle=col||'#fff';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(String(v),x,y)}
 function at(p){return positions[p.id]||p}
 function pickup(q){var yy=q.y,c=({speed:'#a1f6a9',brush:'#f4cb91',shield:'#b6ffd4',freeze:'#cdf7ff',dash:'#80ecff',spring:'#ffe18e'})[q.kind]||'#f9d491';circle(q.x,yy,15,'#25354c',c,2);label(({speed:'S',brush:'B',shield:'SH',freeze:'❄',dash:'D',spring:'J'})[q.kind]||'+',q.x,yy,12,c)}
 function clamp(v,a,b){return Math.max(a,Math.min(b,v))}
 ctx.save();
 if(mode==='tag'){
   for(i=0;i<(d.pickups||[]).length;i++)pickup(d.pickups[i]);
   for(i=0;i<ps.length;i++){p=ps[i];q=at(p);if(!p.alive)continue;if(p.shield>0){circle(q.x,q.y,28,null,'#baffd2',3);label('SH',q.x+23,q.y-22,11,'#baffd2')}if(p.frozen>0){rect(q.x-23,q.y-24,46,49,'rgba(190,240,255,.30)');ctx.strokeStyle='#d8f9ff';ctx.strokeRect(q.x-23,q.y-24,46,49)}}
   if((d.boom||0)<12)badge('PASS IT!  '+Math.ceil(d.boom||0)+'s',480,58,180,'#ffb8c2');
 }else if(mode==='color'){
   for(i=0;i<(d.pickups||[]).length;i++)pickup(d.pickups[i]);
   for(i=0;i<ps.length;i++){p=ps[i];q=at(p);if(p.brush_boost>0)circle(q.x,q.y,26,null,'#ffd99f',3);if(p.speed_boost>0)circle(q.x,q.y,23,null,'#a7ffce',2)}
   if(d.territory){var total=Math.max(1,d.paintable||216);rect(278,8,404,27,'#14243c');rect(284,14,392,7,'#42506c');x=284;for(i=0;i<ps.length;i++){p=ps[i];w=392*(d.territory[p.id]||0)/total;if(w>0){rect(x,14,w,7,p.color);x+=w}}label('TERRITORY '+Math.round((d.claimed||0)*100/total)+'% CLAIMED',480,28,11,'#fff')}
 }else if(mode==='kitchen'){
   var cook=d.cook_remaining||0,remaining=d.order_remaining||0,fr=cook>0?1-cook/(d.cook_total||2):remaining/(d.order_total||24);
   badge(cook>0?'COOKING '+cook.toFixed(1)+'s':'TICKET '+Math.ceil(remaining)+'s · STREAK ×'+(d.combo||0),480,54,250,cook>0?'#bcf4bf':'#ffdfaa');rect(376,65,208,5,'#4d6374');rect(376,65,208*clamp(fr,0,1),5,cook>0?'#b4f3bb':'#ffd4a1');if(cook>0)badge('COOKING…',480,339,130,'#c3ffc9');
 }else if(mode==='golf'){
   badge('PAR '+(d.par||5)+' · AIM & POWER',480,22,214,'#d7fce0');
   for(i=0;i<ps.length;i++){
     p=ps[i];if(p.finished||!p.cursor_visible||Math.sqrt(p.vx*p.vx+p.vy*p.vy)>=20)continue;
     var dx=p.cursor_x-p.x,dy=p.cursor_y-p.y,len=Math.max(1,Math.sqrt(dx*dx+dy*dy)),speed=clamp(len*2.7,90,720),vx=dx/len*speed,vy=dy/len*speed;
     x=p.x;y=p.y;var blocked=function(a,b){for(var k=0;k<(d.walls||[]).length;k++){var wall=d.walls[k];if(wall.x-10<a&&a<wall.x+wall.w+10&&wall.y-10<b&&b<wall.y+wall.h+10)return true}return false};
     for(j=0;j<34;j++){var nx=x+vx/60,ny=y+vy/60;if(nx<15||nx>945){vx*=-.68;nx=clamp(nx,15,945)}if(blocked(nx,y)){vx*=-.7;nx=x}x=nx;if(ny<15||ny>525){vy*=-.68;ny=clamp(ny,15,525)}if(blocked(x,ny)){vy*=-.7;ny=y}y=ny;vx*=Math.pow(.95,1/3);vy*=Math.pow(.95,1/3);if(j%5===0)circle(x,y,2.6,p.color)}
     rect(p.x-25,p.y+17,50,6,'#234537');rect(p.x-25,p.y+17,50*speed/720,6,p.color);label(Math.round(speed*100/720)+'%',p.x,p.y+30,10,'#fffbe0');
   }
 }else if(mode==='gravity'){
   for(i=1;i<(d.checkpoints||[]).length;i++){x=d.checkpoints[i];for(y=32;y<520;y+=26)line(x,y,x,y+10,'#82efc6',1);badge('CP '+i,x,28,52,'#c1ffe0')}
   for(i=0;i<(d.speed_pads||[]).length;i++){q=d.speed_pads[i];rect(q.x-22,q.y-5,44,10,'#86f8b6');label('»»',q.x,q.y,14,'#164a4a')}
   for(i=0;i<ps.length;i++){p=ps[i];q=at(p);if(p.speed_boost>0)circle(q.x,q.y,24,null,'#b7ffc7',2)}
 }else if(mode==='party'){
   if(d.stage===1)for(i=0;i<(d.falling||[]).length;i++){q=d.falling[i];if(q.warn&&!q.open){rect(q.x+5,q.y+5,q.w-10,q.h-10,'rgba(248,200,110,.73)');label('!',q.x+q.w/2,q.y+q.h/2,35,'#fff2bb')}}
   if(d.stage_intro>0){badge(d.stage_title||'Next stage',480,58,300,'#e8ffc8');badge(d.stage_rule||'',480,83,340,'#f4e9c7')}
 }else if(mode==='mystery'){
   badge((d.case_title||'Mystery Manor')+' · '+(d.voting?'VOTE '+Math.ceil(d.vote_remaining||0)+'s':'CLUES '+(d.collected||0)+'/'+(d.required||8)),480,28,420,'#ffe2ac');
 }else if(mode==='draw'&&d.hint_text){badge(d.hint_text,480,18,320,'#fff0b6')}
 ctx.restore();
}
root.ClassicOverlay={draw:draw};
if(typeof module!=='undefined')module.exports=root.ClassicOverlay;
})(typeof window!=='undefined'?window:typeof globalThis!=='undefined'?globalThis:this);
