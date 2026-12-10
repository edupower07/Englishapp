"""共通キットの 新しい 部品のテスト(shared/demo.html で ためす)。"""
import json
import re
from pathlib import Path

from harness import ROOT, scenario
import qr_check

DEMO = "shared/demo.html"


@scenario("kit: demo が エラーなく 開き、勝手に しゃべらない")
def _(t):
    t.open(DEMO)
    t.expect_no_speech("起動")
    keys = t.js("() => Object.keys(AppUI)")
    for k in ["sayButton", "sayLines", "peek", "setupHelp", "interview", "recorder",
              "whiteOut", "boardMode", "config", "codec", "qr", "qrSvg", "romanName",
              # 前からある API も 消えていない
              "speak", "speakQueue", "cardImg", "cardArt", "help", "celebrate", "store", "countdown"]:
        t.ok(k in keys, f"AppUI.{k} がない")
    t.ok(t.js("() => typeof AppUI.help === 'function'"), "AppUI.help が関数でなくなった")
    t.check_390()


@scenario("kit: sayButton / sayLines は 押したときだけ 読む")
def _(t):
    t.open(DEMO)
    t.click_say("#say-row .app-say-btn", expect="Hello!")
    log = t.click_say("#say-row button", nth=1)
    t.eq(log, ["How are you?", "I'm fine, thank you."], "配列は speakQueue で 2つ つづけて")
    t.eq(t.count("#say-lines .app-say-line"), 3, "行の数")
    t.click_say("#say-lines .app-say-btn", nth=0, expect="I'm from Japan.")
    # say: で 読む文を かえられる(表示は 5th、読みは fifth)
    t.expect_text("#say-lines .app-say-line:nth-child(3) .app-say-text", "May 5th.")
    t.click_say("#say-lines .app-say-btn", nth=2, expect="May fifth")
    # 行の 文字(ボタン以外)を おしても しゃべらない
    t.click("#say-lines .app-say-text")
    t.expect_no_speech("文の 文字を おした")
    t.ok(t.js("() => document.querySelector('#say-lines .app-say-btn').hasAttribute('data-say')"),
         "data-say の 印が ない")


@scenario("kit: peek は 4秒だけ 見えて また かくれる")
def _(t):
    t.open(DEMO)
    masked = "() => document.getElementById('peek-target').classList.contains('app-peek-masked')"
    t.ok(t.js(masked), "はじめから かくれていない")
    t.click("#btn-peek")
    t.ok(not t.js(masked), "👀 を おしても 見えない")
    t.expect_text("#btn-peek", "見ています")
    t.wait(3000)
    t.ok(not t.js(masked), "4秒より はやく かくれた")
    t.wait(1300)
    t.ok(t.js(masked), "4秒たっても かくれない")
    t.expect_text("#btn-peek", "👀 見る")
    # render 型
    t.expect_text("#peek-render", "かくれています")
    t.click("#btn-peek2")
    t.expect_text("#peek-render", "apple")
    t.js("() => __peekB.close()")
    t.expect_text("#peek-render", "かくれています")
    # toggle:true と enabled
    res = t.js("""() => {
        const b = document.createElement('button'); document.body.appendChild(b);
        let ok = false; let n = 0;
        const p = AppUI.peek({ button:b, ms:9000, toggle:true, enabled:() => ok, render:o => { n++; } });
        b.click(); const a = p.isOpen();          // enabled=false → ひらかない
        ok = true; b.click(); const c = p.isOpen(); // ひらく
        b.click(); const d = p.isOpen();           // toggle で すぐ とじる
        return [a, c, d, b.textContent];
    }""")
    t.eq(res, [False, True, False, "👀 見る"], "toggle / enabled")
    # maskClass: アプリの クラス(.masked)を つけはずし
    res = t.js("""() => {
        const b = document.createElement('button'), d = document.createElement('div');
        document.body.append(b, d);
        const p = AppUI.peek({ button:b, target:d, maskClass:'masked', toggle:true });
        const a = d.className; b.click(); const c = d.className; p.close();
        return [a, c, d.className];
    }""")
    t.eq(res, ["masked", "", "masked"], "maskClass")
    t.expect_no_speech("peek")


