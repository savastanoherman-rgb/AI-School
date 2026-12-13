// AI מאפס – Service Worker ל־GitHub Pages (התקנה כאפליקציה ועבודה בלי רשת).
// מאפשר עבודה בסיסית בלי רשת, התקנה כאפליקציה, ופתיחת האתר בלחיצה על התראה.
// התראות בשעה קבועה כשהאתר סגור דורשות שרת Push, ולכן הקובץ הזה לא מבטיח אותן.
const CACHE = 'ai-mefes-v5.3';

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(['./', './index.html', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png'])).catch(() => {}));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// רשת קודם, ומטמון כגיבוי. רק בקשות GET מאותו מקור.
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  e.respondWith(
    fetch(e.request)
      .then(res => {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy));
        return res;
      })
      .catch(() => caches.match(e.request).then(r => r || caches.match('./index.html')))
  );
});

self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(
    clients.matchAll({ type: 'window', includeUncontrolled: true }).then(wins => {
      for (const w of wins) if ('focus' in w) return w.focus();
      return clients.openWindow('./');
    })
  );
});
