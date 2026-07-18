// Service worker mínimo: cachea el shell para carga instantánea.
// Las llamadas /api/ SIEMPRE van a la red (datos en tiempo real, RN-08).
const CACHE = 'ecovision-v1'
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(['/'])))
  self.skipWaiting()
})
self.addEventListener('fetch', (e) => {
  if (e.request.url.includes('/api/')) return
  e.respondWith(
    caches.match(e.request).then(hit => hit || fetch(e.request).then(res => {
      const copy = res.clone()
      caches.open(CACHE).then(c => c.put(e.request, copy))
      return res
    }).catch(() => caches.match('/')))
  )
})
