// Network-first: never cache rooms, player sessions or private state.
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{if(e.request.method==='GET'&&new URL(e.request.url).origin===location.origin&&!new URL(e.request.url).pathname.startsWith('/api/'))e.respondWith(fetch(e.request));});
