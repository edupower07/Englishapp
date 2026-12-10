"""アプリごとの 操作シナリオ(主要な 流れを 最後まで とおす)。

どの シナリオも 次を たしかめる:
  - 画面を すすめても、🔊 / data-say 以外で 勝手に しゃべらない
  - 🔊 を おすと 期待した 英文を 読む
  - 390px 幅で 横スクロールしない
  - JS エラーが 出ない(harness が 自動で 見る)
"""
from harness import scenario


# ================================================================
# Small Talk トレーナー
# ================================================================
@scenario("smalltalk: ガチャ→お手本→トークタイム→ふりかえり")
def _(t):
    t.open("apps/smalltalk.html")
    t.expect_no_speech("起動")
    t.click('.gp-btn[data-g="g6"]')
    t.click("#mode-model")
    t.ok(t.js("() => document.getElementById('btn-topic-say').disabled"), "お題前に 🔊 が 押せる")
    t.click("#btn-gacha")
    t.page.wait_for_function("() => !document.getElementById('btn-topic-say').disabled", timeout=5000)
    t.expect_no_speech("話題ガチャ")
    topic = t.text("#topic-en")
    t.click_say("#btn-topic-say", expect=topic)
    n = t.count("#dialog-area .d-line")
    t.ok(n >= 2, "お手本の やりとりが ない")
    # 日本語訳は はじめ かくれている
    t.ok(not t.visible("#dialog-area .jp"), "日本語訳が はじめから 見えている")
    t.click("#btn-jp")
    t.ok(t.visible("#dialog-area .jp"), "👀 日本語 で 見えない")
    t.click("#btn-jp")
    first = t.text("#dialog-area .d-line .en")
    t.click_say("#dialog-area .d-line .say", expect=first)
    log = t.click_say("#btn-say-all")
    t.eq(len(log), n, "まとめて きく の 行数")
    t.click_say("#react-chips button", nth=0)
    t.check_390()

    t.click("#btn-go-talk")
    t.expect_text("#talk-en", topic)
    t.click('.tsel[data-t="30"]')
    t.expect_text("#talk-timer", "0:30")
    t.click("#btn-talk-start")
    t.wait(1300)
    t.ok(t.text("#talk-timer") != "0:30", "タイマーが うごかない")
    t.click("#talk-chips button", nth=0)
    t.click("#talk-chips button", nth=1)
    t.expect_text("#used-n", "2")
    t.expect_no_speech("つかえた ひとこと(ここは 鳴らさない)")
    t.click("#btn-q-next")
    q = t.text("#q-en")
    t.ok(q.endswith("?"), f"しつもんカードが しつもんでない: {q}")
    t.click_say("#btn-q-say", expect=q)
    t.check_390()

    used = [t.js("(i) => document.querySelectorAll('#talk-chips button')[i].dataset.r", i) for i in (0, 1)]
    t.click("#btn-go-look")
    for u in used:
        t.expect_text("#used-list", u)
    t.click("#btn-clear-used")
    t.expect_text("#used-list", "まだ 記録が ないよ")
    t.click("#btn-again")
    t.expect_visible("#scr-talk")
    t.click("#btn-home")
    t.expect_visible("#scr-home")
    t.expect_no_speech("最後")


# ================================================================
# 6年 Unit 1 自己紹介プロフィールカード
# ================================================================
def make_profile(t):
    t.open("apps/g6_u1_profile.html")
    t.expect_no_speech("起動")
    t.click("#mode-make")
    t.ok(t.js("() => document.getElementById('btn-make').disabled"), "はじめから 先へ すすめる")
    t.fill("#f-name", "saKURA 2")
    t.click('#f-country .chip[data-en="Japan"]')
    t.select("#f-month", "4")
    t.select("#f-day", "5")
    t.click('#f-animal .chip[data-en="pandas"]')
    for en in ("soccer", "music", "pizza"):          # 3つめは 入らない(2つまで)
        t.click(f'#f-likes .chip[data-en="{en}"]')
    t.eq(t.count("#f-likes .chip.on"), 2, "すきなものは 2つまで")
    t.expect_no_speech("材料えらび(えらんでも 読まない)")
    t.ok(not t.js("() => document.getElementById('btn-make').disabled"), "そろっても すすめない")


