const CACHE = 'myeconomy-v1-9-3';
self.addEventListener('install', e => {
  self.skipWaiting();
  e.waitUntil(
    caches.open(CACHE).then(c => c.addAll([
      './',
      'index.html',
      'manifest.json',
      'icon-192.png',
      'icon-512.png',
      'icon-maskable-192.png',
      'icon-maskable-512.png',
      'og-image.png'
    ]))
  );
});
self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k.startsWith('myeconomy-') && k !== CACHE).map(k => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});
// Utamakan jaringan agar update app & data/*.json selalu segar; lewati API lintas-domain agar cache tetap bersih.
// Catatan: file dinamis data/*.json sengaja TIDAK masuk c.addAll() wajib saat install agar instalasi PWA tidak pernah gagal.
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const reqUrl = new URL(e.request.url);
  if (reqUrl.origin !== self.location.origin) return;

  // Data dinamis dari GitHub Actions: selalu cek jaringan no-store dulu, fallback cache saat offline
  if (reqUrl.pathname.includes('/data/') && reqUrl.pathname.endsWith('.json')) {
    e.respondWith(
      fetch(e.request.url, { cache: 'no-store' })
        .then(r => {
          if (r.ok) {
            const clone = r.clone();
            caches.open(CACHE).then(c => c.put(e.request, clone));
          }
          return r;
        })
        .catch(() => caches.match(e.request))
    );
    return;
  }

  e.respondWith(
    fetch(e.request)
      .then(r => {
        if (r.ok) {
          const clone = r.clone();
          caches.open(CACHE).then(c => c.put(e.request, clone));
        }
        return r;
      })
      .catch(() => caches.match(e.request))
  );
});
