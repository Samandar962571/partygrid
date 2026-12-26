/* PartyGrid original tabletop/trivia games. ES5 canvas renderer for old TV hosts. */
(function(root){
'use strict';
var W=960,H=540,TAU=Math.PI*2;
function calm(){try{return !!(root.PG_EFFECT_BUDGET===false||root.PG_REDUCED_MOTION||(root.matchMedia&&root.matchMedia('(prefers-reduced-motion: reduce)').matches))}catch(e){return false}}
function fill(c,x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function rr(c,x,y,w,h,r,col,stroke,lw){
 r=Math.min(Math.max(0,r||0),w/2,h/2);c.beginPath();c.moveTo(x+r,y);c.lineTo(x+w-r,y);c.quadraticCurveTo(x+w,y,x+w,y+r);c.lineTo(x+w,y+h-r);c.quadraticCurveTo(x+w,y+h,x+w-r,y+h);c.lineTo(x+r,y+h);c.quadraticCurveTo(x,y+h,x,y+h-r);c.lineTo(x,y+r);c.quadraticCurveTo(x,y,x+r,y);c.closePath();if(col){c.fillStyle=col;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=lw||1;c.stroke()}
}
function circle(c,x,y,r,col,stroke,lw){c.beginPath();c.arc(x,y,Math.max(.1,r),0,TAU);if(col){c.fillStyle=col;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=lw||1;c.stroke()}}
function line(c,x,y,u,v,col,w){c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.lineWidth=w||1;c.strokeStyle=col;c.lineCap='round';c.stroke()}
function text(c,s,x,y,sz,col,align,weight){c.fillStyle=col||'#fff';c.font=(weight||700)+' '+Math.round(sz||16)+'px Arial,sans-serif';c.textAlign=align||'center';c.textBaseline='middle';c.fillText(String(s),x,y)}
function wrap(c,s,x,y,width,sz,col,lineHeight,weight){var words=String(s||'').split(/\s+/),ls=[],cur='',i,test;c.font=(weight||700)+' '+sz+'px Arial,sans-serif';for(i=0;i<words.length;i++){test=cur?cur+' '+words[i]:words[i];if(c.measureText(test).width>width&&cur){ls.push(cur);cur=words[i]}else cur=test}if(cur)ls.push(cur);for(i=0;i<ls.length;i++)text(c,ls[i],x,y+(i-(ls.length-1)/2)*lineHeight,sz,col,'center',weight);return ls.length}
function grad(c,x,y,u,v,a,b){var g=c.createLinearGradient(x,y,u,v);g.addColorStop(0,a);g.addColorStop(1,b);return g}
function bg(c,a,b){fill(c,0,0,W,H,grad(c,0,0,960,540,a,b));for(var i=0;i<20;i++){var x=(i*149+9)%W,y=(i*113+17)%H;circle(c,x,y,2+(i%3),'#cedde526')}}
function find(S,id){var ps=S.players||[];for(var i=0;i<ps.length;i++)if(ps[i].id===id)return ps[i];return null}
function name(S,id){var p=find(S,id);return p?p.name:'Player'}
function color(S,id){var p=find(S,id);return p?p.color||'#9bd6e7':'#9bd6e7'}
function title(c,name,sub){text(c,name,480,31,26,'#f6f8fd');text(c,sub,480,62,14,'#c6d8ef','center',500)}
function scoreStrip(c,S,y){
 var ps=(S.players||[]).slice();ps.sort(function(a,b){return b.score-a.score});var n=ps.length;if(!n)return;var cell=Math.min(146,868/n),x=(W-cell*n)/2;
 for(var i=0;i<n;i++){var p=ps[i];rr(c,x+i*cell+3,y,cell-6,34,9,'#0a1529b5',p.color||'#68758c',1.1);circle(c,x+i*cell+13,y+17,3.8,p.color||'#e7efff');text(c,p.name.length>9?p.name.slice(0,8)+'…':p.name,x+i*cell+21,y+11,11,'#eef5ff','left');text(c,p.score+' pts',x+(i+1)*cell-9,y+24,11,p.color||'#cce5ff','right')}
}
function timer(c,seconds,total,x,y,w){rr(c,x,y,w,8,4,'#192339','#9fbed73b');if(seconds>0)rr(c,x+2,y+2,Math.max(2,Math.min(w-4,(w-4)*seconds/total)),4,2,seconds<2?'#f28e8a':'#75e3dc')}
function trivia(c,S){
 var d=S.data||{},opts=d.options||[],reveal=d.stage==='reveal'||S.phase==='results',answers=d.answered||{},cols=['#64cee6','#e9b96c','#b594ed','#83dfab'];
 bg(c,'#172745','#422951');for(var a=0;a<3;a++){rr(c,10+a*22,84+a*25,17,342-a*54,7,['#a377dc','#65a6c8','#daaa6c'][a]);rr(c,933-a*22,84+a*25,17,342-a*54,7,['#a377dc','#65a6c8','#daaa6c'][a])}title(c,'TRIVIA SHOWDOWN'+(d.trivia_multiplier===2?'  ·  FINAL x2':''),(d.pack_name||'General')+' / '+(d.difficulty||'normal')+'  ·  QUESTION '+(d.trivia_round||1)+' / '+(d.trivia_total||8)+'  ·  '+(reveal?'ANSWER REVEAL':(d.answered_count||0)+' / '+(S.players||[]).length+' ANSWERED'));
 rr(c,55,84,850,130,22,grad(c,55,84,905,214,'#242f52','#162941'),'#a5c2f0',2);for(var lamp=0;lamp<7;lamp++)circle(c,270+lamp*70,95,3,'#c5e8f0');
 wrap(c,d.question||'Loading question…',480,146,775,30,'#f8f4e2',34);
 timer(c,d.turn_remaining||0,reveal?2.4:(d.trivia_answer_time||9),160,218,640);
 var cards=[[55,238],[490,238],[55,339],[490,339]],chars='ABCD';
 for(var i=0;i<4;i++){
  var x=cards[i][0],y=cards[i][1],correct=reveal&&i===d.correct,eliminated=!reveal&&d.trivia_eliminated===i;
  var col=correct?'#297959':reveal||eliminated?'#232c42':'#293e60',edge=correct?'#aeffbf':eliminated?'#9aa9b8':cols[i];
  rr(c,x+3,y+4,415,88,16,'#11192b');rr(c,x,y,415,88,16,col,edge,2);
  circle(c,x+39,y+44,23,edge);text(c,chars.charAt(i),x+39,y+44,20,'#17243a');
  wrap(c,eliminated?'REMOVED BY YOUR HINT':opts[i]||'',x+236,y+(reveal?38:44),302,eliminated?17:22,reveal&&!correct||eliminated?'#a8b5c8':'#fff9ec',23);
  if(correct)text(c,'✓',x+391,y+16,16,'#b2f9c4');
  if(reveal){var voters=[],pp=S.players||[];for(var v=0;v<pp.length;v++){var ans=answers[pp[v].id];if(ans&&ans.choice===i)voters.push(pp[v])}for(v=0;v<voters.length;v++){var who=voters[v],vx=x+95+v*24;circle(c,vx,y+75,9,who.color||'#d7e0ef','#e9f6ff',1.2);text(c,String(who.name||'?').charAt(0).toUpperCase(),vx,y+75,10,'#16253e')}}
 }
 if(reveal&&d.explanation)wrap(c,d.explanation,480,454,840,15,'#d6ebbb',18,500);
 else text(c,d.answer_locked?'ANSWER LOCKED · WAIT FOR REVEAL':d.trivia_lifeline_available?'ONE PRIVATE HINT AVAILABLE · CORRECT + SPEED + STREAK':'Correct + speed + streak bonuses'+(d.trivia_multiplier===2?' · DOUBLE POINTS':''),480,455,16,d.answer_locked?'#c1f4ad':'#bdd8ed');
 var streak=(d.trivia_streaks||{})[S.you]||0;
 if(S.display){for(var key in (d.trivia_streaks||{}))streak=Math.max(streak,d.trivia_streaks[key])}
 if(streak>0)text(c,(S.display?'BEST CURRENT STREAK':'YOUR STREAK')+'  ×'+streak,480,476,13,'#f1ce7d');
 scoreStrip(c,S,490);
}
var MX=72,MY=92,MC=12,MR=8,SZ=48,FLAGX=684,FLAGY=376;
var numberColors=['#dce8df','#2478bd','#3b9e6a','#db5f6d','#8658ba','#ce8654','#3b9cb2','#737b93','#38465c'];
function flag(c,x,y,col){line(c,x-6,y-13,x-6,y+14,'#233149',3);c.beginPath();c.moveTo(x-5,y-12);c.lineTo(x+15,y-6);c.lineTo(x-5,y);c.closePath();c.fillStyle=col;c.fill();line(c,x-14,y+14,x+3,y+14,'#233149',3)}
function mineIcon(c,x,y){circle(c,x,y,12,'#253649','#14243a',1.5);for(var i=0;i<8;i++){var a=i*Math.PI/4;line(c,x+Math.cos(a)*11,y+Math.sin(a)*11,x+Math.cos(a)*17,y+Math.sin(a)*17,'#253649',3)}circle(c,x-4,y-4,3,'#bdccda')}
function mines(c,S){
 var d=S.data||{},cells=d.cells||[],i,x,y,k,cell,col,pal=d.theme==='moon'?['#202945','#5a5374','#8589ae','#dce0f2']:d.theme==='snow'?['#335677','#648caa','#89c1de','#eff9ff']:['#254e4d','#394b65','#649988','#d8eddd'];bg(c,pal[0],pal[1]);title(c,'MINESWEEPER RACE',(d.theme||'field').toUpperCase()+' / '+(d.mine_difficulty||'normal').toUpperCase()+' · Safe +1 · Mines −4');
 rr(c,61,81,MC*SZ+22,MR*SZ+23,13,'#182638','#8faeb8',1.5);
 for(i=0;i<MC;i++)text(c,'ABCDEFGHIJKL'.charAt(i),MX+i*SZ+24,81,11,'#c9e0ec');
 for(i=0;i<MR;i++)text(c,i+1,61,MY+i*SZ+24,11,'#c9e0ec');
 for(i=0;i<MC*MR;i++){
  x=MX+(i%MC)*SZ;y=MY+Math.floor(i/MC)*SZ;cell=cells[i]||{state:'hidden'};
  if(cell.state==='safe'){
   rr(c,x+1,y+1,SZ-2,SZ-2,5,pal[3],'#8ba9a9',1);if(cell.owner){c.save();c.globalAlpha=.15;rr(c,x+2,y+2,SZ-4,SZ-4,4,color(S,cell.owner));c.restore()}
   if(!calm()&&d.event&&d.event.kind==='safe'&&d.event.cascade&&d.event.cascade.indexOf(i)!==-1&&d.event.age<.85){
    c.save();c.globalAlpha=Math.max(0,1-d.event.age/.85)*.65;rr(c,x+2,y+2,SZ-4,SZ-4,6,'#d7f5a8','#5abf8c',2);c.restore()
   }
   if(cell.count>0)text(c,cell.count,x+SZ/2,y+SZ/2,24,numberColors[cell.count]||'#243955');
   if(cell.owner)circle(c,x+6,y+6,3,color(S,cell.owner));
  }else if(cell.state==='mine'){
   rr(c,x+1,y+1,SZ-2,SZ-2,5,'#efb0ac','#b16b73',1.2);mineIcon(c,x+SZ/2,y+SZ/2);if(cell.owner)circle(c,x+6,y+6,3,color(S,cell.owner));
  }else{
   rr(c,x+1,y+2,SZ-2,SZ-2,6,'#172538');rr(c,x+1,y+1,SZ-2,SZ-5,6,grad(c,x,y,x,y+SZ,pal[2],pal[0]),'#a7c7d0',1);
   if(cell.state==='flag')flag(c,x+SZ/2,y+SZ/2,color(S,cell.owner));else{circle(c,x+SZ/2,y+SZ/2,2.6,'#b4d0d770');}
  }
 }
 if(!calm()&&d.event&&typeof d.event.cell==='number'){i=d.event.cell;x=MX+(i%MC)*SZ+24;y=MY+Math.floor(i/MC)*SZ+24;c.save();c.globalAlpha=Math.max(0,1-(d.event.age||0)/1.5);circle(c,x,y,20+20*(d.event.age||0),null,d.event.kind==='mine'?'#ffb4a4':'#e5ffac',3);c.restore()}
 rr(c,684,92,238,119,14,'#1c2b42','#a4c5ca80',1.5);text(c,'SAFE CELLS LEFT',803,120,15,'#b9d8e0');text(c,d.safe_remaining!==undefined?d.safe_remaining:'—',803,161,46,'#effbcf');text(c,d.team_lives_total?'TEAM LIVES '+d.team_lives+' / '+d.team_lives_total:(d.total_mines||14)+' mines',803,191,14,'#cde4ed');
 rr(c,684,224,238,141,14,'#1c2b42','#89a1b880',1);text(c,'QUICK GUIDE',803,245,13,'#e5dec7');text(c,'0 = flood open area',803,271,15,'#e6eff0');text(c,'Numbers = nearby mines',803,300,15,'#e6eff0');text(c,d.team_lives_total?'Protect the team lives':'Flags: +1 if right at end',803,329,15,'#e6eff0');
 var active=d.flag_mode;if(S.display){for(k in (d.flag_modes||{}))if(d.flag_modes[k])active=true}
 rr(c,FLAGX,FLAGY,238,54,12,active?'#a17640':'#3c5267',active?'#ffdd92':'#9bbbc7',2);
 flag(c,709,403,active?'#eec782':'#d7ebee');text(c,active?'FLAG NEXT: ON':'FLAG NEXT',815,403,17,'#fff5e5');
 wrap(c,d.notice||'Tap a cell to reveal it',480,491,860,14,'#e3ebf6',16);
 scoreStrip(c,S,504);
}
function relayGallery(c,S){
 var d=S.data||{},gallery=d.relay_gallery||[],n=gallery.length,i,j,l;
 bg(c,'#2b425c','#5a3852');title(c,'SKETCH GALLERY',n+' finished drawing'+(n===1?'':'s')+' · '+(d.pack_name||'General'));
 var cols=n<=4?Math.min(2,n||1):4,rows=Math.ceil(n/cols),ww=Math.min(430,Math.floor(905/cols)-10),hh=Math.min(190,Math.floor(405/rows)-10),sx=(960-cols*(ww+10))/2;
 for(i=0;i<n;i++){
  var g=gallery[i],x=sx+(i%cols)*(ww+10),y=88+Math.floor(i/cols)*(hh+10);
  rr(c,x,y,ww,hh,12,'#fff9ea','#ecc3ad',2);
  c.save();c.beginPath();c.rect(x+5,y+5,ww-10,hh-35);c.clip();
  var scale=Math.min((ww-15)/960,(hh-38)/385),ox=x+ww/2-480*scale,oy=y+5-79*scale;
  for(j=0;j<(g.lines||[]).length;j++){l=g.lines[j];if(l&&l.length>=4)line(c,ox+l[0]*scale,oy+l[1]*scale,ox+l[2]*scale,oy+l[3]*scale,l[4]||'#243349',Math.max(1,(l[5]||6)*scale))}
  c.restore();text(c,String(g.word||'').slice(0,23),x+ww/2,y+hh-24,14,'#394d5b');text(c,name(S,g.drawer)+' · '+g.guesses+' guessed',x+ww/2,y+hh-10,10,'#536878','center',500)
 }
 scoreStrip(c,S,504)
}
function relay(c,S,localLines){
 var d=S.data||{};if(S.phase==='results'&&d.relay_gallery&&d.relay_gallery.length){relayGallery(c,S);return}
 var ls=d.lines||[],reveal=d.stage==='reveal'||S.phase==='results',artist=d.drawer===S.you,all=ls.concat(localLines||[]),i,l;
 bg(c,'#2b425c','#5a3852');title(c,'PICTIONARY RELAY',(d.relay_team_mode?'TEAM DRAW · ':'')+(d.pack_name||'General')+' · ARTIST '+name(S,d.drawer)+'  ·  TURN '+(d.relay_round||1)+' / '+(d.relay_total||2));
 rr(c,25,79,910,385,20,'#fff9ea','#ecc3ad',2);
 c.save();c.beginPath();c.rect(29,83,902,377);c.clip();
 for(i=0;i<all.length;i++){l=all[i];if(l&&l.length>=4)line(c,l[0],l[1],l[2],l[3],l[4]||'#243349',l[5]||6)}
 if(!all.length&&!reveal){rr(c,278,199,404,143,18,'#f1e9d9','#d9bfa7',2);text(c,artist?'YOUR STUDIO IS READY':'ARTIST AT WORK',480,239,25,'#6e8091');text(c,name(S,d.drawer),480,281,22,'#4e6476');text(c,d.relay_one_line?'ONE CONTINUOUS LINE':'Sketch the first clue!',480,314,13,'#8093a1')}
 c.restore();
 if(reveal||artist){rr(c,285,84,390,37,12,reveal?'#dfedc6':'#c3e3e3','#799d9c',1);text(c,(reveal?'WORD WAS:  ':'DRAW THIS:  ')+(d.word||'…').toUpperCase(),480,102,19,'#34485a')}
 timer(c,d.turn_remaining||0,reveal?2.6:(d.relay_turn_seconds||22),190,469,580);var order=d.order||[],idx=Math.max(0,(d.relay_round||1)-1);if(order[idx+1])text(c,'NEXT: '+name(S,order[idx+1]).slice(0,15),805,469,10,'#e8d7c5');
 if(reveal)text(c,'Great round! Next artist up…',480,485,16,'#d7f0c4');
 else if(artist)text(c,d.relay_one_line?'One-line challenge · Keep each stroke connected!':'Draw · Undo the last stroke with the toolbar · No letters or words!',480,485,13,'#c8e3ee');
 else {var recent=(d.guesses||[]),g=recent.length?recent[recent.length-1]:null;text(c,d.relay_hint?d.relay_hint:g?g.name+': '+g.text:(d.relay_team_mode&&!S.display&&d.relay_eligible&&d.relay_eligible.indexOf(S.you)<0?'Watch the other team’s turn.':'Guess the sketch on your phone!'),480,485,14,'#e0e9fc')}
 scoreStrip(c,S,504);
}
var pulseClock={key:null,remaining:0,at:0};
function pulseLanes(c,S,t,rem){
 var d=S.data||{},notes=d.pulse_notes||[],cols=['#75d9f3','#f3bd73','#cfa1f5','#9feab5'],i,j,shift=(Number(d.pulse_remaining)||0)-rem;
 bg(c,'#18254d','#37234d');title(c,'PULSE TAP · 4 LANES','BEAT '+(d.pulse_index||1)+' / '+(d.pulses||16)+' · '+String(d.pulse_tempo||'normal').toUpperCase()+' · TAP THE MATCHING LANE');
 for(i=0;i<4;i++){
  var x=i*240+10,active=i===d.pulse_lane,window=(d.pulse_window||[.14,.30])[1],good=active&&Math.abs(rem)<=window;
  rr(c,x,87,220,335,18,good?'#3e5264':'#243451',active?cols[i]:'#7887ab',active?3:1);
  for(j=0;j<5;j++)line(c,x+10,132+j*47,x+210,132+j*47,'#b9d3ed16',1);
  rr(c,x+12,345,196,38,10,good?cols[i]:'#15243d',cols[i],good?3:2);text(c,'LANE '+(i+1),x+110,403,16,cols[i]);
 }
 for(i=0;i<notes.length;i++){var n=notes[i],nr=Number(n.remaining)-shift;if(nr<-.3||nr>1.85)continue;var ny=364-nr*140,nx=n.lane*240+26;rr(c,nx,ny-13,188,26,10,cols[n.lane]||'#eff8f2','#f4f8ff',1.2);text(c,String(n.lane+1),nx+94,ny,15,'#19243b');}
 var result=d.pulse_feedback,combo=d.pulse_combo||0;if(result&&result.age<1.2){var tone=result.kind==='perfect'?'#a7f9ad':result.kind==='good'?'#ffe1a2':'#f4a3a4';text(c,result.kind.toUpperCase()+' +'+result.points+'  ·  COMBO x'+combo,480,452,20,tone)}else text(c,'TAP ANYWHERE IN THE LANE AS THE NOTE CROSSES THE LINE · COMBO x'+combo,480,452,13,'#d7e4f8');
 scoreStrip(c,S,493);
}

function pulse(c,S,t){
 var d=S.data||{},k=(S.round_id||'')+':'+d.pulse_index+':'+d.pulse_remaining,rem=Number(d.pulse_remaining)||0;
 if(typeof t==='number'&&isFinite(t)){
  if(pulseClock.key!==k){pulseClock={key:k,remaining:rem,at:t}}
  rem=pulseClock.remaining-Math.min(.25,Math.max(0,t-pulseClock.at));
 }
 if(d.pulse_lanes===4){pulseLanes(c,S,t,rem);return}
 var windows=d.pulse_window||[.14,.30],delta=Math.abs(rem),hit=delta<=windows[0],good=delta<=windows[1],out=Math.min(.86,Math.max(0,rem)),ring=66+out*142;
 bg(c,'#1b2a54','#43264e');title(c,'PULSE TAP','BEAT '+(d.pulse_index||1)+' / '+(d.pulses||16)+'  ·  '+(d.difficulty||'normal').toUpperCase()+' · TAP WHEN THE RING MEETS THE TARGET');
 // Quiet abstract visual metronome, not synchronized with any audio.
 for(var i=0;i<5;i++){circle(c,480,273,217-i*26,null,'#b5c8e81d',1)}
 circle(c,480,273,197,'#1a24448a','#7187b251',1);
 circle(c,480,273,66,hit?'#8fe6ab55':good?'#f6cf6c44':'#79b9e333',hit?'#b1ffb8':'#aad9ff',5);
 circle(c,480,273,ring,null,hit?'#a5ffb3':good?'#ffe09a':'#b0bee4',8);
 circle(c,480,273,38,hit?'#b1f6b2':good?'#f4d78c':'#456c8e');
 text(c,hit?'TAP!':good?'NOW':rem>0?'READY':'WAIT',480,273,17,hit||good?'#173b46':'#f1f7ff');
 var result=d.pulse_feedback;
 if(result&&result.age<1.2){var tone=result.kind==='perfect'?'#a7f9ad':result.kind==='good'?'#ffe1a2':'#f4a3a4';text(c,result.kind.toUpperCase()+'  +'+result.points,480,413,25,tone);if(typeof result.offset_ms==='number')text(c,Math.abs(result.offset_ms)+' ms '+(result.offset_ms<0?'early':'late'),480,440,13,tone)}
 else text(c,'One attempt per beat · Perfect +10 · Good +6 · Combos bonus',480,438,16,'#d7e4f8');
 if(!S.display){rr(c,50,171,175,86,13,'#222a48','#b9dfea');text(c,'ACCURACY',137,191,14,'#b9d7ea');text(c,(d.pulse_accuracy||0)+'%',137,226,31,'#e4f5ff');rr(c,735,171,175,86,13,'#312e4c','#e3cf9d');text(c,'COMBO',822,191,14,'#f0d7a5');text(c,'x'+(d.pulse_combo||0),822,226,31,'#f5e3b8')}
 if(S.display){var rs=d.pulse_results||{},ps=S.players||[];for(i=0;i<ps.length;i++){var e=rs[ps[i].id];if(e&&e.age<1.1){var tone=e.kind==='miss'?'#f7a3a8':e.kind==='perfect'?'#b9f9b8':'#ffe0a0';text(c,ps[i].name+' '+e.kind.toUpperCase(),180+(i%2)*600,112+Math.floor(i/2)*52,15,tone)}}}
 scoreStrip(c,S,493);
}
function hint(S){var d=S.data||{},me=S.you;if(S.mode==='trivia')return d.stage==='reveal'?'Answer revealed. Next question soon.':d.answer_locked?'Answer locked! Watch the screen.':'Choose A, B, C or D. Faster correct answers score more.';if(S.mode==='mines')return d.flag_mode?'FLAG NEXT ON · Confirm a tile to mark/unmark.':'Reveal safe cells. Hold or use FLAG NEXT to mark a tile.';if(S.mode==='relay')return d.stage==='reveal'?'Word was '+(d.word||'')+' · next artist soon.':d.drawer===me?'Draw: '+(d.word||''):(d.relay_hint||'Guess the sketch. Each player draws once.');if(S.mode==='pulse')return d.pulse_feedback?d.pulse_feedback.kind.toUpperCase()+' +'+d.pulse_feedback.points:d.pulse_lanes===4?'Tap the matching lane as the note meets the line.':'Tap as the moving ring meets the target. One shot per beat.';return ''}
var V7Table={draw:function(c,S,positions,t,localLines){if(S.mode==='trivia')trivia(c,S);else if(S.mode==='mines')mines(c,S);else if(S.mode==='relay')relay(c,S,localLines);else if(S.mode==='pulse')pulse(c,S,t)},hint:hint};
root.V7Table=V7Table;if(typeof module!=='undefined')module.exports=V7Table;
})(typeof window!=='undefined'?window:typeof globalThis!=='undefined'?globalThis:this);
