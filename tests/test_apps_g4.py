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
    # 天気の 粒の 範囲(--fx-w)は CSS px(zoom の 分を わる)。切りかえの 通知(onChange)で 測りなおす
    fxw = t.js("() => { const c = document.getElementById('w-scene-fx');"
               " return [parseFloat(c.style.getPropertyValue('--fx-w')), c.offsetWidth]; }")
    t.ok(abs(fxw[0] - fxw[1]) <= 1, f"黒板モードで --fx-w が ずれる: {fxw}")
    t.click('#w-pal [data-cid="coat"] .w-fword')
    drag(t, '#w-pal [data-cid="scarf"]', "#w-charstage-wrap .w-charstage", 0.4)
    t.eq(st()["worn"], {"body": "coat", "neck": "scarf"}, "黒板モードで ドラッグ")
    # 紙の白は「外がわから つながる 白だけ」を すかす(できないときは keyed の フィルタに もどる)
    t.ok(t.js("() => { const a = document.querySelector('#w-charstage-wrap .w-slot[data-slot=body] .app-card-art');"
              " const i = a.querySelector('img');"
              " return a.classList.contains('keyed') || !i || i.hasAttribute('data-cut-src'); }"), "白ぬきが ない")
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


# ================================================================
# 4年 Unit 3 曜日タイムテーブル
# ================================================================
QUIZ_ANSWER_JS = """() => {
  const cells = [...document.querySelectorAll('#cal-grid .cal-cell')];
  const i = cells.findIndex(c => c.classList.contains('target'));
  return ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][(i - 7) % 7];
}"""


def days_build(t):
    """1週間を つくる: タップ と ドラッグで 3つ おく"""
    st = lambda: t.js("() => window.__daysState()")  # noqa: E731
    t.click("#mode-build")
    t.eq(t.count("#week-grid .d-day"), 7, "曜日カード")
    # 活動を えらばずに 曜日を タップ → 案内
    t.click('#week-grid .d-day[data-day="0"] .d-day-head')
    t.expect_text("#week-msg", "まず 下の 活動カードを")
    t.click('#pal-grid .d-pal-card[data-aid="soccer"] .d-pal-word')
    t.eq(st()["selectedActivity"], "soccer", "タップで えらぶ")
    t.click('#week-grid .d-day[data-day="0"] .d-day-head')
    t.click('#week-grid .d-day[data-day="2"] .d-day-head')
    t.click('#pal-grid .d-pal-card[data-aid="piano"] .d-pal-word')
    t.click('#week-grid .d-day[data-day="0"] .d-day-head')
    t.eq(st()["week"][0], ["soccer", "piano"], "月曜に 2つ")
    # ドラッグで おく(read を 金曜へ)
    src = t.page.locator('#pal-grid .d-pal-card[data-aid="read"]').bounding_box()
    dst = t.page.locator('#week-grid .d-day[data-day="4"]').bounding_box()
    sx, sy = src["x"] + src["width"] / 2, src["y"] + src["height"] / 2
    dx, dy = dst["x"] + dst["width"] / 2, dst["y"] + dst["height"] / 2
    t.page.mouse.move(sx, sy)
    t.page.mouse.down()
    for k in range(1, 11):
        t.page.mouse.move(sx + (dx - sx) * k / 10, sy + (dy - sy) * k / 10)
    t.page.mouse.up()
    t.wait(200)
    t.eq(st()["week"][4], ["read"], "ドラッグで おく")
    t.eq(st()["weekCount"], 4, "おいた かず")
    t.expect_text("#week-count", "4")
    # ✕ で けす
    t.click('#week-grid .d-day[data-day="2"] .d-chip-x')
    t.eq(st()["week"][2], [], "✕ で けす")
    t.click_say('#pal-grid .d-pal-card[data-aid="swim"] .d-pal-say', expect="swim")
    t.ok(st()["selectedActivity"] in ("piano", None), "🔊 で えらばれて しまう")
    t.expect_no_speech("1週間を つくる")


@scenario("g4_u3: 1週間を つくる→はっぴょう→クイズ→あてっこ", height=1400)
def _(t):
    t.open("apps/g4_u3_days.html")
    st = lambda: t.js("() => window.__daysState()")  # noqa: E731
    t.expect_no_speech("起動")
    days_build(t)
    t.check_390()
    t.click("#btn-present")
    t.eq(st()["screen"], "present", "はっぴょう画面")
    lines = t.js("() => [...document.querySelectorAll('#present-list .d-present-line span')].map(e => e.textContent)")
    t.eq(lines, ["I play soccer on Mondays.", "I play the piano on Mondays.", "I read books on Fridays."], "はっぴょう文")
    t.click("#fav-row .d-fav-btn", nth=4)
    lines = t.js("() => [...document.querySelectorAll('#present-list .d-present-line span')].map(e => e.textContent)")
    t.eq(lines[0], "I like Fridays!", "すきな 曜日の 文")
    t.ok(t.js("() => document.querySelector('#present-list .d-present-line').classList.contains('fav')"), "fav の 見た目")
    t.expect_no_speech("はっぴょう(文は 子どもが 言う)")
    t.click_say("#present-list .d-say", nth=1, expect="I play soccer on Mondays.")
    log = t.click_say("#btn-speak-all")
    t.eq(log, lines, "ぜんぶ きく")
    t.check_390()
    # 読みこみなおしても 1週間は のこる
    t.open("apps/g4_u3_days.html")
    t.eq(st()["weekCount"], 3, "ほぞん")

    # クイズ 5もん(1もんめは わざと まちがえる)
    t.click("#mode-quiz")
    t.click("#btn-quiz5")
    t.click_say("#btn-quiz-hear-question", expect="What day is it?")
    for q in range(5):
        ans = t.js(QUIZ_ANSWER_JS)
        if q == 0:
            t.page.locator("#day-opts .d-day-opt").filter(has_not_text=ans).first.click()
            t.expect_text("#quiz-msg", "❌")
        t.page.locator("#day-opts .d-day-opt", has_text=ans).first.click()
        t.expect_text("#quiz-msg", "It's " + ans)
        if q == 0:
            t.click_say("#btn-quiz-hear-answer", expect="It's " + ans + "!")
        t.wait(1500)
    t.eq(st()["quiz"]["score"], 5, "せいかい")
    t.eq(st()["quiz"]["maxCombo"], 4, "コンボ")
    t.expect_text("#quiz-msg", "5もん中 5もん せいかい")
    t.js("() => AppUI.hideCelebrate()")

    # あてっこ(じぶんの 時間割)
    t.click("#btn-home")
    t.click("#mode-pair")
    t.click("#btn-pair-setup-own")
    t.eq(st()["screen"], "pair", "あてっこ")
    t.ok(st()["pair"]["hidden"], "時間割が はじめから 見えている")
    t.click("#btn-pair-eye")
    t.ok(not st()["pair"]["hidden"], "👀 みせる")
    t.click("#btn-pair-eye")
    t.expect_hidden("#pair-answer-row")
    t.click("#pair-act-grid .d-pair-act", nth=0)   # soccer
    t.click("#pair-day-grid .d-pair-day", nth=0)   # Monday
    t.expect_text("#pair-question", "Do you have soccer on Mondays?")
    t.expect_no_speech("あてっこ(しつもんは 子どもが 言う)")
    t.click_say("#pair-word-say", expect="soccer")
    t.click("#btn-pair-yes")
    t.expect_text("#pair-result", "あたり")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-pair-next")
    t.click("#pair-act-grid .d-pair-act", nth=8)   # reading time
    t.click("#pair-day-grid .d-pair-day", nth=1)   # Tuesday
    t.click("#btn-pair-yes")
    t.expect_text("#pair-result", "ざんねん")
    t.eq(st()["pair"]["asked"], 2, "たずねた")
    t.eq(st()["pair"]["correct"], 1, "あたった")
    t.click("#btn-pair-random")
    t.ok(st()["pair"]["curAct"] is not None, "ランダム")
    t.check_390()
    # れんしゅう用
    t.click("#btn-home")
    t.click("#mode-pair")
    t.click("#btn-pair-setup-practice")
    t.eq(st()["pair"]["asked"], 0, "れんしゅう用")
    t.expect_no_speech("最後")


def rec_roundtrip(t, box):
    """ろくおん → とめる → じぶんの声が 押せる まで"""
    t.expect_visible(box + " .app-rec")
    t.click(box + " .app-rec-btn", wait=300)
    t.page.wait_for_function(f"() => document.querySelector('{box} .app-rec').dataset.state === 'recording'",
                             timeout=4000)
    t.wait(400)
    t.click(box + " .app-rec-btn", wait=400)
    t.page.wait_for_function(f"() => !document.querySelector('{box} .app-rec-play').disabled", timeout=4000)


def help_and_board(t, help_sel="#btn-help"):
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.click(help_sel)
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "先生用")
    t.expect_text(".app-help-body", "ろくおん")
    t.page.keyboard.press("Escape")
    t.wait(200)
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")


