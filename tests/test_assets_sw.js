/* Native VM regression for the actual V10 bundles and safe SW routing. */
'use strict';
const assert = require('assert'), fs = require('fs'), path = require('path'), vm = require('vm');
const web = path.join(__dirname, '..', 'web');
const legacy = ['V7Party','V7Table','V7Sports','V8Table','V8Stack','V8Bump'];
const modernOnly = ['PartyArt','PlatformArt','ExtraDrive','ExtraParty','ExtraTable'];

function bundleTest(file,expected,excluded) {
  const globals = {console};globals.window=globals;
  const context=vm.createContext(globals);
  vm.runInContext(fs.readFileSync(path.join(web,'bundles',file),'utf8'),context);
  for(const name of expected) assert.equal(typeof globals[name]?.draw,'function',name+' is missing');
  for(const name of excluded) assert.equal(globals[name],undefined,name+' unexpectedly loaded');
}
bundleTest('modern-games.js',modernOnly.concat(legacy),[]);
bundleTest('tv-games.js',legacy,modernOnly);
console.log('PASS modern/TV globals from bundled browser scripts');

const origin='https://party.example',events={},store=new Map(),networkLog=[],cacheLog=[];
let online=true;
class HeadersMock {
  constructor(values={}) {this.values=Object.fromEntries(Object.entries(values).map(([k,v])=>[k.toLowerCase(),v]));}
  has(k) {return Object.prototype.hasOwnProperty.call(this.values,k.toLowerCase());}
}
class RequestMock {
  constructor(url,opts={}) {
    this.url=new URL(url,origin).href;this.method=opts.method||'GET';
    this.headers=new HeadersMock(opts.headers);this.cache=opts.cache;
  }
}
class ResponseMock {
  constructor(body,opts={}) {this.body=body;this.status=opts.status??200;this.ok=this.status>=200&&this.status<300;this.redirected=!!opts.redirected;this.type=opts.type||'basic';this.url=opts.url||'';}
  clone() {return new ResponseMock(this.body,{status:this.status,redirected:this.redirected,type:this.type,url:this.url});}
  static error() {return new ResponseMock('',{status:0,type:'error'});}
}
const caches={
  open(name){if(!store.has(name))store.set(name,new Map());const s=store.get(name);return Promise.resolve({
    match(req){return Promise.resolve(s.get(req.url));},
    put(req,res){cacheLog.push(req.url);s.set(req.url,res);return Promise.resolve();}
  });},
  keys(){return Promise.resolve([...store.keys()]);},
  delete(name){store.delete(name);return Promise.resolve(true);}
};
let override=null, revision=0, skipped=false, claimed=false;
const self={
  location:{origin},
  addEventListener(name,cb){events[name]=cb;},
  skipWaiting(){skipped=true;return Promise.resolve();},
  clients:{claim(){claimed=true;return Promise.resolve();}}
};
function fetchMock(req,opts){
  networkLog.push({url:req.url,opts});
  if(!online)return Promise.reject(new Error('offline'));
  if(override){const v=override;override=null;return Promise.resolve(v);}
  return Promise.resolve(new ResponseMock('public '+req.url+' '+ ++revision,{url:req.url}));
}
const context=vm.createContext({self,caches,Request:RequestMock,Response:ResponseMock,URL,fetch:fetchMock,Promise,Error,console});
vm.runInContext(fs.readFileSync(path.join(web,'sw.js'),'utf8'),context);
function lifecycle(name){let promise;events[name]({waitUntil(p){promise=p;}});assert(promise);return promise;}
function request(url,opts={}) {
  let handled=false,promise;
  events.fetch({request:new RequestMock(url,opts),respondWith(p){handled=true;promise=p;}});
  return {handled,promise};
}
(async()=>{
  await lifecycle('install');
  assert(skipped);
  assert.equal(store.size,1);
  const key=[...store.keys()][0];
  assert(/^partygrid-static-v10-[0-9a-f]{16}$/.test(key));
  const installed=store.get(key);
  assert.equal(installed.size,18);
  for(const url of installed.keys())assert(!new URL(url).search && !url.includes('/api/'));
  store.set('partygrid-static-v9-old',new Map());store.set('other-site-cache',new Map());
  await lifecycle('activate');assert(claimed && !store.has('partygrid-static-v9-old') && store.has('other-site-cache'));

  let count=networkLog.length;
  let e=request('/bundles/modern-games.js');assert(e.handled);assert((await e.promise).ok);
  assert.equal(networkLog.length,count,'static renderer bundle must be cache-first');
  e=request('/assets/game-thumbs.webp');assert(e.handled);await e.promise;assert.equal(networkLog.length,count);

  // Query-bearing private invites, API/catalog/QR/health, auth, POST, range, unknown
  // URLs and external requests must not even call respondWith/Cache API.
  const privateRequests=[
    ['/?room=SECRET&controller=1'], ['/tv?room=SECRET'], ['/api/state?code=SECRET'],
    ['/api/qr?url=https://private.example/secret'], ['/api/catalog'], ['/health'],
    ['/rooms/SECRET'], ['/qr/123'], ['/ws'], ['/unlisted.js'],
    ['/app.js?token=private'], ['/thumb-tag.png?room=SECRET'],
    ['/api',{method:'POST'}], ['/app.js',{headers:{Authorization:'Bearer secret'}}],
    ['/style.css',{headers:{'X-Party-Token':'secret'}}],
    ['/local-engine.zip',{headers:{Range:'bytes=0-1023'}}],
    ['https://other.example/app.js']
  ];
  const writes=cacheLog.length;
  for(const [url,opts] of privateRequests)assert(!request(url,opts).handled,'private/dynamic intercepted: '+url);
  assert.equal(cacheLog.length,writes);
  assert.equal(networkLog.length,count);

  // Original PNG files are cached once on demand, not fetched on install.
  e=request('/thumb-tag.png');assert(e.handled);await e.promise;assert.equal(networkLog.length,count+1);
  count=networkLog.length;e=request('/thumb-tag.png');await e.promise;assert.equal(networkLog.length,count);
  assert(installed.has(origin+'/thumb-tag.png'));

  // Error, redirect and cross-origin results are never written into even an
  // otherwise eligible static URL.
  for(const [url,response] of [
    ['/thumb-missing.png',new ResponseMock('missing',{status:404,url:origin+'/thumb-missing.png'})],
    ['/thumb-redirect.png',new ResponseMock('private',{redirected:true,url:origin+'/api/state'})],
    ['/thumb-external.png',new ResponseMock('external',{url:'https://other.example/static'})]
  ]){override=response;e=request(url);assert(e.handled);await e.promise;assert(!installed.has(origin+url));}

  // Network-first exact shell navigation refreshes cache, then offline opening
  // the public shell succeeds; private room invites remain network-only.
  e=request('/');assert(e.handled);const fresh=await e.promise;assert(fresh.ok);
  online=false;e=request('/');assert.equal((await e.promise).body,fresh.body);
  e=request('/app.js');assert((await e.promise).ok);
  assert(!request('/?room=SECRET').handled);
  assert(!cacheLog.some(url=>url.includes('SECRET')||url.includes('/api/')));
  console.log('PASS SW install, version cleanup, cache-first assets, network-first public shell, offline fallback, private bypass, response validation, lazy PNG caching');
})().catch(err=>{console.error(err);process.exitCode=1;});
