/* ============================================================
   小学校外国語アプリ 共通デザインキット — app-ui.js
   小学校3〜6年生向け外国語学習アプリ集(English App Portal)

   依存ゼロ・ビルド不要のプレーンJS(ES2018程度)。
   読み込むと window.AppUI が使えるようになります。

   使い方(各アプリの <head> 末尾 or <body> 内で):
     <script src="../shared/app-ui.js"></script>
     <script>
       AppUI.sfx.correct();
       AppUI.speak("Hello!");
       const img = AppUI.cardImg("cat.jpg", "🐱");
     </script>

   注意: このファイルは効果音・紙吹雪・読み上げ・カード画像・モーダル・
   保存・乱数ユーティリティを提供しますが、"自動再生"は一切しません。
   呼ばれたときだけ音・演出が発生する設計です(自動読み上げ禁止)。
   ============================================================ */
(function (global) {
  'use strict';

  /* ============================================================
     0. 読み上げの声をそろえる(共通ロジックを自動で内蔵)
     ------------------------------------------------------------
     声を指定しないと端末既定の聞き取りにくい声になることがあるため、
     speechSynthesis.speak をラップし、聞き取りやすい声を優先して選ぶ。
     ・すでに voice が指定された発話はそのまま通す
     ・synth.__appUIVoicePatched フラグで多重ラップを防止
     ・仮に他コードが同種のラップを重ねても "!u.voice" の判定により
       二重に声を割り当てることはなく安全
     ============================================================ */
  (function patchVoice() {
    if (!('speechSynthesis' in global)) return;
    var synth = global.speechSynthesis;
    if (synth.__appUIVoicePatched) return;

    var voices = [];
    function load() {
      try { voices = synth.getVoices() || []; } catch (e) { voices = []; }
    }
    load();
    try { synth.addEventListener('voiceschanged', load); } catch (e) {}

    function pickVoice(lang) {
      if (!voices.length) load();
      var base = String(lang || 'en-US').split('-')[0].toLowerCase();
      var cand = voices.filter(function (v) {
        return v.lang && v.lang.replace('_', '-').toLowerCase().indexOf(base) === 0;
      });
      if (!cand.length) return null;
      function byName(re) {
        for (var i = 0; i < cand.length; i++) { if (re.test(cand[i].name)) return cand[i]; }
        return null;
      }
      if (base === 'en') {
        return byName(/Google US English/i)
          || byName(/Google UK English Female/i)
          || byName(/Samantha/i)
          || byName(/Ava|Allison|Kate/i)
          || cand.filter(function (v) { return v.lang.replace('_', '-') === 'en-US'; })[0]
          || cand[0];
      }
      return byName(/Google/i) || cand[0];
    }

    var orig = synth.speak.bind(synth);
    synth.speak = function (u) {
      try { if (u && !u.voice) { var v = pickVoice(u.lang); if (v) u.voice = v; } } catch (e) {}
      return orig(u);
    };
    synth.__appUIVoicePatched = true;
    global.__appUIPickVoice = pickVoice; // 内部利用/デバッグ用
  })();

  function speak(text, opts) {
    opts = opts || {};
    try {
      if (!('speechSynthesis' in global) || !text) return;
      var u = new SpeechSynthesisUtterance(String(text));
      u.lang = opts.lang || 'en-US';
      u.rate = (typeof opts.rate === 'number') ? opts.rate : 0.85;
      if (typeof opts.pitch === 'number') u.pitch = opts.pitch;
      global.speechSynthesis.cancel();
      global.speechSynthesis.speak(u);
    } catch (e) {}
  }
  function speakSlow(text, opts) {
    opts = opts || {};
    var merged = {};
    for (var k in opts) merged[k] = opts[k];
    merged.rate = (typeof opts.rate === 'number') ? opts.rate : 0.6;
    speak(text, merged);
  }
  /* 何行かを つづけて 読ませる。speak は 直前の 発話を 止めてしまうので、
     お手本の 対話や 道あんないを まとめて 聞かせるときは この関数を つかう。
     端末の 読み上げキューに 順に 積むだけなので、onend に たよらず 確実に 最後まで 鳴る。 */
  function speakQueue(lines, opts) {
    opts = opts || {};
    try {
      if (!('speechSynthesis' in global) || !lines || !lines.length) return;
      var synth = global.speechSynthesis;
      synth.cancel();
      for (var i = 0; i < lines.length; i++) {
        var t = String(lines[i] == null ? '' : lines[i]).trim();
        if (!t) continue;
        var u = new SpeechSynthesisUtterance(t);
        u.lang = opts.lang || 'en-US';
        u.rate = (typeof opts.rate === 'number') ? opts.rate : 0.85;
        if (typeof opts.pitch === 'number') u.pitch = opts.pitch;
        synth.speak(u);
      }
    } catch (e) {}
  }

  /* ============================================================
     1. 効果音(WebAudio 合成 / 音声ファイル不要)
     ============================================================ */
  var _actx = null;
  function actx() {
    if (_actx) return _actx;
    try { _actx = new (global.AudioContext || global.webkitAudioContext)(); }
    catch (e) { _actx = null; }
    return _actx;
  }
  function unlockAudio() {
    var c = actx();
    if (c && c.state === 'suspended') { c.resume().catch(function () {}); }
  }
  ['pointerdown', 'touchstart', 'keydown'].forEach(function (evt) {
    try { document.addEventListener(evt, unlockAudio, { passive: true }); } catch (e) {}
  });

  function tone(c, o) {
    if (!c) return;
    o = o || {};
    var t0 = c.currentTime + (o.start || 0);
    var dur = o.dur || 0.15;
    var attack = (o.attack != null) ? o.attack : 0.006;
    var release = (o.release != null) ? o.release : 0.06;
    var osc = c.createOscillator();
    var gain = c.createGain();
    osc.type = o.type || 'sine';
    osc.frequency.setValueAtTime(o.freq || 440, t0);
    if (o.glide) { osc.frequency.exponentialRampToValueAtTime(o.glide, t0 + dur); }
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.exponentialRampToValueAtTime(Math.max(o.peak || 0.2, 0.001), t0 + attack);
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur + release);
    osc.connect(gain).connect(c.destination);
    osc.start(t0);
    osc.stop(t0 + dur + release + 0.03);
  }

  var _noiseBuf = null;
  function noiseBuffer(c) {
    if (_noiseBuf) return _noiseBuf;
    var len = Math.floor(c.sampleRate * 0.3);
    var buf = c.createBuffer(1, len, c.sampleRate);
    var data = buf.getChannelData(0);
    for (var i = 0; i < len; i++) { data[i] = (Math.random() * 2 - 1) * (1 - i / len); }
    _noiseBuf = buf;
    return buf;
  }
  function noiseHit(c, t0, dur, peak, freq) {
    var src = c.createBufferSource();
    src.buffer = noiseBuffer(c);
    var filt = c.createBiquadFilter();
    filt.type = 'bandpass';
    filt.frequency.value = freq || 1400;
    filt.Q.value = 0.9;
    var gain = c.createGain();
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.exponentialRampToValueAtTime(Math.max(peak, 0.001), t0 + 0.004);
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    src.connect(filt).connect(gain).connect(c.destination);
    src.start(t0);
    src.stop(t0 + dur + 0.02);
  }

  var sfx = {
    tap: function () {
      var c = actx(); if (!c) return; unlockAudio();
      tone(c, { freq: 820, dur: 0.05, type: 'sine', peak: 0.16, release: 0.03 });
    },
    pop: function () {
      var c = actx(); if (!c) return; unlockAudio();
      tone(c, { freq: 320, glide: 720, dur: 0.11, type: 'sine', peak: 0.22, release: 0.04 });
    },
    tick: function () {
      var c = actx(); if (!c) return; unlockAudio();
      tone(c, { freq: 1000, dur: 0.035, type: 'square', peak: 0.1, release: 0.02 });
    },
    correct: function () {
      // ピンポン(クイズ正解音): 上がる2音のチャイム
      var c = actx(); if (!c) return; unlockAudio();
      tone(c, { freq: 784, dur: 0.15, type: 'triangle', peak: 0.22, start: 0 });
      tone(c, { freq: 1046.5, dur: 0.26, type: 'triangle', peak: 0.24, start: 0.13 });
    },
    wrong: function () {
      // ブブー(控えめな不正解音): 低めのやわらかいブザー2発
      var c = actx(); if (!c) return; unlockAudio();
      var filt = c.createBiquadFilter();
      filt.type = 'lowpass'; filt.frequency.value = 900;
      var mkBuzz = function (start) {
        var t0 = c.currentTime + start;
        var osc = c.createOscillator();
        var gain = c.createGain();
        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(190, t0);
        osc.frequency.linearRampToValueAtTime(150, t0 + 0.16);
        gain.gain.setValueAtTime(0.0001, t0);
        gain.gain.exponentialRampToValueAtTime(0.14, t0 + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.18);
        osc.connect(filt).connect(gain).connect(c.destination);
        osc.start(t0); osc.stop(t0 + 0.2);
      };
      filt.connect(c.destination);
      mkBuzz(0);
      mkBuzz(0.19);
    },
    fanfare: function () {
      var c = actx(); if (!c) return; unlockAudio();
      var notes = [523.25, 659.25, 784.0, 1046.5]; // C5 E5 G5 C6
      notes.forEach(function (f, i) {
        tone(c, { freq: f, dur: 0.14, type: 'triangle', peak: 0.2, start: i * 0.11 });
      });
      tone(c, { freq: 1046.5, dur: 0.5, type: 'sine', peak: 0.22, start: notes.length * 0.11, release: 0.25 });
      tone(c, { freq: 1318.5, dur: 0.5, type: 'sine', peak: 0.16, start: notes.length * 0.11, release: 0.25 });
    },
    drumroll: function (durationMs) {
      var c = actx(); if (!c) return; unlockAudio();
      var dur = Math.max(200, durationMs || 1200);
      var step = 0.055;
      var t0 = c.currentTime;
      for (var t = 0; t < dur / 1000; t += step) {
        noiseHit(c, t0 + t, 0.09, 0.14, 1500);
      }
      tone(c, { freq: 1200, dur: 0.05, type: 'square', peak: 0.22, start: dur / 1000 });
      tone(c, { freq: 1800, dur: 0.35, type: 'triangle', peak: 0.2, start: dur / 1000 + 0.02, release: 0.3 });
    }
  };

  /* ============================================================
     2. 紙吹雪 / 星エフェクト
     ============================================================ */
  function confetti(opts) {
    opts = opts || {};
    var durationMs = opts.durationMs || 2200;
    var count = opts.count || 140;
    var canvas = document.createElement('canvas');
    canvas.className = 'app-confetti-canvas';
    canvas.style.position = 'fixed';
    canvas.style.left = '0';
    canvas.style.top = '0';
    canvas.style.width = '100vw';
    canvas.style.height = '100vh';
    canvas.style.pointerEvents = 'none';
    canvas.style.zIndex = '9999';
    document.body.appendChild(canvas);
    var dpr = global.devicePixelRatio || 1;
    function resize() {
      canvas.width = Math.floor(global.innerWidth * dpr);
      canvas.height = Math.floor(global.innerHeight * dpr);
    }
    resize();
    global.addEventListener('resize', resize);
    var ctx2d = canvas.getContext('2d');
    var colors = ['#00cec9', '#ff7675', '#74b9ff', '#fdcb6e', '#a29bfe', '#55efc4', '#ffa502', '#2ed573', '#ff4757', '#2e86de'];
    var pieces = [];
    for (var i = 0; i < count; i++) {
      pieces.push({
        x: Math.random() * global.innerWidth,
        y: -20 - Math.random() * global.innerHeight * 0.6,
        w: 6 + Math.random() * 6,
        h: 8 + Math.random() * 10,
        color: colors[(Math.random() * colors.length) | 0],
        rot: Math.random() * Math.PI * 2,
        vRot: (Math.random() - 0.5) * 0.26,
        vy: 2 + Math.random() * 3,
        vx: (Math.random() - 0.5) * 2,
        shape: Math.random() < 0.5 ? 'rect' : 'circle'
      });
    }
    var start = null;
    var raf = null;
    function frame(now) {
      if (start === null) start = now;
      var elapsed = now - start;
      ctx2d.clearRect(0, 0, canvas.width, canvas.height);
      ctx2d.save();
      ctx2d.scale(dpr, dpr);
      for (var j = 0; j < pieces.length; j++) {
        var p = pieces[j];
        p.x += p.vx; p.y += p.vy; p.rot += p.vRot;
        ctx2d.save();
        ctx2d.translate(p.x, p.y);
        ctx2d.rotate(p.rot);
        ctx2d.fillStyle = p.color;
        if (p.shape === 'rect') { ctx2d.fillRect(-p.w / 2, -p.h / 2, p.w, p.h); }
        else { ctx2d.beginPath(); ctx2d.arc(0, 0, p.w / 2, 0, Math.PI * 2); ctx2d.fill(); }
        ctx2d.restore();
      }
      ctx2d.restore();
      if (elapsed < durationMs) { raf = global.requestAnimationFrame(frame); }
      else { cleanup(); }
    }
    function cleanup() {
      if (raf) global.cancelAnimationFrame(raf);
      global.removeEventListener('resize', resize);
      if (canvas.parentNode) canvas.parentNode.removeChild(canvas);
    }
    raf = global.requestAnimationFrame(frame);
    return { stop: cleanup };
  }

  function stars(x, y, opts) {
    opts = opts || {};
    var n = opts.count || 8;
    try {
      for (var i = 0; i < n; i++) {
        (function (i) {
          var el = document.createElement('span');
          el.textContent = Math.random() < 0.5 ? '⭐' : '✨';
          el.style.position = 'fixed';
          el.style.left = x + 'px';
          el.style.top = y + 'px';
          el.style.fontSize = (14 + Math.random() * 14) + 'px';
          el.style.pointerEvents = 'none';
          el.style.zIndex = '9999';
          el.style.transform = 'translate(-50%,-50%)';
          document.body.appendChild(el);
          var angle = (Math.PI * 2 * i / n) + Math.random() * 0.6;
          var dist = 40 + Math.random() * 50;
          var dx = Math.cos(angle) * dist, dy = Math.sin(angle) * dist;
          var rot = (Math.random() * 180 - 90) | 0;
          if (el.animate) {
            var anim = el.animate([
              { transform: 'translate(-50%,-50%) translate(0,0) scale(0.4) rotate(0deg)', opacity: 1 },
              { transform: 'translate(-50%,-50%) translate(' + dx + 'px,' + dy + 'px) scale(1.1) rotate(' + rot + 'deg)', opacity: 0 }
            ], { duration: 650 + Math.random() * 250, easing: 'cubic-bezier(.22,.61,.36,1)' });
            anim.onfinish = function () { if (el.parentNode) el.parentNode.removeChild(el); };
          } else {
            setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 700);
          }
        })(i);
      }
    } catch (e) {}
  }

  /* ============================================================
     3. 絵カード画像(Picture Dictionary 画像 + 絵文字フォールバック)
     ============================================================ */
  var IMG_BASE = 'https://edupower07.github.io/PictureDictionary/images/';
  function cardImg(imgFileName, emojiFallback) {
    if (!imgFileName) {
      var s0 = document.createElement('span');
      s0.className = 'app-card-emoji';
      s0.textContent = emojiFallback || '❓';
      return s0;
    }
    var img = document.createElement('img');
    img.src = IMG_BASE + encodeURIComponent(imgFileName);
    img.alt = imgFileName;
    img.loading = 'lazy';
    img.onerror = function () {
      var span = document.createElement('span');
      span.className = 'app-card-emoji';
      span.textContent = emojiFallback || '❓';
      try {
        if (img.parentNode) img.parentNode.replaceChild(span, img);
      } catch (e) {}
    };
    return img;
  }

  /* 絵カードから「絵の部分だけ」を切り出して表示する。
     Picture Dictionary の絵カードは全枚数 1040x720 で、
     上から 544px(=75.6%)より下は 4本罫線+英単語のラベル帯になっている。
     罫線の1本目が縁に見えないよう、少し内側の 536px で切る。
     器に盛る・ピザにのせる など「食べ物そのもの」として置きたい場面では、
     文字が入ったカードが入り込むと不自然なので、こちらを使う。
     単語を読ませたい場面では従来どおり cardImg() を使う。 */
  var ART_W = 1040, ART_H = 536;
  function cardArt(imgFileName, emojiFallback) {
    var box = document.createElement('span');
    box.className = 'app-card-art';
    if (!imgFileName) {
      box.appendChild(cardImg(null, emojiFallback));
      return box;
    }
    var img = document.createElement('img');
    img.src = IMG_BASE + encodeURIComponent(imgFileName);
    img.alt = imgFileName;
    img.loading = 'lazy';
    img.onerror = function () {
      var span = document.createElement('span');
      span.className = 'app-card-emoji';
      span.textContent = emojiFallback || '❓';
      box.innerHTML = '';
      box.appendChild(span);
    };
    box.appendChild(img);
    return box;
  }

  /* ============================================================
     4. モーダル: 使い方 / 正解・クリア演出
     ============================================================ */
  var _helpModal = null;
  function ensureHelpModal() {
    if (_helpModal) return _helpModal;
    var modal = document.createElement('div');
    modal.className = 'app-help-modal';
    modal.innerHTML =
      '<div class="app-help-panel" role="dialog" aria-modal="true" aria-label="つかいかた">' +
      '<button type="button" class="app-help-close" aria-label="閉じる">&times;</button>' +
      '<div class="app-help-title"><span aria-hidden="true">📖</span><span class="app-help-title-text">つかいかた</span></div>' +
      '<div class="app-help-body"></div>' +
      '</div>';
    document.body.appendChild(modal);
    modal.addEventListener('click', function (e) { if (e.target === modal) hideHelp(); });
    modal.querySelector('.app-help-close').addEventListener('click', hideHelp);
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && modal.classList.contains('show')) hideHelp();
    });
    _helpModal = modal;
    return modal;
  }
  function showHelp(htmlString, opts) {
    opts = opts || {};
    var modal = ensureHelpModal();
    modal.querySelector('.app-help-title-text').textContent = opts.title || 'つかいかた';
    modal.querySelector('.app-help-title > span[aria-hidden]').textContent = opts.icon || '📖';
    modal.querySelector('.app-help-body').innerHTML = htmlString || '';
    modal.classList.add('show');
  }
  function hideHelp() {
    if (_helpModal) _helpModal.classList.remove('show');
  }

  var _overlay = null;
  var _celebrateTimer = null;
  function ensureOverlay() {
    if (_overlay) return _overlay;
    var overlay = document.createElement('div');
    overlay.className = 'app-overlay';
    overlay.innerHTML =
      '<div class="app-overlay-card">' +
      '<div class="app-overlay-icon">🎉</div>' +
      '<div class="app-overlay-title"></div>' +
      '<div class="app-overlay-sub"></div>' +
      '</div>';
    document.body.appendChild(overlay);
    overlay.addEventListener('click', function (e) {
      if (e.target === overlay) hideCelebrate();
    });
    _overlay = overlay;
    return overlay;
  }
  function celebrate(opts) {
    opts = opts || {};
    var overlay = ensureOverlay();
    var card = overlay.querySelector('.app-overlay-card');
    overlay.querySelector('.app-overlay-icon').textContent = opts.icon || '🎉';
    overlay.querySelector('.app-overlay-title').textContent = opts.title || 'よくできました!';
    var subEl = overlay.querySelector('.app-overlay-sub');
    if (opts.sub) { subEl.textContent = opts.sub; subEl.style.display = ''; }
    else { subEl.textContent = ''; subEl.style.display = 'none'; }
    overlay.classList.add('show');
    card.classList.remove('app-anim-pop');
    void card.offsetWidth; // reflow でアニメーションを再スタート
    card.classList.add('app-anim-pop');
    if (opts.sfx !== false) { try { sfx.fanfare(); } catch (e) {} }
    if (opts.confetti !== false) { try { confetti({ durationMs: opts.confettiMs || 2200 }); } catch (e) {} }
    clearTimeout(_celebrateTimer);
    var autoHide = (typeof opts.autoHideMs === 'number') ? opts.autoHideMs : 2800;
    if (autoHide > 0) { _celebrateTimer = setTimeout(hideCelebrate, autoHide); }
    return { close: hideCelebrate };
  }
  function hideCelebrate() {
    if (_overlay) _overlay.classList.remove('show');
    clearTimeout(_celebrateTimer);
  }

  /* ============================================================
     5. 保存(localStorage ラッパー)
     ============================================================ */
  function store(key) {
    return {
      get: function (def) {
        try {
          var raw = global.localStorage.getItem(key);
          if (raw === null || raw === undefined) return def;
          return JSON.parse(raw);
        } catch (e) { return def; }
      },
      set: function (v) {
        try { global.localStorage.setItem(key, JSON.stringify(v)); return true; }
        catch (e) { return false; }
      },
      remove: function () {
        try { global.localStorage.removeItem(key); return true; }
        catch (e) { return false; }
      }
    };
  }

  /* ============================================================
     6. 乱数ユーティリティ / カウントダウン
     ============================================================ */
  function shuffle(arr) {
    var a = Array.prototype.slice.call(arr || []);
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function pick(arr) {
    if (!arr || !arr.length) return undefined;
    return arr[Math.floor(Math.random() * arr.length)];
  }
  function countdown(el, sec, onEnd, opts) {
    opts = opts || {};
    var remaining = Math.max(0, sec | 0);
    var format = opts.format || function (n) { return String(n); };
    if (el) el.textContent = format(remaining);
    if (remaining <= 0) {
      if (typeof onEnd === 'function') { try { onEnd(); } catch (e) {} }
      return { stop: function () {} };
    }
    var id = setInterval(function () {
      remaining--;
      if (el) el.textContent = format(remaining);
      if (remaining > 0 && opts.sound !== false) { try { sfx.tick(); } catch (e) {} }
      if (remaining <= 0) {
        clearInterval(id);
        if (typeof onEnd === 'function') { try { onEnd(); } catch (e) {} }
      }
    }, 1000);
    return { stop: function () { clearInterval(id); } };
  }

  /* ============================================================
     7. 共通の 小さな 道具(ヘッダへの 差しこみ・要素さがし)
     ============================================================ */
  function $el(x) {
    if (!x) return null;
    if (typeof x === 'string') return document.querySelector(x);
    return x;
  }
  function mk(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  /* ヘッダの ボタン置き場を さがす。
     .app-header-actions があれば そこ。無ければ「ポータルへ」リンクの 親。
     それも 無ければ header そのもの。 */
  function headerSlot() {
    var h = document.querySelector('.app-header') || document.querySelector('header');
    if (!h) return { box: null, before: null };
    var portal = h.querySelector('a[href$="index.html"]');
    var box = h.querySelector('.app-header-actions') || (portal && portal.parentElement) || h;
    return { box: box, before: (portal && portal.parentElement === box) ? portal : null };
  }
  /* ヘッダに ボタンを 入れる(「ポータルへ」の 左どなり)。入れられたら true */
  function addHeaderButton(btn) {
    var s = headerSlot();
    if (!s.box) return false;
    if (s.before) s.box.insertBefore(btn, s.before); else s.box.appendChild(btn);
    return true;
  }
  /* 名前を ローマ字に そろえる: 英字以外を 消して 先頭だけ 大文字 */
  function romanName(s) {
    var n = String(s || '').replace(/[^a-zA-Z]/g, '');
    return n ? n.charAt(0).toUpperCase() + n.slice(1).toLowerCase() : '';
  }
  function onReady(fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  /* ============================================================
     8. 🔊 ボタン / 行ごとの 🔊 つき 英文リスト
     ------------------------------------------------------------
     発話は かならず speak / speakQueue を とおる。
     ボタンを おしたときだけ 鳴る(data-say の 印つき)。
     ============================================================ */
  function sayTextOf(what) {
    var v = (typeof what === 'function') ? what() : what;
    return v;
  }
  function sayNow(what, opts) {
    var v = sayTextOf(what);
    if (v == null || v === '') return;
    if (Array.isArray(v)) speakQueue(v, opts); else speak(v, opts);
  }
  /* 読み上げの オプション(rate / lang)を 押した 瞬間に きめる。
     lang は 'fr-FR' などの 文字列 か、それを かえす 関数(省略で 英語) */
  function sayOpts(opts) {
    var o = {}, n = 0;
    if (opts.rate != null) { o.rate = opts.rate; n++; }
    var lang = (typeof opts.lang === 'function') ? opts.lang() : opts.lang;
    if (lang) { o.lang = String(lang); n++; }
    return n ? o : undefined;
  }
  /* AppUI.sayButton(text, opts) → <button>
     text: 文字列 / 文字列の配列(つづけて読む) / それを かえす関数
     opts: { label:'🔊', className:'app-say-btn', aria:'きく 🔊', rate, lang:'en-US', sfx:'tap' } */
  function sayButton(text, opts) {
    opts = opts || {};
    var b = mk('button', opts.className || 'app-say-btn', opts.label || '🔊');
    b.type = 'button';
    b.setAttribute('data-say', '');
    var aria = opts.aria || 'きく 🔊';
    if (aria.indexOf('🔊') < 0) aria += ' 🔊';
    b.setAttribute('aria-label', aria);
    b.addEventListener('click', function () {
      if (opts.sfx !== false) { try { sfx[opts.sfx || 'tap'](); } catch (e) {} }
      sayNow(text, sayOpts(opts));
    });
    return b;
  }
  /* AppUI.sayLines(container, lines, opts) → 行要素の配列
     lines: 文字列 か { text, say } の配列(say は 読ませたい 文がちがうとき)
     opts: { lineClass:'app-say-line', btnClass:'app-say-btn', textClass:'app-say-text',
             buttonAfter:false, append:false, aria:'この文を きく 🔊', rate } */
  function sayLines(container, lines, opts) {
    opts = opts || {};
    var box = $el(container);
    if (!box) return [];
    if (!opts.append) box.innerHTML = '';
    var out = [];
    (lines || []).forEach(function (ln) {
      var text = (ln && typeof ln === 'object') ? ln.text : ln;
      var said = (ln && typeof ln === 'object' && ln.say) ? ln.say : text;
      var row = mk('div', opts.lineClass || 'app-say-line');
      var btn = sayButton(said, {
        className: opts.btnClass || 'app-say-btn',
        aria: opts.aria || 'この文を きく 🔊',
        rate: opts.rate,
        lang: (ln && typeof ln === 'object' && ln.lang) ? ln.lang : opts.lang
      });
      var tx = mk('span', opts.textClass || 'app-say-text', text);
      if (opts.buttonAfter) { row.appendChild(tx); row.appendChild(btn); }
      else { row.appendChild(btn); row.appendChild(tx); }
      box.appendChild(row);
      out.push(row);
    });
    return out;
  }

  /* ============================================================
     9. のぞき見(👀 を おすと 4秒だけ 見えて また かくれる)
     ------------------------------------------------------------
     1台を 2人で のぞきこむ 情報差の 活動 用。
       AppUI.peek({
         button: '#btn-peek',            // 👀 ボタン
         render: function(open){ ... },  // 見せる/かくす を 自分で かく(どちらか)
         target: '#quiz-target',         // または この要素に .app-peek-masked を つけはずし
         maskClass: 'masked',            // target に つけはずしする クラスを アプリの ものに する とき
         ms: 4000,                       // 0 なら 自動では とじない(おすたびに 見る/かくす の 切りかえ)
         idleLabel: '👀 見る', openLabel: '👀 見ています…',
         toggle: false,                  // true なら 見えている間に もう一度 おすと すぐ かくす(ms:0 なら 既定で true)
         enabled: function(){ return !!secret; },
         onOpen, onClose
       }) → { open(), close(), isOpen(), button }
     ============================================================ */
  function peek(opts) {
    opts = opts || {};
    var btn = $el(opts.button);
    var target = $el(opts.target);
    var ms = (typeof opts.ms === 'number') ? opts.ms : 4000;
    /* ms:0(または Infinity)= 自動では とじない 切りかえ。もう一度 おすと かくれる */
    var auto = ms > 0 && isFinite(ms);
    var toggle = (opts.toggle != null) ? !!opts.toggle : !auto;
    var idle = opts.idleLabel || '👀 見る';
    var openLb = opts.openLabel || (toggle ? '🙈 かくす' : '👀 見ています…');
    var timer = null, isOpen = false;
    function setLabel(t) { if (btn) btn.textContent = t; }
    var maskClass = opts.maskClass || 'app-peek-masked';
    function paint(open) {
      if (target) {
        if (!opts.maskClass) target.classList.add('app-peek-target');
        target.classList.toggle(maskClass, !open);
      }
      if (typeof opts.render === 'function') opts.render(open);
    }
    function close() {
      clearTimeout(timer); timer = null;
      var was = isOpen;
      isOpen = false;
      setLabel(idle);
      if (btn) btn.setAttribute('aria-pressed', 'false');
      paint(false);
      if (was && typeof opts.onClose === 'function') opts.onClose();
    }
    function open() {
      if (typeof opts.enabled === 'function' && !opts.enabled()) return false;
      clearTimeout(timer);
      isOpen = true;
      setLabel(openLb);
      if (btn) btn.setAttribute('aria-pressed', 'true');
      paint(true);
      if (auto) timer = setTimeout(close, ms);
      if (typeof opts.onOpen === 'function') opts.onOpen();
      return true;
    }
    if (btn) {
      btn.addEventListener('click', function () {
        if (typeof opts.enabled === 'function' && !opts.enabled()) return;
        if (opts.sfx !== false) { try { sfx[opts.sfx || 'tap'](); } catch (e) {} }
        if (isOpen && toggle) close(); else open();
      });
    }
    if (opts.initial !== 'none') close();
    return {
      open: open,
      close: close,
      isOpen: function () { return isOpen; },
      button: btn,
      ms: ms
    };
  }

  /* ============================================================
     10. 使い方 ボタンを 1回の 呼び出しで そなえる
     ------------------------------------------------------------
       AppUI.setupHelp(html, {
         title: 'このアプリの使い方',   // モーダルの 見出し
         icon: '❓',                    // 見出しの 前の 絵文字
         button: '#btn-help',          // すでに ある ボタンを つかうとき(無ければ つくって ヘッダへ)
         label: '❓ 使い方'             // つくる ボタンの 文字
       }) → { open(), button }
     html は 文字列 か、文字列を かえす 関数。
     旧式の #app-help-overlay(ah-box)の 中身を そのまま わたせる
     (.ah-tip / h3 / h4 / ol も キット側で 同じ 見た目に する)。
     ============================================================ */
  function setupHelp(html, opts) {
    opts = opts || {};
    var title = opts.title || 'つかいかた';
    function open() {
      showHelp(typeof html === 'function' ? html() : html, { title: title, icon: opts.icon });
    }
    var btn = $el(opts.button);
    if (!btn) {
      btn = mk('button', 'app-nav-btn app-help-nav', opts.label || '❓ 使い方');
      btn.type = 'button';
      btn.id = opts.id || 'btn-app-help';
      if (!addHeaderButton(btn)) {
        btn.classList.add('app-help-float');
        (document.body || document.documentElement).appendChild(btn);
      }
    }
    btn.addEventListener('click', function () {
      if (opts.sfx !== false) { try { sfx.tap(); } catch (e) {} }
      open();
    });
    return { open: open, button: btn };
  }

  /* ============================================================
     11. インタビューの 名前らん(名前 + He / She)
     ------------------------------------------------------------
       var who = AppUI.interview('#iv-name', { placeholder:'Kenta', onChange: ivUpdate });
       who.name()  → 'Kenta'(英字だけ・先頭大文字)
       who.hs()    → 'He' / 'She'     who.his() → 'His' / 'Her'
       who.reset() → 名前を 空に(He/She は のこす)
     置き場の 要素に .iv-name.app-iv-name を つけ、中に input と
     .hs ボタン2つを つくる(既存アプリの CSS が そのまま きく)。
     ============================================================ */
  function interview(container, opts) {
    opts = opts || {};
    var box = $el(container);
    if (!box) return null;
    box.classList.add('iv-name', 'app-iv-name');
    box.innerHTML = '';
    var input = mk('input');
    input.type = 'text';
    input.id = opts.inputId || 'iv-who';
    input.placeholder = opts.placeholder || 'Kenta';
    input.maxLength = opts.maxLength || 12;
    input.autocomplete = 'off';
    input.setAttribute('aria-label', opts.aria || '相手の名前をローマ字で入力');
    box.appendChild(input);
    var hs = opts.initial || 'He';
    var btns = ['He', 'She'].map(function (h) {
      var b = mk('button', 'hs app-iv-hs' + (h === hs ? ' on' : ''), h);
      b.type = 'button';
      b.setAttribute('data-h', h);
      b.addEventListener('click', function () {
        try { sfx.tap(); } catch (e) {}
        hs = h;
        btns.forEach(function (x) { x.classList.toggle('on', x === b); });
        if (typeof opts.onChange === 'function') opts.onChange();
      });
      box.appendChild(b);
      return b;
    });
    input.addEventListener('input', function () {
      if (typeof opts.onChange === 'function') opts.onChange();
    });
    return {
      el: box,
      input: input,
      name: function () { return romanName(input.value); },
      hs: function () { return hs; },
      his: function () { return hs === 'She' ? 'Her' : 'His'; },
      reset: function () {
        input.value = '';
        if (typeof opts.onChange === 'function') opts.onChange();
      }
    };
  }

  /* ============================================================
     12. ろくおん(じぶんの声 → さいせい → お手本と 聞きくらべ)
     ------------------------------------------------------------
       var rec = AppUI.recorder('#rec-box', {
         model: function(){ return cardLines(); },  // 🔊 お手本(文字列 / 配列 / 関数)
         lang: 'en-US',                              // お手本の 言語(文字列 / 関数。省略で 英語)
         maxSec: 30
       });
     ・ろくおんは この端末の メモリの中(Blob)だけ。どこへも 送らない。
       ページを とじると きえる。
     ・マイクが ない / ゆるされない / MediaRecorder が ない 端末では
       何も いわずに かくれる(エラーも 出さない)。
     ============================================================ */
  var _recWidgets = [];
  var _micBlocked = false;
  function recSupported() {
    try {
      return !!(global.MediaRecorder && navigator.mediaDevices &&
        navigator.mediaDevices.getUserMedia && global.isSecureContext !== false);
    } catch (e) { return false; }
  }
  function hideAllRecorders() {
    _micBlocked = true;
    _recWidgets.forEach(function (w) { w.hide(); });
  }
  (function checkMicPermission() {
    try {
      if (navigator.permissions && navigator.permissions.query) {
        navigator.permissions.query({ name: 'microphone' }).then(function (st) {
          if (st && st.state === 'denied') hideAllRecorders();
        }).catch(function () {});
      }
    } catch (e) {}
  })();
  function recorder(container, opts) {
    opts = opts || {};
    var box = $el(container);
    if (!box) return null;
    var lb = opts.labels || {};
    var L = {
      rec: lb.rec || '🎙 ろくおん',
      stop: lb.stop || '■ とめる',
      play: lb.play || '▶ じぶんの声',
      model: lb.model || '🔊 お手本'
    };
    var maxMs = Math.max(1, opts.maxSec || 30) * 1000;
    var wrap = mk('div', 'app-rec' + (opts.className ? ' ' + opts.className : ''));
    var bRec = mk('button', 'app-big-btn sm pink app-rec-btn', L.rec);
    var bPlay = mk('button', 'app-big-btn sm green app-rec-play', L.play);
    bRec.type = bPlay.type = 'button';
    bPlay.disabled = true;
    wrap.appendChild(bRec);
    wrap.appendChild(bPlay);
    var bModel = null;
    if (opts.model != null) {
      bModel = sayButton(opts.model, { className: 'app-big-btn sm blue app-rec-model', label: L.model, aria: 'お手本を きく 🔊',
        rate: opts.rate, lang: opts.lang });
      wrap.appendChild(bModel);
    }
    box.appendChild(wrap);

    var mr = null, stream = null, chunks = [], blob = null, stopTimer = null, audio = null, url = null;
    var state = 'idle';
    function setState(s) {
      state = s;
      wrap.setAttribute('data-state', s);
      bRec.textContent = (s === 'recording') ? L.stop : L.rec;
      bRec.classList.toggle('app-rec-on', s === 'recording');
      bPlay.disabled = !blob || s === 'recording';
      if (typeof opts.onState === 'function') { try { opts.onState(s); } catch (e) {} }
    }
    function hide() {
      wrap.classList.add('app-hidden');
      wrap.hidden = true;
    }
    function releaseStream() {
      if (stream) { try { stream.getTracks().forEach(function (t) { t.stop(); }); } catch (e) {} }
      stream = null;
    }
    function stopAudio() {
      if (audio) { try { audio.pause(); } catch (e) {} }
      audio = null;
    }
    function start() {
      if (state === 'recording' || _micBlocked || !recSupported()) return Promise.resolve(false);
      try { global.speechSynthesis && global.speechSynthesis.cancel(); } catch (e) {}
      stopAudio();
      setState('asking');
      return navigator.mediaDevices.getUserMedia({ audio: true }).then(function (s) {
        stream = s;
        var mt = '';
        try {
          if (MediaRecorder.isTypeSupported('audio/webm')) mt = 'audio/webm';
          else if (MediaRecorder.isTypeSupported('audio/mp4')) mt = 'audio/mp4';
        } catch (e) {}
        mr = new MediaRecorder(s, mt ? { mimeType: mt } : undefined);
        chunks = [];
        mr.ondataavailable = function (e) { if (e.data && e.data.size > 0) chunks.push(e.data); };
        mr.onstop = function () {
          clearTimeout(stopTimer);
          releaseStream();
          if (chunks.length) blob = new Blob(chunks, { type: mt || (chunks[0] && chunks[0].type) || 'audio/webm' });
          chunks = [];
          mr = null;
          if (url) { try { URL.revokeObjectURL(url); } catch (e) {} url = null; }
          setState('idle');
          try { sfx.pop(); } catch (e) {}
          if (typeof opts.onRecorded === 'function') { try { opts.onRecorded(blob); } catch (e) {} }
        };
        mr.start();
        stopTimer = setTimeout(stop, maxMs);
        setState('recording');
        return true;
      }).catch(function () {
        // マイクが ゆるされない・つながっていない → だまって かくれる
        releaseStream();
        mr = null;
        setState('idle');
        hideAllRecorders();
        return false;
      });
    }
    function stop() {
      clearTimeout(stopTimer);
      if (mr && mr.state === 'recording') { try { mr.stop(); } catch (e) {} }
    }
    function play() {
      if (!blob) return false;
      try { global.speechSynthesis && global.speechSynthesis.cancel(); } catch (e) {}
      stopAudio();
      if (!url) url = URL.createObjectURL(blob);
      audio = new Audio(url);
      setState('playing');
      audio.onended = audio.onerror = function () { audio = null; setState('idle'); };
      var p = audio.play();
      if (p && p.catch) p.catch(function () { setState('idle'); });
      return true;
    }
    function clear() {
      stop(); stopAudio();
      if (url) { try { URL.revokeObjectURL(url); } catch (e) {} url = null; }
      blob = null;
      setState('idle');
    }
    bRec.addEventListener('click', function () {
      if (state === 'recording') stop(); else start();
    });
    bPlay.addEventListener('click', function () { try { sfx.tap(); } catch (e) {} play(); });

    var api = {
      el: wrap,
      start: start, stop: stop, play: play, clear: clear, hide: hide,
      has: function () { return !!blob; },
      blob: function () { return blob; },
      state: function () { return state; }
    };
    if (!recSupported() || _micBlocked) hide();
    _recWidgets.push(api);
    setState('idle');
    return api;
  }

  /* ============================================================
     13. 白ぬき(絵カードの 白い紙だけを すきとおらせる)
     ------------------------------------------------------------
     .cutout(乗算)は 祖先の transform などで こわれるが、こちらは
     <img> 自身に SVG フィルタを かけるので どこに おいても こわれない。
     暗い 背景の上でも 絵の色が しずまない。
       var a = AppUI.cardArt('cap.jpg', '🧢'); a.classList.add('keyed');
       または AppUI.whiteOut(a)
     フィルタ本体(#app-white-out)は キットが 自動で 1つだけ 入れる。
     ============================================================ */
  var WHITE_OUT_ID = 'app-white-out';
  function ensureWhiteOut() {
    if (document.getElementById(WHITE_OUT_ID)) return;
    var host = document.body || document.documentElement;
    if (!host) return;
    var NS = 'http://www.w3.org/2000/svg';
    var svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
    svg.setAttribute('width', '0');
    svg.setAttribute('height', '0');
    svg.setAttribute('class', 'app-svg-defs');
    svg.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
    /* アルファ = 1 - 明るさ に してから、きゅうな カーブで 0/1 に よせる。
       白(明るさ1) → 消える / 色の ところ → そのままの色で のこる。 */
    svg.innerHTML =
      '<filter id="' + WHITE_OUT_ID + '" color-interpolation-filters="sRGB">' +
      '<feColorMatrix type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  -0.2126 -0.7152 -0.0722 0 1"/>' +
      '<feComponentTransfer><feFuncA type="linear" slope="7" intercept="-0.28"/></feComponentTransfer>' +
      '</filter>';
    host.appendChild(svg);
  }
  function whiteOut(el) {
    ensureWhiteOut();
    var e = $el(el);
    if (e && e.classList) e.classList.add('keyed');
    return 'url(#' + WHITE_OUT_ID + ')';
  }
  onReady(ensureWhiteOut);

  /* ============================================================
     14. 電子黒板モード(文字・カードを 大きく)
     ------------------------------------------------------------
       AppUI.boardMode()                 // ヘッダに「🖥 大きく」ボタンを 入れる
       AppUI.boardMode({ button:false }) // ボタンなし(状態の 読みこみだけ)
     on / off は localStorage('appui:board')に のこり、ほかの アプリにも 引きつがれる
     (boardMode() を よんだ アプリだけに きく)。
     <html data-board="on"> に なり、CSS 変数 --app-board-zoom の 倍率で
     main と .app-board-zoom を 大きく する(はば 700px 未満では 大きく しない)。
     ============================================================ */
  var BOARD_KEY = 'appui:board';
  var _board = null;
  var _boardFns = [];
  function boardMode(opts) {
    opts = opts || {};
    if (typeof opts.onChange === 'function') _boardFns.push(opts.onChange);
    if (_board) return _board;
    var st = store(BOARD_KEY);
    var on = !!st.get(false);
    var btn = null;
    function apply() {
      if (on) document.documentElement.setAttribute('data-board', 'on');
      else document.documentElement.removeAttribute('data-board');
      if (btn) {
        btn.setAttribute('aria-pressed', on ? 'true' : 'false');
        btn.textContent = on ? (opts.offLabel || '🖥 もとの大きさ') : (opts.label || '🖥 大きく');
      }
    }
    /* 切りかえを 知らせる。data-board が かわった あと(= zoom が きいた あと)に よぶので、
       中で getBoundingClientRect で 測りなおして よい。 */
    function notify() {
      _boardFns.slice().forEach(function (fn) { try { fn(on); } catch (e) {} });
      try { global.dispatchEvent(new CustomEvent('appui:board', { detail: { on: on } })); } catch (e) {}
    }
    function set(v) {
      var was = on;
      on = !!v;
      st.set(on);
      apply();
      if (was !== on) notify();
      return on;
    }
    if (opts.button !== false) {
      btn = $el(opts.button);
      if (!btn) {
        btn = mk('button', 'app-nav-btn app-nav-ghost app-board-btn');
        btn.type = 'button';
        if (!addHeaderButton(btn)) btn = null;
      }
      if (btn) btn.addEventListener('click', function () { try { sfx.tap(); } catch (e) {} set(!on); });
    }
    apply();
    _board = {
      on: function () { return on; },
      set: set,
      toggle: function () { return set(!on); },
      /* あとから 知らせを うける 関数を 足す。かえり値の 関数で とりけし */
      onChange: function (fn) {
        if (typeof fn !== 'function') return function () {};
        _boardFns.push(fn);
        return function () { var i = _boardFns.indexOf(fn); if (i >= 0) _boardFns.splice(i, 1); };
      },
      button: btn
    };
    return _board;
  }

  /* ---- zoom の 補正(黒板モードで px を 測って レイアウトする アプリ用) ----
     CSS zoom の 下では getBoundingClientRect() は 拡大「後」の 大きさ(画面の 上の px)を かえすが、
     style.left / width / transform に 書く px は 拡大「前」の CSS px。
     そのまま 書くと zoom ばい ずれるので、zoomOf で わってから 書く。
       AppUI.zoomOf(el)        → その 要素に かかっている 倍率(黒板モードの main の 中なら 1.3、ふだんは 1)
       AppUI.rectIn(el, box)   → el の 位置・大きさを box の 中の CSS px で(box の 枠線の 内がわが 0,0)
                                  box を 省くと 大きさだけ CSS px に もどした 値(left/top は 画面基準 ÷ 倍率) */
  function zoomOf(el) {
    el = $el(el);
    if (!el || el.nodeType !== 1) return 1;
    var z = 1;
    if (typeof el.currentCSSZoom === 'number' && el.currentCSSZoom > 0) z = el.currentCSSZoom;
    else {
      for (var e = el; e && e.nodeType === 1; e = e.parentElement) {
        var v = parseFloat(getComputedStyle(e).zoom);
        if (v > 0) z *= v;
      }
    }
    return Math.round(z * 10000) / 10000;   // 1.2999999 → 1.3(float の 誤差を まるめる)
  }
  function rectIn(el, box) {
    el = $el(el); box = $el(box);
    if (!el) return null;
    var r = el.getBoundingClientRect();
    var z, ox = 0, oy = 0;
    if (box) {
      var b = box.getBoundingClientRect();
      z = zoomOf(box);
      ox = b.left / z + (box.clientLeft || 0);
      oy = b.top / z + (box.clientTop || 0);
    } else {
      z = zoomOf(el);
    }
    var left = r.left / z - ox, top = r.top / z - oy, w = r.width / z, h = r.height / z;
    return { left: left, top: top, width: w, height: h, right: left + w, bottom: top + h, x: left, y: top, zoom: z };
  }

  /* ============================================================
     15. URL に のせる 圧縮(LZW + base64url)
     ------------------------------------------------------------
     先生用せっていを #cfg=… に 入れるための 小さな 圧縮。
     外部ライブラリなし・同期で うごく。
       AppUI.codec.encode(obj) → 'z…' または 'j…'(みじかい ほう)
       AppUI.codec.decode(str) → obj(こわれていたら null)
     ============================================================ */
  function utf8Bytes(s) {
    if (global.TextEncoder) return Array.prototype.slice.call(new TextEncoder().encode(s));
    var e = unescape(encodeURIComponent(s)), a = [];
    for (var i = 0; i < e.length; i++) a.push(e.charCodeAt(i));
    return a;
  }
  function utf8String(bytes) {
    if (global.TextDecoder) return new TextDecoder('utf-8', { fatal: true }).decode(new Uint8Array(bytes));
    var s = '';
    for (var i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
    return decodeURIComponent(escape(s));
  }
  function b64urlFromBytes(bytes) {
    var s = '';
    for (var i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
    return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function bytesFromB64url(str) {
    var s = String(str).replace(/-/g, '+').replace(/_/g, '/');
    while (s.length % 4) s += '=';
    var bin = atob(s), out = [];
    for (var i = 0; i < bin.length; i++) out.push(bin.charCodeAt(i));
    return out;
  }
  function bitLen(n) { var b = 0; while (n > 0) { b++; n >>>= 1; } return b; }
  var LZW_MAX = 65536;
  /* k ばんめの 符号の ビット数 = その時点の 辞書の 最大番号を あらわせる 長さ */
  function lzwWidth(k) { return bitLen(Math.min(255 + k, LZW_MAX - 1)); }
  function lzwCompress(bytes) {
    var out = [], acc = 0, nacc = 0, k = 0;
    function emit(code) {
      var w = lzwWidth(k++);
      for (var i = w - 1; i >= 0; i--) {
        acc = (acc << 1) | ((code >>> i) & 1);
        if (++nacc === 8) { out.push(acc); acc = 0; nacc = 0; }
      }
    }
    // 先頭に 元の長さ(可変長整数)
    var n = bytes.length, head = [];
    do { var b7 = n & 127; n = Math.floor(n / 128); head.push(n ? b7 | 128 : b7); } while (n);
    if (!bytes.length) return head;
    var dict = new Map(), next = 256, w = String.fromCharCode(bytes[0]);
    for (var i = 1; i < bytes.length; i++) {
      var c = String.fromCharCode(bytes[i]);
      var wc = w + c;
      if (dict.has(wc)) { w = wc; continue; }
      emit(w.length === 1 ? w.charCodeAt(0) : dict.get(w));
      if (next < LZW_MAX) dict.set(wc, next++);
      w = c;
    }
    emit(w.length === 1 ? w.charCodeAt(0) : dict.get(w));
    if (nacc) out.push(acc << (8 - nacc));
    return head.concat(out);
  }
  function lzwDecompress(data) {
    var p = 0, len = 0, mul = 1, b;
    do {
      if (p >= data.length) throw new Error('short');
      b = data[p++]; len += (b & 127) * mul; mul *= 128;
    } while (b & 128);
    if (len > 200000) throw new Error('too long');
    var bitPos = p * 8, total = data.length * 8;
    function read(w) {
      if (bitPos + w > total) throw new Error('eof');
      var v = 0;
      for (var i = 0; i < w; i++, bitPos++) v = (v << 1) | ((data[bitPos >>> 3] >>> (7 - (bitPos & 7))) & 1);
      return v;
    }
    var dict = [], out = [], prev = null, k = 0;
    for (var i = 0; i < 256; i++) dict.push(String.fromCharCode(i));
    var outLen = 0;
    while (outLen < len) {
      var code = read(lzwWidth(k++)), entry;
      if (code < dict.length) entry = dict[code];
      else if (code === dict.length && prev !== null) entry = prev + prev.charAt(0);
      else throw new Error('bad code');
      out.push(entry);
      outLen += entry.length;
      if (prev !== null && dict.length < LZW_MAX) dict.push(prev + entry.charAt(0));
      prev = entry;
    }
    var s = out.join('');
    if (s.length !== len) throw new Error('length');
    var bytes = [];
    for (var j = 0; j < s.length; j++) bytes.push(s.charCodeAt(j));
    return bytes;
  }
  var codec = {
    encode: function (obj) {
      var bytes = utf8Bytes(JSON.stringify(obj));
      var z = 'z' + b64urlFromBytes(lzwCompress(bytes));
      var j = 'j' + b64urlFromBytes(bytes);
      return z.length < j.length ? z : j;
    },
    decode: function (str) {
      try {
        str = String(str || '');
        if (str.length > 20000) return null;
        var kind = str.charAt(0), body = str.slice(1);
        var bytes = bytesFromB64url(body);
        if (kind === 'z') bytes = lzwDecompress(bytes);
        else if (kind !== 'j') return null;
        return JSON.parse(utf8String(bytes));
      } catch (e) { return null; }
    }
  };

  /* ============================================================
     16. QRコード(依存ゼロの 小さな 生成器)
     ------------------------------------------------------------
     バイトモード・誤り訂正 L / M・型番 1〜40。
     手順は QR の 規格(JIS X 0510)どおり:
       データ → 誤り訂正(リード・ソロモン) → 配置 → マスク(8種から 減点が 最小のもの)
       AppUI.qr(text, { ecl:'M' }) → { size, version, mask, get(x,y), svg(opts) }
       AppUI.qrSvg(text, { scale:4, margin:4 }) → '<svg …>'(長すぎれば null)
     ============================================================ */
  var qr = (function () {
    var ECW = { // 1ブロックあたりの 誤り訂正 語数
      L: [-1, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28, 28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30],
      M: [-1, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28]
    };
    var NB = { // ブロックの 数
      L: [-1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 4, 4, 6, 6, 6, 6, 7, 8, 8, 9, 9, 10, 12, 12, 12, 13, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 24, 25],
      M: [-1, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10, 10, 11, 13, 14, 16, 17, 17, 18, 20, 21, 23, 25, 26, 28, 29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49]
    };
    var FMT = { L: 1, M: 0 };
    function rawModules(v) {
      var r = (16 * v + 128) * v + 64;
      if (v >= 2) { var na = Math.floor(v / 7) + 2; r -= (25 * na - 10) * na - 55; if (v >= 7) r -= 36; }
      return r;
    }
    function dataCodewords(v, e) { return Math.floor(rawModules(v) / 8) - ECW[e][v] * NB[e][v]; }
    function gmul(x, y) {
      var z = 0;
      for (var i = 7; i >= 0; i--) { z = (z << 1) ^ ((z >>> 7) * 0x11D); z ^= ((y >>> i) & 1) * x; }
      return z & 255;
    }
    function rsDivisor(deg) {
      var r = [], i, j;
      for (i = 0; i < deg - 1; i++) r.push(0);
      r.push(1);
      var root = 1;
      for (i = 0; i < deg; i++) {
        for (j = 0; j < r.length; j++) { r[j] = gmul(r[j], root); if (j + 1 < r.length) r[j] ^= r[j + 1]; }
        root = gmul(root, 2);
      }
      return r;
    }
    function rsRemainder(data, div) {
      var r = div.map(function () { return 0; });
      data.forEach(function (b) {
        var f = b ^ r.shift(); r.push(0);
        for (var i = 0; i < div.length; i++) r[i] ^= gmul(div[i], f);
      });
      return r;
    }
    function make(text, o) {
      o = o || {};
      var ecl = (o.ecl === 'L') ? 'L' : 'M';
      var data = utf8Bytes(String(text));
      var ver = 0;
      for (var v = (o.minVersion || 1); v <= 40; v++) {
        var cc = v < 10 ? 8 : 16;
        if (data.length < (1 << cc) && 4 + cc + data.length * 8 <= dataCodewords(v, ecl) * 8) { ver = v; break; }
      }
      if (!ver) return null; // 長すぎる
      // ---- ビット列 ----
      var bits = [];
      function put(val, n) { for (var i = n - 1; i >= 0; i--) bits.push((val >>> i) & 1); }
      put(4, 4); put(data.length, ver < 10 ? 8 : 16);
      data.forEach(function (b) { put(b, 8); });
      var cap = dataCodewords(ver, ecl) * 8;
      put(0, Math.min(4, cap - bits.length));
      put(0, (8 - bits.length % 8) % 8);
      for (var pad = 0xEC; bits.length < cap; pad ^= 0xEC ^ 0x11) put(pad, 8);
      var dcw = [];
      for (var i = 0; i < bits.length; i += 8) {
        var byte = 0;
        for (var j = 0; j < 8; j++) byte = (byte << 1) | bits[i + j];
        dcw.push(byte);
      }
      // ---- 誤り訂正 と ならべかえ ----
      var nb = NB[ecl][ver], ecw = ECW[ecl][ver], raw = Math.floor(rawModules(ver) / 8);
      var nShort = nb - raw % nb, shortLen = Math.floor(raw / nb);
      var div = rsDivisor(ecw), blocks = [], k = 0;
      for (i = 0; i < nb; i++) {
        var dat = dcw.slice(k, k + shortLen - ecw + (i < nShort ? 0 : 1));
        k += dat.length;
        var ec = rsRemainder(dat, div);
        if (i < nShort) dat.push(0);
        blocks.push(dat.concat(ec));
      }
      var all = [];
      for (i = 0; i < blocks[0].length; i++) {
        for (j = 0; j < blocks.length; j++) {
          if (i !== shortLen - ecw || j >= nShort) all.push(blocks[j][i]);
        }
      }
      // ---- 配置 ----
      var size = ver * 4 + 17, m = [], fn = [];
      for (i = 0; i < size; i++) { m.push(new Array(size).fill(false)); fn.push(new Array(size).fill(false)); }
      function setF(x, y, d) { m[y][x] = d; fn[y][x] = true; }
      for (i = 0; i < size; i++) { setF(6, i, i % 2 === 0); setF(i, 6, i % 2 === 0); }
      [[3, 3], [size - 4, 3], [3, size - 4]].forEach(function (c) {
        for (var dy = -4; dy <= 4; dy++) for (var dx = -4; dx <= 4; dx++) {
          var d = Math.max(Math.abs(dx), Math.abs(dy)), xx = c[0] + dx, yy = c[1] + dy;
          if (xx >= 0 && xx < size && yy >= 0 && yy < size) setF(xx, yy, d !== 2 && d !== 4);
        }
      });
      var al = [];
      if (ver > 1) {
        var na = Math.floor(ver / 7) + 2;
        var step = Math.floor((ver * 8 + na * 3 + 5) / (na * 4 - 4)) * 2;
        for (var pos = size - 7; al.length < na - 1; pos -= step) al.unshift(pos);
        al.unshift(6);
      }
      for (i = 0; i < al.length; i++) for (j = 0; j < al.length; j++) {
        if ((i === 0 && j === 0) || (i === 0 && j === al.length - 1) || (i === al.length - 1 && j === 0)) continue;
        for (var ay = -2; ay <= 2; ay++) for (var ax = -2; ax <= 2; ax++) {
          setF(al[i] + ax, al[j] + ay, Math.max(Math.abs(ax), Math.abs(ay)) !== 1);
        }
      }
      function drawFormat(mask) {
        var d = FMT[ecl] << 3 | mask, rem = d;
        for (var t = 0; t < 10; t++) rem = (rem << 1) ^ ((rem >>> 9) * 0x537);
        var b = (d << 10 | rem) ^ 0x5412;
        function bit(n) { return ((b >>> n) & 1) !== 0; }
        for (t = 0; t <= 5; t++) setF(8, t, bit(t));
        setF(8, 7, bit(6)); setF(8, 8, bit(7)); setF(7, 8, bit(8));
        for (t = 9; t < 15; t++) setF(14 - t, 8, bit(t));
        for (t = 0; t < 8; t++) setF(size - 1 - t, 8, bit(t));
        for (t = 8; t < 15; t++) setF(8, size - 15 + t, bit(t));
        setF(8, size - 8, true);
      }
      drawFormat(0);
      if (ver >= 7) {
        var rem = ver;
        for (i = 0; i < 12; i++) rem = (rem << 1) ^ ((rem >>> 11) * 0x1F25);
        var vb = ver << 12 | rem;
        for (i = 0; i < 18; i++) {
          var bt = ((vb >>> i) & 1) !== 0, a = size - 11 + i % 3, bb = Math.floor(i / 3);
          setF(a, bb, bt); setF(bb, a, bt);
        }
      }
      var bi = 0;
      for (var right = size - 1; right >= 1; right -= 2) {
        if (right === 6) right = 5;
        for (var vert = 0; vert < size; vert++) for (j = 0; j < 2; j++) {
          var x = right - j, up = ((right + 1) & 2) === 0, y = up ? size - 1 - vert : vert;
          if (!fn[y][x] && bi < all.length * 8) {
            m[y][x] = ((all[bi >>> 3] >>> (7 - (bi & 7))) & 1) !== 0;
            bi++;
          }
        }
      }
      function applyMask(mk_) {
        for (var y = 0; y < size; y++) for (var x = 0; x < size; x++) {
          if (fn[y][x]) continue;
          var inv;
          switch (mk_) {
            case 0: inv = (x + y) % 2 === 0; break;
            case 1: inv = y % 2 === 0; break;
            case 2: inv = x % 3 === 0; break;
            case 3: inv = (x + y) % 3 === 0; break;
            case 4: inv = (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0; break;
            case 5: inv = x * y % 2 + x * y % 3 === 0; break;
            case 6: inv = (x * y % 2 + x * y % 3) % 2 === 0; break;
            default: inv = ((x + y) % 2 + x * y % 3) % 2 === 0;
          }
          if (inv) m[y][x] = !m[y][x];
        }
      }
      function penalty() {
        var res = 0, x, y;
        function addHist(len, h) { if (h[0] === 0) len += size; h.pop(); h.unshift(len); }
        function countPat(h) {
          var n = h[1], core = n > 0 && h[2] === n && h[3] === n * 3 && h[4] === n && h[5] === n;
          return (core && h[0] >= n * 4 && h[6] >= n ? 1 : 0) + (core && h[6] >= n * 4 && h[0] >= n ? 1 : 0);
        }
        function termCount(color, len, h) {
          if (color) { addHist(len, h); len = 0; }
          len += size; addHist(len, h);
          return countPat(h);
        }
        for (var pass = 0; pass < 2; pass++) {
          for (var a = 0; a < size; a++) {
            var color = false, run = 0, h = [0, 0, 0, 0, 0, 0, 0];
            for (var b = 0; b < size; b++) {
              var c = pass === 0 ? m[a][b] : m[b][a];
              if (c === color) { run++; if (run === 5) res += 3; else if (run > 5) res++; }
              else { addHist(run, h); if (!color) res += countPat(h) * 40; color = c; run = 1; }
            }
            res += termCount(color, run, h) * 40;
          }
        }
        for (y = 0; y < size - 1; y++) for (x = 0; x < size - 1; x++) {
          var cc = m[y][x];
          if (cc === m[y][x + 1] && cc === m[y + 1][x] && cc === m[y + 1][x + 1]) res += 3;
        }
        var dark = 0;
        for (y = 0; y < size; y++) for (x = 0; x < size; x++) if (m[y][x]) dark++;
        var total = size * size;
        res += (Math.ceil(Math.abs(dark * 20 - total * 10) / total) - 1) * 10;
        return res;
      }
      var mask = (typeof o.mask === 'number') ? o.mask : -1;
      if (mask < 0) {
        var best = Infinity;
        for (i = 0; i < 8; i++) {
          applyMask(i); drawFormat(i);
          var pn = penalty();
          if (pn < best) { best = pn; mask = i; }
          applyMask(i);
        }
      }
      applyMask(mask); drawFormat(mask);
      return {
        version: ver, size: size, mask: mask, ecl: ecl,
        get: function (x, y) { return x >= 0 && y >= 0 && x < size && y < size && m[y][x]; },
        rows: function () { return m.map(function (r) { return r.map(function (b) { return b ? 1 : 0; }); }); },
        svg: function (so) {
          so = so || {};
          var sc = so.scale || 4, mg = (so.margin != null) ? so.margin : 4, full = size + mg * 2, d = '';
          for (var yy = 0; yy < size; yy++) for (var xx = 0; xx < size; xx++) {
            if (m[yy][xx]) d += 'M' + (xx + mg) + ',' + (yy + mg) + 'h1v1h-1z';
          }
          return '<svg xmlns="http://www.w3.org/2000/svg" class="app-qr" viewBox="0 0 ' + full + ' ' + full +
            '" width="' + full * sc + '" height="' + full * sc + '" shape-rendering="crispEdges" role="img" aria-label="QRコード">' +
            '<rect width="100%" height="100%" fill="#fff"/><path fill="#000" d="' + d + '"/></svg>';
        }
      };
    }
    return make;
  })();
  function qrSvg(text, opts) {
    var q = qr(text, opts);
    return q ? q.svg(opts) : null;
  }

  /* ============================================================
     17. 先生用せってい(ことばの リストを 先生が かえて、URL / QR で くばる)
     ------------------------------------------------------------
       var CFG = AppUI.config({
         id: 'g6_u1_profile',              // アプリの 名前(ほかの アプリの URL を まちがって 読まない ため)
         title: '自己紹介プロフィールカード',
         lists: {
           likes: {
             label: 'すきなもの',            // パネルの 見出し
             items: [ { en:'soccer', img:'soccer.jpg', emoji:'⚽' }, … ],  // さいしょの ことば
             fields: { third:'3人称の形' },  // en / img / emoji の ほかに 先生に 入れてほしい 項目(任意)
             derive: function(it){ return { third: it.en + 's' }; },  // 足された ことばの おぎない(任意)
             // fields の 値は 見出しの 文字列 か { label, multiline:true, max:400, rows:4, keepEmpty:true, hidden:true }
             //   multiline … 複数行の らん(textarea)。max … 字数の 上限(既定 80、multiline は 400)
             //   keepEmpty … 先生が 空に した ときは 空の まま(derive で うめない)
             //   hidden    … パネルに 出さない(古い URL を 読む ためだけに のこす 項目)
             // migrate: function(it, isDefaultWord){ return it; }  // URL から 読んだ 語を 今の 形に よみかえる(任意)
             min: 2, max: 30
           }
         }
       });
       var LIKES = CFG.list('likes');      // URL の #cfg=… が あれば それ、無ければ さいしょの ことば
     ・URL の #cfg=… は AppUI.codec で 圧縮した JSON。こわれていたら だまって さいしょの ことばに もどる。
     ・せっていは URL の 中に だけ 入る(どこにも 送信しない)。
     ・ヘッダの 操作子の 列に「⚙️ 先生用」ボタンが できる(button:false で なし、button:'#id' で 指定、
       place:'footer' で フッタの すぐ下)。
     ============================================================ */
  var BASE_FIELDS = [
    { key: 'en', label: 'ことば(英語)' },
    { key: 'img', label: '絵カード名' },
    { key: 'emoji', label: '絵文字' }
  ];
  function readCfgHash() {
    var h = String(global.location && global.location.hash || '').replace(/^#/, '');
    var parts = h.split('&');
    for (var i = 0; i < parts.length; i++) {
      if (parts[i].indexOf('cfg=') === 0) {
        try { return decodeURIComponent(parts[i].slice(4)); } catch (e) { return parts[i].slice(4); }
      }
    }
    return null;
  }
  function config(opts) {
    opts = opts || {};
    var id = opts.id || String(global.location.pathname || '').split('/').pop().replace(/\.html?$/, '');
    var decl = opts.lists || {};
    var keys = Object.keys(decl);
    function fieldsOf(k) {
      var d = decl[k] || {};
      var f = (d.base || ['en', 'img', 'emoji']).map(function (key) {
        for (var i = 0; i < BASE_FIELDS.length; i++) if (BASE_FIELDS[i].key === key) return BASE_FIELDS[i];
        return { key: key, label: key };
      });
      if (d.fields) Object.keys(d.fields).forEach(function (key) {
        var v = d.fields[key];
        var o = (v && typeof v === 'object') ? v : { label: v };
        f.push({
          key: key, label: o.label || key,
          multiline: !!o.multiline,
          max: (o.max > 0) ? Math.floor(o.max) : (o.multiline ? 400 : 80),
          rows: o.rows || 3,
          keepEmpty: !!o.keepEmpty,
          hidden: !!o.hidden,
          placeholder: o.placeholder || ''
        });
      });
      return f;
    }
    function maxOf(fd) { return fd.max || 80; }
    /* keepEmpty の 項目が ある(= URL に e:1 の 印を つけて「空 = 空のまま」と 読ませる) */
    var hasKeepEmpty = keys.some(function (k) { return fieldsOf(k).some(function (fd) { return fd.keepEmpty; }); });
    function defaultsOf(k) { return (decl[k] && decl[k].items) || []; }
    function baseItem(k, en) {
      var defs = defaultsOf(k);
      for (var i = 0; i < defs.length; i++) if (defs[i].en === en) return defs[i];
      return null;
    }
    function copy(o) { var r = {}; for (var p in o) if (Object.prototype.hasOwnProperty.call(o, p)) r[p] = o[p]; return r; }

    /* URL の データ → { key: [ {en, img, …}, … ] }(おかしければ null) */
    function sanitize(raw) {
      if (!raw || typeof raw !== 'object' || raw.v !== 1 || raw.a !== id || !raw.l || typeof raw.l !== 'object') return null;
      var out = {}, n = 0;
      // e:1 の URL では keepEmpty の 項目の 空文字は「空のまま」(印の ない 古い URL では 今までどおり derive で うめる)
      var keepE = raw.e === 1;
      keys.forEach(function (k) {
        var arr = raw.l[k];
        if (!Array.isArray(arr)) return;
        var f = fieldsOf(k), d = decl[k], max = d.max || 40, min = d.min || 1, seen = {}, items = [];
        arr.slice(0, max).forEach(function (row) {
          if (!Array.isArray(row)) return;
          var en = (typeof row[0] === 'string') ? row[0].trim().slice(0, 80) : '';
          if (!en || seen[en]) return;
          seen[en] = 1;
          var base = baseItem(k, en), it = base ? copy(base) : {};
          var keep = {};
          f.forEach(function (fd, i) {
            var v = row[i];
            if (v === null || v === undefined) return;          // null = さいしょの まま
            v = (typeof v === 'string') ? v.replace(/\r\n?/g, '\n').trim() : String(v);
            it[fd.key] = v.slice(0, maxOf(fd));
            if (keepE && fd.keepEmpty && it[fd.key] === '') keep[fd.key] = 1;
          });
          it.en = en;
          if (!base && typeof d.derive === 'function') {
            try {
              var extra = d.derive(copy(it)) || {};
              for (var p in extra) if (it[p] === undefined || (it[p] === '' && !keep[p])) it[p] = extra[p];
            } catch (e) {}
          }
          // 古い 形の URL を 今の 項目に よみかえる(任意。例: smalltalk の せりふ1〜4 → 長い らん)
          if (typeof d.migrate === 'function') {
            try { var mg = d.migrate(copy(it), !!base); if (mg && typeof mg === 'object') { mg.en = en; it = mg; } } catch (e) {}
          }
          if (!it.img) it.img = null;
          if (!it.emoji) it.emoji = '❓';
          items.push(it);
        });
        if (items.length >= min) { out[k] = items; n++; }
      });
      return n ? out : null;
    }

    var hashStr = readCfgHash();
    var over = null, error = null;
    if (hashStr) {
      over = sanitize(codec.decode(hashStr));
      if (!over) error = 'せっていURLが よめなかったので、さいしょの ことばで ひらいています。';
    }

    function list(k) {
      var src = (over && over[k]) || defaultsOf(k);
      return src.map(copy);
    }
    /* { key:[items] } → #cfg 文字列(さいしょと 同じなら '') */
    function encodeLists(lists) {
      var l = {}, n = 0;
      keys.forEach(function (k) {
        var items = (lists[k] || []).filter(function (it) { return it && String(it.en || '').trim(); });
        var f = fieldsOf(k);
        var rows = items.map(function (it) {
          var en = String(it.en).trim(), base = baseItem(k, en);
          var row = f.map(function (fd, i) {
            if (i === 0) return en;
            var v = it[fd.key] == null ? '' : String(it[fd.key]).replace(/\r\n?/g, '\n').trim();
            if (base && String(base[fd.key] == null ? '' : base[fd.key]) === v) return null;
            if (fd.hidden && v === '') return null;
            return v;
          });
          while (row.length > 1 && row[row.length - 1] === null) row.pop();
          return row;
        });
        var defRows = defaultsOf(k).map(function (it) { return [it.en]; });
        if (JSON.stringify(rows) === JSON.stringify(defRows)) return; // かわっていない
        l[k] = rows; n++;
      });
      if (!n) return '';
      var o = { v: 1, a: id, l: l };
      if (hasKeepEmpty) o.e = 1;
      return codec.encode(o);
    }
    function urlFor(lists) {
      var base = String(global.location.href).split('#')[0];
      var enc = encodeLists(lists);
      return enc ? base + '#cfg=' + enc : base;
    }

    var api = {
      id: id,
      active: !!over,
      error: error,
      keys: keys.slice(),
      list: list,
      fields: fieldsOf,
      defaults: function (k) { return defaultsOf(k).map(copy); },
      encode: encodeLists,
      url: urlFor,
      open: function () { openPanel(); },
      button: null
    };

    /* ---------------- 先生用 パネル ---------------- */
    var modal = null;
    function openPanel() {
      if (!modal) modal = buildPanel();
      modal.classList.add('show');
    }
    function closePanel() { if (modal) modal.classList.remove('show'); }
    function buildPanel() {
      var work = {};
      keys.forEach(function (k) {
        work[k] = list(k).map(function (it) {
          var r = {};
          fieldsOf(k).forEach(function (fd) { r[fd.key] = it[fd.key] == null ? '' : String(it[fd.key]); });
          return r;
        });
      });
      var m = mk('div', 'app-cfg-modal');
      m.setAttribute('data-teacher', '');
      var panel = mk('div', 'app-cfg-panel');
      panel.setAttribute('role', 'dialog');
      panel.setAttribute('aria-modal', 'true');
      panel.setAttribute('aria-label', '先生用せってい');
      m.appendChild(panel);
      var close = mk('button', 'app-help-close app-cfg-close', '×');
      close.type = 'button';
      close.setAttribute('aria-label', '閉じる');
      close.addEventListener('click', closePanel);
      panel.appendChild(close);
      panel.appendChild(mk('div', 'app-cfg-title', '⚙️ 先生用せってい' + (opts.title ? ' — ' + opts.title : '')));
      var note = mk('p', 'app-cfg-note');
      note.innerHTML = 'ことばを ふやす・へらす・ならべかえる ことが できます。<br>' +
        '「絵カード名」は <a href="../cards.html" target="_blank" rel="noopener">絵カードライブラリ</a> の ファイル名(例: <code>cat.jpg</code>)。' +
        '空なら 絵文字で 出ます。<br>できたら「URLとQRをつくる」で 子どもの 端末に くばれます。' +
        'せっていは URL の 中に だけ 入り、どこにも 送信しません。';
      panel.appendChild(note);
      if (error) panel.appendChild(mk('p', 'app-cfg-warn', '⚠ ' + error));
      var lists = mk('div', 'app-cfg-lists');
      panel.appendChild(lists);

      function renderList(k) {
        var sec = lists.querySelector('[data-cfg-key="' + k + '"]');
        if (!sec) { sec = mk('section', 'app-cfg-sec'); sec.setAttribute('data-cfg-key', k); lists.appendChild(sec); }
        sec.innerHTML = '';
        var d = decl[k], all = fieldsOf(k), rows = work[k], min = d.min || 1, max = d.max || 40;
        var f = all.filter(function (fd) { return !fd.hidden; });
        // 絵カードも 絵文字も もたない リストでは ❓ の サムネイル欄を 出さない
        var hasThumb = d.thumb !== false && f.some(function (fd) { return fd.key === 'img' || fd.key === 'emoji'; });
        sec.classList.toggle('app-cfg-nothumb', !hasThumb);
        var h = mk('h4', 'app-cfg-h', (d.label || k) + ' ');
        h.appendChild(mk('span', 'app-cfg-count', rows.length + ' / ' + max));
        sec.appendChild(h);
        var head = mk('div', 'app-cfg-row app-cfg-head');
        head.appendChild(mk('span', 'app-cfg-mv', ''));
        f.forEach(function (fd) { head.appendChild(mk('span', 'app-cfg-lb' + (fd.multiline ? ' app-cfg-lb-long' : ''), fd.label)); });
        if (hasThumb) head.appendChild(mk('span', 'app-cfg-thumb', ''));
        head.appendChild(mk('span', 'app-cfg-del', ''));
        sec.appendChild(head);
        rows.forEach(function (r, i) {
          var row = mk('div', 'app-cfg-row');
          var mv = mk('span', 'app-cfg-mv');
          var up = mk('button', 'app-cfg-mini', '▲'), dn = mk('button', 'app-cfg-mini', '▼');
          up.type = dn.type = 'button';
          up.setAttribute('aria-label', 'うえへ'); dn.setAttribute('aria-label', 'したへ');
          up.disabled = i === 0; dn.disabled = i === rows.length - 1;
          up.addEventListener('click', function () { rows.splice(i - 1, 0, rows.splice(i, 1)[0]); renderList(k); });
          dn.addEventListener('click', function () { rows.splice(i + 1, 0, rows.splice(i, 1)[0]); renderList(k); });
          mv.appendChild(up); mv.appendChild(dn);
          row.appendChild(mv);
          var thumb = hasThumb ? mk('span', 'app-cfg-thumb') : null;
          function paintThumb() {
            if (!thumb) return;
            thumb.innerHTML = '';
            thumb.appendChild(cardImg(r.img || null, r.emoji || '❓'));
          }
          var inputs = {};
          if (!r._auto) r._auto = {};
          /* 先生が 足した 語: keepEmpty の 項目は derive の 案を らんに 入れて 見せる
             (空に すれば「空のまま」。自分で 書きかえた 項目は さわらない) */
          function suggest() {
            if (typeof d.derive !== 'function' || !String(r.en || '').trim() || baseItem(k, String(r.en).trim())) return;
            var ex = null;
            try { ex = d.derive({ en: String(r.en).trim() }) || {}; } catch (e) { return; }
            all.forEach(function (fd) {
              if (!fd.keepEmpty || ex[fd.key] == null) return;
              if (r[fd.key] !== '' && !r._auto[fd.key]) return;
              r[fd.key] = String(ex[fd.key]);
              r._auto[fd.key] = true;
              if (inputs[fd.key]) inputs[fd.key].value = r[fd.key];
            });
          }
          f.forEach(function (fd) {
            var inp;
            if (fd.multiline) {
              inp = mk('textarea', 'app-cfg-in app-cfg-long app-cfg-' + fd.key);
              inp.rows = fd.rows;
            } else {
              inp = mk('input', 'app-cfg-in app-cfg-' + fd.key);
              inp.type = 'text';
            }
            inp.value = r[fd.key] || '';
            inp.maxLength = maxOf(fd);
            if (fd.placeholder) inp.placeholder = fd.placeholder;
            inp.setAttribute('aria-label', fd.label);
            inputs[fd.key] = inp;
            inp.addEventListener('input', function () { r[fd.key] = inp.value; r._auto[fd.key] = false; });
            inp.addEventListener('change', function () {
              r[fd.key] = inp.value;
              if (fd.key === 'en') suggest();
              paintThumb();
            });
            row.appendChild(inp);
          });
          paintThumb();
          if (thumb) row.appendChild(thumb);
          var del = mk('button', 'app-cfg-mini app-cfg-del', '✕');
          del.type = 'button';
          del.setAttribute('aria-label', 'けす');
          del.disabled = rows.length <= min;
          del.addEventListener('click', function () { rows.splice(i, 1); renderList(k); });
          row.appendChild(del);
          sec.appendChild(row);
        });
        var add = mk('button', 'app-big-btn sm outline app-cfg-add', '+ ことばを ふやす');
        add.type = 'button';
        add.disabled = rows.length >= max;
        add.addEventListener('click', function () {
          var r = {};
          f.forEach(function (fd) { r[fd.key] = ''; });
          rows.push(r);
          renderList(k);
          var ins = sec.querySelectorAll('.app-cfg-row:last-of-type input');
          if (ins[0]) { try { ins[0].focus(); } catch (e) {} }
        });
        sec.appendChild(add);
      }
      keys.forEach(renderList);

      var out = mk('div', 'app-cfg-out app-hidden');
      var acts = mk('div', 'app-btn-row app-cfg-acts');
      function btn(label, cls, fn) {
        var b = mk('button', 'app-big-btn sm ' + cls, label);
        b.type = 'button';
        b.addEventListener('click', fn);
        acts.appendChild(b);
        return b;
      }
      btn('🔗 URLとQRをつくる', 'blue app-cfg-make', function () {
        var u = urlFor(work);
        out.innerHTML = '';
        out.classList.remove('app-hidden');
        var svg = qrSvg(u, { ecl: 'M', scale: 4 }) || qrSvg(u, { ecl: 'L', scale: 4 });
        var qbox = mk('div', 'app-cfg-qr');
        if (svg) qbox.innerHTML = svg;
        else qbox.textContent = 'URL が ながすぎて QR に できません。ことばを へらしてね。';
        out.appendChild(qbox);
        var ta = mk('textarea', 'app-cfg-url');
        ta.readOnly = true;
        ta.value = u;
        ta.rows = 3;
        out.appendChild(ta);
        var row = mk('div', 'app-btn-row');
        var cp = mk('button', 'app-big-btn sm green app-cfg-copy', '📋 URLをコピー');
        cp.type = 'button';
        var msg = mk('span', 'app-cfg-msg', '');
        cp.addEventListener('click', function () {
          function fallback() {
            try { ta.select(); document.execCommand('copy'); msg.textContent = 'コピーしました'; }
            catch (e) { msg.textContent = '上の URL を えらんで コピーしてね'; }
          }
          try {
            if (navigator.clipboard && navigator.clipboard.writeText) {
              navigator.clipboard.writeText(u).then(function () { msg.textContent = 'コピーしました'; }, fallback);
            } else fallback();
          } catch (e) { fallback(); }
        });
        row.appendChild(cp);
        row.appendChild(msg);
        out.appendChild(row);
      });
      btn('▶ この せっていで ためす', 'primary app-cfg-apply', function () {
        var u = urlFor(work);
        try {
          global.location.href = u;
          global.location.reload();
        } catch (e) {}
      });
      btn('↩ さいしょの ことばに もどす', 'gray app-cfg-reset', function () {
        keys.forEach(function (k) {
          work[k] = defaultsOf(k).map(function (it) {
            var r = {};
            fieldsOf(k).forEach(function (fd) { r[fd.key] = it[fd.key] == null ? '' : String(it[fd.key]); });
            return r;
          });
          renderList(k);
        });
        out.classList.add('app-hidden');
      });
      panel.appendChild(acts);
      panel.appendChild(out);
      m.addEventListener('click', function (e) { if (e.target === m) closePanel(); });
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && m.classList.contains('show')) closePanel();
      });
      document.body.appendChild(m);
      return m;
    }

    if (opts.button !== false) {
      onReady(function () {
        var b = $el(opts.button);
        if (!b) {
          b = mk('button', 'app-cfg-btn', '⚙️ 先生用');
          b.type = 'button';
          /* 既定は ヘッダの 操作子の 列(「ポータルへ」の 左)。body が flex で main が 画面いっぱいの
             アプリでも 中身と 重ならない。place:'footer' で 前の 置き場(フッタの すぐ下)。 */
          var inHeader = opts.place !== 'footer';
          if (inHeader) {
            b.classList.add('app-cfg-nav');
            inHeader = addHeaderButton(b);
            if (!inHeader) b.classList.remove('app-cfg-nav');
            else {
              // 折りかえさない flex の 列(6年の 独自ヘッダ など)は、せまい 画面で 横に はみ出さないよう 折りかえす
              try {
                var pb = b.parentElement, cs = getComputedStyle(pb);
                if (/flex/.test(cs.display) && cs.flexWrap === 'nowrap' && !pb.matches('header, .app-header')) {
                  pb.style.flexWrap = 'wrap';
                  if (cs.justifyContent === 'normal' || cs.justifyContent === 'flex-start') pb.style.justifyContent = 'flex-end';
                }
              } catch (e) {}
            }
          }
          if (!inHeader) {
            // フッタの すぐ下(無ければ ページの いちばん下)に 1行で おく
            var wrap = mk('div', 'app-cfg-btn-wrap');
            wrap.appendChild(b);
            var foot = document.querySelector('body > footer') || document.querySelector('footer');
            if (foot && foot.parentNode) foot.parentNode.insertBefore(wrap, foot.nextSibling);
            else document.body.appendChild(wrap);
          }
        }
        b.setAttribute('data-teacher', '');
        if (b.classList.contains('app-cfg-nav')) {
          // ヘッダでは みじかく(せまい 画面では ⚙️ だけ。aria-label で 読める)
          b.innerHTML = '⚙️<span class="app-cfg-lbl"> ' + (over ? 'せってい使用中' : '先生用') + '</span>';
          b.setAttribute('aria-label', over ? '先生の せってい 使用中' : '先生用せってい');
          if (over) b.classList.add('app-cfg-on');
        } else if (over) {
          b.classList.add('app-cfg-on');
          b.textContent = '⚙️ 先生の せってい 使用中';
        }
        if (error) b.title = error;
        b.addEventListener('click', openPanel);
        api.button = b;
      });
    }
    api.close = closePanel;
    return api;
  }

  /* ============================================================
     18. オフライン(service worker の 登録)
     ------------------------------------------------------------
     ルートの sw.js を 登録する(shared/app-ui.js から 見て ../sw.js)。
     file:// で ひらいたとき・未対応の ブラウザ・
     window.APPUI_NO_SW = true のときは 何もしない。
     ============================================================ */
  var _kitSrc = (document.currentScript && document.currentScript.src) || '';
  /* ローカル開発(localhost / 127.0.0.1 など)では sw.js を 登録しない。
     cache-first なので、開発中に 古い ファイルが 出て 混乱する ため。
     前に 登録された ものが あれば 外して、アプリ本体の 入れ物も 消す(絵カードの 入れ物は のこす)。
     開発中に オフラインを ためしたいときは window.APPUI_SW = true か localStorage['appui:sw'] = 'on' か URL に ?sw=1。 */
  function isDevHost() {
    var h = String(global.location.hostname || '');
    return h === 'localhost' || h === '127.0.0.1' || h === '0.0.0.0' || h === '[::1]' || h === '::1' || /\.localhost$/.test(h);
  }
  function swForced() {
    if (global.APPUI_SW === true) return true;
    try { if (/[?&]sw=1(&|$)/.test(global.location.search)) return true; } catch (e) {}
    try { return global.localStorage.getItem('appui:sw') === 'on'; } catch (e) { return false; }
  }
  function unregisterDevSW(scope) {
    try {
      navigator.serviceWorker.getRegistrations().then(function (regs) {
        regs.forEach(function (r) {
          var u = (r.active || r.waiting || r.installing || {}).scriptURL || '';
          if (/\/sw\.js(\?|$)/.test(u) && (!scope || r.scope.indexOf(scope) === 0)) r.unregister();
        });
      }).catch(function () {});
      if (global.caches && caches.keys) {
        caches.keys().then(function (keys) {
          keys.forEach(function (k) { if (k.indexOf('englishapp-app-') === 0) caches.delete(k); });
        }).catch(function () {});
      }
    } catch (e) {}
  }
  function registerSW() {
    try {
      if (global.APPUI_NO_SW) return false;
      if (!('serviceWorker' in navigator)) return false;
      if (!/^https?:$/.test(global.location.protocol)) return false;
      if (!_kitSrc || !/\/shared\/app-ui\.js(\?|$)/.test(_kitSrc)) return false;
      if (isDevHost() && !swForced()) { unregisterDevSW(new URL('../', _kitSrc).href); return false; }
      var swUrl = new URL('../sw.js', _kitSrc).href;
      var scope = new URL('../', _kitSrc).href;
      var go = function () { navigator.serviceWorker.register(swUrl, { scope: scope }).catch(function () {}); };
      if (document.readyState === 'complete') go();
      else global.addEventListener('load', go);
      return true;
    } catch (e) { return false; }
  }
  registerSW();

  /* ============================================================
     公開API
     ============================================================ */
  var AppUI = {
    IMG_BASE: IMG_BASE,
    sfx: sfx,
    confetti: confetti,
    stars: stars,
    speak: speak,
    speakSlow: speakSlow,
    speakQueue: speakQueue,
    cardImg: cardImg,
    cardArt: cardArt,
    ART_W: ART_W,
    ART_H: ART_H,
    help: showHelp,
    hideHelp: hideHelp,
    celebrate: celebrate,
    hideCelebrate: hideCelebrate,
    store: store,
    shuffle: shuffle,
    pick: pick,
    countdown: countdown,
    // ---- ここから 2026年12月に 足した 部品(docs/KIT_API.md) ----
    sayButton: sayButton,
    sayLines: sayLines,
    peek: peek,
    setupHelp: setupHelp,
    interview: interview,
    romanName: romanName,
    recorder: recorder,
    whiteOut: whiteOut,
    boardMode: boardMode,
    zoomOf: zoomOf,
    rectIn: rectIn,
    config: config,
    codec: codec,
    qr: qr,
    qrSvg: qrSvg,
    registerSW: registerSW,
    VERSION: '2026.12'
  };

  global.AppUI = AppUI;
})(typeof window !== 'undefined' ? window : this);