@scenario("g4_u3: 新部品(ろくおん・黒板・使い方)", mic=True, height=1400)
def _(t):
    t.open("apps/g4_u3_days.html")
    help_and_board(t)
    days_build(t)          # 黒板モードの まま つくる(ドラッグも)
    # 黒板モード: 月曜の チップを ドラッグで ならべかえ(うごかしている チップは ゆびに ついてくる)
    chip = t.page.locator('#week-grid .d-day[data-day="0"] .d-chip').nth(0)
    b0 = chip.bounding_box()
    sx, sy = b0["x"] + b0["width"] / 3, b0["y"] + b0["height"] / 2
    t.page.mouse.move(sx, sy)
    t.page.mouse.down()
    for k in range(1, 4):
        t.page.mouse.move(sx, sy + 10 * k)
    t.wait(250)   # transform の transition(.12s)を まつ
    moved = t.page.locator('#week-grid .d-day[data-day="0"] .d-chip').nth(0).bounding_box()["y"] - b0["y"]
    t.ok(abs(moved - 30) < 6, f"ドラッグ中の チップが ゆびと ずれる: {moved}px")
    t.page.mouse.move(sx, sy + b0["height"] * 1.5)
    t.page.mouse.up()
    t.wait(200)
    t.eq(t.js("() => window.__daysState().week[0]"), ["piano", "soccer"], "黒板モードで ならべかえ")
    t.click(".app-board-btn")
    t.click("#btn-present")
    rec_roundtrip(t, "#rec-present")
    log = t.click_say("#rec-present .app-rec-model")
    t.eq(log, ["I play the piano on Mondays.", "I play soccer on Mondays.", "I read books on Fridays."], "お手本(ならべかえ後)")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u3: 先生用せってい(活動を 足す/けす)")
def _(t):
    t.open("apps/g4_u3_days.html")
    st = lambda: t.js("() => window.__daysState()")  # noqa: E731
    t.js("() => localStorage.setItem('g4u3_days_week_v1', JSON.stringify([['soccer'],[],[],[],[],[],[]]))")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u3_days', l:{
        acts:[ ['play the piano'], ['play baseball', 'baseball.jpg', '⚾'], ['dance', '', '💃', 'dance class'] ] } })""")
    t.open("apps/g4_u3_days.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-build")
    t.eq(t.js("() => [...document.querySelectorAll('#pal-grid .d-pal-card')].map(c => c.dataset.aid)"),
         ["piano", "play baseball", "dance"], "活動カード")
    # けされた soccer も ほぞんした 1週間には のこる
    t.expect_text('#week-grid .d-day[data-day="0"]', "play soccer")
    t.click('#pal-grid .d-pal-card[data-aid="play baseball"] .d-pal-word')
    t.click('#week-grid .d-day[data-day="1"] .d-day-head')
    t.click('#pal-grid .d-pal-card[data-aid="dance"] .d-pal-word')
    t.click('#week-grid .d-day[data-day="2"] .d-day-head')
    t.eq(st()["week"], [["soccer"], ["play baseball"], ["dance"], [], [], [], []], "1週間")
    t.click("#btn-present")
    t.eq(t.js("() => [...document.querySelectorAll('#present-list .d-present-line span')].map(e => e.textContent)"),
         ["I play soccer on Mondays.", "I play baseball on Tuesdays.", "I dance on Wednesdays."], "はっぴょう文")
    t.click("#btn-home")
    t.click("#mode-pair")
    t.click("#btn-pair-setup-own")
    t.eq(t.js("() => [...document.querySelectorAll('#pair-act-grid .d-pair-act-word')].map(e => e.textContent)"),
         ["piano", "play baseball", "dance class"], "あてっこの ことば")
    t.click("#pair-act-grid .d-pair-act", nth=2)
    t.click("#pair-day-grid .d-pair-day", nth=2)
    t.expect_text("#pair-question", "Do you have dance class on Wednesdays?")
    t.click("#btn-pair-yes")
    t.expect_text("#pair-result", "あたり")
    t.expect_no_speech("最後")


# ================================================================
# 4年 Unit 4 なんじ なにをする? 時計
# ================================================================
def clock_num(t, svg, h):
    t.page.locator(f"#{svg} .ck-num[data-h='{h}'] text").dispatch_event("pointerdown")
    t.wait(60)


def clock_myday(t):
    """わたしの1日時計: カードを おいて しょうかいまで"""
    st = lambda: t.js("() => window.__clockState()")  # noqa: E731
    t.click("#btn-home")
    t.click("#mode-myday")
    t.click("#myday-done")
    t.expect_visible("#myday-msg")
    t.click('#myday-pal .ck-pcard[data-id="wake"] .ck-pword')
    t.eq(st()["myday"]["held"], "wake", "カードを えらぶ")
    t.click('#myday-ringwrap .ck-slot[data-h="6"]')
    t.expect_text("#myday-info", "I get up at 6:00.")
    t.click_say("#myday-info .app-big-btn.blue", expect="I get up at 6:00.")
    t.click('#myday-pal .ck-pcard[data-id="breakfast"] .ck-pword')
    t.click('#myday-ringwrap .ck-slot[data-h="7"]')
    t.click("#myday-pm")
    t.click('#myday-pal .ck-pcard[data-id="bed"] .ck-pword')
    t.click('#myday-ringwrap .ck-slot[data-h="9"]')
    t.eq(st()["myday"]["plan"], {"AM": {"6": "wake", "7": "breakfast"}, "PM": {"9": "bed"}}, "1日の 計画")
    t.click_say('#myday-pal .ck-pcard[data-id="tv"] .ck-say', expect="It's TV time.")
    t.eq(st()["myday"]["held"], None, "🔊 で えらばれて しまう")
    t.expect_no_speech("1日時計")
    t.click("#myday-done")
    t.eq(st()["screen"], "mydayIntro", "しょうかい画面")
    return ["I get up at 6:00.", "I eat breakfast at 7:00.", "I go to bed at 9:00."]


@scenario("g4_u4: うごかす→1日時計→きろく→こうはくせん→クイズ", height=1400)
def _(t):
    t.open("apps/g4_u4_clock.html")
    st = lambda: t.js("() => window.__clockState()")  # noqa: E731
    t.expect_no_speech("起動")
    t.click("#mode-free")
    t.expect_text("#free-digital", "8:00 AM")
    t.expect_text("#free-actphrase", "It's school time.")
    t.click("#free-next")
    t.expect_text("#free-digital", "9:00 AM")
    t.expect_text("#free-actphrase", "It's nine o'clock.")
    clock_num(t, "free-svg", 7)
    t.click("#free-pm")
    t.expect_text("#free-actphrase", "It's TV time.")
    t.expect_no_speech("とけいを うごかす")
    t.click_say("#free-say", expect="It's seven o'clock. It's TV time.")
    t.check_390()

    sentences = clock_myday(t)
    got = t.js("() => [...document.querySelectorAll('#intro-list .ck-infosentence')].map(e => e.textContent)")
    t.eq(got, sentences, "しょうかい文")
    t.eq(st()["myday"]["saved"], 1, "ほぞん")
    t.expect_no_speech("しょうかい画面")
    t.click_say("#intro-list .ck-say", nth=2, expect="I go to bed at 9:00.")
    t.reset_speech()
    t.click("#intro-say-all")
    t.wait(3800)
    t.eq(t.spoken(), sentences, "ぜんぶ きく")
    t.reset_speech()
    t.check_390()
    t.click("#btn-intro-saved")
    t.eq(t.count("#saved-grid .ck-savedcard .ck-savedchip"), 3, "きろくの カード")
    t.click("#btn-saved-new")
    t.eq(st()["screen"], "myday", "きろく → つくる")
    t.click("#myday-fill")
    t.eq(len(st()["myday"]["plan"]["AM"]) + len(st()["myday"]["plan"]["PM"]), 12, "サンプル")
    t.click("#myday-clear")
    t.eq(st()["myday"]["plan"], {"AM": {}, "PM": {}}, "ぜんぶ けす")

    # こうはくせん
    t.click("#btn-home")
    t.click("#mode-battle")
    tg = st()["battle"]["target"]
    t.expect_text("#battle-target-sub", tg["label"])
    t.click_say("#battle-say", expect=tg["phrase"])
    t.click("#battle-white-go")
    if tg["hour"] != 12 or tg["ampm"] != "AM":
        t.expect_text("#battle-msg", "しろチーム、もういちど")
    clock_num(t, "battle-red-svg", tg["hour"])
    t.click("#battle-red-" + tg["ampm"].lower())
    t.click("#battle-red-go")
    t.eq(st()["battle"]["score"]["red"], 1, "あかの とくてん")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#battle-next")
    t.click("#battle-reset")
    t.eq(st()["battle"]["score"], {"red": 0, "white": 0}, "リセット")
    t.check_390()

    # クイズ 5もん(2もんめは まちがえる)
    t.click("#btn-home")
    t.click("#mode-quiz")
    t.click("#quiz-pick-5")
    for i in range(5):
        q = st()["quiz"]["list"][i]
        if q["type"] == "listen":
            t.expect_visible("#quiz-listen-btn")
            t.click_say("#quiz-listen-btn", expect=q["item"]["phrase"])
        else:
            t.expect_text("#quiz-qcard", q["item"]["phrase"])
        if i != 1:
            clock_num(t, "quiz-svg", q["item"]["hour"])
            t.click("#quiz-" + q["item"]["ampm"].lower())
        else:
            clock_num(t, "quiz-svg", q["item"]["hour"] % 12 + 1)
        t.click("#quiz-check")
        t.expect_text("#quiz-feedback", "⭕" if i != 1 else "❌")
        t.click("#quiz-check")
    t.eq(st()["quiz"]["score"], 4, "せいかい")
    t.expect_text("#quiz-qcard", "5もんちゅう 4もん せいかい")
    t.js("() => AppUI.hideCelebrate()")
    t.expect_no_speech("最後")


@scenario("g4_u4: 新部品(ろくおん・黒板・使い方)", mic=True, height=1400)
def _(t):
    t.open("apps/g4_u4_clock.html")
    st = lambda: t.js("() => window.__clockState()")  # noqa: E731
    help_and_board(t)
    # 黒板モード(ズーム中)でも はりを ドラッグで 3時に できる
    t.click("#mode-free")
    box = t.page.locator("#free-svg").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    t.page.mouse.move(cx, cy - box["height"] * 0.3)
    t.page.mouse.down()
    t.page.mouse.move(cx + box["width"] * 0.15, cy - box["height"] * 0.2)
    t.page.mouse.move(cx + box["width"] * 0.3, cy)
    t.page.mouse.up()
    t.eq(st()["free"]["hour"], 3, "黒板モードで はりを ドラッグ")
    sentences = clock_myday(t)
    t.click(".app-board-btn")
    rec_roundtrip(t, "#rec-intro")
    log = t.click_say("#rec-intro .app-rec-model")
    t.eq(log, sentences, "お手本")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u4: 先生用せってい(せいかつカードを かえる)")
def _(t):
    t.open("apps/g4_u4_clock.html")
    st = lambda: t.js("() => window.__clockState()")  # noqa: E731
    # けされる カード(wake)を つかった 下書き
    t.js("() => localStorage.setItem('g4u4_clock_draft', JSON.stringify({ AM:{ '6':'wake' }, PM:{} }))")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u4_clock', l:{
        schedule:[ ['Breakfast Time', null, null, '8'], ['Club Time', 'club.jpg', '🎸', '4', 'pm', 'go to my club'],
                   ['Bad Time', '', '❓', 'x'], ['Lunch Time'] ] } })""")
    t.open("apps/g4_u4_clock.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-myday")
    t.eq(t.js("() => [...document.querySelectorAll('#myday-pal .ck-pword')].map(e => e.textContent)"),
         ["Breakfast Time", "Club Time", "Lunch Time"], "せいかつカード(じこくが よめない カードは 出ない)")
    t.eq(t.count('#myday-ringwrap .ck-slot[data-h="6"].filled'), 1, "けされた カードの 下書きも のこる")
    t.click("#myday-fill")
    t.eq(st()["myday"]["plan"], {"AM": {"6": "wake", "8": "breakfast"}, "PM": {"4": "Club Time", "12": "lunch"}},
         "サンプルは 先生の じこく")
    t.click("#myday-done")
    t.eq(t.js("() => [...document.querySelectorAll('#intro-list .ck-infosentence')].map(e => e.textContent)"),
         ["I get up at 6:00.", "I eat breakfast at 8:00.", "I eat lunch at 12:00.", "I go to my club at 4:00."],
         "しょうかい文")
    t.click("#btn-home")
    t.click("#mode-free")
    clock_num(t, "free-svg", 4)
    t.click("#free-pm")
    t.expect_text("#free-actphrase", "It's club time.")
    t.click_say("#free-say", expect="It's four o'clock. It's club time.")
    t.expect_no_speech("最後")


