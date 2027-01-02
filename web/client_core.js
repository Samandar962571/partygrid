/* PartyGrid V12: pure viewport, input-mode and transport helpers. */
(function(root){
'use strict';
const W=960,H=540,own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const forbidden=k=>k==='__proto__'||k==='constructor'||k==='prototype';
function fitBoardSize(w,h,fill){
 if(!(w>0&&h>0))return {w:0,h:0};
 if(fill)return {w:Math.floor(w),h:Math.floor(h)};
 const s=Math.min(w/W,h/H);return {w:Math.floor(W*s),h:Math.floor(H*s)};
}
function controlLayout(s,meta,touch){
 const d=s.data||{},m=s.mode,kind=meta?.[5]||'move',me=(s.players||[]).find(p=>p.id===s.you);
 const controller=!!(s.controller??(s.layout==='shared'&&!s.display&&!s.spectator));
 const active=s.phase==='playing'&&!!me&&me.alive!==false&&!me.finished&&!s.display&&!s.spectator;
 const stageButtons=['trivia','cards','bingo','ludo','pulse'].includes(m)||(m==='party'&&d.stage===2)||(m==='mystery'&&d.voting);
 const paddle=active&&m==='hockey'&&touch&&!controller;
 const platform=m==='tag'||(m==='party'&&d.stage===0);
 const actionOnly=m==='gravity'&&d.auto_run===true;
 const moving=active&&!stageButtons&&!paddle&&!actionOnly&&['move','moveAction'].includes(kind);
 const action=active&&kind==='moveAction'&&(!['party'].includes(m)||d.stage===0);
 const usesPad=controller&&active&&((kind==='tap'&&!stageButtons)||(['draw','relay'].includes(m)&&d.drawer===s.you));
 return {controller,active,stageButtons,paddle,platform,moving,action,usesPad,precision:kind==='tap'||kind==='draw',actionOnly};
}
function patchObject(old,set,remove){
 const next={...old};
 for(const k of Array.isArray(remove)?remove:[])if(typeof k==='string'&&!forbidden(k))delete next[k];
 if(set&&typeof set==='object'&&!Array.isArray(set))for(const k of Object.keys(set))if(!forbidden(k))next[k]=set[k];
 return next;
}
function applyDelta(old,rev,m){
 if(!old||m.base!==rev||!Number.isSafeInteger(m.rev)||m.rev<=rev)return null;
 const state=patchObject(old,m.set,m.remove);
 if(m.dataSet||m.dataRemove)state.data=patchObject(old.data||{},m.dataSet,m.dataRemove);
 return {state,rev:m.rev};
}
function inputDue(prev,next,elapsed,min,repeat,active){
 return (next==='0.00:0.00'&&prev!==next)||(elapsed>=min&&(prev!==next||(active&&elapsed>=repeat)));
}
// Radial dead zone and magnitude clamp preserve diagonal direction.
function stickVector(x,y,sensitivity=1,dead=.11){
 if(!Number.isFinite(x)||!Number.isFinite(y)||!Number.isFinite(sensitivity))return {x:0,y:0};
 const m=Math.hypot(x,y);
 if(m<dead||m===0)return {x:0,y:0};
 const scale=Math.min(1/m,Math.max(0,sensitivity));
 return {x:x*scale,y:y*scale};
}
function firstGamepad(pads){return Array.from(pads||[]).find(p=>p&&p.connected!==false)||null}
const api={fitBoardSize,controlLayout,applyDelta,inputDue,stickVector,firstGamepad};
if(typeof module==='object'&&module.exports)module.exports=api;
if(root)root.PGCore=api;
})(typeof window!=='undefined'?window:null);
