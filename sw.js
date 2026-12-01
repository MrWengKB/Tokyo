// 自动生成：tools/build.py
const CACHE = "tokyo-fbdc452d4b";
const FILES = ["./", "index.html", "packing.html", "style.css", "js/main.js", "favicon.svg", "manifest.webmanifest", "img/klook-meet-n2.jpg", "img/t1-pickup-guide.jpg", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/apple-touch-icon.png", "spots/ameyoko.html", "spots/arrival.html", "spots/asakusa.html", "spots/caretta.html", "spots/cruise.html", "spots/departure.html", "spots/disney.html", "spots/eastgarden.html", "spots/ginza.html", "spots/harajuku.html", "spots/hotel.html", "spots/kahaku.html", "spots/kiyosumi.html", "spots/meijijingu.html", "spots/nihonbashi.html", "spots/odaiba.html", "spots/puroland.html", "spots/roppongi.html", "spots/shinjuku.html", "spots/skytree.html", "spots/tokyostation.html", "spots/uenozoo.html"];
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