@scenario("kit: interview の 名前らん")
def _(t):
    t.open(DEMO)
    t.fill("#iv-demo input", "  kEN ta1")
    t.eq(t.js("() => __who.name()"), "Kenta", "名前の そろえ方")
    t.eq(t.js("() => __who.hs()"), "He", "はじめは He")
    t.click("#iv-demo .hs[data-h=She]")
    t.eq([t.js("() => __who.hs()"), t.js("() => __who.his()")], ["She", "Her"], "She")
    t.expect_text("#iv-out", "This is Kenta. She likes soccer.")
    t.eq(t.js("() => AppUI.romanName('sato-SHI')"), "Satoshi", "romanName")
    t.expect_no_speech("interview")


@scenario("kit: recorder で ろくおん→さいせい→お手本", mic=True)
def _(t):
    t.open(DEMO)
    t.expect_visible("#rec-demo .app-rec")
    t.ok(t.js("() => document.querySelector('#rec-demo .app-rec-play').disabled"), "はじめは さいせい できない")
    t.click("#rec-demo .app-rec-btn", wait=300)
    t.page.wait_for_function("() => __rec.state() === 'recording'", timeout=4000)
    t.expect_text("#rec-demo .app-rec-btn", "とめる")
    t.wait(700)
    t.click("#rec-demo .app-rec-btn", wait=300)
    t.page.wait_for_function("() => __rec.has() && __rec.state() === 'idle'", timeout=4000)
    t.ok(t.js("() => __rec.blob().size") > 0, "ろくおんが 空")
    t.ok(not t.js("() => document.querySelector('#rec-demo .app-rec-play').disabled"), "さいせいが 押せない")
    t.click("#rec-demo .app-rec-play", wait=200)
    t.ok(t.js("() => ['playing','idle'].includes(__rec.state())"), "さいせい できない")
    t.expect_no_speech("じぶんの声の さいせい")
    t.click_say("#rec-demo .app-rec-model", expect="I like soccer.")
    # 外へ 送っていない(Blob は メモリの中だけ): fetch / XHR / sendBeacon が よばれていないこと
    t.ok(t.js("() => performance.getEntriesByType('resource').every(e => !/blob:|upload/.test(e.name))"), "通信が ある")


@scenario("kit: recorder は マイクを ことわられたら だまって かくれる", mic=True)
def _(t):
    t.ctx.add_init_script("""
      navigator.mediaDevices.getUserMedia = () => Promise.reject(new DOMException('no', 'NotAllowedError'));
    """)
    t.open(DEMO)
    t.expect_visible("#rec-demo .app-rec")
    t.click("#rec-demo .app-rec-btn", wait=400)
    t.expect_hidden("#rec-demo .app-rec")
    # あとから 作った ものも かくれる
    t.ok(t.js("() => { const d = document.createElement('div'); document.body.appendChild(d);"
              " const r = AppUI.recorder(d, {}); return r.el.hidden; }"), "あとの recorder が 出ている")


@scenario("kit: recorder は MediaRecorder が ない 端末では 出ない")
def _(t):
    t.ctx.add_init_script("delete window.MediaRecorder;")
    t.open(DEMO)
    t.expect_hidden("#rec-demo .app-rec")


@scenario("kit: whiteOut(.keyed)の フィルタ")
def _(t):
    t.open(DEMO)
    t.eq(t.count("#app-white-out"), 1, "フィルタは 1つだけ")
    t.js("() => { AppUI.whiteOut(); AppUI.whiteOut(); }")
    t.eq(t.count("#app-white-out"), 1, "なんど よんでも 1つ")
    f = t.js("() => { const i = document.querySelector('#ko-keyed .app-card-art.keyed img');"
             " return i ? getComputedStyle(i).filter : (document.querySelector('#ko-keyed .app-card-art.keyed') ? 'emoji' : null); }")
    t.ok(f and ("app-white-out" in f or f == "emoji"), f"keyed に フィルタが かかっていない: {f}")
    t.eq(t.js("() => AppUI.whiteOut()"), "url(#app-white-out)", "かえり値")


