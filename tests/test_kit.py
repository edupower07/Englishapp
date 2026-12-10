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
    # shared/ の 画像・ポータルの ページも ぜんぶ のっている
    imgs = {p.relative_to(ROOT).as_posix() for p in (ROOT / "shared" / "img").glob("*") if p.is_file()}
    for f in sorted(imgs) + ["index.html", "cards.html", "teachers.html", "shared/app-ui.js", "shared/app-ui.css"]:
        t.ok(f"'{f}'" in src, f"sw.js の PRECACHE に {f} が ない")
    t.ok(re.search(r"const VERSION = 'v\d+'", src), "VERSION が ない")


@scenario("kit: オフラインでも 一度 ひらいた アプリが ひらける", sw=True)
def _(t):
    # テストの サーバは 127.0.0.1(ローカル開発)なので、sw.js を 登録させる 印を つける
    t.ctx.add_init_script("window.APPUI_SW = true;")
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



CFG_CHECK_JS = """() => {
    const b = document.querySelector('.app-cfg-btn');
    if (!b) return { none: true };
    b.scrollIntoView({ block: 'center' });
    const r = b.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    const hit = document.elementFromPoint(x, y);
    const st = getComputedStyle(b);
    return { w: r.width, h: r.height, vis: st.visibility !== 'hidden' && st.display !== 'none' && r.width > 0,
             top: hit === b || b.contains(hit), hit: hit ? (hit.id || String(hit.className) || hit.tagName) : null };
}"""


