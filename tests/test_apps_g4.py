"""4年生アプリの 操作シナリオ(共通キットへの 載せ替えの 回帰基準)。

どの シナリオも 次を たしかめる:
  - 画面を すすめても、🔊 / data-say 以外で 勝手に しゃべらない
  - 🔊 を おすと 期待した 英文を 読む
  - 390px 幅で 横スクロールしない
  - JS エラーが 出ない(harness が 自動で 見る)
"""
from harness import scenario


# ================================================================
# 4年 Unit 2 天気とコーデ(主な 流れは tests/test_apps.py にも ある)
# ================================================================
@scenario("g4_u2: 合わない服の ヒント→紹介モード→きろくから 紹介", height=1500)
def _(t):
    t.open("apps/g4_u2_weather.html")
    st = lambda: t.js("() => window.__weatherState()")  # noqa: E731
    # コーデが ないまま「紹介する」→ 案内が 出て 天気えらびへ
    t.click("#mode-intro")
    t.eq(st()["screen"], "weather", "コーデ なしで 紹介 → 天気えらび")
    t.js("() => AppUI.hideHelp()")
    t.wait(200)
    t.click('#weather-row .w-wcard[data-wid="snowy"]')
    t.expect_text("#w-scene-cap", "It's snowy.")
    # 雪の日に T シャツ → やさしい ヒント(×ではない)
    t.click('#w-pal [data-cid="tshirt"] .w-fword')
    t.click("#btn-dress-done")
    t.expect_text("#dress-msg", "a coat の ほうが あたたかい かも!")
    t.eq(st()["screen"], "dress", "1回目は すすまない")
    # コートを きると 同じ body スロットが 入れかわる
    t.click('#w-pal [data-cid="coat"] .w-fword')
    t.click('#w-pal [data-cid="scarf"] .w-fword')
    t.eq(st()["worn"], {"body": "coat", "neck": "scarf"}, "入れかえ")
    t.click("#btn-dress-clear")
    t.eq(st()["worn"], {}, "ぜんぶ ぬぐ")
    t.click('#w-pal [data-cid="coat"] .w-fword')
    t.click('#w-pal [data-cid="boots"] .w-fword')
    t.click("#btn-dress-done")
    t.page.wait_for_function("() => window.__weatherState().screen === 'play'", timeout=4000)
    t.js("() => AppUI.hideCelebrate()")
    for _i in range(4):
        t.click("#btn-draw")
        t.ok(st()["play"] in ("cards", "read", "draw", "snowman"), f"雪の あそびでない: {st()['play']}")
    t.click("#btn-to-intro")
    lines = t.js("() => [...document.querySelectorAll('#intro-wear-list .w-intro-line span')].map(e => e.textContent)")
    t.eq(lines, ["I wear boots.", "I wear a coat."], "着ている 服の 文(足→体の 順)")
    t.click("#btn-intro-retry")
    t.expect_text("#intro-result", "もういちど")
    t.eq(st()["saved"], 1, "紹介画面で 1回 ほぞん")
    # モードせんたく → 紹介(いまの コーデが ある)
    t.click("#btn-home")
    t.click("#mode-intro")
    t.eq(st()["screen"], "intro", "いまの コーデで 紹介")
    t.eq(st()["saved"], 1, "2回 ほぞん しない")
    # 読みこみなおし → きろくから 紹介
    t.open("apps/g4_u2_weather.html")
    t.click("#mode-saved")
    t.eq(t.count("#saved-grid .w-saved"), 1, "きろくが のこる")
    t.expect_text("#saved-grid .w-saved-wlabel", "snowy")
    t.click("#saved-grid .w-saved .app-big-btn")
    t.eq(st()["screen"], "intro", "きろくから 紹介")
    t.eq(st()["worn"], {"body": "coat", "feet": "boots"}, "きろくの コーデ")
    t.click("#btn-home")
    t.click("#mode-dress")
    t.click("#btn-random-weather")
    t.eq(st()["screen"], "dress", "ランダム天気")
    t.eq(st()["worn"], {}, "天気を かえると ぬぐ")
    t.expect_no_speech("最後")
    t.check_390()


def drag(t, src_sel, dst_sel, fy=0.5):
    src = t.page.locator(src_sel).bounding_box()
    dst = t.page.locator(dst_sel).bounding_box()
    sx, sy = src["x"] + src["width"] / 2, src["y"] + src["height"] / 2
    dx, dy = dst["x"] + dst["width"] / 2, dst["y"] + dst["height"] * fy
    t.page.mouse.move(sx, sy)
    t.page.mouse.down()
    for k in range(1, 11):
        t.page.mouse.move(sx + (dx - sx) * k / 10, sy + (dy - sy) * k / 10)
    t.page.mouse.up()
    t.wait(200)