@scenario("g6_u1: カードづくり→言ってみる→お手本")
def _(t):
    make_profile(t)
    t.click("#btn-make")
    t.eq(t.count("#prompt-list .prompt-line"), 5, "しつもんの 数")
    t.expect_no_speech("言ってみる 画面")
    t.click_say("#prompt-list .say", nth=1, expect="Where are you from?")
    t.click(".aud-chip[data-a=f]")
    t.click("#btn-check")
    t.expect_text("#pc-name", "Sakura")
    lines = [t.js("(i) => document.querySelectorAll('#pc-lines .txt')[i].textContent", i)
             for i in range(t.count("#pc-lines .txt"))]
    t.eq(lines, ["Hello, everyone! I'm Sakura.", "I'm from Japan.", "My birthday is May 5th.",
                 "I like pandas.", "I like soccer and music, too.", "This is me! Thank you!"], "お手本の 文")
    t.expect_no_speech("お手本 画面")
    t.click_say("#pc-lines button", nth=2, expect="My birthday is May 5th.")
    log = t.click_say("#btn-say-all")
    t.eq(log, lines, "ぜんぶ きく")
    t.check_390()
    t.click("#btn-again")
    t.expect_visible("#scr-try")
    t.ok(t.text("#mission").startswith("🎯"), "ミッションが 出ない")
    t.click("#btn-back-make")
    t.expect_visible("#scr-make")
    t.expect_no_speech("最後")


@scenario("g6_u1: だれのカード?(のぞき見→あてる)")
def _(t):
    t.open("apps/g6_u1_profile.html")
    t.click("#mode-guess")
    t.expect_text("#secret", "かくれています")
    t.click("#btn-peek")
    t.ok(t.count("#secret .sa") >= 4, "👀 で 見えない")
    t.expect_text("#btn-peek", "見ています")
    t.wait(4300)
    t.expect_text("#secret", "かくれています")
    t.expect_text("#btn-peek", "👀 見る")
    t.click_say("#qbank button", nth=0, expect="Where are you from?")
    # 8人を じゅんに おして あてる
    hit = None
    for i in range(8):
        t.click("#friends .friend", nth=i, wait=80)
        if t.js("() => document.getElementById('guess-judge').classList.contains('ok')"):
            hit = t.js("(i) => document.querySelectorAll('#friends .friend')[i].dataset.name", i)
            break
    t.ok(hit, "だれも あたらない")
    t.expect_text("#guess-judge", hit)
    t.ok(t.count("#secret .sa") >= 4, "あてたら 見えるはず")
    t.eq(t.text("#sc-ok"), "1", "せいかい数")
    t.js("() => AppUI.hideCelebrate()")
    log = t.click_say("#btn-guess-say")
    t.eq(log[0], f"Hello! I'm {hit}.", "この子の 言い方")
    t.click("#btn-next")
    t.expect_text("#secret", "かくれています")
    t.eq(t.text("#sc-total"), "2", "出した問題")
    t.check_390()
    t.click("#btn-home")
    t.expect_visible("#scr-home")
    t.expect_no_speech("最後")