# ================================================================
# 4年 Unit 5 文房具ショップ
# ================================================================
def st_make(t):
    """おすすめセットづくり: タップ・ドラッグで いれて できあがりへ"""
    st = lambda: t.js("() => window.__stationeryState()")  # noqa: E731
    t.click("#mode-make")
    t.click("#btn-done")
    t.expect_text("#make-msg", "いれてから")
    for i in ["pen", "pen", "eraser", "scissors", "notebook"]:
        t.click(f'#make-pal .st-tile[data-id="{i}"] .st-tword')
    # ドラッグで ruler を カゴへ
    drag(t, '#make-pal .st-tile[data-id="ruler"] .st-tword', "#make-basket")
    t.eq(st()["make"], ["pen", "pen", "eraser", "scissors", "notebook", "ruler"], "セット")
    t.expect_text('#make-pal .st-tile[data-id="pen"] .st-badge', "2")
    t.click("#btn-undo")
    t.click('#make-chips .st-chip-x', nth=2)            # notebook を もどす(チップは 棚の 順)
    t.eq(st()["make"], ["pen", "pen", "eraser", "scissors"], "もどす")
    t.click_say('#make-pal .st-tile[data-id="glue"] .st-say', expect="glue stick")
    t.eq(len(st()["make"]), 4, "🔊 で カゴに はいって しまう")
    t.expect_no_speech("セットづくり")
    t.click("#btn-done")
    t.eq(st()["screen"], "done", "できあがり")
    t.js("() => AppUI.hideCelebrate()")
    return ["I have two pens.", "I have an eraser.", "I have scissors."]


@scenario("g4_u5: セットづくり→できあがり→きろく→お店やさん", height=1500)
def _(t):
    t.open("apps/g4_u5_stationery.html")
    st = lambda: t.js("() => window.__stationeryState()")  # noqa: E731
    t.expect_no_speech("起動")
    lines = st_make(t)
    got = t.js("() => [...document.querySelectorAll('#done-list .st-ing-txt')].map(e => e.textContent)")
    t.eq(got, lines, "しょうかい文")
    t.eq(st()["saved"], 1, "ほぞん")
    t.eq(t.count("#done-layer .st-piece"), 4, "カゴの 絵")
    t.expect_no_speech("できあがり")
    t.click_say("#done-list .st-say", nth=0, expect="I have two pens.")
    t.click_say("#btn-say-done", expect="This is my stationery set.")
    t.check_390()
    t.click("#btn-to-saved")
    t.eq(t.count("#saved-grid .st-saved"), 1, "きろく")
    t.expect_text("#saved-grid .st-stxt", "two pens, an eraser, scissors")
    t.click("#saved-grid .st-sdel")
    t.eq(st()["saved"], 0, "きろくを けす")

    # お店やさん
    t.click("#btn-home")
    t.click("#mode-shop")
    o = st()["order"]
    t.ok(o and o["text"].startswith("Do you have"), "お題カード")
    t.expect_text("#order-body .st-osentence", o["text"])
    t.click("#btn-eye")
    t.ok(not st()["orderShown"], "🙈 かくす")
    t.expect_text("#order-body", "かくれています")
    t.click("#btn-eye")
    t.expect_no_speech("お店やさん(お題は 子どもが 言う)")
    t.click_say('.st-line[data-say="Here you are."]', expect="Here you are.")
    t.click_say(".st-line[data-say]", nth=1, expect="Sorry, I don't have it.")
    t.click("#btn-serve")
    t.expect_text("#shop-msg", "まだ なにも")
    # うりきれ(お題と ちがう 文房具で)
    out = "crayon" if o["itemId"] != "crayon" else "marker"
    t.click(f'#shop-pal .st-tile[data-id="{out}"] .st-stock')
    t.ok(st()["stock"][out] is False, "うりきれ")
    t.click(f'#shop-pal .st-tile[data-id="{out}"] .st-tword')
    t.expect_text("#shop-msg", "うりきれ")
    t.eq(st()["shop"], [], "うりきれは はいらない")
    for _i in range(o["qty"]):
        t.click(f'#shop-pal .st-tile[data-id="{o["itemId"]}"] .st-tword')
    t.eq(len(st()["shop"]), o["qty"], "カゴに いれる")
    t.click("#btn-serve")
    t.expect_visible("#judge")
    t.click("#btn-ok")
    t.eq(st()["score"], 1, "できた数")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-next")
    t.eq(st()["shop"], [], "つぎの おきゃくさんで カゴが からに")
    t.click("#btn-sorry")
    t.expect_text("#judge-sub", "Sorry")
    t.click("#btn-ng")
    t.expect_text("#shop-msg", "もう いちど")
    t.click("#btn-neworder")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u5: 新部品(ろくおん・黒板・使い方)", mic=True, height=1500)
def _(t):
    t.open("apps/g4_u5_stationery.html")
    help_and_board(t)
    lines = st_make(t)            # 黒板モードの まま(ドラッグも)
    t.click(".app-board-btn")
    rec_roundtrip(t, "#rec-done")
    log = t.click_say("#rec-done .app-rec-model")
    t.eq(log, ["This is my stationery set."] + lines, "お手本")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u5: 先生用せってい(文房具・色を かえる)")
