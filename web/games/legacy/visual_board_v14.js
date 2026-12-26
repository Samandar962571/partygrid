/* V14 reference-led board artwork. All interactive geometry is unchanged. */
(function(root){
'use strict';
var W=960,H=540,TAU=Math.PI*2;
var COLORS={red:'#df514e',yellow:'#e2a62b',green:'#2da478',blue:'#347bcc',wild:'#35374f'};
var CARD_RANK={skip:'SKIP',reverse:'REV',plus2:'+2',wild:'WILD'};
var SEAT=['#d95b55','#e6b651','#4bac78','#4c86d0'],SEAT_NAME=['RED','GOLD','GREEN','BLUE'];
function fill(c,x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function rr(c,x,y,w,h,r,col,st,lw){r=Math.max(0,Math.min(r||0,w/2,h/2));c.beginPath();c.moveTo(x+r,y);c.lineTo(x+w-r,y);c.quadraticCurveTo(x+w,y,x+w,y+r);c.lineTo(x+w,y+h-r);c.quadraticCurveTo(x+w,y+h,x+w-r,y+h);c.lineTo(x+r,y+h);c.quadraticCurveTo(x,y+h,x,y+h-r);c.lineTo(x,y+r);c.quadraticCurveTo(x,y,x+r,y);c.closePath();if(col){c.fillStyle=col;c.fill()}if(st){c.strokeStyle=st;c.lineWidth=lw||1;c.stroke()}}
function circle(c,x,y,r,col,st,lw){c.beginPath();c.arc(x,y,Math.max(.1,r),0,TAU);if(col){c.fillStyle=col;c.fill()}if(st){c.strokeStyle=st;c.lineWidth=lw||1;c.stroke()}}
function line(c,x,y,u,v,col,w){c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.strokeStyle=col;c.lineWidth=w||1;c.lineCap='round';c.stroke()}
function polygon(c,points,col,st){c.beginPath();for(var i=0;i<points.length;i++)if(i)c.lineTo(points[i][0],points[i][1]);else c.moveTo(points[i][0],points[i][1]);c.closePath();if(col){c.fillStyle=col;c.fill()}if(st){c.strokeStyle=st;c.stroke()}}
function text(c,s,x,y,sz,col,align,weight){c.fillStyle=col||'#fff';c.font=(weight||700)+' '+Math.round(sz||16)+'px Arial,sans-serif';c.textAlign=align||'center';c.textBaseline='middle';c.fillText(String(s),x,y)}
function clipText(s,n){s=String(s||'');return s.length>n?s.slice(0,n-1)+'…':s}
function wrap(c,s,x,y,wi,sz,col,lh,weight){var words=String(s||'').split(/\s+/),ls=[],cur='',q,i;c.font=(weight||700)+' '+sz+'px Arial,sans-serif';for(i=0;i<words.length;i++){q=cur?cur+' '+words[i]:words[i];if(cur&&c.measureText(q).width>wi){ls.push(cur);cur=words[i]}else cur=q}if(cur)ls.push(cur);for(i=0;i<ls.length;i++)text(c,ls[i],x,y+(i-(ls.length-1)/2)*lh,sz,col,'center',weight)}
function grad(c,x,y,u,v,a,b){var g=c.createLinearGradient(x,y,u,v);g.addColorStop(0,a);g.addColorStop(1,b);return g}
function find(S,id){var ps=S.players||[];for(var i=0;i<ps.length;i++)if(ps[i].id===id)return ps[i];return null}
function name(S,id){var p=find(S,id);return p?p.name:'Player'}
function color(S,id){var p=find(S,id);return p?p.color||'#c4e6dd':'#c4e6dd'}
function has(arr,val){return arr&&arr.indexOf(val)!==-1}
function bg(c,a,b){fill(c,0,0,W,H,grad(c,0,0,960,540,a,b));for(var i=0;i<32;i++)circle(c,(i*157+33)%W,(i*173+19)%H,1.3+i%3,'#ffffff12')}
// Motion is optional, bounded and local. Never change the authoritative face/number.
function motion(d){if(root.PG_EFFECT_BUDGET===false||root.PG_REDUCED_MOTION||d&&d.ludo_animation_speed==='off')return false;try{if(root.matchMedia&&root.matchMedia('(prefers-reduced-motion: reduce)').matches)return false;if(root.localStorage){var q=root.localStorage.getItem(typeof root.PG_EFFECT_BUDGET==='undefined'?'pg-tv-quality':'pg-quality');if(q==='low'||q==='potato'||root.localStorage.getItem('pg-game-effects')==='false')return false}}catch(e){}return true}
function rings(c,x,y,r,age,col){if(age<0||age>1)return;var a=Math.max(0,1-age);c.save();c.globalAlpha=a*.85;circle(c,x,y,r+age*19,null,col,3);c.globalAlpha=a*.48;circle(c,x,y,r+age*32,null,col,1.5);c.restore()}
function progress(c,x,y,w,left,total){rr(c,x,y,w,8,4,'#0b1428','#c1d6e74a');if(left>0)rr(c,x+2,y+2,Math.max(2,Math.min(w-4,(w-4)*left/total)),4,2,left<3?'#f79b9b':'#b9e7be')}
function chip(c,label,y,col,w){w=w||350;rr(c,480-w/2,y,w,38,19,'#121a2d',col,1.5);text(c,label,480,y+19,16,'#fff6e8')}
function dim(c,label,x,y,sz){text(c,label,x,y,sz||13,'#f9f4e8')}
function title(c,label,x,y){text(c,label,x,y,13,'#e6dce9')}
function avatar(c,x,y,col,mark){rr(c,x-21,y-19,42,42,13,'#10203365');rr(c,x-21,y-23,42,42,13,col,'#fff4df',2);circle(c,x-8,y-6,5.5,'#f7f7ed');circle(c,x+8,y-6,5.5,'#f7f7ed');circle(c,x-7,y-5,2.3,'#21333e');circle(c,x+9,y-5,2.3,'#21333e');c.beginPath();c.arc(x,y+3,7,.16,Math.PI-.16);c.strokeStyle='#21333e';c.lineWidth=2.5;c.stroke();if(mark)circle(c,x+18,y-20,5,'#ffdd73','#fff3d1',1)}
function plainCard(c,x,y,w,h,obj,highlight,back){
 var col=back?'#7549b5':COLORS[obj.color]||'#464861',rank=back?'CC':CARD_RANK[obj.rank]||String(obj.rank),f=highlight?'#ffde7b':'#fff5df';
 rr(c,x+3,y+6,w,h,9,'#07192388');rr(c,x,y,w,h,9,col,f,highlight?4:2);
 if(back){rr(c,x+6,y+6,w-12,h-12,6,null,'#ffffff55',1.4);text(c,'CC',x+w/2,y+h/2,Math.min(w,h)*.31,'#fff5df');return}
 text(c,rank,x+w/2,y+h/2,rank.length>2?Math.min(w,h)*.27:Math.min(w,h)*.43,'#fffaf0');
 if(obj.color==='wild'){var k;for(k=0;k<4;k++)circle(c,x+w/2-12+k*8,y+h*.82,3.8,[COLORS.red,COLORS.blue,COLORS.green,COLORS.yellow][k])}
 if(highlight){circle(c,x+w-10,y+10,5,'#ffdf79')}
}
function arcArrow(c,x,y,r,dir){c.save();c.strokeStyle='#ffda6b';c.lineWidth=8;c.lineCap='round';c.beginPath();c.arc(x,y,r,3.55,5.9);c.stroke();var a=dir<0?3.55:5.9,px=x+Math.cos(a)*r,py=y+Math.sin(a)*r,ang=a+(dir<0?-Math.PI/2:Math.PI/2);polygon(c,[[px+Math.cos(ang)*13,py+Math.sin(ang)*13],[px+Math.cos(ang+2.3)*20,py+Math.sin(ang+2.3)*20],[px+Math.cos(ang-2.3)*20,py+Math.sin(ang-2.3)*20]],'#ffda6b');c.restore()}
function cards14(c,S){
 var d=S.data||{},hand=S.display?[]:d.hand||[],counts=d.card_counts||{},ids=d.order||[],own=d.turn===S.you&&d.card_stage==='play',i,id,x,y,p,ev=d.card_event,one=d.card_one_left||[],active=d.active_color,col=COLORS[active]||'#fff5d8';
 var neon=d.card_theme==='neon',felt=d.card_theme==='felt';
 bg(c,neon?'#263855':felt?'#2a795c':'#256b51',neon?'#211d41':'#123d34');
 var g=c.createRadialGradient(480,200,12,480,200,265);g.addColorStop(0,'#f9d29435');g.addColorStop(1,'#fffed000');fill(c,220,0,520,440,g);
 chip(c,d.card_stage==='between'?'HAND COMPLETE · NEXT DEAL':one.length?'LAST CARD! · '+clipText(one.map(function(k){return name(S,k)}).join(', '),24):own?'YOUR TURN · MATCH OR DRAW':clipText(name(S,d.turn),22)+' TO PLAY',12,'#b2d2c2',430);
 text(c,'HAND '+(d.card_round||1)+' / '+(d.card_rounds||1),27,28,13,'#d4e8cb','left');text(c,Math.ceil(d.card_turn_left||0)+'s',931,28,21,'#fff0c7','right');progress(c,838,45,93,d.card_turn_left,d.card_stage==='between'?3:(d.card_turn_duration||15));
 for(i=0;i<ids.length;i++){id=ids[i];p=find(S,id);if(!p)continue;var left=i%2===0,row=Math.floor(i/2);x=left?(row<3?110:235):(row<3?850:725);y=92+(row%3)*65;var activeTurn=id===d.turn;avatar(c,x,y,p.color||'#54abc1',activeTurn);text(c,clipText(p.name,16),x,y+31,12,'#fff6e8');text(c,(counts[id]||0)+' cards'+((d.card_rounds||1)>1?' · '+((d.card_match_points||{})[id]||0)+'W':''),x,y+45,10,'#dcebe0')}
 arcArrow(c,480,241,143,d.card_direction===-1?-1:1);
 plainCard(c,329,154,106,145,{color:'wild',rank:'wild'},false,true);if(d.top_card)plainCard(c,397,154,110,145,d.top_card,false,false);
 text(c,'DRAW PILE',376,313,11,'#e3eae0');text(c,'DISCARD',468,313,11,'#e3eae0');
 circle(c,643,208,27,col,'#fff4e1',3);text(c,active?active.toUpperCase():'COLOR',643,246,13,'#fff4df');text(c,d.card_pending_draw?'STACK +'+d.card_pending_draw:d.card_direction===-1?'REVERSE':'CLOCKWISE',643,269,12,'#ffdf91');
 if(ev&&motion(d)&&ev.age<.38){var f=Math.max(0,Math.min(1,ev.age/.38));c.save();c.globalAlpha=Math.max(0,.55*(1-f));if(ev.kind==='play'&&d.top_card)plainCard(c,397+(1-f)*48,154+(1-f)*10,110,145,d.top_card,false,false);else if(ev.kind==='draw')plainCard(c,329+f*84,154+f*83,70,100,null,false,true);c.restore()}
 rr(c,782,253,140,62,15,d.card_draw_allowed?'#fbe088':'#345748',d.card_draw_allowed?'#fff2c8':'#a7b29a',2);text(c,d.card_pending_draw?'DRAW '+d.card_pending_draw:'DRAW ONE',852,283,18,d.card_draw_allowed?'#254633':'#dddfd0');
 if(S.display||!hand.length){text(c,'HANDS ARE PRIVATE · USE YOUR PHONE',480,342,15,'#d8e9d8');var step=Math.min(108,880/Math.max(ids.length,1)),sx=(960-step*ids.length)/2;for(i=0;i<ids.length;i++){id=ids[i];x=sx+i*step+step/2;plainCard(c,x-26,372,52,80,null,false,true);text(c,counts[id]||0,x,463,18,'#fff7df');text(c,clipText(name(S,id),11),x,486,13,'#fff7df')}}
 else{
  text(c,'YOUR HAND · '+hand.length+' CARDS'+(own?' · '+(d.can_play||[]).length+' PLAYABLE':'')+(hand.length>16?' · more on phone':''),480,333,13,'#e8f1de');
  for(i=0;i<Math.min(16,hand.length);i++){x=44+(i%8)*109;y=345+Math.floor(i/8)*94;p=hand[i];c.save();if(own&&!has(d.can_play,p.id))c.globalAlpha=.65;plainCard(c,x,y,98,83,p,own&&has(d.can_play,p.id),false);c.restore()}
 }
 if(d.card_stage==='between'){rr(c,270,180,420,80,16,'#172e29','#f7e6a6',3);text(c,'HAND COMPLETE',480,205,25,'#fff5dc');text(c,'Next deal in '+Math.ceil(d.card_turn_left||0)+'s',480,239,16,'#d7e2cd')}
 wrap(c,d.notice||'Match color or number. Wild changes color.',480,530,914,12,'#f5f1de',14,500)
}
var BX=270,BY=84,BS=72,LINES=[],i,j;
for(i=0;i<5;i++){var a=[],b=[];for(j=0;j<5;j++){a.push(i*5+j);b.push(j*5+i)}LINES.push(a,b)}
LINES.push([0,6,12,18,24],[4,8,12,16,20]);
function bingo14(c,S){
 var d=S.data||{},board=S.display?[]:d.bingo_board||[],priv=board.length===25,called=d.called||[],counts=d.bingo_progress||d.bingo_lines||{},target=d.bingo_target||5,ptn=d.bingo_pattern||'lines',own=d.turn===S.you,i,j,n,x,y,p,marked={},complete=[],near=[];
 if(!priv){board=[];for(i=1;i<=25;i++)board.push(i)}
 bg(c,d.bingo_theme==='night'?'#312967':d.bingo_theme==='carnival'?'#5a255d':'#432360','#1d1234');
 chip(c,(d.bingo_near&&priv?'ONE CALL AWAY! · '+(own?'YOUR TURN':clipText(name(S,d.turn),18)+' TO CALL'):own?'B I N G O · YOUR TURN':'B I N G O · '+clipText(name(S,d.turn),20)+' TO CALL'),15,'#8a759c',420);
 text(c,priv?'YOUR PRIVATE BOARD':'PUBLIC NUMBER CALLS',480,66,12,'#f0dce9');
 for(i=0;i<25;i++)if(has(called,board[i]))marked[i]=true;
 if(priv&&ptn!=='corners'&&ptn!=='full-house')for(i=0;i<LINES.length;i++){n=0;for(j=0;j<5;j++)if(marked[LINES[i][j]])n++;if(n===5)complete.push(i);else if(n===4&&d.bingo_near)near.push(i)}
 for(i=0;i<25;i++){
  x=BX+(i%5)*BS;y=BY+Math.floor(i/5)*BS;n=board[i];
  rr(c,x+3,y+6,66,66,9,'#1c102d80');rr(c,x+3,y+2,66,66,9,'#fff2ce',marked[i]?'#f9b1c8':'#fffae6',marked[i]?2:1);
  if(marked[i]){circle(c,x+36,y+36,27,'#ff80ab');circle(c,x+36,y+36,24,null,'#ffb6cf',1.1)}
  text(c,n,x+36,y+36,29,marked[i]?'#b42d60':'#402649');
  if(priv&&ptn==='corners'&&has([0,4,20,24],i))rr(c,x+3,y+2,66,66,9,null,'#e7aa45',3);
  if(n===d.bingo_last){rr(c,x+3,y+2,66,66,9,null,'#ffcc5b',3);if(d.bingo_event&&motion(d))rings(c,x+36,y+36,25,d.bingo_event.age/.5,'#ffe3a1')}
 }
 function stripe(arr,col,w){var a=arr[0],b=arr[4],ax=BX+(a%5+.5)*BS,ay=BY+(Math.floor(a/5)+.5)*BS,bx=BX+(b%5+.5)*BS,by=BY+(Math.floor(b/5)+.5)*BS;c.save();c.translate((ax+bx)/2,(ay+by)/2);c.rotate(Math.atan2(by-ay,bx-ax));rr(c,-Math.sqrt(Math.pow(bx-ax,2)+Math.pow(by-ay,2))/2-35,-33,Math.sqrt(Math.pow(bx-ax,2)+Math.pow(by-ay,2))+70,66,29,null,col,w);c.restore()}
 for(i=0;i<near.length;i++)stripe(LINES[near[i]],'#ffdb79',4);
 for(i=0;i<complete.length;i++)stripe(LINES[complete[i]],'#ffea91',5);
 rr(c,28,103,210,46,22,'#18152f','#a790c8',1.5);text(c,'BINGO: '+(priv?(counts[S.you]||0)+' / '+target:target+' '+(ptn==='full-house'?'CELLS':ptn==='corners'?'CORNERS':'LINES')),133,126,17,'#fff0d6');
 var ps=(S.players||[]).slice().sort(function(a,b){return(counts[b.id]||0)-(counts[a.id]||0)});for(i=0;i<ps.length;i++){p=ps[i];y=166+i*23;circle(c,39,y,6,p.color||'#fff5df');text(c,clipText(p.name,15),53,y,13,'#f5e7df','left');text(c,(counts[p.id]||0)+'/'+target,225,y,13,p.id===d.turn?'#ffdc7b':'#dfcce9','right')}
 text(c,d.bingo_near&&priv?'ONE CALL AWAY!':ptn==='corners'?'FOUR CORNERS':ptn==='full-house'?'FULL HOUSE':'ROWS · COLUMNS · DIAGONALS',133,408,12,'#ffdb87');
 title(c,'LAST CALL',807,103);circle(c,810,188,63,'#120e2455');circle(c,807,181,60,'#ffd06a','#fff6cf',3);circle(c,796,160,8,'#fff6ce99');text(c,d.bingo_last||'–',807,181,50,'#4d3328');
 dim(c,d.bingo_last_caller?clipText(name(S,d.bingo_last_caller),18)+' called it':'No calls yet',807,256,12);
 text(c,(d.bingo_count||0)+' / 25 called',807,276,15,'#e3cce7');text(c,Math.ceil(d.bingo_turn_left||0)+'s',807,317,25,'#fff4d9');progress(c,735,340,144,d.bingo_turn_left,d.bingo_turn_duration||13);
 wrap(c,(d.bingo_recent||[]).length?'RECENT: '+d.bingo_recent.join(' · '):'Choose an uncalled number.',808,389,218,13,'#f1dfeb',17,500);
 wrap(c,d.notice||'Complete your selected pattern.',480,501,880,16,'#f9e8d6',19);
 if((d.bingo_winners||[]).length){rr(c,320,232,320,76,18,'#2b1846','#ffdd87',3);text(c,'B I N G O !',480,258,30,'#ffdc75');text(c,d.bingo_winners.map(function(pid){return clipText(name(S,pid),10)}).join(' · '),480,284,14,'#fff1d4')}
}
var LX=270,LY=54,LS=28,GOAL=56;
var TRACK=[[1,6],[2,6],[3,6],[4,6],[5,6],[6,5],[6,4],[6,3],[6,2],[6,1],[6,0],[7,0],[8,0],[8,1],[8,2],[8,3],[8,4],[8,5],[9,6],[10,6],[11,6],[12,6],[13,6],[14,6],[14,7],[14,8],[13,8],[12,8],[11,8],[10,8],[9,8],[8,9],[8,10],[8,11],[8,12],[8,13],[8,14],[7,14],[6,14],[6,13],[6,12],[6,11],[6,10],[6,9],[5,8],[4,8],[3,8],[2,8],[1,8],[0,8],[0,7],[0,6]];
var SAFE=[0,8,13,21,26,34,39,47];
var YARDS=[[[1.5,1.5],[4.5,1.5],[1.5,4.5],[4.5,4.5]],[[10.5,1.5],[13.5,1.5],[10.5,4.5],[13.5,4.5]],[[10.5,10.5],[13.5,10.5],[10.5,13.5],[13.5,13.5]],[[1.5,10.5],[4.5,10.5],[1.5,13.5],[4.5,13.5]]];
function lpos(seat,n,j){if(n<0)return YARDS[seat][j];if(n<=50){var p=TRACK[(seat*13+n)%52];return [p[0]+.5,p[1]+.5]}var k=n-51,q=[[1+k,7],[7,1+k],[13-k,7],[7,13-k]][seat];return [q[0]+.5,q[1]+.5]}
function star(c,x,y,r,col){var a=[],i;for(i=0;i<10;i++){var q=i*Math.PI/5-Math.PI/2,l=i%2?r*.44:r;a.push([x+Math.cos(q)*l,y+Math.sin(q)*l])}polygon(c,a,col)}
function dice(c,x,y,roll){rr(c,x+4,y+7,82,82,15,'#12203390');rr(c,x+2,y+4,82,82,15,'#cfb28b','#a68f72',2);rr(c,x,y,82,78,15,grad(c,x,y,x+58,y+78,'#fffdf4','#ddc9ac'),'#fff1ce',2);rr(c,x+5,y+5,72,66,11,null,'#ffffff9c',1.5);var dots={1:[[1,1]],2:[[0,0],[2,2]],3:[[0,0],[1,1],[2,2]],4:[[0,0],[2,0],[0,2],[2,2]],5:[[0,0],[2,0],[1,1],[0,2],[2,2]],6:[[0,0],[0,1],[0,2],[2,0],[2,1],[2,2]]}[roll]||[];for(var i=0;i<dots.length;i++)circle(c,x+20+dots[i][0]*21,y+18+dots[i][1]*21,5.5,'#25202b','#938394',.7)}
function pawn(c,x,y,col,n,label,active){
 if(active)circle(c,x,y,15,null,'#ffdf73',3);rr(c,x-10,y-8,22,22,6,'#23172b70');rr(c,x-10,y-11,20,21,6,col,'#fff8e8',1.5);circle(c,x-4,y-4,2.4,'#fff8e8');circle(c,x+4,y-4,2.4,'#fff8e8');circle(c,x-4,y-4,1.1,'#27313d');circle(c,x+4,y-4,1.1,'#27313d');text(c,label,x,y+4,10,'#fff7e0')
}
function ludo14(c,S){
 var d=S.data||{},seats=d.ludo_seats||{},pawns=d.ludo_pawns||{},turn=d.turn,home=d.ludo_home||{},roll=d.ludo_roll||0,own=turn===S.you,i,j,k,px,py,n,seat,p,pt,col,active,x,y;
 if(d.ludo_theme==='night')bg(c,'#382664','#231836');else if(d.ludo_theme==='mithai')bg(c,'#8b4961','#522d4a');else bg(c,'#713440','#351a35');
 var animate=motion(d),mvDuration=d.ludo_animation_speed==='fast' ? .30 : .55;
 var boardBase=d.ludo_theme==='night'?'#c0c9ed':d.ludo_theme==='mithai'?'#ffe1bd':'#f6f0de';
 chip(c,(d.ludo_roll===6?'SIX! · ':'')+(own?'YOUR TURN':clipText(name(S,turn),18)+' TO PLAY')+(d.ludo_quick?' · QUICK':d.ludo_team_mode?' · TEAMS':''),5,'#b0a5bb',400);rr(c,LX-8,LY-5,436,432,12,'#25142b66');rr(c,LX-4,LY-4,428,428,10,'#f9e8ce','#fff2d9',2);
 fill(c,LX,LY,420,420,boardBase);
 var corners=[[0,0],[9,0],[9,9],[0,9]];
 for(i=0;i<4;i++){
  var q=corners[i],left=LX+q[0]*LS,top=LY+q[1]*LS;
  rr(c,left+1,top+1,166,166,12,SEAT[i],'#ffedd4',3);
  for(j=0;j<4;j++){pt=YARDS[i][j];circle(c,LX+pt[0]*LS,LY+pt[1]*LS,17,'#191b3929','#ffffff8e',1.6)}
 }
 for(i=0;i<52;i++){pt=TRACK[i];x=LX+pt[0]*LS;y=LY+pt[1]*LS;var sc=i%13===0?SEAT[Math.floor(i/13)]:'#fcf7e7';rr(c,x+.5,y+.5,27,27,1,sc,'#9d9c91',.8);if(has(SAFE,i)){circle(c,x+14,y+14,11,i%13===0?'#30445399':'#e6cd84','#655936',1.1);star(c,x+14,y+14,8,i%13===0?'#fff6da':'#6d5934')}}
 for(i=0;i<4;i++)for(j=0;j<6;j++){pt=lpos(i,51+j,0);x=LX+(pt[0]-.5)*LS;y=LY+(pt[1]-.5)*LS;fill(c,x,y,LS,LS,SEAT[i]);c.strokeStyle='#f6edcf';c.lineWidth=1;c.strokeRect(x+.5,y+.5,LS-1,LS-1)}
 var cx=LX+7.5*LS,cy=LY+7.5*LS;polygon(c,[[cx,cy],[LX+6*LS,LY+6*LS],[LX+6*LS,LY+9*LS]],SEAT[0]);polygon(c,[[cx,cy],[LX+6*LS,LY+6*LS],[LX+9*LS,LY+6*LS]],SEAT[1]);polygon(c,[[cx,cy],[LX+9*LS,LY+6*LS],[LX+9*LS,LY+9*LS]],SEAT[2]);polygon(c,[[cx,cy],[LX+6*LS,LY+9*LS],[LX+9*LS,LY+9*LS]],SEAT[3]);circle(c,cx,cy,19,'#ffdb71','#fff3e0',2);text(c,'HOME',cx,cy,8,'#69472b');
 var groups={},tokens=[];
 for(k in pawns)if(Object.prototype.hasOwnProperty.call(pawns,k)){
  seat=seats[k];if(typeof seat!=='number')continue;if(!find(S,k))continue;
  for(i=0;i<pawns[k].length;i++){
   n=pawns[k][i];var mv=d.ludo_event;if(n===GOAL&&!(animate&&mv&&mv.kind==='move'&&mv.player===k&&mv.pawn===i&&mv.age<mvDuration))continue;pt=lpos(seat,n,i);var key=pt[0]+','+pt[1];
   var tok={id:k,seat:seat,num:i,n:n,pt:pt};tokens.push(tok);if(!groups[key])groups[key]=[];groups[key].push(tok)
  }
 }
 for(i=0;i<tokens.length;i++){
  var o=tokens[i],key2=o.pt[0]+','+o.pt[1],group=groups[key2],idx=group.indexOf(o),off=group.length>1?7:0;
  px=LX+o.pt[0]*LS+Math.cos(idx*TAU/Math.max(group.length,1))*off;py=LY+o.pt[1]*LS+Math.sin(idx*TAU/Math.max(group.length,1))*off;
  var mv=d.ludo_event;
  if(animate&&mv&&mv.kind==='move'&&mv.player===o.id&&mv.pawn===o.num&&mv.age<mvDuration){
   var f=Math.max(0,Math.min(1,mv.age/mvDuration)),a,b,h;
   if(mv.old<0){a=lpos(o.seat,mv.old,o.num);b=lpos(o.seat,mv.new,o.num);h=f}
   else{var z=mv.old+(mv.new-mv.old)*f,lo=Math.floor(z);a=lpos(o.seat,lo,o.num);b=lpos(o.seat,Math.min(mv.new,lo+1),o.num);h=z-lo}
   px=LX+(a[0]+(b[0]-a[0])*h)*LS;py=LY+(a[1]+(b[1]-a[1])*h)*LS-8*Math.sin(f*Math.PI);
  }
  if(animate&&mv&&mv.kind==='move'&&mv.age<mvDuration&&(mv.victims||[]).length){
   for(j=0;j<mv.victims.length;j++){var victim=mv.victims[j];if(victim.player===o.id&&victim.pawn===o.num){var v=lpos(o.seat,victim.old,o.num),u=lpos(o.seat,-1,o.num),f2=mv.age/mvDuration;px=LX+(v[0]+(u[0]-v[0])*f2)*LS;py=LY+(v[1]+(u[1]-v[1])*f2)*LS-36*Math.sin(f2*Math.PI)}}
  }
  active=d.ludo_phase==='move'&&o.id===turn&&((o.n<0&&roll===6)||(o.n>=0&&o.n<GOAL&&o.n+roll<=GOAL));
  pawn(c,px,py,SEAT[o.seat],o.n,o.num+1,active)
 }
 text(c,'PLAYER HOMES',130,93,14,'#f4dfd9');
 var ps=S.players||[],yy=113;
 for(i=0;i<ps.length;i++){
  p=ps[i];seat=seats[p.id];if(typeof seat!=='number')continue;
  if(p.id===turn)rr(c,26,yy,211,45,12,'#492738','#f5d88a',2);
  circle(c,45,yy+22,9,SEAT[seat],'#fff3dd',1.5);text(c,clipText(p.name,12),65,yy+13,13,'#f4f1e2','left');text(c,(home[p.id]||0)+' / '+(d.ludo_target||4)+' HOME',65,yy+31,12,'#cce2cc','left',600);yy+=49
 }
 text(c,'QUICK RULES',130,353,14,'#e7e1c7');wrap(c,d.ludo_team_mode?'6 enters a pawn. Teammates cannot capture each other. Both partners finish to win.':'6 enters a pawn and earns another roll. Stars are safe.'+(d.ludo_capture_bonus?' Capture = extra roll.':' Exact roll to finish.'),130,407,190,13,'#dbe9dc',18,500);
 text(c,own?'YOUR TURN':clipText(name(S,turn),13)+' TO PLAY',829,94,17,'#e4f0d0');
 var ev=d.ludo_event,face=d.ludo_roll||d.ludo_last_roll||(ev&&ev.roll)||0;
 if(ev&&ev.roll===6){rr(c,774,112,106,103,17,'#8a6d3d','#ffe99c',2);if(animate)rings(c,829,163,49,ev.age/.7,'#ffe89a')}
 c.save();c.translate(779,115);c.scale(1.25,1.25);dice(c,0,0,face);c.restore();
 text(c,roll?'ROLLED '+roll:ev&&ev.roll===6?'SIX!':'ROLL THE DICE',829,232,15,'#f4e4b5');text(c,Math.ceil(d.ludo_turn_left||0)+' seconds',829,259,18,'#e2e9d3');progress(c,750,287,160,d.ludo_turn_left,d.ludo_turn_duration||15);
 rr(c,728,351,194,67,15,own&&d.ludo_phase==='roll'?'#ffdc7b':'#59334d',own&&d.ludo_phase==='roll'?'#fff3d0':'#a88095',2);
 text(c,d.ludo_phase==='roll'?'ROLL':'SELECT PAWN',825,382,20,own&&d.ludo_phase==='roll'?'#432639':'#f5efcd');
 wrap(c,d.ludo_phase==='move'?'Tap highlighted pawn or use phone choice.':'Roll from phone or tap this button.',828,449,190,13,'#d9e3d9',17,500);
 if(ev&&ev.kind==='move'&&(ev.home||ev.captured)){
  var msg=ev.home?'HOME!':'CAPTURE '+ev.captured;rr(c,370,38,220,30,15,'#49253e','#ffe297',2);text(c,msg,480,53,16,'#ffe297');if(animate&&ev.home)rings(c,cx,cy,18,ev.age/.75,'#ffe891')
 }
 wrap(c,d.notice||'Your turn',480,505,630,15,'#e8f0df',17)
}

var R=root.PGVisualRenderers||(root.PGVisualRenderers={});
R.cards={draw:cards14};R.bingo={draw:bingo14};R.ludo={draw:ludo14};
})(typeof window!=='undefined'?window:typeof globalThis!=='undefined'?globalThis:this);
