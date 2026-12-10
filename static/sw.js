// BCC Shield — service worker for the installed phone app (/client?mode=phone).
// Static files: network-first with a cache fallback, so the app opens offline but still gets updates online.
// The API and the WebSocket are always from the network (never cached) — the demo must show live state.
const CACHE = "bcc-shield-v1";
const SHELL = [
  "/client?mode=phone",
  "/static/css/fonts.css", "/static/css/app.css", "/static/css/tailwind.css", "/static/css/bcc.css",
  "/static/js/common.js", "/static/js/client.js", "/static/js/demo.js", "/static/js/sand.js",
  "/static/brand/logo.svg", "/static/brand/icon-192.png", "/static/favicon.svg",
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET") return;                       // POST / etc. — straight to the network
  if (url.pathname.startsWith("/api/") || url.pathname === "/ws") return;  // live data is never served from cache
  e.respondWith(
    fetch(e.request).then((res) => {
      if (res.ok && url.origin === location.origin) {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copy));
      }
      return res;
    }).catch(() => caches.match(e.request).then((r) => r || caches.match("/client?mode=phone")))
  );
});