@scenario("kit: boardMode で 大きくなり、保存される")
def _(t):
    t.open(DEMO)
    t.ok(t.js("() => !document.documentElement.hasAttribute('data-board')"), "はじめから on")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.getAttribute('data-board')"), "on", "on に ならない")
    t.eq(t.js("() => getComputedStyle(document.querySelector('main')).zoom"), "1.3", "main が 大きくならない")
    t.eq(t.js("() => localStorage.getItem('appui:board')"), "true", "保存されない")
    t.open(DEMO)
    t.eq(t.js("() => document.documentElement.getAttribute('data-board')"), "on", "ひらきなおすと もどる")
    t.check_390()   # せまい 画面では 大きく しない
    t.click(".app-board-btn")
    t.ok(t.js("() => !document.documentElement.hasAttribute('data-board')"), "off に ならない")


@scenario("kit: codec は こわれた 入力でも 落ちない・往復できる")
def _(t):
    t.open(DEMO)
    res = t.js("""() => {
      const bad = [];
      const words = ['soccer','ice cream','🍎','あいう','a"b','\\\\x', '', 'z'.repeat(300)];
      for (let n = 0; n < 300; n++) {
        const l = [];
        for (let i = 0; i < (n % 17); i++) l.push([words[(n * 7 + i) % words.length], i % 3 ? null : 'x' + i]);
        const o = { v:1, a:'demo', l:{ fruits:l }, n:n };
        const e = AppUI.codec.encode(o);
        if (!/^[zj][A-Za-z0-9_-]*$/.test(e)) bad.push('charset ' + n);
        if (JSON.stringify(AppUI.codec.decode(e)) !== JSON.stringify(o)) bad.push('roundtrip ' + n);
      }
      for (const g of ['', 'z', 'j', 'zzzz', 'j!!!', 'x123', 'z' + 'A'.repeat(50), 'j' + btoa('{bad json')])
        if (AppUI.codec.decode(g) !== null) bad.push('garbage ' + g.slice(0, 8));
      return bad;
    }""")
    t.eq(res, [], "codec")


@scenario("kit: QR は 型番 1〜40(L/M)で 規格どおりに 読める")
def _(t):
    t.ok(not qr_check.check_tables(), "QR の 表が 規格の 容量と あわない")
    t.open(DEMO)
    for ecl in ("L", "M"):
        for v in range(1, 41):
            n = qr_check.byte_capacity(v, ecl)          # その型番に ちょうど 入る 長さ
            text = ("https://e.x/" + "あa🍎b" * 800).encode()[:n].decode("utf-8", "ignore")
            r = t.js("([s, e]) => { const q = AppUI.qr(s, { ecl:e }); return q && { rows:q.rows(), v:q.version } }",
                     [text, ecl])
            t.ok(r is not None, f"{ecl}-{v}: 作れない")
            out, info = qr_check.decode(r["rows"])
            t.eq(out, text, f"{ecl}-{v}: 読みとり")
            t.ok(info["version"] <= v, f"{ecl}-{v}: 型番が 大きすぎる {info}")
    # 全マスク
    for m in range(8):
        r = t.js("(m) => AppUI.qr('mask test ' + m, { ecl:'M', mask:m }).rows()", m)
        t.eq(qr_check.decode(r)[1]["mask"], m, "マスク")
    t.eq(t.js("() => AppUI.qr('x'.repeat(3000))"), None, "長すぎる ときは null")
    t.ok(t.js("() => AppUI.qrSvg('hi').startsWith('<svg')"), "qrSvg")


