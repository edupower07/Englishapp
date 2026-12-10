/* ============================================================
   オフライン用の service worker(sw.js)
   ------------------------------------------------------------
   ・アプリ本体(apps/*.html)・ポータル・shared/ を はじめに ためておく。
   ・一度 表示した 絵カード(PictureDictionary の 画像)も ためておく。
   ・ためたものを すぐ 出し(cache-first)、うらで 新しいものを とりにいく
     (つぎに ひらいたときに 新しく なる)。
   ・登録は shared/app-ui.js と index.html から(file:// では 登録しない)。
   ・ローカル開発(localhost / 127.0.0.1)では 登録しない(前の 登録は 外す)。
     開発中に ためすときは URL に ?sw=1 か localStorage['appui:sw'] = 'on'。

   ★ 更新の 手順(README「オフライン対応」も 見てね)
     1. アプリや shared/ を なおしたら、下の VERSION を 1つ あげる
        (例: 'v1' → 'v2')。古い 入れ物は 自動で すてられる。
     2. アプリを 足したら PRECACHE に その パスを 足す
        (tests/test_kit.py が apps/*.html と くらべて 足りないと 失敗する)。
   ============================================================ */
'use strict';

const VERSION = 'v2';   // 2026.12 キットの 仕上げ(先生用ボタン・lang・boardMode の 通知 など)
const PREFIX = 'englishapp-';
const CACHE = PREFIX + 'app-' + VERSION;      // アプリ本体(VERSION ごとに 作りなおす)
const IMG_CACHE = PREFIX + 'img-v1';           // 絵カード・フォント(VERSION を あげても のこす)

// パスは この sw.js からの 相対(GitHub Pages の /Englishapp/ の 下でも うごく)
const PRECACHE = [
  './',
  'index.html',
  'cards.html',
  'teachers.html',
  'shared/app-ui.css',
  'shared/app-ui.js',
  'shared/demo.html',
  'shared/img/weather-kid.png',
  'shared/img/weather-kid-girl.png',
  'apps/g3_u1_greetings.html',
  'apps/g3_u2_feelings.html',
  'apps/g3_u3_numbers.html',
  'apps/g3_u45_survey.html',
  'apps/g3_u6_alphabet.html',
  'apps/g3_u7_card.html',
  'apps/g3_u8_whatsthis.html',
  'apps/g3_u9_animals.html',
  'apps/g4_u2_weather.html',
  'apps/g4_u3_days.html',
  'apps/g4_u4_clock.html',
  'apps/g4_u5_stationery.html',
  'apps/g4_u6_lowercase.html',
  'apps/g4_u7_juicepizza.html',
  'apps/g4_u7b_yogurtsalad.html',
  'apps/g4_u8_school.html',
  'apps/g4_u9_myday.html',
  'apps/g5_u1_spelling.html',
  'apps/g5_u2_birthday.html',
  'apps/g5_u3_dreams.html',
  'apps/g5_u4_hero.html',
  'apps/g5_u5_map.html',
  'apps/g5_u6_restaurant.html',
  'apps/g5_u7_sugoroku.html',
  'apps/g5_u8_herospeech.html',
  'apps/g6_u1_profile.html',
  'apps/g6_u2_schoollife.html',
  'apps/g6_u3_countryposter.html',
  'apps/g6_u4_summer.html',
  'apps/g6_u5_foodchain.html',
  'apps/g6_u6_foodmap.html',
  'apps/g6_u7_memory.html',
  'apps/g6_u8_dreamspeech.html',
  'apps/smalltalk.html',
];

const IMG_HOSTS = [
  'edupower07.github.io',   // PictureDictionary の 絵カード
  'fonts.googleapis.com',
  'fonts.gstatic.com'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE).then(cache =>
      // 1つ 取れなくても ほかは ためる(全部 失敗あつかいに しない)
      Promise.all(PRECACHE.map(u =>
        cache.add(new Request(u, { cache: 'reload' })).catch(() => {})
      ))
    ).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(
      keys.filter(k => k.startsWith(PREFIX) && k !== CACHE && k !== IMG_CACHE)
        .map(k => caches.delete(k))
    )).then(() => self.clients.claim())
  );
});

function isPictureOrFont(url) {
  if (!IMG_HOSTS.includes(url.hostname)) return false;
  if (url.hostname === 'edupower07.github.io') return url.pathname.indexOf('/PictureDictionary/') === 0;
  return true;
}

/* ためたものを すぐ 返し、うらで 新しいものに さしかえる */
function cacheFirst(event, cacheName) {
  const req = event.request;
  return caches.open(cacheName).then(cache =>
    cache.match(req).then(hit => {
      const update = fetch(req).then(res => {
        // 画像は no-cors(opaque, status 0)でも ためる
        if (res && (res.ok || res.type === 'opaque')) {
          return cache.put(req, res.clone()).then(() => res);
        }
        return res;
      });
      if (hit) {
        event.waitUntil(update.catch(() => {}));
        return hit;
      }
      return update.catch(() => cache.match(req, { ignoreSearch: true })
        .then(r => r || Response.error()));
    })
  );
}

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  let url;
  try { url = new URL(req.url); } catch (e) { return; }
  if (url.origin === self.location.origin) {
    // この サイトの 中だけ(sw.js より 上の ディレクトリは さわらない)
    const scope = new URL('./', self.location.href).pathname;
    if (!url.pathname.startsWith(scope)) return;
    event.respondWith(cacheFirst(event, CACHE));
    return;
  }
  if (isPictureOrFont(url)) {
    event.respondWith(cacheFirst(event, IMG_CACHE));
  }
});