def _(t):
    t.open("apps/g4_u5_stationery.html")
    st = lambda: t.js("() => window.__stationeryState()")  # noqa: E731
    t.js("() => localStorage.setItem('g4u5_stationery_sets', JSON.stringify([{ id:1, at:'2026-12-01T00:00:00Z', list:['pen','crayon','crayon'] }]))")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u5_stationery', l:{
        stationery:[ ['pen'], ['eraser'], ['stapler', 'stapler.jpg', '📎'], ['glasses', '', '👓', 'glasses', '-'], ['box'] ],
        colors:[ ['white'] ] } })""")
    t.open("apps/g4_u5_stationery.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-saved")
    t.expect_text("#saved-grid .st-stxt", "a pen, two crayons")   # けされた crayon も 文が 出る
    t.eq(t.count("#saved-grid .st-piece"), 3, "けされた 文房具の 絵")
    t.click("#btn-saved-make")
    t.eq(t.js("() => [...document.querySelectorAll('#make-pal .st-tile')].map(e => e.dataset.id)"),
         ["pen", "eraser", "stapler", "glasses", "box"], "棚")
    for i in ["stapler", "stapler", "eraser", "glasses", "box"]:
        t.click(f'#make-pal .st-tile[data-id="{i}"] .st-tword')
    t.click("#btn-done")
    t.js("() => AppUI.hideCelebrate()")
    t.eq(t.js("() => [...document.querySelectorAll('#done-list .st-ing-txt')].map(e => e.textContent)"),
         ["I have an eraser.", "I have two staplers.", "I have glasses.", "I have a box."], "しょうかい文")
    # お題は 先生の 文房具と 色だけ
    t.click("#btn-home")
    t.click("#mode-shop")
    for _i in range(12):
        o = st()["order"]
        t.ok(o["itemId"] in ("pen", "eraser", "stapler", "glasses", "box"), f"お題の 文房具: {o}")
        t.ok(o["color"] in (None, "white"), f"お題の 色: {o}")
        t.click("#btn-neworder")
    t.expect_no_speech("最後")


# ================================================================
# 4年 Unit 6 小文字
# ================================================================
def u6_memory_solo(t):
    st = lambda: t.js("() => window.__u6State()")  # noqa: E731
    t.click("#mode-memory")
    t.click('#mem-player-row .u6-toggle[data-p="1"]')
    t.click("#btn-mem-start")
    t.eq(t.count("#mem-grid .mcard"), 12, "6ペア")
    t.wait(300)
    # グリッドが 画面に おさまる(カードが 横に はみ出さない)
    over = t.js("""() => { const g = document.getElementById('mem-grid'), r = g.getBoundingClientRect();
        return [...g.children].some(c => c.getBoundingClientRect().right > r.right + 2); }""")
    t.ok(not over, "カードが グリッドから はみ出す")
    keys = t.js("() => [...document.querySelectorAll('#mem-grid .mcard')].map(c => c.dataset.key)")
    first = keys[0]
    j = keys.index(first, 1)
    t.click("#mem-grid .mcard", nth=0)
    t.ok(first in t.text("#mem-say-words").lower(), "めくった 文字が 出ない")
    t.click_say("#mem-say-words .u6-say-chip", nth=0, expect=first)
    t.click_say("#mem-grid .mcard.flipped .mcard-say", expect=first)
    t.click("#mem-grid .mcard", nth=j, wait=900)
    t.eq(st()["mem"]["matchedPairs"], 1, "ペアが そろう")
    done = {0, j}
    for i, k in enumerate(keys):
        if i in done:
            continue
        m = next(x for x in range(len(keys)) if x != i and keys[x] == k)
        done |= {i, m}
        t.click("#mem-grid .mcard", nth=i, wait=60)
        t.click("#mem-grid .mcard", nth=m, wait=700)
    t.page.wait_for_function("() => window.__u6State().screen === 'mem-result'", timeout=5000)
    t.expect_text("#mem-result-box", "ぜんぶ そろったね")
    t.js("() => AppUI.hideCelebrate()")


@scenario("g4_u6: 神経衰弱→まぎらわしい文字→タイピング→名前", height=900)
def _(t):
    t.open("apps/g4_u6_lowercase.html")
    st = lambda: t.js("() => window.__u6State()")  # noqa: E731
    t.expect_no_speech("起動")
    u6_memory_solo(t)
    # 2人: まちがえると こうたい
    t.click("#btn-mem-setup2")
    t.click('#mem-player-row .u6-toggle[data-p="2"]')
    t.click("#btn-mem-start")
    keys = t.js("() => [...document.querySelectorAll('#mem-grid .mcard')].map(c => c.dataset.key)")
    other = next(i for i in range(1, len(keys)) if keys[i] != keys[0])
    t.click("#mem-grid .mcard", nth=0, wait=60)
    t.click("#mem-grid .mcard", nth=other, wait=1200)
    t.eq(st()["mem"]["turn"], 1, "こうたい")
    t.expect_text("#mem-turn-text", "プレイヤー2")
    t.expect_no_speech("神経衰弱")
    t.check_390()

    # まぎらわしい文字 8もん(1もんめは まちがえる)
    t.click("#btn-home")
    t.click("#mode-conf")
    t.click('#conf-size-row .u6-toggle[data-n="8"]')
    t.click("#btn-conf-start")
    for q in range(8):
        t.page.wait_for_function(f"() => window.__u6State().conf.idx === {q}", timeout=3000)
        t.wait(80)
        letter = t.js("() => { const e = document.querySelector('#conf-target .u6-conf-letter'); return e ? e.textContent.toLowerCase() : null; }")
        if letter is None:
            log = t.click_say("#conf-target")
            letter = log[-1]
        if q == 0:
            t.page.locator("#conf-opts .u6-conf-opt").filter(has_not_text=letter).first.click()
            t.eq(st()["conf"]["mistakes"], 1, "おてつき")
        t.click(f'#conf-opts .u6-conf-opt[data-letter="{letter}"]', wait=60)
    t.page.wait_for_function("() => window.__u6State().screen === 'conf-result'", timeout=3000)
    t.eq(st()["conf"]["maxCombo"], 8, "コンボ")
    t.expect_text("#conf-result-box", "8もん クリア")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-conf-setup2")
    t.expect_text("#conf-best-hint", "さいこうコンボ: 8")

    # タイピング 10もん(画面の キー と 実物の キー)
    t.click("#btn-home")
    t.click("#mode-type")
    t.click('#type-size-row .u6-toggle[data-n="10"]')
    t.click("#btn-type-start")
    for q in range(10):
        letter = t.text("#type-letter")
        if q == 0:
            t.click_say("#type-say", expect=letter)
            wrong = "a" if letter != "a" else "b"
            t.click(f'#type-kbd .u6-key[data-k="{wrong}"]')
        if q % 2:
            t.page.keyboard.press(letter)
        else:
            t.click(f'#type-kbd .u6-key[data-k="{letter}"]', wait=60)
    t.page.wait_for_function("() => window.__u6State().screen === 'type-result'", timeout=3000)
    t.eq(st()["type"]["miss"], 1, "ミス")
    t.js("() => AppUI.hideCelebrate()")

    # 名前
    t.click("#btn-home")
    t.click("#mode-name")
    t.click("#btn-name-done")
    t.expect_text("#name-msg", "ならべてから")
    for L in "kneta":
        t.click(f'#name-pal .u6-ptile[data-letter="{L}"]', wait=40)
    t.page.keyboard.press("x")
    t.page.keyboard.press("Backspace")
    # e と n を 入れかえ(k n e t a → k e n t a)
    t.click("#name-slots .u6-ntile", nth=1)
    t.click("#name-slots .u6-ntile", nth=2)
    t.eq(st()["name"]["letters"], list("kenta"), "入れかえ")
    t.click_say('#name-pal .u6-ptile[data-letter="q"] .u6-ptile-say', expect="q")
    t.eq(st()["name"]["letters"], list("kenta"), "🔊 で 文字が ふえる")
    t.expect_no_speech("名前")
    t.click_say("#btn-name-hear", expect="k, e, n, t, a")
    t.click("#btn-name-done")
    t.eq(st()["screen"], "name-done", "できあがり")
    t.js("() => AppUI.hideCelebrate()")
    t.click_say("#btn-name-done-hear", expect="k, e, n, t, a")
    t.check_390()
    t.click("#btn-name-to-saved")
    t.eq(t.js("() => document.querySelector('#name-saved-grid .u6-nameplate').textContent"), "kenta", "きろく")
    t.expect_no_speech("最後")


@scenario("g4_u6: 新部品(ろくおん・黒板・使い方)", mic=True, height=900)
def _(t):
    t.open("apps/g4_u6_lowercase.html")
    help_and_board(t)
    u6_memory_solo(t)          # 黒板モードでも カードが グリッドに おさまる
    t.click("#btn-home")
    t.click(".app-board-btn")
    t.click("#mode-name")
    for L in "aya":
        t.click(f'#name-pal .u6-ptile[data-letter="{L}"]', wait=40)
    t.click("#btn-name-done")
    t.js("() => AppUI.hideCelebrate()")
    rec_roundtrip(t, "#rec-name")
    log = t.click_say("#rec-name .app-rec-model")
    t.eq(log, ["a, y, a"], "お手本")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u6: 先生用せってい(まぎらわしい文字の グループ)")
def _(t):
    t.open("apps/g4_u6_lowercase.html")
    st = lambda: t.js("() => window.__u6State()")  # noqa: E731
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u6_lowercase', l:{
        groups:[ ['g q y'], ['x'], ['C, c'] ] } })""")
    t.open("apps/g4_u6_lowercase.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-conf")
    t.click('#conf-size-row .u6-toggle[data-n="8"]')
    t.click("#btn-conf-start")
    for q in range(8):
        t.page.wait_for_function(f"() => window.__u6State().conf.idx === {q}", timeout=3000)
        t.wait(80)
        letter = t.js("() => { const e = document.querySelector('#conf-target .u6-conf-letter'); return e ? e.textContent.toLowerCase() : null; }")
        if letter is None:
            letter = t.click_say("#conf-target")[-1]
        t.ok(letter in ("g", "q", "y"), f"先生の グループに ない 文字: {letter}")
        opts = t.js("() => [...document.querySelectorAll('#conf-opts .u6-conf-opt')].map(b => b.dataset.letter)")
        t.ok({"g", "q", "y"} <= set(opts), f"グループの 文字が 選択肢に ない: {opts}")
        t.click(f'#conf-opts .u6-conf-opt[data-letter="{letter}"]', wait=60)
    t.page.wait_for_function("() => window.__u6State().screen === 'conf-result'", timeout=3000)
    t.eq(st()["conf"]["mistakes"], 0, "おてつき")
    t.js("() => AppUI.hideCelebrate()")
    t.expect_no_speech("最後")