@scenario("kit: config の 先生用パネルで 語を かえ、URL と QR で くばれる")
def _(t):
    t.open(DEMO)
    t.eq(t.js("() => __cfg.list('fruits').map(f => f.en)"), ["apple", "banana", "strawberry", "grapes"], "さいしょ")
    t.ok(not t.js("() => __cfg.active"), "はじめから active")
    t.ok(t.js("() => document.querySelector('.app-cfg-btn').hasAttribute('data-teacher')"), "⚙️ ボタンが ない")
    t.click(".app-cfg-btn")
    t.expect_visible(".app-cfg-modal.show")
    sec = '.app-cfg-sec[data-cfg-key="fruits"]'
    # grapes(4つめ)を けす → banana を 下へ → 1つ ふやす
    t.click(f"{sec} .app-cfg-row:not(.app-cfg-head) .app-cfg-del", nth=3)
    t.click(f"{sec} .app-cfg-mv .app-cfg-mini", nth=3)   # 2行目の ▼
    t.click(f"{sec} .app-cfg-add")
    rows = f"{sec} .app-cfg-row:not(.app-cfg-head)"
    last = t.count(rows) - 1
    t.page.locator(rows).nth(last).locator(".app-cfg-en").fill("peach")
    t.page.locator(rows).nth(last).locator(".app-cfg-emoji").fill("🍑")
    # いろ: 足した 語は derive で hex が おぎなわれる
    csec = '.app-cfg-sec[data-cfg-key="colors"]'
    t.click(f"{csec} .app-cfg-add")
    crow = t.page.locator(f"{csec} .app-cfg-row:not(.app-cfg-head)").nth(2)
    crow.locator(".app-cfg-en").fill("green")
    t.click(".app-cfg-make")
    url = t.js("() => document.querySelector('.app-cfg-url').value")
    t.ok("#cfg=" in url, f"URL に cfg が ない: {url}")
    t.ok(len(url) < 400, f"URL が ながすぎる({len(url)})")
    t.expect_visible(".app-cfg-qr svg")
    rows_qr = t.js("(u) => AppUI.qr(u, {ecl:'M'}).rows()", url)
    t.eq(qr_check.decode(rows_qr)[0], url, "QR の 中身")
    t.expect_no_speech("先生用パネル")
    # その URL で ひらく
    t.page.goto(url)
    t.page.reload()
    t.wait(400)
    t.eq(t.js("() => __cfg.list('fruits').map(f => f.en)"), ["apple", "strawberry", "banana", "peach"], "上書き")
    t.eq(t.js("() => __cfg.list('fruits')[3].emoji"), "🍑", "絵文字")
    t.eq(t.js("() => __cfg.list('fruits')[0].img"), "apple.jpg", "かえていない 項目は さいしょの まま")
    t.eq(t.js("() => __cfg.list('colors').map(c => c.en + c.hex)"),
         ["red#e74c3c", "blue#3498db", "green#888888"], "derive")
    t.ok(t.js("() => __cfg.active"), "active に ならない")
    t.expect_text(".app-cfg-btn", "使用中")
    t.eq(t.count("#cfg-grid .app-card"), 4, "画面に 反映")
    # パネルで「さいしょに もどす」→ URL は cfg なし
    t.click(".app-cfg-btn")
    t.click(".app-cfg-reset")
    t.click(".app-cfg-make")
    t.ok("#cfg=" not in t.js("() => document.querySelector('.app-cfg-url').value"), "もどしたのに cfg が のこる")


