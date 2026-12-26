/* Extensible renderer registry. New legacy renderer plugins can serve PC and TV. */
(function(root){
 'use strict';
 var map=root.PartyGridRenderers||{};
 root.PartyGridRenderers=map;
 root.PartyGridRegister=function(ids,renderer){
   if(typeof ids==='string')ids=[ids];
   if(!renderer||typeof renderer.draw!=='function')return;
   for(var i=0;i<ids.length;i++)if(typeof ids[i]==='string')map[ids[i]]=renderer;
 };
})(typeof window!=='undefined'?window:typeof globalThis!=='undefined'?globalThis:this);
