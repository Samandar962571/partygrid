/* PartyGrid V12: cache immutable-by-release public assets, never rooms or private state. */
'use strict';

var CACHE_PREFIX = 'partygrid-static-v12-';
var CACHE_NAME = 'partygrid-static-v12-5996e2940f94dfb2';
var SHELL = ['/', '/tv'];
var STATIC_ASSETS = [
  '/style.css', '/tv.css', '/app.js', '/client_core.js', '/party_fx.js', '/party_fx.css', '/tv.js', '/v7_ui.js',
  '/local_p2p.js', '/local_worker.js', '/local-engine.zip',
  '/bundles/modern-games.js', '/bundles/tv-games.js',
  '/assets/game-thumbs.css', '/assets/game-thumbs.webp',
  '/manifest.webmanifest', '/icon.svg', '/icon-192.png', '/icon-512.png'
];

function publicRoute(request) {
  // All API calls, WebSocket traffic, QR images, password/room URL queries,
  // authorization-bearing requests, external assets, and POST writes bypass the cache.
  if (request.method !== 'GET') return null;
  if (request.headers.has('Authorization') || request.headers.has('X-Party-Token')) return null;
  if (request.headers.has('Range') || request.headers.has('If-Range')) return null;
  var url = new URL(request.url);
  if (url.origin !== self.location.origin || url.search || url.hash) return null;
  if (SHELL.indexOf(url.pathname) >= 0) return 'shell';
  if (STATIC_ASSETS.indexOf(url.pathname) >= 0) return 'asset';
  // Tutorial fallback PNGs can be cached on demand, without prefetching 32 separate images.
  if (/^\/thumb-[a-z0-9_-]{1,48}\.png$/.test(url.pathname)) return 'asset';
  return null;
}

function isPublicResponse(response, request) {
  if (!response || !response.ok || response.status !== 200 || response.redirected) return false;
  if (response.type === 'opaque' || response.type === 'opaqueredirect') return false;
  // Verify final origin when available. Never store another origin's data.
  if (response.url && new URL(response.url).origin !== self.location.origin) return false;
  return !!publicRoute(request);
}

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE_NAME).then(function (cache) {
      // cache: reload ensures a new release doesn't copy stale HTTP-cache files.
      var requests = SHELL.concat(STATIC_ASSETS).map(function (path) {
        return new Request(path, {cache: 'reload', credentials: 'same-origin'});
      });
      // Verify the static shell before activating; never replace a working old
      // cache with a partially installed release if the server is updating.
      return Promise.all(requests.map(function (request) {
        return fetch(request).then(function (response) {
          if (!isPublicResponse(response, request)) throw new Error('Static asset unavailable: ' + request.url);
          return cache.put(request, response);
        });
      }));
    }).then(function () {
      return self.skipWaiting();
    })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (key) {
        // Clean up only PartyGrid's own static caches, not unrelated origin caches.
        if (/^partygrid-static-v[0-9]+-/.test(key) && key !== CACHE_NAME) return caches.delete(key);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

function cacheAsset(request) {
  return caches.open(CACHE_NAME).then(function (cache) {
    return cache.match(request).then(function (cached) {
      if (cached) return cached;
      return fetch(request).then(function (response) {
        if (!isPublicResponse(response, request)) return response;
        // Quota errors should not interrupt a normal network response.
        return cache.put(request, response.clone()).catch(function () {}).then(function () { return response; });
      });
    });
  });
}

function networkShell(request) {
  return caches.open(CACHE_NAME).then(function (cache) {
    // HTML is always network-first. An exact, query-free shell is the only
    // offline navigation fallback. Private invite URLs never reach here.
    return fetch(request, {cache: 'no-store'}).then(function (response) {
      if (!isPublicResponse(response, request)) return response;
      return cache.put(request, response.clone()).catch(function () {}).then(function () { return response; });
    }).catch(function () {
      return cache.match(request).then(function (cached) {
        if (cached) return cached;
        return Response.error();
      });
    });
  });
}

self.addEventListener('fetch', function (event) {
  var route = publicRoute(event.request);
  if (route === 'shell') event.respondWith(networkShell(event.request));
  else if (route === 'asset') event.respondWith(cacheAsset(event.request));
  // No respondWith for private/dynamic traffic: the browser talks to the network directly.
});
