// 自动生成：tools/build.py
const CACHE = "tokyo-5c940c1b16";
const FILES = ["./", "index.html", "packing.html", "spots/nearby.html", "style.css", "js/main.js", "favicon.svg", "manifest.webmanifest", "img/t1-pickup-guide.jpg", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/apple-touch-icon.png", "spots/arrival.html", "spots/asakusa.html", "spots/caretta.html", "spots/chinatown.html", "spots/cruise.html", "spots/departure.html", "spots/disney.html", "spots/eastgarden.html", "spots/ginza.html", "spots/harajuku.html", "spots/hotel.html", "spots/kinokuniya.html", "spots/kiyosumi.html", "spots/meijijingu.html", "spots/minatomirai.html", "spots/nihonbashi.html", "spots/odaiba.html", "spots/rikugien.html", "spots/roppongi.html", "spots/sanriocafe.html", "spots/shinkansen.html", "spots/skytree.html", "spots/tokyostation.html", "spots/uenozoo.html", "spots/yamashita.html"];
self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  // 先上网取最新；没信号时用缓存
  e.respondWith(
    fetch(req).then((res) => {
      const copy = res.clone();
      caches.open(CACHE).then((c) => c.put(req, copy));
      return res;
    }).catch(() => caches.match(req, { ignoreSearch: true }).then((r) => r || caches.match("index.html")))
  );
});
