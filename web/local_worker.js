/* V9 browser host: WebAssembly Python runs entirely inside this Worker. */
'use strict';
const BASE='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
let py=null,requestFn=null,statesFn=null,advanceFn=null,ready=false;
async function initialize(){
 try{
  postMessage({type:'progress',text:'Loading the browser game engine (first time only)…'});
  importScripts(BASE+'pyodide.js');
  py=await loadPyodide({indexURL:BASE});
  postMessage({type:'progress',text:'Starting the 32 local game modes…'});
  const r=await fetch('/local-engine.zip');if(!r.ok)throw Error('Local game engine is missing');
  py.FS.writeFile('/tmp/local-engine.zip',new Uint8Array(await r.arrayBuffer()));
  py.runPython("import sys\nsys.path.insert(0, '/tmp/local-engine.zip')\nfrom partygrid.browser_bridge import request, states, advance");
  requestFn=py.globals.get('request');statesFn=py.globals.get('states');advanceFn=py.globals.get('advance');ready=true;
  const ticker=setInterval(()=>{try{advanceFn()}catch(e){clearInterval(ticker);postMessage({type:'fatal',error:'Local game simulation stopped: '+String(e).slice(0,180)})}},33);
  postMessage({type:'ready'});
 }catch(e){postMessage({type:'fatal',error:'Could not load local game engine: '+String(e).slice(0,220)})}
}
self.onmessage=e=>{
 const m=e.data||{};if(m.type==='init'){if(!py&&!ready)initialize();return}
 if(!ready)return;
 try{
  const fn=m.type==='request'?requestFn:m.type==='states'?statesFn:null;
  if(!fn)throw Error('Unknown engine command');
  const data=JSON.parse(fn(JSON.stringify(m.payload)));
  postMessage({type:'result',id:m.id,data});
 }catch(e){postMessage({type:'result',id:m.id,error:String(e).slice(0,240)})}
};