# ================================================================
# 4年 Unit 2 天気とコーデ
# ================================================================
@scenario("g4_u2: 天気→きせかえ→あそび→紹介→きろく", height=1500)
def _(t):
    t.open("apps/g4_u2_weather.html")
    st = lambda: t.js("() => window.__weatherState()")  # noqa: E731
    t.expect_no_speech("起動")
    t.click("#mode-dress")
    t.eq(t.count("#weather-row .w-wcard"), 5, "天気カード")
    t.click('#weather-row .w-wcard[data-wid="sunny"]')
    t.eq(st()["screen"], "dress", "きせかえ画面へ")
    t.expect_text("#w-scene-cap", "sunny")
    t.click_say("#btn-say-weather", expect="It's sunny.")
    # タップで きせる
    t.click('#w-pal [data-cid="cap"] .w-fword')
    t.click('#w-pal [data-cid="tshirt"] .w-fword')
    t.eq(st()["worn"], {"head": "cap", "body": "tshirt"}, "タップで きせる")
    t.ok(t.js("() => document.querySelector('#w-pal [data-cid=cap]').classList.contains('on')"), "✓ が つかない")
    # ドラッグで きせる(サングラスを キャラクターへ)
    # (画面の 外では マウスが とどかないので 縦長の 画面で ためす)
    src = t.page.locator('#w-pal [data-cid="sunglasses"]').bounding_box()
    dst = t.page.locator("#w-charstage-wrap .w-charstage").bounding_box()
    t.page.mouse.move(src["x"] + src["width"] / 2, src["y"] + src["height"] / 2)
    t.page.mouse.down()
    for k in range(1, 11):
        t.page.mouse.move(src["x"] + (dst["x"] + dst["width"] / 2 - src["x"]) * k / 10,
                          src["y"] + (dst["y"] + dst["height"] / 3 - src["y"]) * k / 10)
    t.page.mouse.up()
    t.wait(200)
    t.eq(st()["worn"].get("face"), "sunglasses", "ドラッグで きせる")
    # 着ている 服を タップで ぬぐ
    t.click('#w-charstage-wrap .w-slot[data-slot="face"]')
    t.ok("face" not in st()["worn"], "タップで ぬげない")
    t.expect_no_speech("きせかえ")
    t.click_say('#w-pal [data-cid="cap"] .w-say', expect="a cap")
    # 白ぬき フィルタが きいている(キャラの 服)
    f = t.js("() => { const i = document.querySelector('#w-charstage-wrap .w-slot .app-card-art > img');"
             " if(!i) return 'emoji'; if(i.hasAttribute('data-cut-src')) return 'white-out(cut)';"
             " return getComputedStyle(i).filter; }")
    t.ok("white-out" in f or f == "emoji", f"白ぬき フィルタが ない: {f}")
    t.check_390()

    t.click("#btn-dress-done")
    t.page.wait_for_function("() => window.__weatherState().screen === 'play'", timeout=4000)
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-draw")
    play = st()["play"]
    t.ok(play, "あそびカードが 引けない")
    t.click_say("#play-card .w-say", expect="Let's")
    t.click("#btn-to-intro")
    t.eq(st()["screen"], "intro", "紹介画面へ")
    t.expect_text("#intro-weather-cap", "It's sunny.")
    t.eq(t.count("#intro-wear-list .w-intro-line"), 2, "着ている 服の 文")
    t.expect_no_speech("紹介画面(文は 子どもが 言う)")
    t.click_say("#intro-wear-list .w-say", nth=0, expect="I wear a T-shirt.")
    t.click("#btn-intro-ok")
    t.eq(st()["introScore"], 1, "つたわった かず")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-intro-saved")
    t.eq(st()["screen"], "saved", "きろく画面へ")
    t.eq(t.count("#saved-grid .w-saved"), 1, "きろくが 1つ")
    t.check_390()
    t.click("#saved-grid .w-sdel")
    t.eq(st()["saved"], 0, "きろくが けせない")
    t.expect_no_speech("最後")


@scenario("g4_u2: ローカル絵カードが 読みこまれる(あれば)")
def _(t):
    import pwkit
    t.open("apps/g4_u2_weather.html")
    t.click("#mode-dress")
    t.click('#weather-row .w-wcard[data-wid="rainy"]')
    t.wait(500)
    loaded = t.js("() => [...document.querySelectorAll('#w-pal img')].filter(i => i.complete && i.naturalWidth > 0).length")
    emoji = t.count("#w-pal .app-card-emoji")
    if pwkit.has_local_images():
        t.ok(loaded >= 3, f"ローカル画像が 出ない({loaded}枚)")
    else:
        t.ok(emoji >= 3, "画像が ないのに 絵文字に ならない")


