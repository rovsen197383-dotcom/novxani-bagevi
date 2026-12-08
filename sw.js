// kirayebag.az service worker: lets the site open as an app and work with a weak connection.
// Pages: always try the network first (so prices are fresh), fall back to the saved copy offline.
// Photos and icons: shown from the saved copy, refreshed in the background.
const CACHE = 'kirayebag-v1';
const PRECACHE = ['/', '/ru', '/logo.png', '/icon-192.png', '/hovuz-gunduz.jpg'];

self.addEventListener('install', e => {
  // Each file is saved on its own, so one missing file does not stop the rest.
  e.waitUntil(caches.open(CACHE)
    .then(c => Promise.all(PRECACHE.map(u => c.add(u).catch(() => {}))))
    .then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(res => {
      const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); return res;
    }).catch(() => caches.match(req).then(r => r || caches.match('/'))));
    return;
  }
  if (/\.(jpg|jpeg|png|ico|webp)$/i.test(url.pathname)) {
    e.respondWith(caches.open(CACHE).then(c => c.match(req).then(hit => {
      const net = fetch(req).then(res => { if (res.ok) c.put(req, res.clone()); return res; }).catch(() => hit);
      return hit || net;
    })));
  }
});