@scenario("kit: config は こわれた・よその cfg を 無視する")
def _(t):
    for h in ["#cfg=zGARBAGE", "#cfg=j" + "e30", "#cfg=%E3%81%82", "#cfg="]:
        t.open(DEMO + h)
        t.eq(t.js("() => __cfg.list('fruits').length"), 4, f"{h}: さいしょに もどらない")
        t.ok(not t.js("() => __cfg.active"), f"{h}: active")
    # よその アプリ用 / 数が 少なすぎ / 型が ちがう
    for payload in [
        {"v": 1, "a": "other_app", "l": {"fruits": [["kiwi"], ["melon"]]}},
        {"v": 1, "a": "demo", "l": {"fruits": [["kiwi"]]}},            # min:2 未満
        {"v": 2, "a": "demo", "l": {"fruits": [["kiwi"], ["melon"]]}},
        {"v": 1, "a": "demo", "l": {"fruits": "kiwi"}},
        {"v": 1, "a": "demo", "l": {"fruits": [123, {"en": "x"}, None]}},
    ]:
        enc = t.js("(o) => AppUI.codec.encode(o)", payload)
        t.open(DEMO + "#cfg=" + enc)
        t.eq(t.js("() => __cfg.list('fruits').length"), 4, f"{payload}: 無視されない")
    # 長すぎる 文字・多すぎる 数は きりつめる
    enc = t.js("(o) => AppUI.codec.encode(o)",
               {"v": 1, "a": "demo", "l": {"fruits": [["w%d" % i, None, "x" * 500] for i in range(50)]}})
    t.open(DEMO + "#cfg=" + enc)
    t.eq(t.js("() => __cfg.list('fruits').length"), 12, "max で きりつめ")
    t.eq(t.js("() => __cfg.list('fruits')[0].emoji.length"), 80, "80文字で きりつめ")


@scenario("kit: setupHelp は ボタンを ヘッダに 入れて モーダルを 出す")
def _(t):
    t.open(DEMO)
    t.ok(t.js("() => !!document.querySelector('.app-header-actions #btn-app-help')"), "ヘッダに ボタンが ない")
    t.click("#btn-app-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-modal .app-help-title", "setupHelp")
    t.ok(t.js("() => getComputedStyle(document.querySelector('.app-help-body .ah-tip')).borderStyle") == "dashed",
         "ah-tip の 見た目")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.expect_hidden(".app-help-modal.show")
    t.expect_no_speech("使い方")


@scenario("kit: sw.js の PRECACHE に 全アプリが のっている")
def _(t):
    src = (ROOT / "sw.js").read_text(encoding="utf-8")
    listed = set(re.findall(r"'(apps/[^']+\.html)'", src))
    actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "apps").glob("*.html")}
    t.eq(sorted(actual - listed), [], "sw.js に のっていない アプリ")
    t.eq(sorted(listed - actual), [], "sw.js に あるが 実在しない アプリ")
    for f in re.findall(r"'((?:shared|apps)/[^']+)'", src):
        t.ok((ROOT / f).exists(), f"{f} が ない")
    t.ok(re.search(r"const VERSION = 'v\d+'", src), "VERSION が ない")


@scenario("kit: オフラインでも 一度 ひらいた アプリが ひらける", sw=True)
def _(t):
    t.open("index.html", wait=300)
    t.page.wait_for_function("() => navigator.serviceWorker && navigator.serviceWorker.controller !== undefined", timeout=5000)
    t.js("() => navigator.serviceWorker.ready")
    # すべて ためおわるまで 待つ
    t.page.wait_for_function("""async () => {
        const keys = await caches.keys();
        const k = keys.find(k => k.startsWith('englishapp-app-'));
        if (!k) return false;
        const c = await caches.open(k);
        return (await c.keys()).length >= 38;
    }""", timeout=20000, polling=300)
    t.ctx.set_offline(True)
    t.open("apps/g6_u1_profile.html", wait=500)
    t.ok(t.js("() => !!window.AppUI && !!document.getElementById('scr-home')"), "オフラインで ひらけない")
    t.open("apps/smalltalk.html", wait=300)
    t.ok(t.js("() => !!document.getElementById('mode-model')"), "smalltalk が ひらけない")
    t.ctx.set_offline(False)
    t.allow_errors()   # オフライン中の フォント読みこみ失敗などは 気にしない
