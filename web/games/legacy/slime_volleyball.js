/* Original, lightweight Slime Volleyball renderer. ES5 for old TV browsers. */
(function(root){
'use strict';
var W=960,H=540,PI=Math.PI,TAU=PI*2,TEAM=['#49b9f5','#f677a6'],staticLayer=null,staticKey='';
function draw(ctx,S,positions,time){
 var d=S.data||{},ps=S.players||[],me=null,i,ball=d.ball||{x:480,y:205},floor=d.floor||478,netTop=d.netTop||304;
 positions=positions||{};time=time||0;
 var fx=root.PG_EFFECT_BUDGET!==false&&!root.PG_REDUCED_MOTION,radius=d.ballRadius||16;
 if(root.PG_REDUCED_MOTION)time=0;
 function staticPaint(key,render){
   // Single cached logical-size background; old TVs fall back to direct drawing.
   if(!ctx.drawImage||(!root.OffscreenCanvas&&!root.document)){render();return}
   if(staticKey!==key||!staticLayer){
     var prev=ctx;
     try{
       var layer=root.OffscreenCanvas?new root.OffscreenCanvas(W,H):root.document.createElement('canvas');
       layer.width=W;layer.height=H;ctx=layer.getContext('2d');if(!ctx)throw Error('canvas');
       render();ctx=prev;staticLayer=layer;staticKey=key;
     }catch(e){ctx=prev;staticLayer=null;staticKey='';render();return}
   }
   ctx.drawImage(staticLayer,0,0,W,H)
 }
 for(i=0;i<ps.length;i++)if(ps[i].id===S.you)me=ps[i];
 function rect(x,y,w,h,col){ctx.fillStyle=col;ctx.fillRect(x,y,w,h)}
 function rr(x,y,w,h,r,col,stroke,thick){ctx.beginPath();ctx.moveTo(x+r,y);ctx.lineTo(x+w-r,y);ctx.quadraticCurveTo(x+w,y,x+w,y+r);ctx.lineTo(x+w,y+h-r);ctx.quadraticCurveTo(x+w,y+h,x+w-r,y+h);ctx.lineTo(x+r,y+h);ctx.quadraticCurveTo(x,y+h,x,y+h-r);ctx.lineTo(x,y+r);ctx.quadraticCurveTo(x,y,x+r,y);ctx.closePath();if(col){ctx.fillStyle=col;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=thick||1;ctx.stroke()}}
 function dot(x,y,r,col,stroke,thick){ctx.beginPath();ctx.arc(x,y,r,0,TAU);if(col){ctx.fillStyle=col;ctx.fill()}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=thick||1;ctx.stroke()}}
 function ell(x,y,rx,ry,col,stroke,thick){ctx.save();ctx.translate(x,y);ctx.scale(1,ry/rx);dot(0,0,rx,col,stroke,thick);ctx.restore()}
 function path(pts,col,n){var j;ctx.beginPath();for(j=0;j<pts.length;j++){if(j)ctx.lineTo(pts[j][0],pts[j][1]);else ctx.moveTo(pts[j][0],pts[j][1])}ctx.strokeStyle=col;ctx.lineWidth=n||1;ctx.lineCap='round';ctx.lineJoin='round';ctx.stroke()}
 function poly(pts,col,stroke,n){var j;ctx.beginPath();for(j=0;j<pts.length;j++){if(j)ctx.lineTo(pts[j][0],pts[j][1]);else ctx.moveTo(pts[j][0],pts[j][1])}ctx.closePath();ctx.fillStyle=col;ctx.fill();if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=n||1;ctx.stroke()}}
 function label(t,x,y,size,col,align){ctx.fillStyle=col||'#f5fbff';ctx.font='bold '+size+'px Arial,sans-serif';ctx.textAlign=align||'center';ctx.textBaseline='middle';ctx.fillText(String(t),x,y)}
 function grad(x,y,x2,y2,stops){var g=ctx.createLinearGradient(x,y,x2,y2),j;for(j=0;j<stops.length;j++)g.addColorStop(stops[j][0],stops[j][1]);return g}
 function cloud(x,y,scale,col){ell(x,y,38*scale,13*scale,col);dot(x-14*scale,y-8*scale,14*scale,col);dot(x+6*scale,y-13*scale,18*scale,col);dot(x+26*scale,y-6*scale,13*scale,col)}
 function star(x,y,r,col){var pts=[],j,a,k;for(j=0;j<10;j++){a=j*PI/5-PI/2;k=j%2?r*.43:r;pts.push([x+Math.cos(a)*k,y+Math.sin(a)*k])}poly(pts,col)}
 function scene(){
   var map=d.map||'beach',j,x,y;
   if(map==='rooftop'){
     rect(0,0,W,H,grad(0,0,0,490,[[0,'#5960a4'],[.6,'#d4b4c8'],[1,'#eec28f']]));
     dot(778,132,42,'#fff0b3');cloud(198,128,.9,'#eee3ee');cloud(625,99,1.05,'#f6d9e3');
     for(j=0;j<16;j++){x=j*64;y=228+(j*37)%120;rr(x,y,52,230,4,'#35486c','#7285a8',1);for(var a=0;a<3;a++)for(var b=0;b<9;b++)rect(x+9+a*13,y+12+b*15,5,7,(a+b+j)%3?'#acbde0':'#f4caa5')}
     rect(0,438,W,H-438,grad(0,438,0,H,[[0,'#83b6bf'],[1,'#41687f']]));for(j=0;j<20;j++){x=j*48;path([[x,478],[x-14,540]],'#b8d3d7',1.7)}
   }else if(map==='snow'){
     rect(0,0,W,H,grad(0,0,0,490,[[0,'#9ccce8'],[.6,'#dbedf3'],[1,'#c2dae6']]));
     cloud(173,129,1.1,'#ecf5fc');cloud(685,98,1.05,'#f2f8fc');
     for(j=0;j<12;j++){x=j*91;y=236+(j*59)%120;poly([[x-45,405],[x,y],[x+47,405]],'#8faac4','#7593ac',1);poly([[x-20,y+58],[x,y],[x+22,y+58]],'#fff9f2')}
     rect(0,435,W,H-435,grad(0,435,0,H,[[0,'#e5f2f6'],[1,'#8ebacc']]));for(j=0;j<32;j++){x=(j*137)%W;y=445+(j*47)%90;ell(x,y,8,1.7,'#87b1c7')}
   }else if(map==='space'){
     rect(0,0,W,H,grad(0,0,0,520,[[0,'#172044'],[.62,'#504a89'],[1,'#8b8ab7']]));
     for(j=0;j<53;j++){x=(j*173+31)%W;y=72+(j*83)%250;dot(x,y,j%7===0?2.1:1.15,j%3?'#d5edff':'#fbd7ae')}
     ell(790,142,88,20,null,'#beace6',6);dot(790,142,54,'#e4b5c8','#f4cee1',2);ell(777,124,27,7,'#f5c7db');ell(801,157,20,8,'#ba87b0');ell(790,145,46,8,null,'#eed7e9',3);
     poly([[0,392],[91,327],[175,365],[255,293],[360,395],[443,346],[538,388],[630,306],[736,364],[853,301],[960,383],[960,478],[0,478]],'#454e78');
     poly([[0,425],[167,365],[338,418],[472,376],[620,428],[825,370],[960,427],[960,478],[0,478]],'#69779b');
     rect(0,440,W,H-440,grad(0,440,0,H,[[0,'#8a9cc0'],[1,'#3f526e']]));
     for(j=0;j<30;j++){x=(j*151)%W;y=452+(j*83)%80;ell(x,y,5+(j%6)*3,2+j%3,'#6b7fa5')}
   }else if(map==='garden'){
     rect(0,0,W,H,grad(0,0,0,500,[[0,'#6fb9dc'],[.5,'#d9f0c9'],[1,'#9fc985']]));
     dot(170,128,36,'#fff2b3');cloud(370,113,.9,'#eaf8e6');cloud(780,132,1.15,'#f0f6dc');cloud(90,198,.66,'#f2f9e2');
     poly([[0,327],[100,248],[204,308],[318,231],[435,312],[571,225],[673,295],[812,218],[960,318],[960,478],[0,478]],'#88b48e');
     poly([[0,395],[175,307],[325,373],[463,311],[646,365],[783,313],[960,381],[960,478],[0,478]],'#4e9d75');
     for(j=0;j<17;j++){x=j*62+6;y=362+(j*13)%46;rect(x-3,y,6,31,'#9d7659');ell(x,y,21,25,'#78c885');ell(x-14,y+6,15,17,'#6fb67b');ell(x+14,y+6,15,17,'#80ca84')}
     rect(0,438,W,H-438,grad(0,438,0,H,[[0,'#96c86c'],[1,'#4d9a61']]));
     for(j=0;j<36;j++){x=(j*157)%W;y=452+(j*41)%80;path([[x,y],[x+2,y-5],[x+6,y]],'#dce497',1.5)}
   }else{
     rect(0,0,W,H,grad(0,0,0,500,[[0,'#61bee1'],[.45,'#a9dbdc'],[.78,'#f5c58d'],[1,'#ffd5a1']]));
     dot(789,157,57,'#ffdf9d');cloud(169,150,1.15,'#fff1cc');cloud(450,114,.85,'#ecf9ed');cloud(695,88,.84,'#fff8d9');
     // Rounded sea cliffs, turquoise shoreline and small foam stripes.
     poly([[0,371],[94,308],[155,340],[241,296],[342,377],[0,430]],'#779b91');
     poly([[960,340],[875,300],[800,348],[728,325],[650,402],[960,430]],'#659b96');
     rect(0,368,W,83,grad(0,368,0,451,[[0,'#65bcb5'],[1,'#a2dcc6']]));
     for(j=0;j<12;j++){x=(j*137)%W;y=381+j%4*17;path([[x,y],[x+35,y],[x+48,y+2]],'rgba(250,255,229,.65)',2.2)}
     rect(0,435,W,H-435,grad(0,435,0,H,[[0,'#f9e0ab'],[1,'#d6a570']]));
     for(j=0;j<44;j++){x=(j*181)%W;y=452+(j*29)%80;ell(x,y,1+j%3,1.1,'rgba(153,106,63,.19)')}
     // Friendly shell props beyond the end line.
     for(j=0;j<3;j++){x=25+j*25;y=floor+29+j%2*12;ell(x,y,8,4,'#e89b8d','#ac735f',.8)}
   }
   // A subtle team-half tint does not hide the background.
   rect(0,52,480,floor-52,'rgba(79,176,255,.075)');rect(480,52,480,floor-52,'rgba(255,110,156,.075)');
   rect(0,floor,W,4,'#f9fff3');rect(0,floor+4,W,3,'rgba(27,45,62,.36)');
   for(j=0;j<18;j++)rect(j*55,floor+5,25,4,j<9?'#8ed4f8':'#ffa6c2');
 }
 function net(){
   var y,j;
   rect(476,netTop,8,floor-netTop,grad(476,0,484,0,[[0,'#375b7b'],[.45,'#bfe7f1'],[1,'#3e607b']]));
   for(y=netTop+6;y<floor;y+=12){path([[475,y],[485,y]],'#eef6ef',1.5)}
   rr(471,netTop-5,18,11,5,'#fff5dc','#526d8d',2);
   ell(480,floor+3,22,4,'rgba(26,42,64,.27)');
   rr(471,floor-6,18,12,4,'#496c8b','#cfebf1',1.2);
 }
 function blob(p){
   var q=positions[p.id]||p,x=Number.isFinite&&Number.isFinite(q.x)?q.x:typeof q.x==='number'?q.x:p.x,y=typeof q.y==='number'?q.y:p.y;
   var color=TEAM[p.team]||'#7fdac8',own=p.id===S.you,bob=fx&&p.grounded?Math.sin(time*5+x*.03)*1.4:0,bodyY=y+bob;
   ell(x,floor+5,34,7,'rgba(33,60,69,.36)');
   if(own){dot(x,y,38,null,'#fff6ae',3);poly([[x,y-39],[x-6,y-50],[x+6,y-50]],'#fff5a3','#334f61',1.5)}
   if(p.spike>0)dot(x,y,40,null,'#ffdd85',4);
   if(p.dive>0){ell(x,y+13,42,15,'rgba(220,255,250,.32)');if(fx)for(var j=0;j<6;j++)dot(x-((p.vx||0)>=0?1:-1)*(25+j*7),y+22-j%3*5,2+j%3,'#ffe7b0aa');path([[x-39,y+9],[x-58,y+9]],'#fff6d9',3)}
   ctx.save();ctx.translate(x,bodyY);
   var squash=fx?(p.dive>0 ? .87 : p.grounded&&Math.abs(p.vx||0)>80 ? .94:!p.grounded?1.07:1):1;
   ctx.scale(1.08/squash,squash);
   ctx.beginPath();ctx.moveTo(-31,23);ctx.bezierCurveTo(-36,2,-26,-31,0,-32);ctx.bezierCurveTo(26,-32,36,2,31,23);ctx.quadraticCurveTo(0,32,-31,23);ctx.closePath();
   ctx.fillStyle=grad(-19,-31,24,31,[[0,'#e3ffff'],[.23,color],[.82,color],[1,'#285c82']]);ctx.fill();ctx.strokeStyle='#22405f';ctx.lineWidth=3;ctx.stroke();
   ell(-12,-18,10,5,'rgba(255,255,255,.62)');
   var dx=ball.x>x?3:-3,dy=ball.y<y?-2:2;
   dot(-12,-7,8,'#fff9ed','#244361',1.1);dot(11,-7,8,'#fff9ed','#244361',1.1);
   dot(-12+dx,-7+dy,3.4,'#26364b');dot(11+dx,-7+dy,3.4,'#26364b');ell(-18,4,6,3,'#eea8b1');ell(18,4,6,3,'#eea8b1');
   path([[-5,11],[0,13],[6,10]],'#274660',2);
   rr(-17,19,34,7,3,p.color||color,'#f0fbf7',.8);
   if(d.powerups&&p.spikeMeter>=.95){star(24,-25,10,'#ffe7a2');dot(24,-25,11,null,'#fff8d5',1.3)}
   ctx.restore();
   var name=String(p.name||'Player').slice(0,13),w=Math.min(125,Math.max(62,name.length*7+17)),tx=Math.max(w/2+5,Math.min(W-w/2-5,x)),ty=Math.max(67,y-47);
   rr(tx-w/2,ty-11,w,22,8,'rgba(24,47,69,.91)',own?'#fff2a6':'#c9e7e9',1.15);label(name,tx,ty,13,'#ffffff');
   if(d.powerups){rr(x-25,y+35,50,5,2,'#29405d');var amount=Math.min(1,Math.max(0,p.spikeMeter||0));if(amount>0)rr(x-25,y+35,Math.max(4,50*amount),5,2,amount>=.95?'#ffd677':'#bbf4df')}
   if(p.role)label(p.role,x,y+47,11,'#223c55');
   if(p.feedbackTime>.05&&p.feedback){var f=String(p.feedback),fy=Math.max(72,ty-26);ctx.save();ctx.globalAlpha=Math.min(1,p.feedbackTime*4);rr(tx-72,fy-12,144,24,8,'#264c63','#e1f8ef',1.1);label(f,tx,fy,14,'#fffac4');ctx.restore()}
 }
 function scoreboard(){
   var g=d.goals||[0,0],goal=d.goalLimit||(me&&me.goalLimit)||5;
   rr(305,8,350,46,13,'#203d5b','#eef7ed',2);
   label('BLUE',361,31,17,'#74d4ff');label(g[0],434,31,28,'#92dfff');label(':',480,31,23,'#e1e9e7');label(g[1],526,31,28,'#fca9cb');label('PINK',598,31,17,'#ffb0d0');
   rr(13,11,190,38,10,'#2b576b','#f3f7d9',1.3);label('FIRST TO '+goal,108,30,15,'#fff9cf');
   rr(757,11,190,38,10,'#2b576b','#f3f7d9',1.3);label('RALLY '+(d.rally||0)+'  ·  BEST '+(d.record||0),852,30,15,(d.rally||0)>=7?'#fff184':'#fff9cf');
   if(d.wind)label('WIND '+(d.wind>0?'→':'←'),480,72,15,'#fffce8');
   if(me&&d.powerups&&me.spikeMeter>=.95)label('SUPER SPIKE READY',me.team===0?200:760,79,17,'#fff2a3');
 }
 function bouncyBall(){
   var x=ball.x,y=ball.y,speed=Math.sqrt((ball.vx||0)*(ball.vx||0)+(ball.vy||0)*(ball.vy||0)),j,l,ux,uy;
   // Current ball shadow stays visible on all backgrounds. A falling ball
   // gets a small unobstructed-flight landing forecast (net/player hits can alter it).
   ell(x,floor+5,Math.max(9,25-(floor-y)*.024),5,'rgba(25,39,59,.58)','#f5fff1',1.5);
   if((ball.vy||0)>0&&d.pause<=0){
     var g=d.gravity||575,vy=ball.vy||0,fall=Math.max(0,floor-radius-y),t=(-vy+Math.sqrt(vy*vy+2*g*fall))/g;
     var q=x+(ball.vx||0)*t+.5*(d.wind||0)*t*t,span=W-2*radius;
     q=((q-radius)%(2*span)+2*span)%(2*span);if(q>span)q=2*span-q;q+=radius;
     ell(q,floor-2,18,5,'rgba(255,235,150,.65)','#28455b',2);
   }
   if(fx&&speed>270){ux=(ball.vx||0)/speed;uy=(ball.vy||0)/speed;for(j=3;j>0;j--){l=j*12;dot(x-ux*l,y-uy*l,16-j*3,ball.flash>.1?'rgba(255,241,169,.55)':'rgba(237,255,248,.35)')}}
   if(fx&&(ball.flash>.1||d.rally>=7)){dot(x,y,26,'rgba(255,240,163,.32)');star(x,y,25,'rgba(255,250,199,.23)')}
   dot(x,y,radius+2,null,'#fff9e4aa',2);dot(x,y,radius,'#fff6d9','#263e58',2.7);
   ctx.save();ctx.translate(x,y);ctx.scale(radius/16,radius/16);ctx.rotate(fx?time*2.6+(ball.x||0)*.02:0);
   path([[-13,-6],[-5,-12],[6,-12],[13,-4]],'#f2a37d',4);
   path([[-13,5],[-7,12],[4,12],[13,4]],'#6fbad4',4);
   path([[-1,-13],[3,-5],[3,3],[-1,13]],'#eec668',3.4);ctx.restore();
 }
 function celebration(){
   if(!(d.pause>0))return;
   var message=d.lastTeam===0?'BLUE POINT!':d.lastTeam===1?'PINK POINT!':'SERVE · '+(d.serve===0?'BLUE':'PINK'),col=d.lastTeam>=0?TEAM[d.lastTeam]:'#fff1bc',j,a,r,x,y;
   if(fx&&d.lastTeam>=0){for(j=0;j<18;j++){a=j*2.399;r=45+(1-Math.min(1,d.pause/1.35))*120+j%6*7;x=480+Math.cos(a)*r;y=190+Math.sin(a)*r*.55;ctx.save();ctx.translate(x,y);ctx.rotate(a+time*4);rect(-4,-2,8,4,j%2?col:'#fff4ae');ctx.restore()}}
   rr(315,161,330,59,15,'#284765','#f8f7d9',2.1);label(message,480,190,30,col);
 }
 ctx.save();ctx.clearRect(0,0,W,H);staticPaint('volley:'+d.map+':'+floor,scene);scoreboard();net();
 for(i=0;i<ps.length;i++)blob(ps[i]);
 bouncyBall();celebration();ctx.restore();
}
function hint(S){
 var d=S.data||{},ps=S.players||[],me=null,i;
 for(i=0;i<ps.length;i++)if(ps[i].id===S.you)me=ps[i];
 if(S.phase==='results')return S.message||'Round complete!';
 if(d.pause>0)return d.lastTeam===0?'Blue point!':d.lastTeam===1?'Pink point!':'Serving…';
 var goal=d.goalLimit||(me&&me.goalLimit)||5;
 return me?(me.team===0?'Blue':'Pink')+' team · Move + jump; air tap = spike; down + tap = dive · First to '+goal+(d.powerups&&me.spikeMeter>=.95?' · SUPER SPIKE READY':'') +(me.feedbackTime>.1&&me.feedback?' · '+me.feedback:''):'Keep the ball off your half of the court · First to '+goal+' points';
}
function actionLabel(S){var a=S&&S.players||[];for(var i=0;i<a.length;i++){if(a[i].id===S.you)return a[i].grounded?'JUMP / DIVE':a[i].spikeMeter>=.95?'SUPER SPIKE':'SPIKE'}return 'JUMP'}
root.V7Sports={draw:draw,hint:hint,actionLabel:actionLabel,modeIds:['volley']};
if(typeof module!=='undefined'&&module.exports)module.exports=root.V7Sports;
})(typeof globalThis==='undefined'?this:globalThis);