# ================================================================
# 4年 Unit 7 ジュース・ピザ
# ================================================================
def jp_make(t, kind, picks, remove_chip=None):
    """ジュース / ピザを つくって できあがりまで。picks: 材料 id の ならび"""
    st = lambda: t.js("() => window.__jpState()")  # noqa: E731
    t.click("#btn-home")
    t.click("#mode-" + kind)
    t.eq(st()["curType"], kind, "種類")
    t.click("#btn-finish")
    t.expect_text("#make-msg", "いれてから")
    for f in picks:
        t.click(f'#make-pal .j-icard[data-fid="{f}"] .j-iword', wait=60)
    if remove_chip is not None:
        t.click("#make-chips .j-chip-x", nth=remove_chip)
    t.click_say(f'#make-pal .j-icard[data-fid="{picks[0]}"] .j-say')
    t.expect_no_speech("つくる")
    made = st()["make"]
    t.click("#btn-finish")
    t.page.wait_for_function("() => window.__jpState().screen === 'done'", timeout=4000)
    t.js("() => AppUI.hideCelebrate()")
    return made


@scenario("g4_u7: ジュース→ピザ→きろく→お店やさん", height=1500)
def _(t):
    t.open("apps/g4_u7_juicepizza.html")
    st = lambda: t.js("() => window.__jpState()")  # noqa: E731
    t.expect_no_speech("起動")
    made = jp_make(t, "juice", ["apple", "banana", "apple", "kiwi", "grapes", "grapes"], remove_chip=3)
    t.eq(made, ["apple", "banana", "apple", "grapes", "grapes"], "ジュースの 材料(kiwi を もどす)")
    got = t.js("() => [...document.querySelectorAll('#done-list .j-ing-txt')].map(e => e.textContent)")
    t.eq(got, ["two apples", "one banana", "two grapes"], "ジュースの ことば")
    t.eq(t.count("#done-vessel .j-ing"), 5, "うつわの 絵")
    t.click_say("#done-list .j-say", nth=0, expect="two apples")
    t.click_say("#btn-say-done", expect="This is my original juice!")
    t.check_390()
    made = jp_make(t, "pizza", ["tomato", "cheese", "cheese", "corn"])
    got = t.js("() => [...document.querySelectorAll('#done-list .j-ing-txt')].map(e => e.textContent)")
    t.eq(got, ["one tomato", "corn", "cheese"], "ピザの ことば")
    t.click_say("#btn-say-done", expect="This is my original pizza!")
    t.eq(st()["saved"], 2, "ほぞん")
    t.click("#btn-to-saved")
    t.eq(t.count("#saved-grid .j-saved"), 2, "きろく")
    t.expect_text("#saved-grid .j-saved .j-stxt", "one tomato, corn, cheese")
    t.click("#saved-grid .j-sdel")
    t.eq(st()["saved"], 1, "きろくを けす")

    # お店やさん
    t.click("#btn-home")
    t.click("#mode-shop")
    o = st()["order"]
    t.ok(2 <= len(o) <= 3, f"ちゅうもんカード: {o}")
    t.eq(t.count("#order-grid .j-ocard"), len(o), "ちゅうもんカードの 絵")
    t.click("#btn-eye")
    t.ok(not st()["orderShown"], "かくす")
    t.click("#btn-eye")
    t.expect_no_speech("お店やさん")
    t.click_say('.j-line[data-say="What do you want?"]', expect="What do you want?")
    t.click_say('.j-line[data-say="Here you are."]', expect="Here you are.")
    t.click("#btn-serve")
    t.expect_text("#shop-msg", "まだ なにも")
    for x in o:
        for _i in range(x["n"]):
            t.click(f'#shop-pal .j-icard[data-fid="{x["id"]}"] .j-iword', wait=40)
    t.click("#btn-serve")
    t.click("#btn-ok")
    t.eq(st()["score"], 1, "できた かず")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-next")
    t.eq(st()["shop"], [], "つぎ")
    t.click("#shop-type-pizza")
    t.eq(st()["shopType"], "pizza", "ピザやさん")
    t.ok(all(x["id"] in ("tomato", "onion", "pepper", "mushroom", "corn", "sausage", "bacon", "cheese") for x in st()["order"]), "ピザの ちゅうもん")
    t.click('#shop-pal .j-icard[data-fid="onion"] .j-iword')
    t.click("#btn-serve")
    t.click("#btn-ng")
    t.expect_text("#shop-msg", "もう いちど")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u7: 新部品(ろくおん・黒板・使い方)", mic=True, height=1500)
def _(t):
    t.open("apps/g4_u7_juicepizza.html")
    help_and_board(t)
    # 黒板モード(ズーム)でも 乗算合成が 生きている(祖先に transform / filter / opacity / z-index が ない)
    jp_make(t, "pizza", ["tomato", "tomato", "cheese"])
    bad = t.js("""() => { const out = [];
        document.querySelectorAll('#done-vessel .app-card-art.cutout').forEach(a => {
          for (let e = a.parentElement; e && e !== document.body; e = e.parentElement) {
            const s = getComputedStyle(e);
            if (s.transform !== 'none' || s.filter !== 'none' || +s.opacity < 1 ||
                (s.zIndex !== 'auto' && s.position !== 'static')) { out.push(e.className || e.tagName); break; }
          } });
        return out; }""")
    t.eq(bad, [], "cutout の 祖先が スタッキングを つくる")
    t.click(".app-board-btn")
    rec_roundtrip(t, "#rec-done")
    log = t.click_say("#rec-done .app-rec-model")
    t.eq(log, ["This is my original pizza!", "two tomatoes", "cheese"], "お手本")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u7: 先生用せってい(くだもの・トッピングを かえる)", height=1500)
def _(t):
    t.open("apps/g4_u7_juicepizza.html")
    st = lambda: t.js("() => window.__jpState()")  # noqa: E731
    t.js("""() => localStorage.setItem('g4u7_juice_pizza_makes', JSON.stringify([
        { id:1, at:'2026-12-01T00:00:00Z', type:'juice', list:['melon','melon','apple'] }]))""")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u7_juicepizza', l:{
        fruits:[ ['apple'], ['lemon', 'lemon.jpg', '🍋', '', '#fff200'], ['cherry', '', '🍒', '', 'red'] ],
        toppings:[ ['cheese'], ['ham', 'ham.jpg', '🍖', 'ham', 'false'], ['potato', '', '🥔'] ] } })""")
    t.open("apps/g4_u7_juicepizza.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-saved")
    t.expect_text("#saved-grid .j-stxt", "one apple, two melons")   # けされた melon も のこる
    t.eq(t.count("#saved-grid .j-ing"), 3, "けされた くだものの 絵")
    t.click("#btn-saved-juice")
    t.eq(t.js("() => [...document.querySelectorAll('#make-pal .j-icard')].map(c => c.dataset.fid)"),
         ["apple", "lemon", "cherry"], "くだもの")
    for f in ["lemon", "cherry", "cherry"]:
        t.click(f'#make-pal .j-icard[data-fid="{f}"] .j-iword', wait=40)
    color = t.js("() => document.querySelector('#make-vessel .j-liquid').style.background")
    t.ok(color.startswith("rgb("), f"ジュースの 色: {color}")
    t.click("#btn-finish")
    t.page.wait_for_function("() => window.__jpState().screen === 'done'", timeout=4000)
    t.js("() => AppUI.hideCelebrate()")
    t.eq(t.js("() => [...document.querySelectorAll('#done-list .j-ing-txt')].map(e => e.textContent)"),
         ["one lemon", "two cherries"], "ジュースの ことば")
    made = jp_make(t, "pizza", ["ham", "ham", "potato", "potato"])
    t.eq(made, ["ham", "ham", "potato", "potato"], "ピザ")
    t.eq(t.js("() => [...document.querySelectorAll('#done-list .j-ing-txt')].map(e => e.textContent)"),
         ["ham", "two potatoes"], "ピザの ことば")
    t.click("#btn-home")
    t.click("#mode-shop")
    for _i in range(5):
        t.ok(all(x["id"] in ("apple", "lemon", "cherry") for x in st()["order"]), f"ちゅうもん: {st()['order']}")
        t.click("#btn-neworder")
    t.expect_no_speech("最後")


# ================================================================
# 4年 Unit 7 ヨーグルトサラダ
# ================================================================
def ys_make(t, picks, remove_chip=None):
    st = lambda: t.js("() => window.__yogurtState()")  # noqa: E731
    t.click("#btn-home")
    t.click("#mode-make")
    t.click("#btn-done")
    t.expect_text("#make-msg", "いれてから")
    for f in picks:
        t.click(f'#make-pal .y-fcard[data-fid="{f}"] .y-fword', wait=60)
    if remove_chip is not None:
        t.click("#make-chips .y-chip-x", nth=remove_chip)
    t.click_say(f'#make-pal .y-fcard[data-fid="{picks[0]}"] .y-say')
    t.expect_no_speech("つくる")
    made = st()["make"]
    t.click("#btn-done")
    t.eq(st()["screen"], "done", "できあがり")
    t.js("() => AppUI.hideCelebrate()")
    return made


@scenario("g4_u7b: サラダ→きろく→お店やさん", height=1500)
def _(t):
    t.open("apps/g4_u7b_yogurtsalad.html")
    st = lambda: t.js("() => window.__yogurtState()")  # noqa: E731
    t.expect_no_speech("起動")
    made = ys_make(t, ["strawberry", "banana", "strawberry", "pear", "cherry"], remove_chip=3)
    t.eq(made, ["strawberry", "banana", "strawberry", "cherry"], "サラダ(pear を もどす)")
    got = t.js("() => [...document.querySelectorAll('#done-list .y-ing-txt')].map(e => e.textContent)")
    t.eq(got, ["one banana", "two strawberries", "one cherry"], "ことば")
    t.eq(t.count("#done-layer .y-fruit"), 4, "うつわの 絵")
    t.click_say("#done-list .y-say", nth=1, expect="two strawberries")
    t.click_say("#btn-say-done", expect="This is my yogurt salad.")
    t.eq(st()["saved"], 1, "ほぞん")
    t.check_390()
    t.click("#btn-to-saved")
    t.expect_text("#saved-grid .y-stxt", "one banana, two strawberries, one cherry")
    t.click("#saved-grid .y-sdel")
    t.eq(st()["saved"], 0, "きろくを けす")

    t.click("#btn-home")
    t.click("#mode-shop")
    o = st()["order"]
    t.ok(2 <= len(o) <= 3, f"ちゅうもん: {o}")
    t.click("#btn-eye")
    t.ok(not st()["orderShown"], "かくす")
    t.click("#btn-eye")
    t.expect_no_speech("お店やさん")
    t.click_say('.y-line[data-say="What do you want?"]', expect="What do you want?")
    t.click("#btn-serve")
    t.expect_text("#shop-msg", "まだ なにも")
    for x in o:
        for _i in range(x["n"]):
            t.click(f'#shop-pal .y-fcard[data-fid="{x["id"]}"] .y-fword', wait=40)
    t.click("#btn-serve")
    t.click("#btn-ok")
    t.eq(st()["score"], 1, "できた かず")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-next")
    t.eq(st()["shop"], [], "つぎ")
    t.click('#shop-pal .y-fcard[data-fid="melon"] .y-fword')
    t.click("#btn-serve")
    t.click("#btn-ng")
    t.expect_text("#shop-msg", "もう いちど")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u7b: 新部品(ろくおん・黒板・使い方)", mic=True, height=1500)
def _(t):
    t.open("apps/g4_u7b_yogurtsalad.html")
    help_and_board(t)
    ys_make(t, ["apple", "apple", "grapes"])
    bad = t.js("""() => { const out = [];
        document.querySelectorAll('#done-bowl .app-card-art.cutout').forEach(a => {
          for (let e = a.parentElement; e && e !== document.body; e = e.parentElement) {
            const s = getComputedStyle(e);
            if (s.transform !== 'none' || s.filter !== 'none' || +s.opacity < 1 ||
                (s.zIndex !== 'auto' && s.position !== 'static')) { out.push(e.className || e.tagName); break; }
          } });
        return out; }""")
    t.eq(bad, [], "cutout の 祖先が スタッキングを つくる")
    t.click(".app-board-btn")
    rec_roundtrip(t, "#rec-done")
    log = t.click_say("#rec-done .app-rec-model")
    t.eq(log, ["This is my yogurt salad.", "two apples", "grapes"], "お手本")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u7b: 先生用せってい(くだものを かえる)", height=1500)
def _(t):
    t.open("apps/g4_u7b_yogurtsalad.html")
    st = lambda: t.js("() => window.__yogurtState()")  # noqa: E731
    t.js("() => localStorage.setItem('g4u7b_yogurt_salads', JSON.stringify([{ id:1, at:'2026-12-01T00:00:00Z', list:['pear','apple'] }]))")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u7b_yogurtsalad', l:{
        fruits:[ ['apple'], ['blueberry', 'blueberry.jpg', '🫐'] ] } })""")
    t.open("apps/g4_u7b_yogurtsalad.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-saved")
    t.expect_text("#saved-grid .y-stxt", "one apple, one Japanese pear")
    t.eq(t.count("#saved-grid .y-fruit"), 2, "けされた くだものの 絵")
    made = ys_make(t, ["blueberry", "blueberry", "apple"])
    t.eq(made, ["blueberry", "blueberry", "apple"], "サラダ")
    t.eq(t.js("() => [...document.querySelectorAll('#done-list .y-ing-txt')].map(e => e.textContent)"),
         ["one apple", "two blueberries"], "ことば")
    t.click("#btn-home")
    t.click("#mode-shop")
    for _i in range(6):   # 2しゅるい だけでも ちゅうもんが 引ける
        o = st()["order"]
        t.ok(len(o) == 2 and {x["id"] for x in o} == {"apple", "blueberry"}, f"ちゅうもん: {o}")
        t.click("#btn-neworder")
    t.expect_no_speech("最後")


