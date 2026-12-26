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
 $('fx-banner-kicker').textContent=s.party_night?.finale?'DOUBLE POINTS · GO!':s.tournament?.round?'ROUND '+s.tournament.round+' · GO!':'ROUND START · GO!';
 el.classList.toggle('fx-calm',opts.reduced);el.hidden=false;clearTimeout(bannerTimer);
 bannerTimer=setTimeout(()=>{el.hidden=true},1150);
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
})(window);