@scenario("g4_u2: 新部品(白ぬき・ろくおん・黒板・使い方・絵カード名)", mic=True, height=1500)
def _(t):
    reqs = []
    t.page.on("request", lambda r: reqs.append(r.url) if "PictureDictionary" in r.url else None)
    t.open("apps/g4_u2_weather.html")
    st = lambda: t.js("() => window.__weatherState()")  # noqa: E731
    # 白ぬきは キットの フィルタだけ(独自の #w-white-out は ない)
    t.eq(t.count("#w-white-out"), 0, "独自の 白ぬきフィルタが のこっている")
    t.eq(t.count("#app-white-out"), 1, "キットの 白ぬきフィルタ")
    # 使い方: 既存の ? ボタンから キットの モーダル
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "先生用")
    t.expect_text(".app-help-body", "ろくおん")
    t.page.keyboard.press("Escape")
    t.wait(200)
    t.click("#mode-dress")
    t.click('#weather-row .w-wcard[data-wid="snowy"]')
    t.wait(600)
    # 絵カードが まだ ない 服も ファイル名を さしている(画像が なければ 絵文字)
    for f in ["boots.jpg", "raincoat.jpg", "coat.jpg", "gloves.jpg", "scarf.jpg", "sunglasses.jpg", "swimsuit.jpg"]:
        t.ok(any(u.endswith("/" + f) for u in reqs), f"{f} を 読みにいかない")
    emo = t.js("() => document.querySelector('#w-pal [data-cid=boots] .w-fimg').textContent.trim()")
    has_img = t.js("() => { const i = document.querySelector('#w-pal [data-cid=boots] img');"
                   " return !!(i && i.complete && i.naturalWidth); }")
    t.ok(has_img or emo == "👢", f"boots が 絵にも 絵文字にも ならない: {emo!r}")
    # 黒板モード(ズーム中も ドラッグで きせられる)
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click('#w-pal [data-cid="coat"] .w-fword')
    drag(t, '#w-pal [data-cid="scarf"]', "#w-charstage-wrap .w-charstage", 0.4)
    t.eq(st()["worn"], {"body": "coat", "neck": "scarf"}, "黒板モードで ドラッグ")
    t.ok(t.js("() => document.querySelector('#w-charstage-wrap .w-slot[data-slot=body] .app-card-art')"
              ".classList.contains('keyed')"), "keyed が ない")
    t.click(".app-board-btn")
    t.click("#btn-dress-done")
    t.page.wait_for_function("() => window.__weatherState().screen === 'play'", timeout=4000)
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-draw")
    play = t.js("() => document.querySelector('#play-card .w-pl-row span').textContent")
    t.click_say("#play-card .w-say", expect=play)
    t.click("#btn-to-intro")
    # ろくおん: 紹介画面。お手本は 天気・服・あそびの 文
    t.expect_visible("#rec-intro .app-rec")
    t.expect_no_speech("紹介画面")
    t.click("#rec-intro .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-intro .app-rec').dataset.state === 'recording'",
                             timeout=4000)
    t.wait(400)
    t.click("#rec-intro .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-intro .app-rec-play').disabled", timeout=4000)
    log = t.click_say("#rec-intro .app-rec-model")
    t.eq(log, ["It's snowy.", "I wear a coat.", "I wear a scarf.", play], "お手本")
    t.click_say("#intro-wear-list .w-say", nth=1, expect="I wear a scarf.")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u2: 先生用せってい(服・あそびを 足す/けす)", height=1500)
def _(t):
    # まず さいしょの リストで 雪の コーデを ほぞん(あとで けされる coat を 着る)
    t.open("apps/g4_u2_weather.html")
    t.click("#mode-dress")
    t.click('#weather-row .w-wcard[data-wid="snowy"]')
    t.click('#w-pal [data-cid="coat"] .w-fword')
    t.click("#btn-dress-done")
    t.page.wait_for_function("() => window.__weatherState().screen === 'play'", timeout=4000)
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-to-intro")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u2_weather', l:{
        clothes:[ ['a cap'], ['a hat', 'hat.jpg', '👒', 'head', 'sunny, cloudy', 'rainy'], ['boots'], ['a sweater', '', '🧶'] ],
        plays:[ ["Let's play tag!"], ["Let's swim!", 'swim.jpg', '🏊', 'sunny'] ] } })""")
    t.open("apps/g4_u2_weather.html#cfg=" + enc)
    st = lambda: t.js("() => window.__weatherState()")  # noqa: E731
    t.expect_text(".app-cfg-btn", "使用中")
    # きろく: けされた coat も 絵が 出る
    t.click("#mode-saved")
    t.eq(t.count("#saved-grid .w-saved .w-slot.filled"), 1, "けされた 服の きろく")
    t.click("#btn-saved-make")
    t.click('#weather-row .w-wcard[data-wid="sunny"]')
    t.eq(t.js("() => [...document.querySelectorAll('#w-pal [data-cid]')].map(c => c.dataset.cid)"),
         ["cap", "a hat", "boots", "a sweater"], "服の パレット")
    t.click('#w-pal [data-cid="a hat"] .w-fword')
    t.click('#w-pal [data-cid="a sweater"] .w-fword')
    t.eq(st()["worn"], {"head": "a hat", "body": "a sweater"}, "足した 服の きる ところ")
    t.click("#btn-dress-done")
    t.page.wait_for_function("() => window.__weatherState().screen === 'play'", timeout=4000)
    t.js("() => AppUI.hideCelebrate()")
    for _i in range(5):
        t.click("#btn-draw")
        t.ok(st()["play"] in ("tag", "Let's swim!"), f"先生の あそびでない: {st()['play']}")
    t.click("#btn-to-intro")
    t.eq(t.js("() => [...document.querySelectorAll('#intro-wear-list .w-intro-line span')].map(e => e.textContent)"),
         ["I wear a sweater.", "I wear a hat."], "紹介の 文")
    # 雨の日に hat(あわない)→ ヒントは リストに ある 服だけ(umbrella は けされた)
    t.click("#btn-intro-newweather")
    t.click('#weather-row .w-wcard[data-wid="rainy"]')
    t.click('#w-pal [data-cid="a hat"] .w-fword')
    t.click("#btn-dress-done")
    t.expect_text("#dress-msg", "boots の ほうが")
    # 壊れた cfg は だまって 既定に もどる
    t.open("apps/g4_u2_weather.html#cfg=zzzz")
    t.click("#mode-dress")
    t.click('#weather-row .w-wcard[data-wid="sunny"]')
    t.eq(t.count("#w-pal [data-cid]"), 10, "既定の 服")
    t.expect_no_speech("最後")
