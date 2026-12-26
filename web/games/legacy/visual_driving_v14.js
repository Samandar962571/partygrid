/* V14: original flat, toy-like sports arenas. ES5, authoritative coordinates. */
(function(root){
'use strict';
var W=960,H=540,TAU=Math.PI*2,teams=['#31cfde','#ff6589'],cache={},R=root.PGVisualRenderers||(root.PGVisualRenderers={});
function art(c,S,P,t){
 var a={},fx=root.PG_EFFECT_BUDGET!==false&&!root.PG_REDUCED_MOTION,ps=S.players||[],d=S.data||{},i;
 a.d=d;a.ps=ps;a.fx=fx;a.me=null;for(i=0;i<ps.length;i++)if(ps[i].id===S.you)a.me=ps[i];
 a.pos=function(p){var q=(P||{})[p.id]||p;return {x:typeof q.x==='number'?q.x:p.x,y:typeof q.y==='number'?q.y:p.y}};
 a.rect=function(x,y,w,h,f){c.fillStyle=f;c.fillRect(x,y,w,h)};
 a.round=function(x,y,w,h,r,f,s,n){r=Math.min(r,w/2,h/2);c.beginPath();c.moveTo(x+r,y);c.lineTo(x+w-r,y);c.quadraticCurveTo(x+w,y,x+w,y+r);c.lineTo(x+w,y+h-r);c.quadraticCurveTo(x+w,y+h,x+w-r,y+h);c.lineTo(x+r,y+h);c.quadraticCurveTo(x,y+h,x,y+h-r);c.lineTo(x,y+r);c.quadraticCurveTo(x,y,x+r,y);c.closePath();if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=n||1;c.stroke()}};
 a.dot=function(x,y,r,f,s,n){c.beginPath();c.arc(x,y,r,0,TAU);if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=n||1;c.stroke()}};
 a.ellipse=function(x,y,rx,ry,f){c.save();c.translate(x,y);c.scale(1,ry/rx);a.dot(0,0,rx,f);c.restore()};
 a.line=function(pts,s,n){c.beginPath();for(var j=0;j<pts.length;j++){if(j)c.lineTo(pts[j][0],pts[j][1]);else c.moveTo(pts[j][0],pts[j][1])}c.strokeStyle=s;c.lineCap='round';c.lineJoin='round';c.lineWidth=n||1;c.stroke()};
 a.poly=function(pts,f){c.beginPath();for(var j=0;j<pts.length;j++){if(j)c.lineTo(pts[j][0],pts[j][1]);else c.moveTo(pts[j][0],pts[j][1])}c.closePath();c.fillStyle=f;c.fill()};
 a.label=function(v,x,y,size,col){c.fillStyle=col||'#fff';c.font='bold '+size+'px Arial,sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(String(v),x,y)};
 a.chip=function(v,x,y,w,col){a.round(x-w/2,y-19,w,38,18,'#131c34','#77819b',1.5);a.label(v,x,y,19,col)};
 a.name=function(p,x,y){var s=String(p.name||'Player').slice(0,12);x=Math.max(55,Math.min(905,x));y=Math.max(53,Math.min(520,y));a.round(x-Math.max(25,s.length*4.3+6),y-9,Math.max(50,s.length*8.6+12),18,8,'rgba(18,29,48,.78)');a.label(s,x,y,14,'#fff')};
 a.feedback=function(p,x,y){if(p.feedback&&p.feedbackTime>0){var s=String(p.feedback).slice(0,24),w=Math.max(100,s.length*9+14);x=Math.max(w/2+4,Math.min(W-w/2-4,x));y=Math.max(48,Math.min(516,y));a.round(x-w/2,y-12,w,24,9,'#17243c','#ffe194',1);a.label(s,x,y,13,'#ffe194')}};
 a.gradient=function(top,bottom){var g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,top);g.addColorStop(1,bottom);return g};
 a.cache=function(k,paint){var key=S.mode+':'+k,layer=cache[S.mode];if(layer&&layer.key===key){c.drawImage(layer.canvas,0,0);return}try{var canvas=root.OffscreenCanvas?new root.OffscreenCanvas(W,H):root.document&&root.document.createElement('canvas');if(!canvas)throw Error('no canvas');canvas.width=W;canvas.height=H;var cc=canvas.getContext('2d');paint(art(cc,S,P,t),cc);cache[S.mode]={key:key,canvas:canvas};c.drawImage(canvas,0,0)}catch(e){paint(a,c)}};
 a.car=function(p,holder){var q=a.pos(p),x=q.x,y=q.y,ang=p.heading||0,col=S.mode==='turbo'&&d.teamMode?teams[p.team]:p.color;if(!col)col='#31cfde';
   if(fx&&(p.boostTime>0||(holder&&Math.abs(p.vx||0)+Math.abs(p.vy||0)>35))){for(var i=8;i>=1;i--){var dist=23+i*13;a.dot(x-Math.cos(ang)*dist,y-Math.sin(ang)*dist,4+i*.15+(9-i)*.8,i%2?'rgba(255,156,53,.55)':'rgba(255,202,76,.72)')}}
   if(p.itemShield>0)a.dot(x,y,34,null,'#8be7fa',3);
   if(p.drafting||p.drifting)a.dot(x,y,30,null,'#ffdc89',2);
   if(holder)a.dot(x,y,37,'rgba(255,218,90,.10)','#ffd35a',3);
   if(p.id===S.you)a.dot(x,y,31,null,'#fff2b0',2);
   a.ellipse(x+3,y+6,30,17,'rgba(8,15,29,.35)');
   c.save();c.translate(x,y);c.rotate(ang);
   a.round(-28,-17,56,34,10,col,'#fff',2.8);a.round(-3,-12,17,24,5,'#17243f');a.rect(15,-10,5,5,'#fff8bd');a.rect(15,5,5,5,'#fff8bd');a.rect(-27,-8,4,5,'#a72e49');a.rect(-27,3,4,5,'#a72e49');c.restore();
   if(holder){a.poly([[x+2,y-62],[x-8,y-43],[x+1,y-43],[x-4,y-28],[x+13,y-49],[x+4,y-49]],'#ffdc5c')}
   a.name(p,x,y+30);a.feedback(p,x,y-53);
 };
 return a;
}
function race(ctx,S,P,t){
 var a=art(ctx,S,P,t),d=a.d,me=a.me,tr=d.track||{},rx=tr.rx||351,ry=tr.ry||176,inner=tr.inner||.72,outer=tr.outer||1.2,colors={classic:['#1a6547','#104535','#383d52'],night:['#45335f','#151a38','#39394d'],coast:['#9e8b52','#237a70','#49445a'],city:['#29614e','#253f50','#3e4658'],desert:['#e4ba70','#b47d4f','#574653'],snow:['#d8ecf1','#9cbccc','#4d6079'],neon:['#28264e','#141a35','#38344f']},col=colors[d.map]||colors.classic;
 function pt(angle,lane){var f=lane*(1+(tr.shape||0)*Math.cos((tr.lobes||0)*angle+(tr.phase||0)));return [480+rx*f*Math.cos(angle),270+ry*f*Math.sin(angle)]}
 a.cache(d.map+JSON.stringify(tr),function(b,c){
   b.rect(0,0,W,H,b.gradient(col[0],col[1]));
   function ring(lane,f,s,w){c.beginPath();for(var j=0;j<=144;j++){var p=pt(TAU*j/144,lane);if(j)c.lineTo(p[0],p[1]);else c.moveTo(p[0],p[1])}c.closePath();c.fillStyle=f;c.fill();c.strokeStyle=s;c.lineWidth=w;c.stroke()}
   ring(outer,col[2],'#fff',5);ring(inner,col[0],'#fff',5);
   for(var i=0;i<64;i++){var q=pt(TAU*i/64,outer+.022);b.dot(q[0],q[1],6,i%2?'#fff':'#ff6689')}
   for(i=0;i<4;i++){var s=pt(TAU*i/4,(inner+outer)/2),ang=TAU*i/4+Math.PI/2;c.save();c.translate(s[0],s[1]);c.rotate(ang);b.line([[-7,-6],[0,0],[-7,6]],'rgba(255,255,255,.30)',3);c.restore()}
 });
 var gates=d.gates||[],i,j,g,p1,p2;for(i=0;i<gates.length;i++){g=gates[i];p1=pt(g.angle,inner+.02);p2=pt(g.angle,outer-.025);
   if(i===3){ctx.save();ctx.translate(p1[0],p1[1]);ctx.rotate(Math.atan2(p2[1]-p1[1],p2[0]-p1[0]));var length=Math.sqrt(Math.pow(p2[0]-p1[0],2)+Math.pow(p2[1]-p1[1],2));for(j=0;j<length;j+=8){a.rect(j,-8,Math.min(8,length-j),8,j%16?'#111827':'#fff');a.rect(j,0,Math.min(8,length-j),8,j%16?'#fff':'#111827')}ctx.restore()}
   else if(me&&me.gate===i)a.line([p1,p2],'#ffdf69',5);
   a.dot(g.x,g.y,10,me&&me.gate===i?'#ffe16c':'#1d273b','#fff',1.4);a.label(i+1,g.x,g.y,12,me&&me.gate===i?'#16223b':'#fff');
 }
 (d.boostPads||[]).forEach(function(v){a.dot(v.x,v.y,15,'#49d9cd','#d3fff6',2);a.poly([[v.x+2,v.y-10],[v.x-8,v.y+1],[v.x,v.y+1],[v.x-2,v.y+10],[v.x+10,v.y-2],[v.x+2,v.y-2]],'#123b4d')});
 (d.items||[]).forEach(function(v){a.round(v.x-13,v.y-13,26,26,6,v.wait>0?'#697382':'#ffda5e',v.wait>0?'#b9c8cf':'#fff4ba',2);a.label(v.kind==='shield'?'S':v.kind==='nitro'?'N':'~',v.x,v.y,16,'#27354b')});
 (d.slicks||[]).forEach(function(v){if(v.time>0)a.ellipse(v.x,v.y,23,11,'rgba(131,69,184,.8)')});
 var leaders=a.ps.slice().sort(function(p,q){return (q.score||0)-(p.score||0)}).slice(0,3);a.chip(leaders.map(function(p,i){return (i+1)+' '+String(p.name||'P').slice(0,8)}).join('   '),480,270,Math.min(348,Math.max(128,leaders.length*104)));
 a.label(d.mapName||'Neon Circuit',480,231,17,'#fff');
 if(me){a.label('GATE '+((me.gate||0)+1)+' / 4  •  '+(me.drafting?'DRAFTING':'DRIFT '+Math.round((me.drift||0)*100)+'%'),480,311,15,'#d8f5db');a.chip('LAP '+Math.min(d.laps||3,(me.lap||0)+1)+'/'+(d.laps||3),120,25,154);a.chip((me.boostCooldown||0)>.1?'NITRO '+Math.ceil(me.boostCooldown)+'s':'NITRO READY',826,25,206,'#8df9f1')}
 if(a.fx)a.ps.forEach(function(p){var trail=p.trail||[];for(var k=1;k<trail.length;k++)a.line([[trail[k-1][0],trail[k-1][1]],[trail[k][0],trail[k][1]]],'rgba(9,15,25,.30)',3)});
 a.ps.forEach(function(p){a.car(p,false)});
}
function turbo(ctx,S,P,t){
 var a=art(ctx,S,P,t),d=a.d,cs={classic:['#292e48','#141629'],stadium:['#292d44','#151727'],open:['#20474a','#122832'],cross:['#37274d','#1d253b'],ice:['#547d9f','#293e59'],construction:['#5c4b45','#303344']},col=cs[d.map]||cs.classic,holder=null;
 a.cache(d.map+JSON.stringify(d.blocks||[]),function(b){b.rect(0,0,W,H,b.gradient(col[0],col[1]));b.round(14,48,932,479,32,null,'#35d4df',6);(d.blocks||[]).forEach(function(v){b.round(v.x+4,v.y+5,v.w,v.h,12,'#11182c');b.round(v.x,v.y,v.w,v.h,12,'#534391','#e2d5ff',2.5);b.label('BARRIER',v.x+v.w/2,v.y+v.h/2,12,'#e9deff')})});
 if(d.bankSpark&&d.bankZone){var z=d.bankZone;a.dot(z.x,z.y,z.r,'#5a4498','#fff',3);a.label('BANK',z.x,z.y,17,'#fff')}
 (d.chargePads||[]).forEach(function(v){a.dot(v.x,v.y,16,v.wait>0?'#36415b':'#36b8af',v.wait>0?'#6b799a':'#dbfff6',2);a.poly([[v.x-4,v.y-9],[v.x+7,v.y-9],[v.x+1,v.y-1],[v.x+8,v.y-1],[v.x-6,v.y+11],[v.x-2,v.y+2],[v.x-9,v.y+2]],v.wait>0?'#a3bdce':'#093b43')});
 (d.portals||[]).forEach(function(p){a.dot(p.x,p.y,23,'#62439b','#d6abff',3);a.dot(p.x,p.y,12,null,'#92fbf5',3);a.label('WARP',p.x,p.y+31,11)});
 a.ps.forEach(function(p){if(p.id===d.holder)holder=p;else a.car(p,false)});if(holder){a.car(holder,true);var q=a.pos(holder);if(a.fx)a.line([[q.x-3,q.y-64],[q.x+8,q.y-87],[q.x-11,q.y-87],[q.x+2,Math.max(49,q.y-111)]],'#ffda59',4)}
 if(holder&&d.bankSpark)a.label('CARRY '+(holder.sparkCarry||0).toFixed(1)+'s',480,68,14,'#ffe47c');
 if(d.teamMode&&d.teamTotal)a.label('BLUE '+(d.teamTotal[0]/10).toFixed(1)+' : '+(d.teamTotal[1]/10).toFixed(1)+' PINK',480,510,15,'#fff');
 if(d.targetScore)a.label('TARGET '+d.targetScore+'s',120,510,14,'#ffe49c');
 a.chip((d.mapName||'TURBO TAG').toUpperCase()+(holder?'  •  '+String(holder.name).slice(0,15)+' HAS SPARK':''),480,24,460);
 if(a.me){a.chip(d.bankSpark?'BANK '+((a.me.score||0)/10).toFixed(1)+'s':'HELD '+((a.me.score||0)/10).toFixed(1)+'s',118,24,172,'#ffe47c');a.chip(a.me.boostCooldown>.1?'BOOST '+Math.ceil(a.me.boostCooldown)+'s':'BOOST READY',842,24,180,'#9cf9ef')}
}
function soccer(ctx,S,P,t){
 var a=art(ctx,S,P,t),d=a.d,gmin=d.goalMin||198,gmax=d.goalMax||342,field=d.map==='ice'?['#8cc8e4','#77b6d3']:d.map==='street'?['#687b88','#5e6b79']:['#36a65b','#2d974f'];
 a.cache(d.map+':'+gmin+':'+gmax,function(b,c){
   b.rect(0,0,W,H,'#141c38');for(var i=0;i<50;i++){var colors=['#ff6689','#31cfde','#ffdc66','#fff'];b.dot(10+i*19.2,46,4.5,colors[i%4]);b.dot(10+i*19.2,57,4.5,colors[(i+1)%4]);b.dot(10+i*19.2,532,5.5,colors[(i+2)%4])}
   for(i=0;i<8;i++)b.rect(18+i*115.5,65,115.5,457,field[i%2]);c.strokeStyle='#fff';c.lineWidth=4;c.strokeRect(18,65,924,457);
   b.line([[480,66],[480,521]],'rgba(255,255,255,.76)',3);b.dot(480,270,58,null,'#fff',4);b.dot(480,270,4,'#fff');
   for(i=0;i<2;i++){var x=i?920:0;b.rect(x,gmin,40,gmax-gmin,'rgba(255,255,255,.13)');for(var y=gmin;y<=gmax;y+=11)b.line([[x,y],[x+40,y]],'#fff',1);for(var j=x;j<=x+40;j+=8)b.line([[j,gmin],[j,gmax]],'#fff',1);b.line([[i?942:18,gmin],[i?942:18,gmax]],'#fff',5)}
 });
 var b=d.ball;
 a.ps.forEach(function(p){var q=a.pos(p),x=q.x,y=q.y,col=teams[p.team]||'#31cfde',dx=b&&b.x>x?2:-2;
   if(p.goalieDive>0)a.dot(x,y,34,null,'#ffc86b',3);if(p.id===S.you)a.dot(x,y,32,null,'#fff5a1',2);a.ellipse(x,y+22,26,9,'rgba(16,44,29,.3)');a.round(x-26,y-26,52,52,15,col,'#fff',3.5);
   a.dot(x-10,y-5,8,'#fff');a.dot(x+10,y-5,8,'#fff');a.dot(x-10+dx,y-5,3.5,'#16233c');a.dot(x+10+dx,y-5,3.5,'#16233c');a.line([[x-10,y+10],[x,y+16],[x+10,y+10]],'#182a3f',3);
   a.name(p,x,y-39);a.feedback(p,x,y+41);if(p.kickNear&&!(p.kickCooldown>.1))a.dot(x,y,32,null,'#fce879',2)
 });
 if(b){var vx=b.vx||0,vy=b.vy||0,speed=Math.sqrt(vx*vx+vy*vy);if(a.fx&&speed>150)for(var i=8;i>0;i--)a.dot(b.x-vx/speed*i*13,b.y-vy/speed*i*13,3+(8-i)*.8,'rgba(255,249,176,.65)');a.ellipse(b.x+2,b.y+6,14,7,'rgba(9,44,29,.4)');a.dot(b.x,b.y,13,'#ffdf6c','#fff',2.6);a.dot(b.x-4,b.y-4,4,'#fff2a0')}
 var goals=d.goals||[0,0];a.chip('BLUE '+goals[0]+' : '+goals[1]+' PINK'+(d.goldenGoal?' • GOLDEN GOAL':''),480,25,355);a.chip('FIRST TO '+(d.goalLimit||5),109,25,158,'#fce49e');
 if(a.me)a.chip(a.me.kickCooldown>.1?'KICK '+a.me.kickCooldown.toFixed(1)+'s':a.me.kickNear?'KICK NOW!':'CHASE BALL',846,25,187,'#beffd6');
 if(d.pause>0){if(d.lastTeam>=0&&a.fx){var gx=d.lastTeam===0?930:30,gy=(gmin+gmax)/2;for(var n=0;n<14;n++){var angle=n*2.399,r=16+(1-Math.min(1,d.pause))*50+n%4*9;a.dot(Math.max(8,Math.min(952,gx+Math.cos(angle)*r)),gy+Math.sin(angle)*r,3+n%3,n%2?'#ffdc65':'#fff4b7')}}a.chip(d.lastTeam===0?'BLUE GOAL!':d.lastTeam===1?'PINK GOAL!':'KICK OFF!',480,123,214,'#ffe18a')}
}
function volley(ctx,S,P,t){
 var a=art(ctx,S,P,t),d=a.d,floor=d.floor||478,net=d.netTop||304,ball=d.ball||{},radius=d.ballRadius||16,cs={beach:['#ff9478','#ffd49b','#e9c17b','#fff0b3'],garden:['#91d8c9','#c6edbd','#96bf78','#fff0b5'],snow:['#98c5eb','#e0f1f9','#b0cde1','#fff'],space:['#48456e','#777fb5','#9fa2bd','#dfb6e3'],rooftop:['#8475b1','#f7c6b1','#8294aa','#fff1bd']},col=cs[d.map]||cs.beach;
 a.cache(d.map+':'+floor+':'+net,function(b){
   b.rect(0,0,W,H,b.gradient(col[0],col[1]));b.dot(480,155,70,col[3]);
   if(d.map==='space'){for(var i=0;i<48;i++)b.dot((i*173+11)%960,48+(i*37)%300,i%6?1:2,'#fff')}
   if(d.map==='garden'||d.map==='snow'||d.map==='rooftop'){for(var j=0;j<9;j++){var x=j*124,y=320+(j*51)%54;b.poly([[x-70,390],[x,y-80],[x+70,390]],d.map==='garden'?'#77ad92':d.map==='snow'?'#8fb7d6':'#6a7896')}}
   b.rect(0,floor-86,W,H-floor+86,col[2]);b.line([[0,floor],[W,floor]],'rgba(255,255,255,.45)',3);b.rect(475,net,10,floor-net,d.map==='beach'?'#805037':'#504965');
 });
 a.ps.forEach(function(p){var q=a.pos(p),x=q.x,y=q.y,dx=ball.x>x?3:-3,dy=ball.y<y?-2:2,col=teams[p.team]||teams[0];
   a.ellipse(x,floor+9,43,8,'rgba(59,49,52,.23)');if(p.id===S.you)a.dot(x,y,40,null,'#fff4a9',2);if(p.spike>0)a.dot(x,y,42,null,'#ffe462',3);
   if(a.fx&&p.dive>0)for(var i=0;i<5;i++)a.dot(x-(p.vx>0?1:-1)*(38+i*8),floor-i%3*11,4+i%3,'rgba(132,91,55,.40)');
   ctx.beginPath();ctx.moveTo(x-43,y+28);ctx.bezierCurveTo(x-43,y-31,x+43,y-31,x+43,y+28);ctx.closePath();ctx.fillStyle=col;ctx.fill();ctx.strokeStyle='#fff';ctx.lineWidth=2;ctx.stroke();
   a.dot(x-15,y-2,10,'#fff');a.dot(x+15,y-2,10,'#fff');a.dot(x-15+dx,y-2+dy,4,'#18233b');a.dot(x+15+dx,y-2+dy,4,'#18233b');a.line([[x-7,y+12],[x,y+15],[x+7,y+12]],'#253a50',2.6);
   a.name(p,x,y-32);a.feedback(p,x,y-56);if(p.role)a.label(p.role,x,Math.min(floor-5,y+44),11,'#473e51');
   if(d.powerups){var w=Math.min(1,p.spikeMeter||0)*76;a.round(x-38,y+30,76,5,2,'#51465c');if(w>0)a.round(x-38,y+30,w,5,2,'#ffe273')}
 });
 if(typeof ball.x==='number'){var vx=ball.vx||0,vy=ball.vy||0,speed=Math.sqrt(vx*vx+vy*vy);a.ellipse(ball.x,floor+7,Math.max(12,27-(floor-ball.y)*.027),5,'rgba(71,55,47,.40)');
   if(vy>0&&d.pause<=0){var gravity=d.gravity||575,fall=Math.max(0,floor-radius-ball.y),seconds=(-vy+Math.sqrt(vy*vy+2*gravity*fall))/gravity,span=W-2*radius,land=ball.x+vx*seconds+.5*(d.wind||0)*seconds*seconds;land=((land-radius)%(2*span)+2*span)%(2*span);if(land>span)land=2*span-land;land+=radius;a.ellipse(land,floor-3,18,4,'rgba(255,247,170,.85)')}
   if(a.fx&&speed>160)for(var n=8;n>0;n--)a.dot(ball.x-vx/speed*n*13,ball.y-vy/speed*n*13,Math.max(3,radius-n*.9),'rgba(255,111,35,.50)');a.dot(ball.x,ball.y,radius,'#fff6d9','#ed9d65',2);a.line([[ball.x-radius*.6,ball.y-radius*.65],[ball.x,ball.y],[ball.x+radius*.55,ball.y+radius*.65]],'#ff9c66',3)}
 var g=d.goals||[0,0];a.chip('BLUE '+g[0]+' : '+g[1]+' PINK  •  RALLY ×'+(d.rally||0),480,25,387);a.chip('FIRST TO '+(d.goalLimit||5),104,25,158,'#fbe49a');
 if(a.me&&d.powerups){var amount=Math.max(0,Math.min(1,a.me.spikeMeter||0));a.round(29,62,225,24,12,'#815c55','#fff',2);if(amount>0)a.round(29,62,225*amount,24,12,'#ffdc66');a.label(amount>=.95?'SUPER SPIKE READY':'SPIKE '+Math.round(amount*100)+'%',141,74,14,amount>.45?'#342b39':'#fff')}
 if(d.wind)a.chip('WIND '+(d.wind>0?'→':'←'),850,25,145);
 if(d.pause>0)a.chip(d.lastTeam===0?'BLUE POINT!':d.lastTeam===1?'PINK POINT!':'SERVE',480,88,192,'#ffecae');
}
function wrap(fn){return function(ctx,S,P,t){ctx.save();ctx.clearRect(0,0,W,H);try{fn(ctx,S,P,t||0)}finally{ctx.restore()}}}
R.race={draw:wrap(race)};R.turbo={draw:wrap(turbo)};R.soccer={draw:wrap(soccer)};R.volley={draw:wrap(volley)};
})(typeof globalThis==='undefined'?this:globalThis);
