// 首页：按东京时间高亮“今天”，显示出发倒计时；详情页：复制地址
(function () {
  function tokyoToday() {
    var s = new Date().toLocaleDateString("en-CA", { timeZone: "Asia/Tokyo" });
    return s; // YYYY-MM-DD
  }

  function tokyoNow() {
    // "YYYY-MM-DD HH:MM"（东京时间）
    return new Date().toLocaleString("sv-SE", { timeZone: "Asia/Tokyo", hour12: false }).slice(0, 16);
  }

  var today = tokyoToday();
  var days = document.querySelectorAll(".day[data-date]");
  var scrolled = false;
  // 东京时间每天 23:59 起，当天（及更早）的卡片从主页隐藏；详情页不受影响
  function refreshDays() {
    var now = tokyoNow();
    today = now.slice(0, 10);
    days.forEach(function (d) {
      var date = d.getAttribute("data-date");
      var over = date < today || (date === today && now.slice(11) >= "23:59");
      d.hidden = over;
      d.classList.toggle("today", date === today && !over);
      if (date === today && !over && !scrolled && !location.hash) {
        scrolled = true;
        d.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    });
  }
  // 定时到下一个东京 23:59（东京固定 UTC+9，没有夏令时）
  function scheduleNext() {
    var nowMs = Date.now();
    var t = new Date(nowMs + 9 * 3600000);           // 以 UTC 字段表示东京时间
    var next = Date.UTC(t.getUTCFullYear(), t.getUTCMonth(), t.getUTCDate(), 23, 59) - 9 * 3600000;
    if (next <= nowMs) next += 86400000;
    setTimeout(function () { refreshDays(); scheduleNext(); }, next - nowMs + 500);
  }
  refreshDays();
  scheduleNext();
  // 手机休眠时定时器可能延后，回到页面时再检查一次
  document.addEventListener("visibilitychange", function () { if (!document.hidden) refreshDays(); });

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

// 加密资料（公寓、专车）：输入密码后在本机解密（PBKDF2 + AES-GCM），可记住在这部手机
(function () {
  var blobs = {};
  document.querySelectorAll("script.enc[data-name]").forEach(function (el) {
    blobs[el.getAttribute("data-name")] = JSON.parse(el.textContent);
  });
  var boxes = document.querySelectorAll(".lockbox[data-name]");
  if (!boxes.length || !window.crypto || !crypto.subtle) return;
  function b64(s) { return Uint8Array.from(atob(s), function (c) { return c.charCodeAt(0); }); }
  function esc(t) { var d = document.createElement("div"); d.textContent = t == null ? "" : String(t); return d.innerHTML; }

  function decrypt(enc, pw) {
    return crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveKey"])
      .then(function (base) {
        return crypto.subtle.deriveKey({ name: "PBKDF2", salt: b64(enc.salt), iterations: enc.iter, hash: "SHA-256" },
          base, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
      })
      .then(function (key) { return crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(enc.iv) }, key, b64(enc.ct)); })
      .then(function (buf) { return JSON.parse(new TextDecoder().decode(buf)); });
  }

  var render = {
    apt: function (info) {
      var q = encodeURIComponent(info.map);
      var full = info.address + " " + info.name;
      return '<p><b>' + esc(info.name) + '</b></p>' +
        '<p class="addr">日文地址：' + esc(full) + ' <button class="copy" type="button" data-copy="' + esc(full) + '">复制</button></p>' +
        '<div class="map"><iframe src="https://maps.google.com/maps?q=' + q + '&hl=zh-CN&z=16&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="地图：公寓"></iframe></div>' +
        '<p class="maplinks"><a href="https://www.google.com/maps/search/?api=1&query=' + q + '" target="_blank" rel="noopener">在 Google 地图打开</a> · ' +
        '<a href="https://www.google.com/maps/dir/?api=1&destination=' + q + '&travelmode=transit" target="_blank" rel="noopener">导航到这里</a> · ' +
        '<a href="#" class="relock">锁上</a></p>';
    },
    car: function (info) {
      return '<dl class="cardl">' +
        '<dt>服务</dt><dd>' + esc(info.title) + '</dd>' +
        '<dt>预订编号</dt><dd>' + esc(info.booking) + ' <button class="copy" type="button" data-copy="' + esc(info.booking) + '">复制</button></dd>' +
        '<dt>司机</dt><dd>' + esc(info.driver) + '</dd>' +
        (info.tel ? '<dt>联络</dt><dd><a class="wa" href="https://wa.me/' + esc(String(info.tel).replace(/\D/g, '')) + '" target="_blank" rel="noopener">WhatsApp</a> ' + esc(info.phone) + ' <button class="copy" type="button" data-copy="' + esc(info.tel) + '">复制</button></dd>' : '') +
        '<dt>车牌</dt><dd>' + esc(info.plate) + '</dd>' +
        '<dt>车辆</dt><dd>' + esc(info.vehicle) + '</dd>' +
        (info.operator ? '<dt>营运公司</dt><dd>' + esc(info.operator) + '</dd>' : '') +
        (info.op_tel ? '<dt>公司电话</dt><dd>' + esc(info.op_phone) + ' <button class="copy" type="button" data-copy="' + esc(info.op_tel) + '">复制</button></dd>' : '') +
        (info.op_email ? '<dt>公司邮箱</dt><dd><a href="mailto:' + esc(info.op_email) + '">' + esc(info.op_email) + '</a></dd>' : '') +
        (info.wechat ? '<dt>微信</dt><dd>' + esc(info.wechat) + ' <button class="copy" type="button" data-copy="' + esc(info.wechat) + '">复制</button></dd>' : '') +
        '</dl>' +
        (info.photo ? '<img class="photo" src="' + info.photo + '" alt="专车照片">' : '') +
        '<p class="maplinks"><a href="#" class="relock">锁上</a></p>';
    }
  };

  function wire(box) {
    box.querySelectorAll(".copy[data-copy]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var t = btn.getAttribute("data-copy");
        if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () {
          btn.textContent = "已复制"; setTimeout(function () { btn.textContent = "复制"; }, 1500);
        }, function () {});
      });
    });
    box.querySelectorAll(".relock").forEach(function (a) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        try { localStorage.removeItem("aptpw"); } catch (err) {}
        location.reload();
      });
    });
  }

  function unlockAll(pw) {
    var names = Object.keys(blobs);
    return Promise.all(names.map(function (n) { return decrypt(blobs[n], pw); })).then(function (infos) {
      var data = {};
      names.forEach(function (n, i) { data[n] = infos[i]; });
      boxes.forEach(function (box) {
        var n = box.getAttribute("data-name");
        if (data[n] && render[n]) { box.innerHTML = render[n](data[n]); wire(box); }
      });
    });
  }

  boxes.forEach(function (box) {
    var form = box.querySelector(".unlockform");
    if (!form) return;
    var err = box.querySelector(".apterr");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var pw = form.querySelector("input").value.trim();
      var b = form.querySelector("button");
      b.disabled = true; b.textContent = "解密中…";
      unlockAll(pw).then(function () {
        try { localStorage.setItem("aptpw", pw); } catch (x) {}
      }, function () {
        err.hidden = false; b.disabled = false; b.textContent = "查看";
      });
    });
  });

  var saved = null;
  try { saved = localStorage.getItem("aptpw"); } catch (e) {}
  if (saved) unlockAll(saved).catch(function () { try { localStorage.removeItem("aptpw"); } catch (e) {} });
})();