# ================================================================
# 4年 Unit 8 学校の 道案内
# ================================================================
U8_DX, U8_DY = [0, 1, 0, -1], [-1, 0, 1, 0]


def u8_path(tx, ty):
    """スタート(2,2)・上むき から (tx,ty) へ いく ブロックの ならび"""
    prog, d = [], 0

    def face(nd):
        nonlocal d
        while d != nd:
            prog.append("right")
            d = (d + 1) % 4
    if ty != 2:
        face(0 if ty < 2 else 2)
        prog += ["straight"] * abs(ty - 2)
    if tx != 2:
        face(1 if tx > 2 else 3)
        prog += ["straight"] * abs(tx - 2)
    return prog + ["stop"]


def u8_end(prog):
    x, y, d = 2, 2, 0
    for b in prog:
        if b == "stop":
            break
        if b == "right":
            d = (d + 1) % 4
        elif b == "left":
            d = (d + 3) % 4
        else:
            x, y = x + U8_DX[d], y + U8_DY[d]
    return x, y


def u8_walker_ok(t, grid, x, y):
    """キャラクターが (x,y) の マスに かさなっている(見た目で)"""
    r = t.js(f"""() => {{ const c = document.querySelector('#{grid}').children[{y} * 5 + {x}].getBoundingClientRect();
        const w = document.querySelector('#{grid}').parentElement.querySelector('.sch-walker').getBoundingClientRect();
        return [Math.abs(c.left - w.left), Math.abs(c.top - w.top), Math.abs(c.width - w.width)]; }}""")
    t.ok(max(r) < 6, f"キャラクターが マスに かさならない: {r}")


def u8_guide_round(t):
    st = lambda: t.js("() => window.__schoolState()")  # noqa: E731
    s = st()
    t.expect_text("#guide-eye-state", "かくれています")
    t.click("#btn-guide-eye")
    t.ok(st()["guideEyeOpen"], "👀 見る")
    sec = next(b for b in s["town"] if b["id"] == s["guideSecret"])
    word = t.text("#guide-secret-body .sch-secret-word")
    t.click_say("#guide-secret-body .app-big-btn", expect="It’s the " + word + ".")
    t.click("#btn-guide-eye")
    t.click("#btn-guide-run")
    t.expect_text("#guide-msg", "ブロックを ならべて")
    blocks = u8_path(sec["x"], sec["y"])
    for b in blocks:
        t.click(f'#guide-blocks .sch-block[data-b="{b}"] .sch-block-txt', wait=30)
    t.eq(st()["guideProgram"], blocks, "ブロック")
    t.click_say('#guide-blocks .sch-block[data-b="right"] .sch-block-say', expect="Turn right.")
    t.expect_no_speech("道案内")
    t.click("#btn-guide-run")
    t.page.wait_for_function("() => !document.getElementById('guide-judge').classList.contains('app-hidden')",
                             timeout=8000)
    t.expect_text("#guide-jsub", word)
    u8_walker_ok(t, "guide-grid", sec["x"], sec["y"])
    t.click("#btn-guide-ok")
    t.js("() => AppUI.hideCelebrate()")
    return word


@scenario("g4_u8: 道案内→どこにつくかな→マップづくり→出題", height=1500)
def _(t):
    t.open("apps/g4_u8_school.html")
    st = lambda: t.js("() => window.__schoolState()")  # noqa: E731
    t.expect_no_speech("起動")
    t.click("#mode-guide")
    u8_guide_round(t)
    t.eq(st()["guideScore"], 1, "せいこう")
    t.click("#btn-guide-next")
    # まちがい(なにもない マスへ)→ 🔁
    t.click('#guide-blocks .sch-block[data-b="straight"] .sch-block-txt')
    t.click("#btn-guide-run")
    t.page.wait_for_function("() => !document.getElementById('guide-judge').classList.contains('app-hidden')",
                             timeout=8000)
    t.expect_text("#guide-jsub", "なにも ない")
    t.click("#btn-guide-ng")
    t.expect_text("#guide-msg", "もう一度")
    # かべ
    t.click("#btn-guide-clear")
    for _i in range(3):
        t.click('#guide-blocks .sch-block[data-b="straight"] .sch-block-txt', wait=30)
    t.click("#btn-guide-run")
    t.page.wait_for_function("() => document.getElementById('guide-msg').textContent.includes('かべ')", timeout=8000)
    t.check_390()

    # どこにつくかな?
    t.click("#btn-home")
    t.click("#mode-guess")
    prog = st()["guessProgram"]
    t.eq(prog[-1], "stop", "もんだい")
    t.expect_no_speech("どこにつくかな(問題は 🔊 で)")
    names = {"straight": "Go straight.", "right": "Turn right.", "left": "Turn left.", "stop": "Stop."}
    log = t.click_say("#btn-guess-listen")
    t.eq(log, [names[b] for b in prog], "道あんない")
    t.click("#btn-guess-run")
    t.expect_text("#guess-msg", "さきに 予想")
    ex, ey = u8_end(prog)
    t.click("#guess-grid .sch-cell", nth=ey * 5 + ex)
    t.expect_text("#guess-pick-msg", "予想")
    t.click("#btn-guess-run")
    t.page.wait_for_function("() => window.__schoolState().guessTotal === 1", timeout=8000)
    t.wait(100)
    t.eq(st()["guessScore"], 1, "せいかい")
    t.expect_text("#guess-msg", "せいかい")
    u8_walker_ok(t, "guess-grid", ex, ey)
    t.click_say("#guess-msg .app-big-btn", expect="It’s the ")
    t.click("#btn-guess-next")
    t.eq(st()["guessPick"], None, "つぎの もんだい")
    t.check_390()

    # マップづくり
    t.click("#btn-home")
    t.click("#mode-edit")
    t.click('#edit-pal .sch-pcard[data-id="pool"]')
    t.click("#edit-grid .sch-cell", nth=1)          # (1,0) に プール
    t.click('#edit-pal .sch-pcard[data-id="erase"]')
    t.click("#edit-grid .sch-cell", nth=0)          # library を けす
    town = {b["id"]: (b["x"], b["y"]) for b in st()["town"]}
    t.eq(town.get("pool"), (1, 0), "プールを おく")
    t.ok("library" not in town, "けす")
    t.click("#btn-edit-save")
    t.js("() => AppUI.hideCelebrate()")
    t.eq(st()["savedCount"], 1, "ほぞん")
    t.click("#btn-edit-reset")
    t.ok("library" in {b["id"] for b in st()["town"]}, "はじめに もどす")
    t.click("#btn-edit-saved")
    t.expect_text("#saved-grid .sch-s-words", "swimming pool")
    t.click("#saved-grid .app-big-btn")
    t.eq(st()["screen"], "edit", "このマップを使う")
    t.ok("pool" in {b["id"] for b in st()["town"]}, "ほぞんした マップ")
    t.click("#btn-edit-challenge")
    t.eq(st()["screen"], "guide", "友だちに出題")
    t.eq(t.count("#guide-grid .sch-cell .app-card-art"), 8, "マップの 教室")
    t.expect_no_speech("最後")