@scenario("kit: 全アプリで「⚙️ 先生用」が 見えていて 押せる(ふつう・黒板・390px)")
def _(t):
    no_cfg = []
    for f in sorted((ROOT / "apps").glob("*.html")):
        path = f.relative_to(ROOT).as_posix()
        uses = "AppUI.config(" in f.read_text(encoding="utf-8")
        for mode, w in (("ふつう", 1280), ("黒板", 1280), ("390px", 390)):
            t.page.set_viewport_size({"width": w, "height": 800})
            t.open(path, wait=200)
            t.js("(on) => { try { localStorage.setItem('appui:board', on ? 'true' : 'false'); } catch (e) {} }",
                 mode == "黒板")
            t.page.reload()
            t.wait(300)
            r = t.js(CFG_CHECK_JS)
            if r.get("none"):
                t.ok(not uses, f"{path}: config を つかうのに ⚙️ ボタンが ない")
                if mode == "ふつう":
                    no_cfg.append(f.stem)
                continue
            t.ok(r["vis"] and r["top"], f"{path}({mode}): ⚙️ 先生用 が 見えない/ほかの 要素の 下({r})")
            over = t.js("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            t.ok(over <= 1, f"{path}({mode}): ヘッダが 横に {over}px はみ出す")
            t.page.locator(".app-cfg-btn").first.click(timeout=3000)
            t.wait(150)
            t.ok(t.visible(".app-cfg-modal.show"), f"{path}({mode}): 押しても パネルが ひらかない")
            t.page.keyboard.press("Escape")
            # 「ポータルへ」(a.app-nav-btn)に 下線が ない
            deco = t.js("() => { const a = document.querySelector('a.app-nav-btn');"
                        " return a ? getComputedStyle(a).textDecorationLine : 'none'; }")
            t.eq(deco, "none", f"{path}: ポータルへ に 下線")
    t.page.set_viewport_size({"width": 1280, "height": 800})
    # config を もたない アプリ(先生用せっていの 対象外)
    t.eq(no_cfg, ["g3_u8_whatsthis", "g6_u5_foodchain"], "config の ない アプリ")
    t.expect_no_speech("先生用ボタン")


@scenario("kit: sayButton / recorder の lang(英語 以外の 言語で 読む)", mic=True)
def _(t):
    t.open(DEMO)
    t.reset_speech()
    t.click("#say-row button", nth=2)
    t.eq([t.spoken(), t.spoken_langs()], [["Bonjour !"], ["fr-FR"]], "sayButton の lang")
    t.reset_speech()
    t.click("#say-row button", nth=0)
    t.eq(t.spoken_langs(), ["en-US"], "lang なしは 英語")
    # 関数で わたすと 押した 瞬間の 言語
    res = t.js("""() => {
        let lang = 'ko-KR';
        const b = AppUI.sayButton(['안녕', '하세요'], { lang: () => lang }); document.body.appendChild(b);
        window.__speakLog.length = 0; window.__speakLang.length = 0;
        b.click(); const a = window.__speakLang.slice();
        lang = 'zh-CN'; b.click();
        const d = document.createElement('div'); document.body.appendChild(d);
        const r = AppUI.recorder(d, { model: 'Hei!', lang: () => 'fi-FI' });
        r.el.querySelector('.app-rec-model').click();
        const ls = document.createElement('div'); document.body.appendChild(ls);
        AppUI.sayLines(ls, ['Hola', { text: 'Ciao', lang: 'it-IT' }], { lang: 'es-ES' });
        ls.querySelectorAll('button').forEach(x => x.click());
        return [a, window.__speakLang.slice()];
    }""")
    t.eq(res[0], ["ko-KR", "ko-KR"], "関数の lang(配列も)")
    t.eq(res[1], ["ko-KR", "ko-KR", "zh-CN", "zh-CN", "fi-FI", "es-ES", "it-IT"], "recorder / sayLines の lang")


@scenario("kit: peek の ms:0 は 自動で とじない 切りかえ")
def _(t):
    t.open(DEMO)
    masked = "() => document.getElementById('peek-toggle').classList.contains('app-peek-masked')"
    t.ok(t.js(masked), "はじめから 見えている")
    t.expect_text("#btn-peek3", "👀 見る")
    t.click("#btn-peek3")
    t.ok(not t.js(masked), "おしても 見えない")
    t.expect_text("#btn-peek3", "🙈 かくす")
    t.wait(4600)
    t.ok(not t.js(masked), "ms:0 なのに 時間で とじた")
    t.click("#btn-peek3")
    t.ok(t.js(masked), "もう一度 おしても かくれない")
    t.expect_text("#btn-peek3", "👀 見る")
    # toggle:false を 明示すれば おしても とじない(close() だけ)
    res = t.js("""() => {
        const b = document.createElement('button'); document.body.appendChild(b);
        const p = AppUI.peek({ button: b, ms: 0, toggle: false, render: () => {} });
        b.click(); b.click(); const a = p.isOpen(); p.close();
        return [a, p.isOpen(), p.ms];
    }""")
    t.eq(res, [True, False, 0], "ms:0 + toggle:false")
    t.expect_no_speech("peek")


@scenario("kit: boardMode の onChange / appui:board と zoomOf / rectIn")
def _(t):
    t.open(DEMO)
    t.js("() => { window.__ev = []; addEventListener('appui:board', e => __ev.push(e.detail.on)); }")
    t.eq(t.js("() => AppUI.zoomOf('#board-state')"), 1, "ふだんの 倍率")
    t.click(".app-board-btn")
    t.eq(t.js("() => [__boardLog.slice(), __ev.slice()]"), [[True], [True]], "on の 通知")
    t.eq(t.js("() => AppUI.zoomOf('#board-state')"), 1.3, "黒板モードの 倍率")
    t.eq(t.js("() => AppUI.zoomOf(document.querySelector('header'))"), 1, "main の 外は 1")
    # rectIn は 拡大前の CSS px(offsetLeft / offsetWidth と 一致する)
    r = t.js("""() => {
        const box = document.getElementById('sec-board'), el = document.getElementById('board-state');
        const r = AppUI.rectIn(el, box), raw = el.getBoundingClientRect();
        return { w: r.width, ow: el.offsetWidth, raw: raw.width, left: r.left, ol: el.offsetLeft - box.offsetLeft - box.clientLeft,
                 top: r.top, ot: el.offsetTop - box.offsetTop - box.clientTop, z: r.zoom };
    }""")
    t.ok(abs(r["w"] - r["ow"]) < 1 and abs(r["raw"] - r["ow"] * 1.3) < 2, f"rectIn の 大きさ: {r}")
    t.ok(abs(r["left"] - r["ol"]) < 1.5 and abs(r["top"] - r["ot"]) < 1.5, f"rectIn の 位置: {r}")
    # あとから onChange を 足す / とりけす。同じ 値の set では 通知しない
    t.js("() => { window.__n = 0; window.__off = AppUI.boardMode().onChange(() => __n++); AppUI.boardMode().set(true); }")
    t.eq(t.js("() => __n"), 0, "かわらないのに 通知")
    t.click(".app-board-btn")
    t.eq(t.js("() => [__boardLog.slice(), __ev.slice(), __n]"), [[True, False], [True, False], 1], "off の 通知")
    t.js("() => { __off(); AppUI.boardMode().toggle(); }")
    t.eq(t.js("() => __n"), 1, "とりけした のに 通知")
    t.js("() => AppUI.boardMode().set(false)")
    t.expect_no_speech("boardMode")


@scenario("kit: config の 長い文の らん・サムネイルなし・keepEmpty")
def _(t):
    t.open(DEMO)
    t.click(".app-cfg-btn")
    lines = '.app-cfg-sec[data-cfg-key="lines"]'
    things = '.app-cfg-sec[data-cfg-key="things"]'
    # 絵カードも 絵文字も ない リストには ❓ の 欄が ない
    t.eq(t.count(f"{lines} .app-cfg-thumb"), 0, "サムネイル欄が ある")
    t.ok(t.count('.app-cfg-sec[data-cfg-key="fruits"] .app-cfg-thumb') > 0, "くだものの サムネイルが ない")
    # 長い 文の らんは textarea(字数の 上限つき)
    ta = f"{lines} textarea.app-cfg-talk"
    t.eq(t.count(ta), 1, "textarea が ない")
    t.eq(t.js(f"() => document.querySelector('{ta}').maxLength"), 300, "字数の 上限")
    long_text = "\n".join(["Line %d: I like soccer very much. How about you?" % i for i in range(5)])
    t.fill(ta, long_text)
    # keepEmpty: 足した 語には derive の 案が 入り、空に すれば 空のまま
    t.click(f"{things} .app-cfg-add")
    row = t.page.locator(f"{things} .app-cfg-row:not(.app-cfg-head)").nth(2)
    row.locator(".app-cfg-en").fill("eraser")
    row.locator(".app-cfg-en").dispatch_event("change")
    t.eq(row.locator(".app-cfg-article").input_value(), "an", "derive の 案")
    t.click(f"{things} .app-cfg-add")
    row = t.page.locator(f"{things} .app-cfg-row:not(.app-cfg-head)").nth(3)
    row.locator(".app-cfg-en").fill("glasses")
    row.locator(".app-cfg-en").dispatch_event("change")
    row.locator(".app-cfg-article").fill("")
    t.click(".app-cfg-make")
    url = t.js("() => document.querySelector('.app-cfg-url').value")
    t.page.goto(url)
    t.page.reload()
    t.wait(300)
    t.eq(t.js("() => __cfg.list('lines')[0].talk"), long_text, "長い 文が 80字で 切れる/かわる")
    t.eq(t.js("() => __cfg.list('things').map(x => x.en + ':' + x.article)"),
         ["pen:a", "scissors:", "eraser:an", "glasses:"], "keepEmpty")
    # 印(e:1)の ない 古い URL では 空らんは 今までどおり derive で うめる
    enc = t.js("() => AppUI.codec.encode({ v:1, a:'demo', l:{ things:[['pen'], ['apple', '', '']] } })")
    t.open(DEMO + "#cfg=" + enc)
    t.eq(t.js("() => __cfg.list('things').map(x => x.en + ':' + x.article)"), ["pen:a", "apple:an"], "古い URL の 互換")
    # 長すぎる 文は 項目ごとの 上限で 切る
    enc = t.js("(s) => AppUI.codec.encode({ v:1, a:'demo', l:{ lines:[['Hi', s]] } })", "x" * 1000)
    t.open(DEMO + "#cfg=" + enc)
    t.eq(t.js("() => __cfg.list('lines')[0].talk.length"), 300, "multiline の 上限")
    t.expect_no_speech("config")


@scenario("kit: ローカル開発(127.0.0.1)では sw.js を 登録せず、前の 登録を 外す", sw=True)
def _(t):
    # まず 強制で 登録させて(前に 登録された 状態を つくる)…
    t.open("apps/g6_u1_profile.html?sw=1", wait=300)
    t.page.wait_for_function("async () => (await navigator.serviceWorker.getRegistrations()).length > 0", timeout=8000)
    t.page.wait_for_function("async () => (await caches.keys()).some(k => k.startsWith('englishapp-app-'))", timeout=15000)
    # …印なしで ひらくと 外れて、アプリの 入れ物も 消える
    t.open("apps/g6_u1_profile.html", wait=300)
    t.page.wait_for_function("async () => (await navigator.serviceWorker.getRegistrations()).length === 0", timeout=8000)
    t.page.wait_for_function("async () => !(await caches.keys()).some(k => k.startsWith('englishapp-app-'))", timeout=8000)
    t.ok(t.js("() => AppUI.registerSW()") is False, "registerSW が 127.0.0.1 で 登録する")
    t.open("index.html", wait=600)
    t.eq(t.js("async () => (await navigator.serviceWorker.getRegistrations()).length"), 0, "index.html が 登録した")
    t.allow_errors()


@scenario("kit: QR の 第三者検証(公開ベクタ・BCH の 表・別の 実装と 1ます残らず 一致)")
def _(t):
    import qr_vectors as qv
    # (a)(b) 公開されている 誤り訂正語の 例・形式情報/型番情報の 表と、ここで 書いた 素朴な 計算が 一致
    t.eq(qv.check_tables(), [], "公開ベクタ / BCH の 表")
    t.open(DEMO)
    gen = "([s, e, m]) => { const q = AppUI.qr(s, { ecl:e, mask:m }); return q && { rows:q.rows(), v:q.version, m:q.mask }; }"
    # (a) 1ブロックの 型番: データ語は バイトモードの 規則どおり、誤り訂正語は 素朴な わり算と 同じ
    for (v, ecl), (nd, ne) in sorted(qv.SINGLE_BLOCK.items()):
        n = nd - 2                                  # 型番 v に ちょうど 入る 長さ(4+8 ビット の 見出し)
        text = ("QR-" + "0123456789abcdef" * 8)[:n]
        for mask in (0, 5):
            r = t.js(gen, [text, ecl, mask])
            t.eq((r["v"], r["m"]), (v, mask), f"{v}-{ecl} の 型番/マスク")
            cw = qv.read_single_block(r["rows"], v, mask)
            t.eq(len(cw), nd + ne, f"{v}-{ecl} の 符号語の 数")
            t.eq(cw[:nd], qv.byte_mode_data(text.encode(), nd), f"{v}-{ecl} の データ語")
            t.eq(cw[nd:], qv.rs_naive(cw[:nd], ne), f"{v}-{ecl} の 誤り訂正語")
    # (b) ます目に 書かれた 形式情報(2か所)・型番情報(2か所)が 規格の 表の 値
    for ecl in ("L", "M"):
        for mask in range(8):
            rows = t.js(gen, ["format " + ecl + str(mask), ecl, mask])["rows"]
            want = qv.FORMAT_TABLE[ecl][mask]
            t.eq([qv.format_bits_topleft(rows), qv.format_bits_other(rows)], [want, want], f"形式情報 {ecl}{mask}")
    for v in range(7, 41):
        r = t.js("([s, v]) => { const q = AppUI.qr(s, { ecl:'L', minVersion:v }); return { rows:q.rows(), v:q.version }; }",
                 ["ver", v])
        t.eq(r["v"], v, "minVersion")
        t.eq(list(qv.version_bits(r["rows"])), [qv.VERSION_TABLE[v]] * 2, f"型番情報 {v}")
    # (c) 別の 実装(Arase 氏の QRCode for JavaScript。npm に 同梱)と ます目が 1ます残らず 同じ
    lib = qv.find_arase()
    if not lib:
        print("      (別の QR 実装が 見つからないので (c) は とばす)")
        return
    cases = []
    texts = ["https://edupower07.github.io/Englishapp/apps/g6_u1_profile.html#cfg=zAbC-_0123",
             "あいう 🍎 Hello", "x", "QR " * 300]
    for i, s in enumerate(texts):
        for ecl in ("L", "M"):
            for mask in range(8):
                if i == 3 and mask % 3:
                    continue
                cases.append({"text": s, "ecl": ecl, "mask": mask})
    lens = {1: 10, 2: 20, 6: 100, 7: 120, 9: 180, 10: 210, 14: 380, 20: 650, 27: 1200, 33: 1800, 40: 2300}
    for v, n in lens.items():                       # 型番を 広く(長さで きまる)
        for ecl in ("L", "M"):
            cases.append({"text": "v" * n, "ecl": ecl, "mask": v % 8})
    ours = t.js("(cs) => cs.map(c => { const q = AppUI.qr(c.text, { ecl:c.ecl, mask:c.mask });"
                " return { rows:q.rows(), v:q.version }; })", cases)
    for c, o in zip(cases, ours):
        c["version"] = o["v"]
    theirs = qv.arase_matrices(lib, cases)
    diff = [f"{c['ecl']}-{c['version']} m{c['mask']} {c['text'][:12]!r}"
            for c, o, a in zip(cases, ours, theirs) if o["rows"] != a]
    t.eq(diff, [], f"別の 実装と ちがう(全 {len(cases)} 件)")
    t.ok(len({c["version"] for c in cases}) >= 10, "型番の ばらつきが すくない")
    print(f"      (別の 実装と {len(cases)} 件 一致。型番 {sorted({c['version'] for c in cases})})")
