/* V12.1 lightweight presentation. No physics, score changes or private data. */
(function(root){
'use strict';
let round='',phase='',bannerTimer=0,confettiTimer=0;
const $=id=>document.getElementById(id);
function settings(){return {
 enabled:localStorageSafe('pg-game-effects')!=='false',
 reduced:!!root.PG_REDUCED_MOTION||!!(root.matchMedia&&root.matchMedia('(prefers-reduced-motion: reduce)').matches),
 quality:localStorageSafe('pg-quality')||'auto',
 budget:root.PG_EFFECT_BUDGET!==false
}}
function localStorageSafe(key){try{return root.localStorage.getItem(key)}catch{return null}}
function cleanup(){
 clearTimeout(bannerTimer);clearTimeout(confettiTimer);bannerTimer=confettiTimer=0;
 const banner=$('fx-round-banner'),confetti=$('fx-confetti');
 if(banner)banner.hidden=true;if(confetti){confetti.hidden=true;confetti.replaceChildren()}
}
function reset(){cleanup();round='';phase=''}
function banner(s,opts){
 const el=$('fx-round-banner');if(!el||s.controller||s.spectator||['tag','party'].includes(s.mode))return;
 const title=String(s.catalog?.[s.mode]?.[0]||root.PG_FX_TITLE||s.mode||'Game').slice(0,40);
 $('fx-banner-title').textContent=title.toUpperCase();
 const tip=$('fx-banner-tip');if(tip)tip.textContent=String(root.PG_FX_TIP||'').slice(0,95);
 $('fx-banner-kicker').textContent=s.party_night?.finale?'DOUBLE POINTS · GO!':s.tournament?.round?'ROUND '+s.tournament.round+' · GO!':'ROUND START · GO!';
 el.classList.toggle('fx-calm',opts.reduced);el.hidden=false;clearTimeout(bannerTimer);
 bannerTimer=setTimeout(()=>{el.hidden=true},1600);
}
function celebrate(s,opts){
 if(s.controller||s.spectator||opts.reduced||opts.quality==='potato'||opts.quality==='low'||!opts.budget||document.hidden)return;
 const box=$('fx-confetti');if(!box)return;
 box.replaceChildren();const colors=['#80eaff','#ffbf79','#a5f5b7','#d7bbff','#f5e58e'];
 const n=root.matchMedia?.('(pointer: coarse)').matches?12:22;
 for(let i=0;i<n;i++){const item=document.createElement('i');item.style.left=(5+(i*89)%91)+'%';item.style.backgroundColor=colors[i%colors.length];item.style.animationDelay=(i%5)*.055+'s';item.style.setProperty('--fx-offset',((i*31)%101-50)+'px');box.appendChild(item)}
 box.hidden=false;clearTimeout(confettiTimer);
 confettiTimer=setTimeout(()=>{box.hidden=true;box.replaceChildren()},2350);
}
function update(s){
 if(!s||s.phase==='lobby'){reset();return}
 const opts=settings(),id=String(s.round_id||'');
 if(!opts.enabled){cleanup();round=id;phase=s.phase;return}
 if(id!==round){cleanup();round=id;phase='';if(s.phase==='playing')banner(s,opts)}
 if(s.phase==='results'&&phase!=='results'){cleanup();celebrate(s,opts)}
 phase=s.phase;
}
root.V12FX={update,reset,cleanup};
// V13: bounded client-only scoring feedback, driven solely by public snapshots.
// No extra packets and no gameplay changes. One HUD pop plus a fixed-size pool of rings.
let jRound='',scores=new Map(),tokens=[],popTimer=0,lastPop=0;
const MOVING=new Set(['color','kitchen','clash','gems','delivery','freeze','bump']);
function juiceAllowed(){const o=settings();return o.enabled&&!document.hidden&&!o.reduced&&o.quality!=='potato'&&o.quality!=='low'&&o.budget}
function clearJuice(){jRound='';scores.clear();tokens=[];clearTimeout(popTimer);const elm=$('fx-score-pop');if(elm)elm.hidden=true;const timer=$('timer');if(timer)timer.classList.toggle('fx-final',false)}
function observe(s){
 if(!s||s.phase==='lobby'){clearJuice();return}const id=String(s.round_id||''),pop=$('fx-score-pop'),timer=$('timer');
 if(id!==jRound){clearJuice();jRound=id}
 const o=settings();if(!o.enabled||document.hidden){if(pop)pop.hidden=true;tokens=[];if(timer)timer.classList.toggle('fx-final',false);return}
 if(timer)timer.classList.toggle('fx-final',s.phase==='playing'&&s.seconds>0&&s.seconds<=10);
 const now=root.performance?.now?.()||Date.now();
 for(const player of s.players||[]){const n=Number(player.score||0),prev=scores.get(player.id);scores.set(player.id,n);
  if(s.phase!=='playing'||prev===undefined||n<=prev||s.spectator)continue;
  if(player.id===s.you&&pop&&now-lastPop>150){lastPop=now;pop.textContent='+'+(Math.round((n-prev)*10)/10)+' POINTS';pop.hidden=false;clearTimeout(popTimer);popTimer=setTimeout(()=>{pop.hidden=true},650)}
  if(juiceAllowed()&&!s.controller&&MOVING.has(s.mode)&&Number.isFinite(player.x)&&Number.isFinite(player.y)&&player.alive!==false&&tokens.length<12){tokens.push({id:player.id,x:player.x,y:player.y,t:now,color:player.color||'#a9efcb',gain:Math.round((n-prev)*10)/10})}
 }
 if(s.phase==='results')tokens=[];
}
function draw(ctx,s,positions,t){
 if(!juiceAllowed()||s.phase!=='playing'||s.controller||s.spectator){tokens=[];return}
 tokens=tokens.filter(q=>t-q.t<520&&t>=q.t-20);if(!tokens.length)return;
 ctx.save();ctx.lineWidth=2;ctx.font='bold 14px Arial';ctx.textAlign='center';for(const q of tokens){const f=Math.max(0,Math.min(1,(t-q.t)/520)),pos=positions[q.id]||q,x=Math.max(18,Math.min(942,pos.x)),y=Math.max(28,Math.min(512,pos.y));ctx.globalAlpha=(1-f)*.8;ctx.strokeStyle=q.color;ctx.beginPath();ctx.arc(x,y,21+f*22,0,Math.PI*2);ctx.stroke();ctx.fillStyle='#fff';ctx.fillText('+'+q.gain,x,Math.max(18,y-28-f*15))}ctx.restore();
}
root.V13Juice={observe,draw,reset:clearJuice};
})(window);