@scenario("g4_u8: 新部品(黒板・使い方)", height=1500)
def _(t):
    t.open("apps/g4_u8_school.html")
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.click("#btn-help")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(200)
    t.click("#mode-guide")
    u8_walker_ok(t, "guide-grid", 2, 2)
    # 黒板モード: きりかえても、あるいても キャラクターが マスに かさなる
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.wait(200)
    u8_walker_ok(t, "guide-grid", 2, 2)
    u8_guide_round(t)
    t.click(".app-board-btn")
    t.wait(200)
    t.click("#btn-guide-next")
    u8_walker_ok(t, "guide-grid", 2, 2)
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u8: 先生用せってい(教室カードを かえる)", height=1500)
def _(t):
    t.open("apps/g4_u8_school.html")
    st = lambda: t.js("() => window.__schoolState()")  # noqa: E731
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u8_school', l:{
        buildings:[ ['library'], ['art room', 'arts and crafts room.jpg', '🎨'], ['playground', '', '⚽'] ] } })""")
    t.open("apps/g4_u8_school.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-edit")
    t.eq(t.js("() => [...document.querySelectorAll('#edit-pal .sch-pcard')].map(c => c.dataset.id)"),
         ["library", "art room", "playground", "erase"], "教室カード")
    # はじめの 地図の 教室(けされた gym など)も 絵と ことばが 出る
    t.eq(t.count("#edit-grid .sch-cell .app-card-art"), 8, "はじめの 地図")
    t.expect_text("#edit-grid", "gym")
    t.click('#edit-pal .sch-pcard[data-id="art room"]')
    t.click("#edit-grid .sch-cell", nth=7)          # (2,1)
    t.eq({b["id"]: (b["x"], b["y"]) for b in st()["town"]}.get("art room"), (2, 1), "足した 教室を おく")
    t.click("#btn-edit-challenge")
    # 目的地を art room に して 道案内
    for _i in range(30):
        if st()["guideSecret"] == "art room":
            break
        t.js("() => document.getElementById('btn-guide-next').click()")   # (かくれた ボタン。つぎの 目的地へ)
    t.eq(st()["guideSecret"], "art room", "目的地")
    t.click("#btn-guide-eye")
    t.click_say("#guide-secret-body .app-big-btn", expect="It’s the art room.")
    t.expect_no_speech("最後")


# ================================================================
# 4年 Unit 9 わたしの 1日
# ================================================================
def md_add(t, en, hour=None, minute=None, tail=None, tab=None):
    """カードを タップ → じこく・そえことば → ついか"""
    if tab:
        t.click(f'#tabs .m-tab[data-tab="{tab}"]')
    t.page.locator("#pool .m-pcard", has_text=en).first.click()
    t.wait(120)
    t.expect_visible("#sheet")
    if hour is not None:
        t.page.locator("#hour-row .m-chip", has_text=str(hour)).filter(has_not_text="なし").first.click()
        if minute:
            t.page.locator("#min-row .m-chip", has_text=":" + minute).click()
    if tail:
        t.page.locator("#tail-row .m-chip", has_text=tail).click()
    txt = t.text("#prev-txt")
    t.click("#sheet-ok", wait=400)
    return txt


def md_texts(t):
    return [s["text"] for s in t.js("() => window.__mydayState().list")]


def md_drag(t, frm, to):
    h = t.page.locator("#list .m-row .m-handle").nth(frm).bounding_box()
    dst = t.page.locator("#list .m-row").nth(to).bounding_box()
    sx, sy = h["x"] + h["width"] / 2, h["y"] + h["height"] / 2
    dy = dst["y"] + dst["height"] / 2
    t.page.mouse.move(sx, sy)
    t.page.mouse.down()
    for k in range(1, 11):
        t.page.mouse.move(sx, sy + (dy - sy) * k / 10)
    t.page.mouse.up()
    t.wait(200)


@scenario("g4_u9: ぶんを つくる・ならべる→えほん→ろくおん", mic=True, height=1400)
def _(t):
    t.open("apps/g4_u9_myday.html")
    st = lambda: t.js("() => window.__mydayState()")  # noqa: E731
    t.expect_no_speech("起動")
    t.click("#mode-build")
    t.ok(t.js("() => document.getElementById('btn-to-book').disabled"), "ぶんが ないのに えほんへ いける")
    a = md_add(t, "I get up.", 6, "30", "every day")
    t.eq(a, "I get up at 6:30 every day.", "じこく・そえことば")
    md_add(t, "I eat breakfast.", tail="with my family")
    md_add(t, "I go to bed.", 9, tab="🌙")
    md_add(t, "I play tag.", tail="with my friends", tab="more")
    t.eq(md_texts(t), ["I get up at 6:30 every day.", "I eat breakfast with my family.", "I go to bed at 9:00.",
                       "I play tag with my friends."], "はっぴょう")
    t.expect_no_speech("ぶんを つくる(タップでは 読まない)")
    # シートの 🔊
    t.click('#tabs .m-tab[data-tab="🌅"]')
    t.page.locator("#pool .m-pcard", has_text="I wash my face.").click()
    t.click_say("#prev-say", expect="I wash my face.")
    t.click("#sheet-close", wait=400)
    # おなじ ぶん
    md_add(t, "I eat breakfast.", tail="with my family")
    t.ok("I eat breakfast with my family." in st()["dup"], "おなじ ぶんの おしらせ")
    t.click("#list .m-row .m-mini.del", nth=4)
    t.eq(st()["dup"], "", "おしらせが きえない")
    # ✏️ で なおす
    t.click("#list .m-row .m-mini.edit", nth=2)
    t.page.locator("#hour-row .m-chip", has_text="8").first.click()
    t.click("#sheet-ok", wait=400)
    t.eq(md_texts(t)[2], "I go to bed at 8:00.", "なおす")
    # ▲▼ と ドラッグ
    t.click("#list .m-row .m-mini.up", nth=3)
    t.eq(md_texts(t)[2], "I play tag with my friends.", "▲")
    md_drag(t, 0, 2)
    t.eq(md_texts(t), ["I eat breakfast with my family.", "I play tag with my friends.",
                       "I get up at 6:30 every day.", "I go to bed at 8:00."], "ドラッグ")
    t.click_say("#list .m-row .m-mini.play", nth=0, expect="I eat breakfast with my family.")
    # ろくおん(行の 🎙)
    t.click("#list .m-row .m-mini.rec", nth=1, wait=500)
    t.page.wait_for_function("() => !!document.querySelector('#list .m-mini.rec.recording')", timeout=4000)
    t.wait(400)
    t.click("#list .m-row .m-mini.rec.recording", wait=500)
    t.page.wait_for_function("() => window.__mydayState().list[1].rec === 1", timeout=4000)
    t.expect_visible("#list .m-row:nth-child(2) .m-mini.mine")
    t.check_390()
    # 読みこみなおしても のこる
    t.open("apps/g4_u9_myday.html")
    t.eq(len(st()["list"]), 4, "ほぞん")
    t.eq(st()["list"][1]["rec"], 1, "ろくおんの しるし")

    # えほん
    t.click("#mode-build")
    t.click("#btn-to-book")
    t.js("() => AppUI.hideCelebrate()")
    t.eq(st()["screen"], "book", "えほん")
    t.expect_text("#book .m-book-txt", "I eat breakfast with my family.")
    t.expect_text("#page-chip", "1 / 4")
    t.ok(t.js("() => document.getElementById('btn-prev').disabled"), "1ページめで ◀")
    t.expect_hidden("#btn-book-mine")
    t.click("#btn-next")
    t.expect_no_speech("ページを めくっても 読まない")
    t.expect_visible("#btn-book-mine")
    t.click_say("#btn-book-say", expect="I play tag with my friends.")
    t.click("#btn-book-minedel", wait=400)
    t.eq(st()["list"][1]["rec"], 0, "ろくおんを けす")
    t.expect_hidden("#btn-book-mine")
    # えほんの 🎙
    t.click("#btn-book-rec", wait=500)
    t.page.wait_for_function("() => document.getElementById('btn-book-rec').textContent.includes('とめる')", timeout=4000)
    t.wait(400)
    t.click("#btn-book-rec", wait=500)
    t.page.wait_for_function("() => window.__mydayState().list[1].rec === 1", timeout=4000)
    t.expect_visible("#btn-book-mine")
    t.click("#btn-next")
    t.click("#btn-next")
    t.ok(t.js("() => document.getElementById('btn-next').disabled"), "さいごの ページで ▶")
    t.check_390()
    # つくりなおす(2かい)
    t.click("#btn-back")
    t.click("#btn-reset")
    t.eq(len(st()["list"]), 4, "1かいでは けさない")
    t.click("#btn-reset")
    t.eq(st()["list"], [], "つくりなおす")
    t.expect_no_speech("最後")


@scenario("g4_u9: 新部品(黒板・使い方)", height=1400)
def _(t):
    t.open("apps/g4_u9_myday.html")
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.click("#btn-help")
    t.expect_text(".app-help-body", "先生用")
    t.expect_text(".app-help-body", "ろくおん")
    t.page.keyboard.press("Escape")
    t.wait(200)
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click("#mode-build")
    # 下から 出る シート(main の 外)も 黒板モードで 大きく なり、画面から はみ出さない
    t.page.locator("#pool .m-pcard").first.click()
    t.wait(400)
    sh = t.js("""() => { const s = document.getElementById('sheet'), ok = document.getElementById('sheet-ok').getBoundingClientRect();
        return { z: AppUI.zoomOf('#sheet-ok'), bottom: ok.bottom, vh: innerHeight, sw: document.documentElement.scrollWidth,
                 vw: innerWidth, ssw: s.scrollWidth - s.clientWidth }; }""")
    t.eq(sh["z"], 1.3, "シートが 大きく ならない")
    t.ok(sh["bottom"] <= sh["vh"] + 1 and sh["sw"] <= sh["vw"] + 1 and sh["ssw"] <= 1, f"シートが はみ出す: {sh}")
    t.click("#sheet-close")
    t.wait(300)
    for en in ["I get up.", "I wash my face.", "I eat breakfast.", "I go to school."]:
        md_add(t, en)
    # 黒板モード(ズーム)でも ⠿ ドラッグで ならべかえ られる。うごかしている 行は ゆびに ついてくる
    h = t.page.locator("#list .m-row .m-handle").nth(0).bounding_box()
    row0 = t.page.locator("#list .m-row").nth(0).bounding_box()
    sx, sy = h["x"] + h["width"] / 2, h["y"] + h["height"] / 2
    t.page.mouse.move(sx, sy)
    t.page.mouse.down()
    for k in range(1, 6):
        t.page.mouse.move(sx, sy + 20 * k)
    moved = t.page.locator("#list .m-row").nth(0).bounding_box()["y"] - row0["y"]
    t.ok(abs(moved - 100) < 8, f"ドラッグ中の 行が ゆびと ずれる: {moved}px")
    for k in range(6, 11):
        t.page.mouse.move(sx, sy + 20 * k)
    t.page.mouse.up()
    t.wait(200)
    t.eq(md_texts(t)[0], "I wash my face.", "黒板モードで ドラッグ")
    t.click(".app-board-btn")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g4_u9: 先生用せってい(ことばの カードを かえる)", height=1400)
def _(t):
    t.open("apps/g4_u9_myday.html")
    st = lambda: t.js("() => window.__mydayState()")  # noqa: E731
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u9_myday', l:{
        core:[ ['I get up.'], ['I feed my cat.', 'feed the cat.jpg', '🐈', 'よる', 'at home, every day'],
               ['I practice the piano.', '', '🎹', '🏫'] ] } })""")
    t.open("apps/g4_u9_myday.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-build")
    t.eq(t.js("() => [...document.querySelectorAll('#pool .m-pcard-en')].map(e => e.textContent)"),
         ["I get up."], "あさの カード")
    t.click('#tabs .m-tab[data-tab="🏫"]')
    t.eq(t.js("() => [...document.querySelectorAll('#pool .m-pcard-en')].map(e => e.textContent)"),
         ["I practice the piano."], "がっこうの カード")
    a = md_add(t, "I feed my cat.", 7, tail="at home", tab="🌙")
    t.eq(a, "I feed my cat at 7:00 at home.", "先生の カードで ぶんを つくる")
    md_add(t, "I practice the piano.", tail="every day", tab="🏫")
    t.eq(md_texts(t), ["I feed my cat at 7:00 at home.", "I practice the piano every day."], "はっぴょう")
    # ➕ もっと は さいしょの まま
    t.click('#tabs .m-tab[data-tab="more"]')
    t.ok(t.count("#pool .m-pcard") >= 19, "もっと の カード")
    t.eq(len(st()["list"]), 2, "ほぞん")
    t.expect_no_speech("最後")


