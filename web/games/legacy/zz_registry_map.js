/* Register shared family renderers after all legacy sources load. */
(function(root){
 var add=root.PartyGridRegister;
 add(['prop','freeze','delivery','musical','memory','clash','trails','gems'],root.V7Party);
 add(['trivia','mines','relay','pulse'],root.V7Table);
 add('volley',root.V7Sports);
 add(['cards','bingo','ludo'],root.V8Table);
 add('stack',root.V8Stack);
 add('bump',root.V8Bump);
})(typeof window!=='undefined'?window:typeof globalThis!=='undefined'?globalThis:this);