@scenario("g6_u1: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    make_profile(t)
    t.click("#btn-make")
    t.click("#btn-check")
    # ろくおん: お手本の 画面に ある
    t.expect_visible("#rec-model .app-rec")
    t.click("#rec-model .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-model .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-model .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-model .app-rec-play').disabled", timeout=4000)
    log = t.click_say("#rec-model .app-rec-model")
    t.eq(len(log), 6, "お手本は カードの 6文")
    # 黒板モード / 使い方
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click(".app-board-btn")
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    # 先生用せってい: すきなものに volleyball を 足し、soccer を けした URL
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g6_u1_profile', l:{ likes:[
        ['volleyball', 'volleyball.jpg', '🏐'], ['music'], ['pizza'] ] } })""")
    t.open("apps/g6_u1_profile.html#cfg=" + enc)
    t.click("#mode-make")
    likes = t.js("() => [...document.querySelectorAll('#f-likes .chip')].map(c => c.dataset.en)")
    t.eq(likes, ["volleyball", "music", "pizza"], "すきなもの が 先生の リストに")
    t.eq(t.count("#f-country .chip"), 12, "国は さいしょの まま")
    t.expect_text(".app-cfg-btn", "使用中")
    # けした soccer を すきな ともだちも 絵が 出る(だれのカード?)
    t.click("#btn-home")
    t.click("#mode-guess")
    t.ok(t.count("#friends .friend .fa") >= 32, "ともだちの 絵が 欠ける")
    t.expect_no_speech("新部品")


@scenario("g6_u2: じぶんの学校生活→くらべる→インタビュー", mic=True)
def _(t):
    t.open("apps/g6_u2_schoollife.html")
    t.expect_no_speech("起動")
    # 使い方: 旧式モーダルは なく、キットの ボタンが ヘッダに 1つ
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header #btn-app-help"), 1, "❓ 使い方 ボタン")
    t.click("#btn-app-help")
    t.expect_text(".app-help-modal .app-help-title", "このアプリの使い方")
    t.expect_text(".app-help-body", "ペアで インタビュー")
    t.page.keyboard.press("Escape")
    t.wait(250)

    t.click("#mode-mine")
    t.click('#f-transport .chip[data-en="by bike"]')
    t.click('#f-freq .chip[data-en="usually"]')
    t.click('#f-activity .chip[data-en="read books"]')
    t.click('#f-day .chip[data-en="Fridays"]')
    t.expect_no_speech("材料えらび")
    t.click("#btn-make")
    t.expect_visible("#scr-try")
    t.click("#btn-check")
    t.expect_text("#my-lines", "I usually read books on Fridays.")
    t.click_say("#my-lines .lc-line", nth=0, expect="I usually go to school by bike.")
    t.click(".friend-tab[data-i='2']")
    t.expect_text("#same-note", "Mei")   # Mei も by bike
    t.expect_visible("#rec-mine .app-rec")
    log = t.click_say("#rec-mine .app-rec-model")
    t.eq(log, ["I usually go to school by bike.", "I usually read books on Fridays.", "How is your school life?"], "お手本")
    t.check_390()
    t.click("#btn-again-try")
    t.ok(t.text("#retry-mission").startswith("🎯"), "ミッション")

    t.click("#btn-home")
    t.click("#mode-iv")
    t.ok(t.js("() => document.getElementById('btn-iv-make').disabled"), "はじめから つくれる")
    t.fill("#iv-who", "aya")
    t.click("#iv-name .hs[data-h=She]")
    for q, en in enumerate(["by train", "play soccer", "sometimes", "Mondays"]):
        t.click(f"#iv-qs .iv-q:nth-child({q + 1}) .chip[data-en='{en}']")
    t.click_say("#iv-qs .say", nth=1, expect="What do you do after school?")
    t.expect_no_speech("インタビュー")
    t.click("#btn-iv-make")
    t.expect_text("#iv-head", "AYA")
    lines = t.js("() => [...document.querySelectorAll('#iv-lines .iv-line .txt')].map(e => e.textContent)")
    t.eq(lines, ["This is Aya.", "She usually goes to school by train.", "She sometimes plays soccer on Mondays."], "しょうかい文")
    t.click_say("#iv-lines .say", nth=2, expect="She sometimes plays soccer on Mondays.")
    log = t.click_say("#btn-iv-say")
    t.eq(log, lines, "ぜんぶ きく")
    t.click("#btn-iv-clear")
    t.eq(t.js("() => document.getElementById('iv-who').value"), "", "名前が のこる")
    t.ok(t.js("() => document.querySelector('#iv-name .hs[data-h=She]').classList.contains('on')"), "She が のこらない")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u2: 先生用せってい(活動を 足すと 3人称を おぎなう)")
def _(t):
    t.open("apps/g6_u2_schoollife.html")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g6_u2_schoollife', l:{
        activity:[['play soccer'], ['study English', 'study.jpg', '📘'], ['watch TV', '', '📺', 'watches TV']] } })""")
    t.open("apps/g6_u2_schoollife.html#cfg=" + enc)
    t.click("#mode-iv")
    t.eq(t.js("() => [...document.querySelectorAll('#iv-qs .iv-q:nth-child(2) .chip')].map(c => c.dataset.en)"),
         ["play soccer", "study English", "watch TV"], "活動の リスト")
    t.fill("#iv-who", "Ken")
    for q, en in enumerate(["by bus", "study English", "always", "Sundays"]):
        t.click(f"#iv-qs .iv-q:nth-child({q + 1}) .chip[data-en='{en}']")
    t.click("#btn-iv-make")
    t.expect_text("#iv-lines", "He always studies English on Sundays.")
