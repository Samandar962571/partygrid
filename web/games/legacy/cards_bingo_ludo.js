/* Original vector tabletop art. Written in ES5 for Android-TV browsers. */
(function(root){
'use strict';
var W=960,H=540,TAU=Math.PI*2;
var COLORS={red:'#d95557',yellow:'#e4b547',green:'#4baf83',blue:'#4b8ad0',wild:'#334255'};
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
function wood(c,theme){
 if(theme==='neon'){bg(c,'#19283c','#281c42');for(var j=0;j<6;j++)line(c,20,j*96+20,940,j*96+20,'#6397c425',1);return}
 if(theme==='felt'){bg(c,'#124f40','#143b3c');for(var k=0;k<7;k++)line(c,k*170,0,k*170+75,540,'#f0ffe00b',1);return}
 fill(c,0,0,W,H,grad(c,0,0,0,540,'#4f3027','#281e22'));
 for(var i=0;i<9;i++){var y=i*60;fill(c,0,y,960,58,i%2?'#80553936':'#c3855533');line(c,0,y,960,y,'#241820',2)}
 for(i=0;i<90;i++){var yy=(i*43+31)%540,x=(i*107+17)%900;line(c,x,yy,x+30+i%69,yy-1,'#e2a47823',1)}
}
function badge(c,txt,x,y,w,col){rr(c,x,y,w,32,9,'#172337',col||'#b3cadc',1.5);text(c,txt,x+w/2,y+16,13,col||'#e8eef8')}
function progress(c,x,y,w,left,total){rr(c,x,y,w,8,4,'#0b1428','#c1d6e74a');if(left>0)rr(c,x+2,y+2,Math.max(2,Math.min(w-4,(w-4)*left/total)),4,2,left<3?'#f79b9b':'#b9e7be')}
function card(c,x,y,w,h,obj,on,back){
 var col=back?'#344a61':COLORS[obj.color]||'#344255',rank=CARD_RANK[obj.rank]||String(obj.rank);
 rr(c,x+3,y+4,w,h,9,'#1d14156c');
 rr(c,x,y,w,h,9,'#fff3d9',on?'#baff97':'#d8c49e',on?3:1.5);
 rr(c,x+4,y+4,w-8,h-8,7,col,'#23324633',1);
 c.save();c.translate(x+w/2,y+h/2);c.rotate(-.16);
 if(back){rr(c,-w*.32,-h*.3,w*.64,h*.6,6,'#6a8192','#dce9d8',1.2);circle(c,0,0,Math.min(w,h)*.17,'#b9d6c8');text(c,'CC',0,0,Math.min(w,h)*.16,'#364f5d')}
 else{
  rr(c,-w*.34,-h*.29,w*.68,h*.58,Math.min(w,h)*.22,'#fff4df');
  text(c,rank,0,0,Math.min(w,h)*(rank.length>2 ? .22 : .43),col);
  if(obj.color==='wild'){var rs=Math.min(w,h)*.06;for(var i=0;i<4;i++)circle(c,-rs*3+i*rs*2,h*.19,rs,['#d95557','#e4b547','#4baf83','#4b8ad0'][i])}
 }
 c.restore();
 if(!back){text(c,rank,x+13,y+13,Math.min(12,h*.13),'#fff8e9');text(c,rank,x+w-13,y+h-11,Math.min(12,h*.13),'#fff8e9')}
}
function cards(c,S){
 var d=S.data||{},counts=d.card_counts||{},hand=d.hand||[],turn=d.turn,active=d.active_color,own=turn===S.you&&d.card_stage!=='between'&&d.card_stage!=='complete',ids=d.order||[],n=ids.length,i,p,k,x,y,obj;
 wood(c,d.card_theme);
 rr(c,18,15,924,54,15,'#2c2632','#d9b27c88',1.5);text(c,'COLOR CARDS  ·  HAND '+(d.card_round||1)+' / '+(d.card_rounds||1),480,34,25,'#f9e0b0');text(c,d.card_stage==='between'?'HAND COMPLETE · NEXT DEAL':own?'YOUR TURN · MATCH OR DRAW':name(S,turn)+' TO PLAY',480,54,13,own?'#c7f1b8':'#e9ceac');
 rr(c,21,87,176,242,18,'#32262c','#caa37a',1.5);text(c,'PLAYERS',109,106,14,'#f7dab3');
 for(i=0;i<n;i++){k=ids[i];p=find(S,k);if(!p)continue;y=126+i*24;if(k===turn)rr(c,30,y-9,158,22,7,'#5d4c38','#bcd49c',1);circle(c,42,y+2,5,p.color||'#ffe6bf');text(c,clipText(p.name,12),52,y+2,12,'#f0e3d4','left');text(c,(counts[k]||0)+'c'+((d.card_rounds||1)>1?' · '+((d.card_match_points||{})[k]||0)+'W':''),180,y+2,12,'#e7d4b6','right',600)}
 rr(c,220,87,490,242,18,d.card_theme==='neon'?'#23395a':d.card_theme==='felt'?'#225e4a':'#2c4440','#a4bea0',2);
 if((d.card_one_left||[]).length){var one=(d.card_one_left||[]).map(function(pid){return clipText(name(S,pid),12)}).join(', ');rr(c,231,286,200,29,9,'#f1d78d','#ffe9ae',1);text(c,clipText(one,20)+' · LAST CARD',331,300,11,'#43372d');}
 text(c,'DRAW PILE',328,108,13,'#dce9ce');card(c,266,129,100,151,{color:'wild',rank:'wild'},false,true);card(c,274,135,100,151,{color:'wild',rank:'wild'},false,true);
 text(c,'DISCARD',493,108,13,'#dce9ce');if(d.top_card)card(c,445,129,105,151,d.top_card,false,false);
 circle(c,641,170,29,COLORS[active]||'#87929a','#fdf1d2',2);text(c,active?active.toUpperCase():'COLOR',641,215,13,'#f3e6c9');var dir=d.card_direction===-1?-1:1;line(c,464-dir*20,303,464+dir*20,303,'#d8efc9',4);polygon(c,[[464+dir*26,303],[464+dir*13,294],[464+dir*13,312]],'#d8efc9');text(c,dir<0?'REVERSE':'CLOCKWISE',531,303,13,'#c7e4d3');
 if(d.card_pending_draw){badge(c,'STACK +'+d.card_pending_draw,578,246,119,'#ffd994')}
 var evt=d.card_event;
 if(evt&&motion(d)&&evt.age<.38){
  var f=Math.min(1,evt.age/.38),u=1-f;
  if(evt.kind==='play'&&d.top_card){c.save();c.globalAlpha=u*.8;card(c,445+u*34,129+u*16,105,151,d.top_card,false,false);c.restore()}
  else if(evt.kind==='draw'){c.save();c.globalAlpha=u*.7;card(c,274+f*86,135+f*65,70,101,{color:'wild',rank:'wild'},false,true);c.restore()}
 }
 rr(c,728,87,211,242,18,'#32262c','#caa37a',1.5);
 text(c,'TURN TIMER',833,111,15,'#f0d4aa');text(c,Math.ceil(d.card_turn_left||0)+'s',833,151,39,'#f4e9cf');progress(c,753,177,160,d.card_turn_left,d.card_stage==='between'?3:(d.card_turn_duration||15));
 wrap(c,d.card_pending_draw?'Stack another +2 or take '+d.card_pending_draw+' cards.':'Match color or number. Wild changes color.',833,215,185,14,'#e9ddcd',17,500);
 rr(c,782,253,140,62,13,d.card_draw_allowed?'#b1d59a':'#605149',d.card_draw_allowed?'#e9f7cd':'#b6977c',2);text(c,d.card_pending_draw?'DRAW '+d.card_pending_draw:'DRAW ONE',852,283,18,d.card_draw_allowed?'#253428':'#e3d7c6');
 if(S.display||!hand.length){
  rr(c,23,345,914,170,18,'#33272d','#caa37a',1.5);text(c,'HANDS ARE PRIVATE',480,366,17,'#f3d6ae');
  var step=Math.min(109,860/Math.max(1,n)),sx=(W-step*n)/2;
  for(i=0;i<n;i++){k=ids[i];x=sx+i*step;obj=counts[k]||0;card(c,x+step/2-25,384,50,73,{color:'wild',rank:'wild'},false,true);text(c,obj,x+step/2,445,19,'#ffffff');text(c,clipText(name(S,k),10),x+step/2,475,13,color(S,k));}
 }else{
  text(c,'YOUR HAND · '+hand.length+' CARDS'+(own?' · '+(d.can_play||[]).length+' PLAYABLE':'')+(hand.length>16?' · more on phone':''),480,337,14,'#fbe9c8');
  for(i=0;i<Math.min(16,hand.length);i++){
   obj=hand[i];x=44+(i%8)*109;y=345+Math.floor(i/8)*94;
   var playable=own&&has(d.can_play,obj.id);
   c.save();if(own&&!playable)c.globalAlpha=.58;card(c,x,y,98,83,obj,playable,false);c.restore();
   if(playable){rr(c,x+1,y+1,96,81,9,null,'#d8ff89',4);rr(c,x+20,y+64,58,17,7,'#d2fcaa','#edf6c8');text(c,'PLAY',x+49,y+72,10,'#25422c')}
  }
 }
 if(d.card_stage==='between'){
  rr(c,285,188,390,78,16,'#192d2aeb','#d4e8bf',2);
  text(c,'HAND COMPLETE',480,211,22,'#f9edc9');text(c,'Next deal in '+Math.ceil(d.card_turn_left||0)+'s',480,241,15,'#b5d8b5')
 }
 wrap(c,d.notice||'Match the top card',480,531,880,12,'#efd9bd',14,500)
}
var BX=270,BY=84,BS=72,LINES=[],i,j;
for(i=0;i<5;i++){var a=[],b=[];for(j=0;j<5;j++){a.push(i*5+j);b.push(j*5+i)}LINES.push(a,b)}
LINES.push([0,6,12,18,24],[4,8,12,16,20]);
function bingo(c,S){
 var d=S.data||{},board=d.bingo_board||[],called=d.called||[],counts=d.bingo_progress||d.bingo_lines||{},target=d.bingo_target||5,pattern=d.bingo_pattern||'lines',turn=d.turn,own=turn===S.you,priv=board.length===25,i,j,p,x,y,n;
 if(!priv){board=[];for(i=1;i<=25;i++)board.push(i)}
 if(d.bingo_theme==='night')bg(c,'#15273e','#302945');else if(d.bingo_theme==='carnival')bg(c,'#46344a','#435a65');else bg(c,'#193b4a','#294e53');
 text(c,'BINGO 25',480,25,29,'#f1f5dc');text(c,(priv?'YOUR PRIVATE BOARD':'PUBLIC NUMBER CALLS')+'  ·  '+(own?'YOUR TURN':name(S,turn)+' TO CALL'),480,53,14,'#bce5d8');
 rr(c,258,72,384,384,12,'#163343','#a7cfd0',2);
 var completed=[],marked={};for(i=0;i<25;i++)if(has(called,board[i]))marked[i]=true;
 if(priv)for(i=0;i<LINES.length;i++){var good=true;for(j=0;j<5;j++)if(!marked[LINES[i][j]])good=false;if(good)completed.push(i)}
 for(i=0;i<25;i++){
  x=BX+(i%5)*BS;y=BY+Math.floor(i/5)*BS;n=board[i];
  rr(c,x+2,y+2,68,68,5,marked[i]?'#b6dcbf':'#f5f2e5','#779b9a',1.2);
  if(marked[i]){circle(c,x+36,y+36,27,d.bingo_theme==='carnival'?'#e7bb74':d.bingo_theme==='night'?'#a5c4ee':'#9ed4ac','#4f966f',2);circle(c,x+36,y+36,23,null,'#fff6db80',1.2)}
  text(c,n,x+36,y+36,34,marked[i]?'#234f3b':'#304a57');
  if(priv&&pattern==='corners'&&has([0,4,20,24],i))rr(c,x+3,y+3,66,66,5,null,'#dca96b',3);if(d.bingo_last===n){rr(c,x+3,y+3,66,66,5,null,'#f3c05a',3);if(d.bingo_event&&motion(d))rings(c,x+36,y+36,25,d.bingo_event.age/.5,'#ffecb6')}
 }
 for(i=0;i<completed.length;i++){var arr=LINES[completed[i]],a=arr[0],b=arr[4];line(c,BX+(a%5+.5)*BS,BY+(Math.floor(a/5)+.5)*BS,BX+(b%5+.5)*BS,BY+(Math.floor(b/5)+.5)*BS,'#197d7960',8)}
 rr(c,23,83,211,210,15,'#172e3c','#7eada9',1.5);text(c,'PATTERN LEADERS',129,103,15,'#d0e5d8');
 var ps=(S.players||[]).slice().sort(function(a,b){return (counts[b.id]||0)-(counts[a.id]||0)});
 for(i=0;i<ps.length;i++){p=ps[i];y=123+i*20;if(p.id===turn)rr(c,32,y-8,193,20,5,'#416758');circle(c,41,y+2,4,p.color||'#c1e6db');text(c,clipText(p.name,13),51,y+2,12,'#eaf1e0','left');text(c,(counts[p.id]||0)+' / '+target,218,y+2,13,'#bce3cd','right')}
 rr(c,23,308,211,135,16,'#1c3743','#8bafac',1.3);text(c,priv?'YOUR PROGRESS':'BINGO GOAL',129,330,13,'#d4e7de');text(c,priv?(counts[S.you]||0)+' / '+target:target+(pattern==='full-house'?' CELLS':pattern==='corners'?' CORNERS':' LINES'),129,366,25,'#e5f4c9');
 wrap(c,d.bingo_near?'ONE CALL AWAY!':pattern==='corners'?'Mark four highlighted corners.':pattern==='full-house'?'Cover every square.':'Rows, columns and diagonals count.',129,409,180,13,d.bingo_near?'#ffe69e':'#d1e0d8',16,d.bingo_near?700:500);
 rr(c,726,83,211,167,16,'#172e3c','#7eada9',1.5);text(c,'LAST CALL',832,106,15,'#d4e8df');circle(c,832,167,44,'#af884a','#fbe7b0',2);circle(c,830,164,38,grad(c,800,131,854,194,'#fff4c2','#cc9c46'));circle(c,818,151,8,'#ffffff85');if(d.bingo_event&&motion(d))rings(c,832,167,43,d.bingo_event.age/.8,'#ffdd88');text(c,d.bingo_last||'–',832,167,34,'#324a50');text(c,d.bingo_last_caller?clipText(name(S,d.bingo_last_caller),14)+' called it':'No calls yet',832,218,12,'#e0ecda');text(c,(d.bingo_count||0)+' / 25 called',832,237,13,'#e0ecda');
 rr(c,726,263,211,180,16,'#1b3441','#89aaa8',1.5);text(c,'TURN TIMER',832,286,14,'#d2e3d8');text(c,Math.ceil(d.bingo_turn_left||0)+'s',832,327,34,'#f4e6c4');progress(c,754,350,156,d.bingo_turn_left,d.bingo_turn_duration||13);wrap(c, (d.bingo_recent||[]).length?'Recent: '+d.bingo_recent.join(' · '):'Choose an uncalled number on your board.',832,397,182,13,'#e0ece4',18,500);
 rr(c,141,473,678,46,12,'#1c3940','#90b2ae',1);wrap(c,d.notice||'Complete five lines first.',480,496,640,17,'#e3f0df',19);
 if((d.bingo_winners||[]).length){rr(c,335,232,290,65,14,'#183b3bee','#ffe8a2',3);text(c,'B I N G O !',480,255,29,'#ffe8a2');text(c,(d.bingo_winners||[]).map(function(pid){return clipText(name(S,pid),9)}).join(' · '),480,280,12,'#f6eed2')}
}
var LX=270,LY=54,LS=28,GOAL=56;
var TRACK=[[1,6],[2,6],[3,6],[4,6],[5,6],[6,5],[6,4],[6,3],[6,2],[6,1],[6,0],[7,0],[8,0],[8,1],[8,2],[8,3],[8,4],[8,5],[9,6],[10,6],[11,6],[12,6],[13,6],[14,6],[14,7],[14,8],[13,8],[12,8],[11,8],[10,8],[9,8],[8,9],[8,10],[8,11],[8,12],[8,13],[8,14],[7,14],[6,14],[6,13],[6,12],[6,11],[6,10],[6,9],[5,8],[4,8],[3,8],[2,8],[1,8],[0,8],[0,7],[0,6]];
var SAFE=[0,8,13,21,26,34,39,47];
var YARDS=[[[1.5,1.5],[4.5,1.5],[1.5,4.5],[4.5,4.5]],[[10.5,1.5],[13.5,1.5],[10.5,4.5],[13.5,4.5]],[[10.5,10.5],[13.5,10.5],[10.5,13.5],[13.5,13.5]],[[1.5,10.5],[4.5,10.5],[1.5,13.5],[4.5,13.5]]];
function lpos(seat,n,j){if(n<0)return YARDS[seat][j];if(n<=50){var p=TRACK[(seat*13+n)%52];return [p[0]+.5,p[1]+.5]}var k=n-51,q=[[1+k,7],[7,1+k],[13-k,7],[7,13-k]][seat];return [q[0]+.5,q[1]+.5]}
function star(c,x,y,r,col){var a=[],i;for(i=0;i<10;i++){var q=i*Math.PI/5-Math.PI/2,l=i%2?r*.44:r;a.push([x+Math.cos(q)*l,y+Math.sin(q)*l])}polygon(c,a,col)}
function dice(c,x,y,roll){rr(c,x+4,y+7,82,82,15,'#12203390');rr(c,x+2,y+4,82,82,15,'#cfb28b','#a68f72',2);rr(c,x,y,82,78,15,grad(c,x,y,x+58,y+78,'#fffdf4','#ddc9ac'),'#fff1ce',2);rr(c,x+5,y+5,72,66,11,null,'#ffffff9c',1.5);var dots={1:[[1,1]],2:[[0,0],[2,2]],3:[[0,0],[1,1],[2,2]],4:[[0,0],[2,0],[0,2],[2,2]],5:[[0,0],[2,0],[1,1],[0,2],[2,2]],6:[[0,0],[0,1],[0,2],[2,0],[2,1],[2,2]]}[roll]||[];for(var i=0;i<dots.length;i++)circle(c,x+20+dots[i][0]*21,y+18+dots[i][1]*21,5.5,'#314253','#aeb2aa',.7)}
function pawn(c,x,y,col,n,label,active){
 circle(c,x+1,y+2,11,'#2736445c');if(active)circle(c,x,y,14,null,'#fff5a5',2.5);
 circle(c,x,y,10,col,'#f9f4d7',1.6);circle(c,x-2,y-3,3.4,'#ffffff60');text(c,label,x,y+1,10,'#263542');if(n===GOAL)circle(c,x,y,11,null,'#fff7c0',1.5)
}
function ludo(c,S){
 var d=S.data||{},seats=d.ludo_seats||{},pawns=d.ludo_pawns||{},turn=d.turn,home=d.ludo_home||{},roll=d.ludo_roll||0,own=turn===S.you,i,j,k,px,py,n,seat,p,pt,col,active,x,y;
 if(d.ludo_theme==='night')bg(c,'#131c3c','#39294f');else if(d.ludo_theme==='mithai')bg(c,'#733d50','#5c493e');else bg(c,'#253b51','#284245');
 var animate=motion(d),mvDuration=d.ludo_animation_speed==='fast' ? .30 : .55;
 var boardBase=d.ludo_theme==='night'?'#c0c9ed':d.ludo_theme==='mithai'?'#ffe1bd':'#f6f0de';
 text(c,d.ludo_quick?'LUDO LANE · QUICK':d.ludo_team_mode?'LUDO LANE · TEAMS':'LUDO LANE',480,25,27,'#f7ebca');rr(c,LX-8,LY-8,436,436,13,'#eedcc4','#bbae91',2);
 fill(c,LX,LY,420,420,boardBase);
 var corners=[[0,0],[9,0],[9,9],[0,9]];
 for(i=0;i<4;i++){
  var q=corners[i],left=LX+q[0]*LS,top=LY+q[1]*LS;
  fill(c,left,top,168,168,SEAT[i]);rr(c,left+14,top+14,140,140,18,'#f7efd8','#ffffffb0',2);
  for(j=0;j<4;j++){pt=YARDS[i][j];circle(c,LX+pt[0]*LS,LY+pt[1]*LS,18,SEAT[i]+'55',SEAT[i],2)}
 }
 for(i=0;i<52;i++){pt=TRACK[i];x=LX+pt[0]*LS;y=LY+pt[1]*LS;var sc=i%13===0?SEAT[Math.floor(i/13)]:'#fcf7e7';rr(c,x+.5,y+.5,27,27,1,sc,'#9d9c91',.8);if(has(SAFE,i)){circle(c,x+14,y+14,11,i%13===0?'#30445399':'#e6cd84','#655936',1.1);star(c,x+14,y+14,8,i%13===0?'#fff6da':'#6d5934')}}
 for(i=0;i<4;i++)for(j=0;j<6;j++){pt=lpos(i,51+j,0);x=LX+(pt[0]-.5)*LS;y=LY+(pt[1]-.5)*LS;fill(c,x,y,LS,LS,SEAT[i]);c.strokeStyle='#f6edcf';c.lineWidth=1;c.strokeRect(x+.5,y+.5,LS-1,LS-1)}
 var cx=LX+7.5*LS,cy=LY+7.5*LS;polygon(c,[[cx,cy],[LX+6*LS,LY+6*LS],[LX+6*LS,LY+9*LS]],SEAT[0]);polygon(c,[[cx,cy],[LX+6*LS,LY+6*LS],[LX+9*LS,LY+6*LS]],SEAT[1]);polygon(c,[[cx,cy],[LX+9*LS,LY+6*LS],[LX+9*LS,LY+9*LS]],SEAT[2]);polygon(c,[[cx,cy],[LX+6*LS,LY+9*LS],[LX+9*LS,LY+9*LS]],SEAT[3]);star(c,cx,cy,13,'#fff5ce');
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
 rr(c,24,69,212,253,15,'#1e3044','#9fbbaa',1.4);text(c,'PLAYER HOMES',130,91,15,'#d2e5d9');
 var ps=S.players||[],yy=113;
 for(i=0;i<ps.length;i++){
  p=ps[i];seat=seats[p.id];if(typeof seat!=='number')continue;
  rr(c,35,yy,189,45,9,p.id===turn?'#436051':'#273b4e',SEAT[seat],p.id===turn?2:1);
  circle(c,51,yy+22,8,SEAT[seat]);text(c,clipText(p.name,12),65,yy+13,13,'#f4f1e2','left');text(c,(home[p.id]||0)+' / '+(d.ludo_target||4)+' HOME',65,yy+31,12,'#cce2cc','left',600);yy+=49
 }
 rr(c,24,334,212,140,15,'#203649','#a5b7a6',1.2);text(c,'QUICK RULES',130,353,14,'#e7e1c7');wrap(c,d.ludo_team_mode?'6 enters a pawn. Teammates cannot capture each other. Both partners finish to win.':'6 enters a pawn and earns another roll. Stars are safe.'+(d.ludo_capture_bonus?' Capture = extra roll.':' Exact roll to finish.'),130,407,190,13,'#dbe9dc',18,500);
 rr(c,720,69,217,260,15,'#1f3445','#9cb8aa',1.4);text(c,own?'YOUR TURN':clipText(name(S,turn),13)+' TO PLAY',829,94,17,'#e4f0d0');
 var ev=d.ludo_event,face=d.ludo_roll||d.ludo_last_roll||(ev&&ev.roll)||0;
 if(ev&&ev.roll===6){rr(c,774,112,106,103,17,'#8a6d3d','#ffe99c',2);if(animate)rings(c,829,163,49,ev.age/.7,'#ffe89a')}
 dice(c,788,120,face);
 text(c,roll?'ROLLED '+roll:ev&&ev.roll===6?'SIX!':'ROLL THE DICE',829,215,15,'#f4e4b5');text(c,Math.ceil(d.ludo_turn_left||0)+' seconds',829,251,18,'#e2e9d3');progress(c,750,278,160,d.ludo_turn_left,d.ludo_turn_duration||15);
 rr(c,728,351,194,67,15,d.ludo_phase==='roll'?'#bfd7aa':'#43565e',d.ludo_phase==='roll'?'#f5f6ce':'#a4b7ae',2);
 text(c,d.ludo_phase==='roll'?'ROLL':'SELECT PAWN',825,382,20,d.ludo_phase==='roll'?'#273b42':'#f5efcd');
 wrap(c,d.ludo_phase==='move'?'Tap highlighted pawn or use phone choice.':'Roll from phone or tap this button.',828,449,190,13,'#d9e3d9',17,500);
 if(ev&&ev.kind==='move'&&(ev.home||ev.captured)){
  var msg=ev.home?'HOME!':'CAPTURE '+ev.captured;badge(c,msg,370,37,220,'#fff2a1');if(animate&&ev.home)rings(c,cx,cy,18,ev.age/.75,'#ffe891')
 }
 rr(c,150,485,660,39,11,'#1b3143','#90aca8',1);wrap(c,d.notice||'Your turn',480,505,630,15,'#e8f0df',17)
}
function hint(S){
 var d=S.data||{};if(S.mode==='cards')return d.card_stage==='between'?'Hand complete · next deal soon.':d.turn===S.you?(d.card_pending_draw?'Stack +2 or draw '+d.card_pending_draw+'.':'Your turn · Match color or number, or draw one.'):name(S,d.turn)+' to play · Your cards stay private.';
 if(S.mode==='bingo')return d.turn===S.you?(d.bingo_near?'One call away! Choose from your board.':'Your turn · Call a number from your own board.'):name(S,d.turn)+' to call · Complete '+(d.bingo_target||5)+' pattern marks.';
 if(S.mode==='ludo')return d.turn===S.you?(d.ludo_phase==='roll'?'Your turn · Roll the dice.':'Choose a highlighted pawn.'):(name(S,d.turn)+' to play.');
 return '';
}
var V8Table={draw:function(c,S,positions,t){if(S.mode==='cards')cards(c,S);else if(S.mode==='bingo')bingo(c,S);else if(S.mode==='ludo')ludo(c,S)},hint:hint};
root.V8Table=V8Table;if(typeof module!=='undefined')module.exports=V8Table;
})(typeof window!=='undefined'?window:typeof globalThis!=='undefined'?globalThis:this);
