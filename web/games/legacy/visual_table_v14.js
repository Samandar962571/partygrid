/* PartyGrid V14 tabletop: original vector artwork; board and hit geometry are authoritative. */
(function(root){
'use strict';
var A=root.PGArt,rect=A.rect,round=A.round,circle=A.circle,line=A.line,txt=A.text,poly=A.poly;
var pockets=[[118,94],[480,94],[842,94],[118,446],[480,446],[842,446]];
var colors=['#fffcef','#ffcf45','#3e8df3','#f64f60','#9b56df','#ff8c3a','#34bb81','#a54464','#202332','#ffcf45','#3e8df3','#f64f60','#9b56df','#ff8c3a','#34bb81','#a54464'];
function name(S,id){for(var i=0;i<S.players.length;i++)if(S.players[i].id===id)return String(S.players[i].name||'Player').slice(0,16);return 'Player'}
function player(S,id){for(var i=0;i<S.players.length;i++)if(S.players[i].id===id)return S.players[i];return null}
function length(x,y){return Math.sqrt(x*x+y*y)}
function clock(v){var n=Math.max(0,Math.ceil(Number(v)||0)),s=n%60;return Math.floor(n/60)+':'+(s<10?'0':'')+s}
function cursor(S,id,fall){var p=player(S,id);if(id===S.you&&!S.display&&S.localCursor&&isFinite(S.localCursor.x)&&isFinite(S.localCursor.y))return S.localCursor;if(p&&p.cursor_visible&&isFinite(p.cursor_x)&&isFinite(p.cursor_y))return {x:p.cursor_x,y:p.cursor_y};return fall}
function rail(ctx,x1,y1,x2,y2,c,w){line(ctx,[[x1,y1],[x2,y2]],c,w)}
function notice(ctx,s,c){txt(ctx,String(s||'').slice(0,105),480,522,14,c||'#e8e9fa')}
function spark(ctx,e,c){if(!e||!isFinite(e.age)||e.age>1.2||!isFinite(e.x)||!isFinite(e.y)||A.calm())return;ctx.save();ctx.globalAlpha=Math.max(0,1-e.age/1.2);A.burst(ctx,e.x,e.y,12+e.age*55,9,c,0.2);ctx.restore()}
function poolBall(ctx,b){
 var x=b.x,y=b.y,n=b.n,r=12,col=colors[n]||'#eeeeee';
 circle(ctx,x+3,y+4,r+1,'#062a2590');
 circle(ctx,x,y,r,n>8?'#fff8e8':col);
 if(n>8){ctx.save();ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.clip();rect(ctx,x-r,y-5,2*r,10,col);ctx.restore()}
 circle(ctx,x-4,y-5,3.7,'#ffffffa5');
 if(n){circle(ctx,x,y,5.5,'#fffdf7');txt(ctx,n,x,y+.5,n>9?7:9,'#1c2332')}
}
var felts={classic:['#167b62','#3ea987'],emerald:['#087c61','#51bd96'],sapphire:['#16558d','#328ac2'],ruby:['#96354e','#d66b83']};
function guide(ctx,S,d,cue){
 var target=cursor(S,d.turn,{x:620,y:270}),dx=target.x-cue.x,dy=target.y-cue.y,len=length(dx,dy),i;
 if(len<10)return;
 var ux=dx/len,uy=dy/len,power=Math.min(830,Math.max(130,len*2.25))/830,distance=Math.max(0,Math.min(ux>0?(830-cue.x)/ux:ux<0?(130-cue.x)/ux:Infinity,uy>0?(434-cue.y)/uy:uy<0?(106-cue.y)/uy:Infinity)),hit=null;
 for(i=0;i<(d.balls||[]).length;i++){
  var b=d.balls[i];if(!b.n||b.pocketed)continue;
  var px=b.x-cue.x,py=b.y-cue.y,proj=px*ux+py*uy,off=px*px+py*py-proj*proj;
  if(proj<=0||off>=576)continue;var at=proj-Math.sqrt(Math.max(0,576-off));if(at>=0&&at<distance){distance=at;hit=b}
 }
 var own=(d.groups||{})[d.turn],clear=true;
 for(i=0;i<(d.balls||[]).length;i++){var q=d.balls[i];if(!q.pocketed&&(own==='solid'?q.n>=1&&q.n<=7:q.n>=9&&q.n<=15))clear=false}
 var legal=hit&&(clear?hit.n===8:own==='solid'?hit.n>=1&&hit.n<=7:hit.n>=9&&hit.n<=15),guideColor=hit&&!legal?'#ffc39c':'#fff9ed';
 ctx.save();ctx.beginPath();ctx.rect(118,94,724,352);ctx.clip();
 rail(ctx,cue.x-ux*(116+power*20),cue.y-uy*(116+power*20),cue.x-ux*25,cue.y-uy*25,'#e8c58b',8);
 rail(ctx,cue.x-ux*34,cue.y-uy*34,cue.x-ux*21,cue.y-uy*21,'#f9eecf',5);
 if(d.pool_hints!==false){
  for(i=22;i<distance;i+=19)circle(ctx,cue.x+ux*i,cue.y+uy*i,2.7,guideColor);
  circle(ctx,cue.x+ux*distance,cue.y+uy*distance,12,null,guideColor,1.7);
  if(hit){var ex=cue.x+ux*distance,ey=cue.y+uy*distance,nx=hit.x-ex,ny=hit.y-ey,n=length(nx,ny)||1;for(i=23;i<61;i+=12)circle(ctx,hit.x+nx/n*i,hit.y+ny/n*i,2.3,'#ffe6aa')}
 }
 ctx.restore();
 round(ctx,365,477,231,15,7,'#160f16','#fff2d4',2.2);
 round(ctx,366,478,Math.max(2,229*power),13,6,'#ffd256');
 txt(ctx,'POWER '+Math.round(power*100)+'%',480,501,12,'#fce6b3');
 if(hit&&d.pool_hints!==false)txt(ctx,legal?'LEGAL FIRST BALL':'WRONG GROUP',480,465,11,guideColor)
}
function pool(ctx,S){
 var d=S.data,p=felts[d.map]||felts.classic,i,j,b,ids=d.order||[],cue=null;
 A.bg(ctx,'#2b171c','#140d16');
 round(ctx,79,72,802,399,27,'#09080b');
 round(ctx,84,66,792,410,26,'#794c2d','#fff2db',3);
 round(ctx,108,90,744,360,12,p[0]);
 if(!A.calm()){var g=ctx.createRadialGradient(488,258,9,488,258,300);g.addColorStop(0,p[1]);g.addColorStop(1,p[0]);round(ctx,118,94,724,352,7,g)}
 for(i=0;i<pockets.length;i++){circle(ctx,pockets[i][0],pockets[i][1],23,'#0a090e','#cf9e53',2.5)}
 for(i=0;i<(d.balls||[]).length;i++){b=d.balls[i];if(b.n===0&&!b.pocketed)cue=b}
 if(cue&&!d.moving&&S.phase==='playing'){
  if(d.ball_in_hand){var target=cursor(S,d.turn,cue),valid=target.x>=130&&target.x<=830&&target.y>=106&&target.y<=434;
   for(i=0;i<pockets.length;i++)if(length(target.x-pockets[i][0],target.y-pockets[i][1])<30)valid=false;
   for(i=0;i<d.balls.length;i++){b=d.balls[i];if(b.n&&!b.pocketed&&length(target.x-b.x,target.y-b.y)<25)valid=false}
   circle(ctx,target.x,target.y,12,'#ffffff66',valid?'#aaff99':'#ff9a91',3);txt(ctx,'PLACE CUE BALL',480,486,17,valid?'#aaff99':'#ff9a91')
  }else guide(ctx,S,d,cue)
 }
 for(i=0;i<(d.balls||[]).length;i++){b=d.balls[i];if(!b.pocketed)poolBall(ctx,b)}
 if(cue&&!d.moving&&S.phase==='playing')circle(ctx,cue.x,cue.y,15,null,d.turn===S.you?'#ffeea2':'#ffffff70',1.2);
 var spin=(d.pool_spin||0),turn=name(S,d.turn),status=d.moving?'BALLS ROLLING':d.ball_in_hand?'BALL IN HAND':turn+'  •  SPIN: '+(spin<0?'LEFT':spin>0?'RIGHT':'CENTER')+(d.pool_shot_limit?'  •  '+clock(d.pool_shot_remaining):'');
 A.chip(ctx,status,480,30,390,'#141a31','#fff',17);
 for(i=0;i<ids.length&&i<2;i++){var count=0,group=(d.groups||{})[ids[i]];for(j=0;j<d.balls.length;j++){b=d.balls[j];if(!b.pocketed&&(group==='solid'?b.n>=1&&b.n<=7:b.n>=9&&b.n<=15))count++}
 var x=i===0?20:940;txt(ctx,name(S,ids[i]),x,20,17,d.turn===ids[i]?'#ffdc80':'#fff',i===0?'left':'right');txt(ctx,(group==='solid'?'SOLIDS':'STRIPES')+' · '+count+' left',x,40,12,'#e2c5b1',i===0?'left':'right')}
 if(!d.moving&&!d.ball_in_hand&&S.phase==='playing'){
  for(i=0;i<3;i++){var xx=108+i*75,on=spin===i-1;round(ctx,xx,479,69,24,7,on?'#ffdc79':'#312435',on?'#fff1b6':'#766276',1.5);txt(ctx,['LEFT','CENTER','RIGHT'][i],xx+34.5,491,11,on?'#322419':'#fff')}
  if(d.pool_shot_limit){round(ctx,687,478,154,26,8,'#211b2e',d.pool_shot_remaining<=5?'#ff857c':'#907d94',1.5);txt(ctx,'SHOT · '+Math.ceil(d.pool_shot_remaining||0)+'s',764,491,14,d.pool_shot_remaining<=5?'#ff857c':'#fff')}
 }
 if(d.event&&d.event.kind==='pocket'){spark(ctx,d.event,d.event.ball?'#ffe184':'#ff8f92');if(d.event.age<1.1)A.chip(ctx,d.event.ball?'POCKET!':'SCRATCH',480,76,126,'#192333',d.event.ball?'#b8ff9e':'#ff9b8c',14)}
 notice(ctx,d.notice,'#f4e4d3')
}
var chessThemes={classic:['#f2dab8','#795539'],wood:['#eec88e','#965e35'],marble:['#e5eeed','#819b9d'],midnight:['#c6d5eb','#405a80']};
function piece(ctx,p,x,y,r){
 if(!p||p===' ')return;var white=p===p.toUpperCase(),k=p.toLowerCase(),ink=white?'#202433':'#fffdf0',base=white?'#fffaf2':'#242733';
 circle(ctx,x+2,y+3,r,'#22181455');circle(ctx,x,y,r,base,white?'#988b79':'#a8a6a3',2);
 ctx.save();ctx.translate(x,y);ctx.scale(r/21,r/21);
 round(ctx,-11,9,22,4,2,ink);round(ctx,-9,5,18,4,2,ink);
 if(k==='p'){poly(ctx,[[-8,7],[-4,-3],[4,-3],[8,7]],ink);circle(ctx,0,-7,5,ink)}
 if(k==='r'){poly(ctx,[[-8,7],[-6,-4],[-9,-4],[-9,-13],[-5,-13],[-5,-9],[-2,-9],[-2,-13],[2,-13],[2,-9],[5,-9],[5,-13],[9,-13],[9,-4],[6,-4],[8,7]],ink)}
 if(k==='n'){poly(ctx,[[-8,7],[-5,-4],[-11,-2],[-9,-8],[0,-15],[7,-11],[10,-5],[9,7]],ink);circle(ctx,0,-9,1.4,base)}
 if(k==='b'){poly(ctx,[[-8,7],[-4,-1],[-6,-7],[0,-14],[6,-7],[4,-1],[8,7]],ink);rail(ctx,1,-10,-3,-5,base,1.5)}
 if(k==='q'){poly(ctx,[[-10,7],[-7,0],[-11,-10],[-3,-5],[0,-13],[3,-5],[11,-10],[7,0],[10,7]],ink);circle(ctx,-11,-11,2.3,ink);circle(ctx,0,-14,2.3,ink);circle(ctx,11,-11,2.3,ink)}
 if(k==='k'){poly(ctx,[[-9,7],[-5,-1],[-7,-8],[7,-8],[5,-1],[9,7]],ink);rail(ctx,0,-17,0,-7,ink,3);rail(ctx,-5,-13,5,-13,ink,3)}
 ctx.restore()
}
function chess(ctx,S){
 var d=S.data,b=d.board||[],palette=chessThemes[d.map]||chessThemes.classic,turn=d.side==='w'?d.white:d.black,h=cursor(S,turn,null),i,r,c,x,y,white=name(S,d.white),black=name(S,d.black),cl=d.chess_clock||{};
 A.bg(ctx,'#202034','#111222');round(ctx,259,49,442,442,6,'#090c18');
 A.chip(ctx,(d.check?'CHECK!':'MOVE '+(d.move_count||0))+'  •  '+white+(d.chess_clock_limit?' '+clock(cl.w):'')+'  |  '+black+(d.chess_clock_limit?' '+clock(cl.b):''),480,24,464,'#131b31','#fff',17);
 for(r=0;r<8;r++)for(c=0;c<8;c++){
  i=r*8+c;x=264+c*54;y=54+r*54;
  rect(ctx,x,y,54,54,(r+c)%2?palette[1]:palette[0]);
  if((d.last||[]).indexOf(i)>=0)rect(ctx,x,y,54,54,'#f9d56f7a');
  if(i===d.selected)rect(ctx,x,y,54,54,'#8cdb829c');
  if(d.check&&b[i]===(d.side==='w'?'K':'k')){rect(ctx,x,y,54,54,'#ff6b568e');round(ctx,x+2,y+2,50,50,5,null,'#ff9c90',2)}
  if(d.chess_hints!==false&&(d.legal||[]).indexOf(i)>=0){if(!b[i]||b[i]===' ')circle(ctx,x+27,y+27,7,'#8fe85e');else circle(ctx,x+27,y+27,25,null,'#a2ff77',4)}
  if(h&&S.phase==='playing'&&Math.floor((h.x-264)/54)===c&&Math.floor((h.y-54)/54)===r)round(ctx,x+2,y+2,50,50,4,null,'#fff6de',2);
  piece(ctx,b[i],x+27,y+27,21);
  if(c===0)txt(ctx,8-r,x+5,y+6,8,(r+c)%2?'#f2dab8':'#725338');
  if(r===7)txt(ctx,'abcdefgh'.charAt(c),x+49,y+48,8,(r+c)%2?'#f2dab8':'#725338')
 }
 round(ctx,32,88,202,92,11,'#2b2b43',turn===d.white?'#ffeaba':'#6c6c82',2);txt(ctx,white,133,112,19,'#fff');txt(ctx,'WHITE'+(turn===d.white?' • TURN':''),133,137,14,'#f6dca8');if(d.chess_clock_limit)txt(ctx,clock(cl.w),133,161,17,'#fff');
 round(ctx,32,192,202,92,11,'#2b2b43',turn===d.black?'#ffeaba':'#6c6c82',2);txt(ctx,black,133,216,19,'#fff');txt(ctx,'BLACK'+(turn===d.black?' • TURN':''),133,241,14,'#c1c7e1');if(d.chess_clock_limit)txt(ctx,clock(cl.b),133,265,17,'#fff');
 round(ctx,32,300,202,129,11,'#2b2b43','#77788e',1.5);txt(ctx,'RECENT MOVES',133,316,13,'#a8accb');
 var hs=(d.chess_history||[]).slice(-4);for(i=0;i<hs.length;i++)txt(ctx,Math.ceil(hs[i].ply/2)+'. '+hs[i].move,133,342+i*20,15,'#f4e9da');
 if(!hs.length)txt(ctx,'Select a piece',133,357,16,'#fff');
 round(ctx,725,88,202,218,11,'#2b2b43','#a2a2b3',1.7);txt(ctx,'CAPTURED',826,111,15,'#f4e9da');
 for(i=0;i<(d.captured||[]).length&&i<30;i++)piece(ctx,d.captured[i],745+i%6*32,140+Math.floor(i/6)*34,13);
 if(!d.captured||!d.captured.length)txt(ctx,'No captures yet',826,184,14,'#a8accb');
 round(ctx,725,321,202,80,11,'#2b2b43','#77788e',1.5);txt(ctx,d.last_text||'Select a piece',826,347,17,'#fff');txt(ctx,d.check?'CHECK!':d.side==='w'?'White to move':'Black to move',826,376,14,d.check?'#ff938c':'#bdd6bb');
 if(d.promotion_pending){txt(ctx,'PROMOTE PAWN',830,410,13,'#ffedb7');for(i=0;i<4;i++){var p='qrbn'.charAt(i);round(ctx,724+i*53,420,51,50,6,'#52694f','#eeedc0',2);piece(ctx,d.side==='w'?p.toUpperCase():p,749.5+i*53,444,19)}}
 if(d.draw_offer){round(ctx,32,442,202,42,8,'#655136','#ffe2a1',1.5);txt(ctx,name(S,d.draw_offer)+' offers draw',133,463,13,'#fff1c7')}
 notice(ctx,d.notice,'#e7ddcb')
}
var rinkThemes={classic:['#11132e','#2fdae1','#fa6591'],neon:['#190d33','#69ffe6','#ff62ca'],ice:['#112d44','#b5f4ff','#ff90b3'],space:['#16122f','#a9a0ff','#f99cea']};
function hockey(ctx,S,positions){
 var d=S.data,pal=rinkThemes[d.map]||rinkThemes.classic,mr=d.mallet_radius||26,ids=d.order||[],p1=player(S,ids[0]),p2=player(S,ids[1]),b=d.puck,i;
 A.bg(ctx,pal[0],'#190b30');
 round(ctx,61,69,838,402,45,'#0b1030',pal[1],6);
 rail(ctx,480,76,480,464,pal[2],3);circle(ctx,480,270,62,null,pal[2],3);circle(ctx,480,270,3,pal[2]);
 rail(ctx,68,166,68,374,'#eafcff',8);rail(ctx,892,166,892,374,'#fff1f8',8);
 rail(ctx,68,166,68,374,pal[1],4);rail(ctx,892,166,892,374,pal[2],4);
 if(d.map==='space'&&!A.calm())for(i=0;i<16;i++)circle(ctx,84+i*197%790,86+i*113%360,i%3===0?1.6:1,'#ffffff55');
 if(b){var speed=length(b.vx||0,b.vy||0);
  if(!A.calm()&&speed>180&&!d.serve_remaining){ctx.save();ctx.beginPath();ctx.rect(68,76,824,388);ctx.clip();var dx=(b.vx||0)/speed,dy=(b.vy||0)/speed;for(i=10;i>0;i--){ctx.globalAlpha=(11-i)*.075;circle(ctx,b.x-dx*(i*17+12),b.y-dy*(i*17+12),Math.max(2,14-i), '#ffca59')}ctx.restore()}
 }
 for(i=0;i<S.players.length;i++){var pl=S.players[i],v=A.position(pl,positions);if(!isFinite(v.x)||!isFinite(v.y))continue;var col=pl.id===ids[0]?pal[1]:pal[2];circle(ctx,v.x+3,v.y+5,mr+1,'#04091b');circle(ctx,v.x,v.y,mr,col,'#fff',3);circle(ctx,v.x,v.y,mr*.40,'#fffdf7');if(pl.id===S.you)circle(ctx,v.x,v.y,mr+4,null,'#fff2a2',1.5);txt(ctx,String(pl.name||'Player').slice(0,14),v.x,Math.max(88,v.y-mr-13),13,'#fff')}
 if(b){circle(ctx,b.x,b.y,13,d.power_puck?'#ff933c':'#ffd05a','#fff5d6',2.2);circle(ctx,b.x-4,b.y-4,3,'#fff7ba')}
 if(p1&&p2){txt(ctx,name(S,p1.id),28,27,16,pal[1],'left');txt(ctx,name(S,p2.id),932,27,16,pal[2],'right')}
 A.chip(ctx,(p1?p1.score:0)+' : '+(p2?p2.score:0)+'  •  '+(d.power_puck?'POWER PUCK':d.match_point?'MATCH POINT':'FIRST TO '+(d.goal_limit||7)),480,26,350,'#151c33','#fff',19);
 if(d.event&&d.event.kind==='wall')spark(ctx,d.event,pal[1]);
 if(d.event&&d.event.kind==='goal'&&d.event.age<1.6){spark(ctx,d.event,d.event.color||pal[1]);round(ctx,327,158,306,64,16,'#171e37','#ffffff',2);txt(ctx,'GOAL!',480,178,25,'#fff');txt(ctx,d.event.name+' scores',480,203,15,'#ffde93')}
 if(d.serve_remaining>0)A.chip(ctx,'SERVE IN '+Math.ceil(d.serve_remaining),480,338,190,'#1b2543','#fff',17);
 notice(ctx,d.notice||'Drag your mallet to hit the puck.','#d5dcff')
}
A.register('pool',pool);A.register('chess',chess);A.register('hockey',hockey);
})(typeof globalThis!=='undefined'?globalThis:this);
