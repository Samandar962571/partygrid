/* Sky Stack — original, playful toy-block art, ES5 Canvas for phone/TV browsers. */
(function(root){
'use strict';
var W=960,H=540,UNIT=19,LANE=120,PI=Math.PI,TW=PI*2;
var shapes={puff:[[0,0]],bean:[[0,0],[1,0]],beam:[[0,0],[1,0],[2,0]],square:[[0,0],[1,0],[0,1],[1,1]],corner:[[0,0],[0,1],[1,1]],stairs:[[0,0],[1,0],[1,1],[2,1]],bridge:[[0,0],[1,0],[2,0],[0,1],[2,1]],flower:[[1,0],[0,1],[1,1],[2,1]]};
var themes={
 classic:{sky:['#84cdeb','#e1eafb'],cloud:'#fff7ed',far:'#c6e2f0',land:'#a6d9e7',base:'#dcad76',rim:'#f6ca89',sun:'#fff0b4',accent:'#42739d'},
 breeze:{sky:['#80c7da','#d9ede9'],cloud:'#effced',far:'#afd9d1',land:'#96d1bd',base:'#91b8a6',rim:'#d2edb7',sun:'#fff2b2',accent:'#326f77'},
 frost:{sky:['#91b7ee','#ecf2fc'],cloud:'#f8fcff',far:'#c3dbef',land:'#a4cae7',base:'#83b6d6',rim:'#d6f4ff',sun:'#f9ffff',accent:'#4d7aaa'},
 city:{sky:['#444b86','#a6cadb'],cloud:'#e3f4ff',far:'#7e93b0',land:'#6b7eaa',base:'#688dbb',rim:'#aeeaf4',sun:'#ffe3aa',accent:'#3f567f'},
 moon:{sky:['#293551','#69799b'],cloud:'#c1cce1',far:'#a9b8d0',land:'#8394ac',base:'#b3bdc8',rim:'#d8f9f7',sun:'#edf4ff',accent:'#455778'},
 sunset:{sky:['#e7a0b9','#f8d4a0'],cloud:'#fff0d6',far:'#efb7c5',land:'#d7a2c5',base:'#b58cb9',rim:'#ffda91',sun:'#ffe9ab',accent:'#835f96'}
};
function me(S){var a=S.players||[];for(var i=0;i<a.length;i++)if(a[i].id===S.you)return a[i];return null}
function hint(S){
 var d=S.data||{},p=me(S),status=p?p.stack_status:'';
 if(S.phase==='results')return S.message||'Tallest stable tower wins!';
 if(!p)return 'Sky Stack · Move left/right, rotate, drop and balance the tower. Highest stable stack wins.';
 if(p.finished)return 'Sky high! Your tower is ready.';
 if(status==='Wobble!')return 'Whoa! Your tower is leaning. Watch for the candy-block tumble!';
 return 'Left/right to move · ROTATE turns · Down = fast drop · '+(p.stack_piece||'Block')+(p.stack_next?' → '+p.stack_next+' next':'')+' · Height '+(p.stack_height||0)+' / '+(d.target||342);
}
function actionLabel(){return 'ROTATE ↻'}
function offsets(shape,r){
 var pts=shapes[shape]||shapes.puff,i,j,x,y,k,w=0,h=0,out=[];
 for(i=0;i<pts.length;i++){w=Math.max(w,pts[i][0]+1);h=Math.max(h,pts[i][1]+1)}
 for(i=0;i<pts.length;i++){x=(pts[i][0]-(w-1)/2)*UNIT;y=(pts[i][1]-(h-1)/2)*UNIT;for(j=0;j<(r||0)%4;j++){k=x;x=-y;y=k}out.push([x,y])}
 return out;
}
function draw(ctx,S,positions,time){
 var d=S.data||{},players=S.players||[],T=themes[d.map]||themes.classic,n=Math.max(2,players.length),width=W/n,floor=d.floor||493,goal=d.target||342;
 var low=root.PG_EFFECT_BUDGET===false||(root.matchMedia&&root.matchMedia('(prefers-reduced-motion: reduce)').matches);time=low?0:(time||0);
 function rr(x,y,w,h,r,c,s,l){if(w<=0||h<=0)return;r=Math.min(r,w/2,h/2);ctx.beginPath();ctx.moveTo(x+r,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w,y+r);ctx.lineTo(x+w,y+h-r);ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x,y+h-r);ctx.lineTo(x,y+r);ctx.quadraticCurveTo(x,y,x+r,y);ctx.closePath();if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l||1;ctx.stroke()}}
 function rect(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h)}
 function circle(x,y,r,c,s,l){ctx.beginPath();ctx.arc(x,y,Math.max(.1,r),0,TW);if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l||1;ctx.stroke()}}
 function ell(x,y,rx,ry,c,s,l){ctx.save();ctx.translate(x,y);ctx.scale(1,ry/Math.max(.01,rx));circle(0,0,rx,c,s,l);ctx.restore()}
 function line(pts,c,w){ctx.beginPath();for(var i=0;i<pts.length;i++)i?ctx.lineTo(pts[i][0],pts[i][1]):ctx.moveTo(pts[i][0],pts[i][1]);ctx.strokeStyle=c;ctx.lineWidth=w||1;ctx.lineCap='round';ctx.lineJoin='round';ctx.stroke()}
 function poly(pts,c,s,l){ctx.beginPath();for(var i=0;i<pts.length;i++)i?ctx.lineTo(pts[i][0],pts[i][1]):ctx.moveTo(pts[i][0],pts[i][1]);ctx.closePath();if(c){ctx.fillStyle=c;ctx.fill()}if(s){ctx.strokeStyle=s;ctx.lineWidth=l||1;ctx.stroke()}}
 function text(v,x,y,size,c,align){ctx.font='bold '+size+'px Arial,sans-serif';ctx.textAlign=align||'center';ctx.textBaseline='middle';ctx.fillStyle=c||'#28405e';ctx.fillText(v==null?'':String(v),x,y)}
 function grad(x1,y1,x2,y2,a,b){var g=ctx.createLinearGradient(x1,y1,x2,y2);g.addColorStop(0,a);g.addColorStop(1,b);return g}
 function rgba(hex,a){var v=parseInt((hex||'#fff0cd').slice(1),16);return 'rgba('+((v>>16)&255)+','+((v>>8)&255)+','+(v&255)+','+Math.max(0,Math.min(1,a))+')'}
 function glow(x,y,r,c){if(low)return;var g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,c);g.addColorStop(1,'rgba(0,0,0,0)');circle(x,y,r,g)}
 function star(x,y,r,c,s){var pts=[];for(var i=0;i<10;i++){var a=i*PI/5-PI/2,rad=i%2?r*.45:r;pts.push([x+Math.cos(a)*rad,y+Math.sin(a)*rad])}poly(pts,c,s,1.1)}
 function shine(x,y,r,c){poly([[x,y-r],[x+r*.22,y-r*.24],[x+r,y],[x+r*.22,y+r*.24],[x,y+r],[x-r*.22,y+r*.24],[x-r,y],[x-r*.22,y-r*.24]],c)}
 function cloud(x,y,w,c,edge){
   ell(x,y+5,w*.47,w*.15,c);ell(x-w*.25,y-3,w*.23,w*.24,c);ell(x,y-w*.13,w*.30,w*.29,c);ell(x+w*.26,y-4,w*.22,w*.20,c);
   if(edge){ell(x,y+w*.14,w*.44,w*.045,edge)}
 }
 function balloon(x,y,r,c){
   line([[x,y+r],[x-4,y+r+20],[x+1,y+r+36]],rgba('#466887',.7),1.5);
   ell(x,y,r*.80,r,c,rgba('#31597c',.55),1.5);ell(x-r*.22,y-r*.32,r*.20,r*.29,rgba('#ffffed',.75));
   poly([[x-3,y+r-2],[x+3,y+r-2],[x+5,y+r+6],[x-5,y+r+6]],c);
 }
 function sky(){
   rect(0,0,W,H,grad(0,0,0,H,T.sky[0],T.sky[1]));
   glow(795,69,115,rgba(T.sun,.75));circle(795,69,46,T.sun);circle(785,58,31,rgba('#ffffff',.36));
   // Smiling sun; distant clouds and mountaintops create a lively but readable sky.
   circle(785,65,3,'#7e907c');circle(805,65,3,'#7e907c');ctx.beginPath();ctx.arc(795,74,8,.1,PI-.1);ctx.strokeStyle='#a29b70';ctx.lineWidth=2;ctx.stroke();
   for(var i=0;i<8;i++){
     var x=((i*164+time*(2+i%3))%(W+220))-110,y=80+(i*61)%220;cloud(x,y,105+(i%3)*32,rgba(T.cloud,.62),null)
   }
   if(d.map==='city'){for(i=0;i<12;i++){x=i*86;var hh=75+(i*41)%100;rr(x,H-hh,70,hh,5,T.land);for(var j=0;j<3;j++){rr(x+10,H-hh+12+j*20,8,8,2,'#ffe7b9');rr(x+34,H-hh+12+j*20,8,8,2,'#a0d4f0')}}}
   if(d.map==='moon')for(i=0;i<24;i++)shine((i*131)%W,(i*83)%340,2.3,'#eafaff');
   if(d.map==='frost'){
     for(i=0;i<8;i++){x=i*148-80;var h=105+(i*41)%86;poly([[x,540],[x+80,540-h],[x+185,540]],T.land);poly([[x+55,540-h+38],[x+80,540-h],[x+109,540-h+45],[x+94,540-h+32],[x+80,540-h+49],[x+66,540-h+28]],T.cloud)}
     for(i=0;i<28;i++){x=(i*111+time*9)%W;y=(i*71+time*18)%H;shine(x,y,2.6,'rgba(255,255,255,.78)')}
   }else{
     for(i=0;i<6;i++){x=i*182-48;cloud(x,511+(i%2)*7,195,T.far,'rgba(115,164,194,.12)')}
     if(d.map==='breeze'){balloon(104,121+Math.sin(time)*7,27,'#ffd38c');balloon(858,162+Math.sin(time*1.2)*7,25,'#f2a5bd')}
     if(d.map==='sunset')for(i=0;i<5;i++){x=i*217+time*3;line([[x%W,72+i*30],[(x+42)%W,73+i*30]],'rgba(255,246,214,.35)',3)}
   }
 }
 function badge(v,x,y,w,c){
   rr(x-w/2,y-12,w,24,7,rgba('#ffffff',.82),T.accent,1.1);text(v,x,y,11,c||T.accent);
 }
 function face(x,y,r,c){
   var ex=r*.30,ey=y-r*.04;
   circle(x-ex,ey,r*.20,'#fff7e5','#31516c',.8);circle(x+ex,ey,r*.20,'#fff7e5','#31516c',.8);
   circle(x-ex+.4,ey+.3,r*.10,'#234359');circle(x+ex+.4,ey+.3,r*.10,'#234359');
   ell(x-r*.55,y+r*.20,r*.16,r*.08,'rgba(255,145,169,.8)');ell(x+r*.55,y+r*.20,r*.16,r*.08,'rgba(255,145,169,.8)');
   ctx.beginPath();ctx.arc(x,y+r*.06,r*.21,.2,PI-.2);ctx.strokeStyle='#35516c';ctx.lineWidth=1.15;ctx.stroke();
 }
 function cell(x,y,c,ghost,featured){
   var u=UNIT/2;
   if(ghost){rr(x-u+.9,y-u+.9,UNIT-1.8,UNIT-1.8,4,rgba(c,.11),rgba('#476987',.58),1.1);return}
   rr(x-u+.3,y-u+1.2,UNIT-.6,UNIT-1,4,rgba('#314d6b',.50),'#36546c',1.0);
   rr(x-u+.5,y-u+.4,UNIT-1.2,UNIT-2,3.8,c,'#38566e',.9);
   rr(x-u+2,y-u+2,UNIT-4,4,2,'rgba(255,255,245,.55)');
   rr(x-u+2,y+u-6,UNIT-4,3,1.4,rgba('#3d5770',.20));
   if(featured)face(x,y+.5,6.7,c);
 }
 function piece(q,ghost,angle,jitter){
   if(!q)return;var c=q.color||'#f7c682',off=offsets(q.shape,q.rot),center=0,i,best=1e6;
   // Pick one central cell for an expressive mascot face.
   for(i=0;i<off.length;i++){var z=Math.abs(off[i][0])+Math.abs(off[i][1]);if(z<best){best=z;center=i}}
   ctx.save();ctx.translate(q.x+(jitter||0),q.y);if(angle)ctx.rotate(angle);
   for(i=0;i<off.length;i++)cell(off[i][0],off[i][1],c,ghost,i===center);
   if(!ghost&&q.kind==='glue')star(off[center][0]+5,off[center][1]-5,4,'#eaff89','#46685f');
   if(!ghost&&q.kind==='heavy')circle(off[center][0]+5,off[center][1]-5,3.8,'#485a84','#effaff',.8);
   ctx.restore();
 }
 function nextBox(shape,x,y){
   var off=offsets(shape,0);ctx.save();ctx.translate(x,y);ctx.scale(.40,.40);
   for(var i=0;i<off.length;i++)cell(off[i][0],off[i][1],'#f3c783',false,false);
   ctx.restore();
 }
 function laneCloud(base){
   // An original rounded floating stage with a crisp physical support edge.
   ell(60,floor+25,base*.59,9,rgba('#517799',.20));
   cloud(60,floor+17,base*1.34,T.cloud,rgba(T.far,.5));
   rr(60-base/2,floor,base,13,4,T.base,'#66829a',1.5);
   rr(61-base/2,floor+1,base-2,5,2,T.rim);
   for(var i=60-base/2+7;i<60+base/2-2;i+=12)circle(i,floor+10,1.35,rgba('#fff7df',.75));
   line([[60-base/2,floor],[60+base/2,floor]],'#fff7df',1.2);
 }
 function laneHUD(p,l,idx,center){
   var c=p.color||'#82bed8',w=Math.min(width-8,186),x=center-w/2;
   rr(x,5,w,42,10,rgba('#fffaf0',.94),c,2);
   circle(x+15,20,8,c,'#486982',1.2);
   var nm=String(p.name||('P'+(idx+1))).slice(0,Math.max(5,Math.min(13,Math.floor((w-28)/6))));
   text((p.id===S.you?'YOU ':'')+nm,x+28,17,Math.min(13,width/8.8),'#29475f','left');
   text(p.score||0,x+10,35,14,'#3c6385','left');
   if(d.preview!==false&&l.next){text('NEXT',x+w-35,33,8,'#668ba4');nextBox(l.next,x+w-13,33)}else text((p.stack_height||0)+'H',x+w-23,33,10,'#668ba4');
   if(l.unstable){rr(center-w/2,58,w,22,7,'#fff0b6','#b68b5a',1.5);text('WOBBLE!',center,69,12,'#8a6241')}
   else if(p.finished||l.status==='TOP'){rr(center-w/2,58,w,24,8,'#fff0b5','#9a8965',1.4);text('SKY HIGH!',center,70,12,'#7b6440')}
   else if(l.milestoneFlash>0){rr(center-w/2,58,w,22,7,'#fff5b6','#a98554',1.5);text('★ '+(l.milestone*25)+'% HIGH!',center,69,12,'#7c6542')}
   else if(l.flash>0&&l.status==='NICE'){text('NICE!',center,66,12,'#467ca2');shine(center-27,66,5,'#fff3ad');shine(center+27,66,5,'#fff3ad')}
   else if(l.flash>0&&l.status==='MISSED')text('Oops!',center,66,13,'#9b658c');
   else if(l.active&&l.active.kind==='glue')text('GLUE · '+(p.stack_height||0)+' HIGH',center,66,11,'#255b5c');
   else if(l.active&&l.active.kind==='heavy')text('HEAVY · '+(p.stack_height||0)+' HIGH',center,66,11,'#345677');
 }
 function laneRender(p,l,idx){
   var center=(idx+.5)*width,scale=Math.max(.86,Math.min(1.45,(width-12)/LANE));
   // Lane border: colored soft ribbon, clear separation even for eight players.
   rr(idx*width+3,51,width-6,480,13,rgba('#ffffff',idx%2 ? .13 : .08),rgba(p.color||'#8ab4d2',.52),1.5);
   var progress=Math.max(0,Math.min(1,(p.stack_height||0)/goal)),h=goal;
   rr(idx*width+7,floor-h,5,h,2,rgba('#507ca0',.20));
   rr(idx*width+7,floor-progress*h,5,Math.max(2,progress*h),2,p.color||'#82c0d5');
   if(p.id===S.you)rr(idx*width+4,52,width-8,479,12,null,'#fff9d9',3);
   ctx.save();ctx.beginPath();ctx.rect(idx*width+3,49,width-6,H-49);ctx.clip();
   ctx.translate(center-LANE/2*scale,0);ctx.scale(scale,1);
   laneCloud(d.base||84);
   if(l.ghost_y!=null&&l.active){line([[l.active.x,l.active.y],[l.active.x,l.ghost_y]],rgba('#476987',.24),1);piece({shape:l.active.shape,rot:l.active.rot,x:l.active.x,y:l.ghost_y,color:l.active.color},true)}
   var ids=l.unstable?l.unstable.ids||[]:[];
   for(var i=0;i<(l.stack||[]).length;i++){
     var q=l.stack[i],wobble=ids.indexOf(q.id)>=0,shake=wobble&&!low?Math.sin(time*32+q.id*.5)*2.5:0;
     piece(q,false,wobble&&!low?Math.sin(time*27+q.id)*.075:0,shake);
     if(wobble&&i===l.stack.length-1)star(q.x+18,q.y-20,9,'#ffecad','#a27c62');
   }
   for(i=0;i<(l.debris||[]).length;i++){
     q=l.debris[i];ctx.save();ctx.globalAlpha=Math.max(0,Math.min(1,q.life*2));piece(q,false,q.angle||0,0);ctx.restore();
   }
   if(l.active){
     q=l.active;glow(q.x,q.y,40,rgba(q.color,.35));line([[q.x-9,q.y-20],[q.x-9,q.y-31]],rgba('#fff',.59),2);line([[q.x+9,q.y-22],[q.x+9,q.y-35]],rgba('#fff',.46),2);
     piece(q,false,0,0);
   }
   ctx.restore();
   laneHUD(p,l,idx,center);
 }
 ctx.save();sky();
 // Level goal line is visible between towers and cloud platforms.
 var gy=floor-goal;for(var x=0;x<W;x+=18)line([[x,gy],[Math.min(W,x+9),gy]],rgba(T.accent,.59),1.6);
 badge('★ GOAL',44,gy-11,76,T.accent);
 for(var i=0;i<players.length;i++){
   var p=players[i],l=(d.lanes||{})[p.id];
   if(l)laneRender(p,l,i);
 }
 // Footer is in unplayable cloud space; provides map context without obscuring pieces.
 rr(337,517,286,19,8,rgba('#fff8e8',.92),T.accent,1.1);
 var wind=d.wind||0;var label=(d.map_name||'Cotton Clouds')+(d.wind_strength?' · Wind '+(wind>.7?'→':wind<-.7?'←':'·'):'');
 text(label,480,527,11,T.accent);
 ctx.restore();
}
var api={draw:draw,hint:hint,actionLabel:actionLabel,dropLabel:function(){return 'DROP ↓'}};
root.V8Stack=api;if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:typeof global!=='undefined'?global:this);