@scenario("g4: 🙈 かくす / 👀 見る の 切りかえ(AppUI.peek ms:0)は 時間で とじない", height=1400)
def _(t):
    # お店やさん(u5 / u7 / u7b): お題は はじめ 見えていて、🙈 で かくす・👀 で 見る
    for path, mode, st_fn in [("apps/g4_u5_stationery.html", "#mode-shop", "__stState"),
                              ("apps/g4_u7_juicepizza.html", "#mode-shop", None),
                              ("apps/g4_u7b_yogurtsalad.html", "#mode-shop", None)]:
        t.open(path)
        if t.count(mode):
            t.click(mode)
        t.expect_text("#btn-eye", "🙈 かくす")
        t.eq(t.js("() => document.getElementById('btn-eye').getAttribute('aria-pressed')"), "true", path)
        t.click("#btn-eye")
        t.expect_text("#btn-eye", "👀 見る")
        t.wait(300)
        t.click("#btn-eye")
        t.expect_text("#btn-eye", "🙈 かくす")
        t.wait(4500)   # 時間では とじない
        t.expect_text("#btn-eye", "🙈 かくす")
        t.ok("かくれています" not in t.text("#order-eye"), f"{path}: 時間で かくれた")
        t.expect_no_speech(path)
    # 学校あんない(u8): 目的地は はじめ かくれていて、👀 で 見る
    t.open("apps/g4_u8_school.html")
    t.click("#mode-guide")
    t.expect_text("#btn-guide-eye", "👀 見る")
    t.click("#btn-guide-eye")
    t.expect_text("#btn-guide-eye", "🙈 かくす")
    t.wait(4500)
    t.expect_text("#guide-eye-state", "あんない役だけ")
    t.click("#btn-home")              # もう一度 はいると つぎの 目的地(かくれて はじまる)
    t.click("#mode-guide")
    t.expect_text("#btn-guide-eye", "👀 見る")
    t.expect_text("#guide-eye-state", "かくれています")
    # 時間割(u3 あてっこ)
    t.open("apps/g4_u3_days.html")
    t.click("#mode-pair")
    t.click("#btn-pair-setup-practice")
    t.expect_text("#btn-pair-eye", "👀 みせる")
    t.ok(t.js("() => document.getElementById('pair-wrap').classList.contains('hidden-cover')"), "はじめから 見える")
    t.click("#btn-pair-eye")
    t.expect_text("#btn-pair-eye", "🙈 かくす")
    t.wait(4500)
    t.ok(not t.js("() => document.getElementById('pair-wrap').classList.contains('hidden-cover')"), "時間で かくれた")
    t.click("#btn-pair-eye")
    t.ok(t.js("() => document.getElementById('pair-wrap').classList.contains('hidden-cover')"), "かくれない")
    t.expect_no_speech("最後")


@scenario("g4_u5: 先生用せってい の a / an は 空らん = つけない(keepEmpty)")
def _(t):
    t.open("apps/g4_u5_stationery.html")
    # パネル: 足した 語には a / an の 案が 入り、空に すれば つけない
    t.click(".app-cfg-btn")
    sec = '.app-cfg-sec[data-cfg-key="stationery"]'
    t.click(f"{sec} .app-cfg-add")
    row = t.page.locator(f"{sec} .app-cfg-row:not(.app-cfg-head)").last
    row.locator(".app-cfg-en").fill("glasses")
    row.locator(".app-cfg-en").dispatch_event("change")
    t.eq(row.locator(".app-cfg-article").input_value(), "a", "a / an の 案")
    row.locator(".app-cfg-article").fill("")
    row.locator(".app-cfg-emoji").fill("👓")
    t.click(f"{sec} .app-cfg-add")
    row = t.page.locator(f"{sec} .app-cfg-row:not(.app-cfg-head)").last
    row.locator(".app-cfg-en").fill("apron")
    row.locator(".app-cfg-en").dispatch_event("change")
    t.click(".app-cfg-make")
    url = t.js("() => document.querySelector('.app-cfg-url').value")
    t.page.goto(url)
    t.page.reload()
    t.wait(300)
    arts = dict(a.split(":", 1) for a in t.js("() => window.__stationeryState().articles"))
    t.eq([arts.get("glasses"), arts.get("apron"), arts.get("scissors"), arts.get("pen")], ["", "an", "", "a"], "a / an")
    # 前の 約束(-)も 読める・印の ない 古い URL の 空らんは 今までどおり a / an を おぎなう
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g4_u5_stationery', l:{
        stationery:[ ['pen'], ['jeans', '', '👖', 'jeans', '-'], ['egg', '', '🥚', 'eggs', ''] ] } })""")
    t.open("apps/g4_u5_stationery.html#cfg=" + enc)
    t.eq(t.js("() => window.__stationeryState().articles"), ["pen:a", "jeans:", "egg:an"], "古い URL")
    t.expect_no_speech("最後")
