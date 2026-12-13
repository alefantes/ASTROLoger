// frontend/public/sw.js
const CACHE_NAME = 'astrologer-tile-cache-v2';

// Кэшируем ресурсы OpenFreeMap basemap: style, vector tiles, sprites and fonts.
const BASEMAP_URL_PATTERN = /^https:\/\/tiles\.openfreemap\.org\//;

function canCacheResponse(request, response) {
  return (
    request.method === 'GET' &&
    !request.headers.has('range') &&
    response &&
    response.status === 200 &&
    response.type !== 'opaque'
  );
}

self.addEventListener('install', (event) => {
  console.log('[SW] installed');
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  console.log('[SW] activated');
  event.waitUntil(
    caches.keys().then((cacheNames) => Promise.all(
      cacheNames
        .filter((cacheName) => cacheName.startsWith('astrologer-tile-cache-') && cacheName !== CACHE_NAME)
        .map((cacheName) => caches.delete(cacheName))
    )).then(() => clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const url = event.request.url;
  // Кэшируем только внешний basemap, слой Bortle не трогаем.
  if (event.request.method === 'GET' && BASEMAP_URL_PATTERN.test(url)) {
    event.respondWith(
      caches.open(CACHE_NAME).then(async (cache) => {
        const cachedResponse = await cache.match(event.request);
        if (cachedResponse) {
          return cachedResponse;
        }
        try {
          const response = await fetch(event.request);
          if (canCacheResponse(event.request, response)) {
            try {
              await cache.put(event.request, response.clone());
            } catch (cacheError) {
              console.warn('[SW] failed to cache basemap resource:', url, cacheError);
            }
          }
          return response;
        } catch (e) {
          // Если нет интернета и тайла нет в кэше — возвращаем пустое изображение или ошибку
          return new Response('Tile not found', { status: 404 });
        }
      })
    );
  }
});
