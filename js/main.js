// 首页：按东京时间高亮“今天”，显示出发倒计时；详情页：复制地址
(function () {
  function tokyoToday() {
    var s = new Date().toLocaleDateString("en-CA", { timeZone: "Asia/Tokyo" });
    return s; // YYYY-MM-DD
  }

  var today = tokyoToday();
  var days = document.querySelectorAll(".day[data-date]");
  days.forEach(function (d) {
    var date = d.getAttribute("data-date");
    if (date === today) {
      d.classList.add("today");
      if (!location.hash) d.scrollIntoView({ behavior: "smooth", block: "start" });
    } else if (date < today && today <= "2026-12-10") {
      d.classList.add("past");
    }
  });

  var cd = document.getElementById("countdown");
  if (cd) {
    var start = new Date("2026-12-02T00:00:00+09:00");
    var diff = Math.ceil((start - new Date()) / 86400000);
    if (diff > 0) cd.textContent = "距离出发还有 " + diff + " 天";
    else if (today <= "2026-12-10") cd.textContent = "旅途中 · 玩得开心！";
  }

  document.querySelectorAll(".copy[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var text = b.getAttribute("data-copy");
      var done = function () { b.textContent = "已复制"; setTimeout(function () { b.textContent = "复制"; }, 1500); };
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
    });
  });
})();

// PWA：注册 Service Worker（离线可用）+ 安装按钮
(function () {
  var me = document.currentScript || document.querySelector("script[data-root]");
  var root = (me && me.getAttribute("data-root")) || "";
  if ("serviceWorker" in navigator && location.protocol !== "file:") {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register(root + "sw.js", { scope: root || "./" }).catch(function () {});
    });
  }

  var box = document.getElementById("install");
  if (!box) return;
  var standalone = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone;
  if (standalone) return;

  var btn = document.getElementById("installBtn");
  var deferred = null;
  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault();
    deferred = e;
    box.hidden = false;
    btn.hidden = false;
  });
  btn.addEventListener("click", function () {
    if (!deferred) return;
    deferred.prompt();
    deferred.userChoice.finally(function () { deferred = null; box.hidden = true; });
  });
  window.addEventListener("appinstalled", function () { box.hidden = true; });

  var ua = navigator.userAgent;
  var isIOS = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  if (isIOS) {
    box.hidden = false;
    document.getElementById("iosHint").hidden = false;
  }
})();

// 字体大小调整（16–26px），记住选择
(function () {
  var sizes = [16, 17, 19, 21, 23, 26];
  function current() {
    var v = parseFloat(getComputedStyle(document.documentElement).fontSize) || 19;
    var best = 0;
    sizes.forEach(function (s, i) { if (Math.abs(s - v) < Math.abs(sizes[best] - v)) best = i; });
    return best;
  }
  document.querySelectorAll(".fontctl button").forEach(function (b) {
    b.addEventListener("click", function () {
      var i = Math.min(sizes.length - 1, Math.max(0, current() + parseInt(b.getAttribute("data-fs"), 10)));
      document.documentElement.style.fontSize = sizes[i] + "px";
      try { localStorage.setItem("fs", sizes[i]); } catch (e) {}
    });
  });
})();

// 公寓资料：输入密码后在本机解密（PBKDF2 + AES-GCM），可记住在这部手机
(function () {
  var encEl = document.getElementById("apt-enc");
  var boxes = document.querySelectorAll(".aptbox");
  if (!encEl || !boxes.length || !window.crypto || !crypto.subtle) return;
  var enc = JSON.parse(encEl.textContent);
  function b64(s) { return Uint8Array.from(atob(s), function (c) { return c.charCodeAt(0); }); }
  function esc(t) { var d = document.createElement("div"); d.textContent = t; return d.innerHTML; }

  function decrypt(pw) {
    return crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveKey"])
      .then(function (base) {
        return crypto.subtle.deriveKey({ name: "PBKDF2", salt: b64(enc.salt), iterations: enc.iter, hash: "SHA-256" },
          base, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
      })
      .then(function (key) { return crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(enc.iv) }, key, b64(enc.ct)); })
      .then(function (buf) { return JSON.parse(new TextDecoder().decode(buf)); });
  }

  function show(info) {
    var q = encodeURIComponent(info.map);
    var full = info.address + " " + info.name;
    boxes.forEach(function (box) {
      box.innerHTML =
        '<p><b>' + esc(info.name) + '</b></p>' +
        '<p class="addr">日文地址：' + esc(full) + ' <button class="copy" type="button">复制</button></p>' +
        '<div class="map"><iframe src="https://maps.google.com/maps?q=' + q + '&hl=zh-CN&z=16&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="地图：公寓"></iframe></div>' +
        '<p class="maplinks"><a href="https://www.google.com/maps/search/?api=1&query=' + q + '" target="_blank" rel="noopener">在 Google 地图打开</a> · ' +
        '<a href="https://www.google.com/maps/dir/?api=1&destination=' + q + '&travelmode=transit" target="_blank" rel="noopener">导航到这里</a> · ' +
        '<a href="#" class="aptlock">锁上</a></p>';
      var btn = box.querySelector(".copy");
      btn.addEventListener("click", function () {
        if (navigator.clipboard) navigator.clipboard.writeText(full).then(function () {
          btn.textContent = "已复制"; setTimeout(function () { btn.textContent = "复制"; }, 1500);
        }, function () {});
      });
      box.querySelector(".aptlock").addEventListener("click", function (e) {
        e.preventDefault();
        try { localStorage.removeItem("aptpw"); } catch (err) {}
        location.reload();
      });
    });
  }

  boxes.forEach(function (box) {
    var form = box.querySelector(".aptform");
    var err = box.querySelector(".apterr");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var pw = form.querySelector("input").value.trim();
      var b = form.querySelector("button");
      b.disabled = true; b.textContent = "解密中…";
      decrypt(pw).then(function (info) {
        try { localStorage.setItem("aptpw", pw); } catch (x) {}
        show(info);
      }, function () {
        err.hidden = false; b.disabled = false; b.textContent = "查看";
      });
    });
  });

  var saved = null;
  try { saved = localStorage.getItem("aptpw"); } catch (e) {}
  if (saved) decrypt(saved).then(show, function () { try { localStorage.removeItem("aptpw"); } catch (e) {} });
})();

// 出发前清单：勾选只存在本机
(function () {
  var boxes = document.querySelectorAll(".checklist input[type=checkbox]");
  if (!boxes.length) return;
  var KEY = "packing";
  var state = {};
  try { state = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { state = {}; }
  var counter = document.getElementById("packcount");
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} }
  function count() {
    var done = 0;
    boxes.forEach(function (b) { if (b.checked) done++; });
    if (counter) counter.textContent = "已备好 " + done + " / " + boxes.length + " 项。";
  }
  boxes.forEach(function (b) {
    var id = b.getAttribute("data-id");
    b.checked = !!state[id];
    b.closest("li").classList.toggle("done", b.checked);
    b.addEventListener("change", function () {
      if (b.checked) state[id] = 1; else delete state[id];
      b.closest("li").classList.toggle("done", b.checked);
      save(); count();
    });
  });
  count();
  var reset = document.getElementById("packreset");
  if (reset) reset.addEventListener("click", function () {
    state = {}; save();
    boxes.forEach(function (b) { b.checked = false; b.closest("li").classList.remove("done"); });
    count();
  });
})();
