"""6年生(Unit3〜8)の 操作シナリオ。載せ替えの 前後で おなじ 流れが とおることを たしかめる。"""
from harness import scenario


# ================================================================
# g6_u3 世界の国紹介ポスター
# ================================================================
@scenario("g6_u3: ポスター(国→材料→言ってみる→お手本)")
def _(t):
    t.open("apps/g6_u3_countryposter.html")
    t.expect_no_speech("起動")
    t.click("#mode-poster")
    t.eq(t.count("#flag-grid .flag-card"), 9, "国は 9つ")
    t.click('#flag-grid .flag-card[data-i="0"]')
    t.expect_text("#form-title", "Italy")
    t.ok(t.js("() => document.getElementById('btn-make').disabled"), "材料前は 押せない")
    t.click('#see-chips .chip[data-v="the Colosseum"]')
    t.fill("#eat-input", "pasta")      # 自由入力でも よい
    t.click('#adj-chips .chip[data-v="famous"]')
    t.expect_no_speech("材料えらび")
    t.click("#btn-make")
    t.expect_visible("#scr-try")
    t.eq(t.count("#try-list .try-line"), 4, "しつもんは 4つ")
    t.click_say("#try-list .try-line", nth=1, expect="What can you see?")
    t.click("#btn-check")
    t.expect_visible("#scr-poster")
    lines = t.js("() => [...document.querySelectorAll('#po-lines .po-line')].map(e => e.textContent.replace('🔊 ', ''))")
    t.eq(lines, ["Let's go to Italy!", "You can see the Colosseum.", "You can eat pasta.", "It's famous!", "Let's go together!"], "お手本")
    t.click_say("#po-lines .po-line", nth=2, expect="You can eat pasta.")
    log = t.click_say("#btn-speak-all")
    t.eq(log, lines, "ぜんぶ読み上げ")
    t.check_390()
    t.click("#btn-again-try")
    t.ok(t.text("#retry-mission").startswith("🎯"), "ミッション")
    t.expect_visible("#scr-try")
    t.expect_no_speech("最後")


@scenario("g6_u3: どの国かな(のぞき見→あてる)")
def _(t):
    t.open("apps/g6_u3_countryposter.html")
    t.click("#mode-quiz")
    t.expect_visible("#scr-quiz")
    t.eq(t.text("#qz-total"), "1", "1問目")
    t.expect_no_speech("あてっこ")
    t.eq(t.count("#qz-secret .s-line"), 0, "はじめは かくれている")
    t.click("#qz-peek")
    t.eq(t.count("#qz-secret .s-line"), 3, "のぞくと 3行")
    t.eq(t.text("#qz-peek"), "👀 見ています…")
    t.wait(4300)
    t.eq(t.count("#qz-secret .s-line"), 0, "4秒で かくれる")
    t.eq(t.text("#qz-peek"), "👀 見る")
    right = t.js("() => COUNTRIES.indexOf(qzSecret)")
    wrong = 0 if right != 0 else 1
    t.click(f'#qz-flags .flag-card[data-i="{wrong}"]')
    t.ok(t.js(f"() => document.querySelector('#qz-flags .flag-card[data-i=\"{wrong}\"]').classList.contains('ng')"), "ちがう")
    t.click(f'#qz-flags .flag-card[data-i="{right}"]')
    t.expect_text("#qz-judge", "せいかい")
    t.eq(t.count("#qz-secret .s-line"), 3, "正解で 見える")
    t.js("() => AppUI.hideCelebrate()")
    t.expect_visible("#qz-after")
    sec = t.js("() => qzSecret")
    t.click_say("#qz-say", expect=f"Let's go to {sec['en']}!")
    t.eq(t.text("#qz-ok"), "1", "せいかい 1")
    t.click("#qz-next")
    t.eq(t.text("#qz-total"), "2", "2問目")
    t.eq(t.count("#qz-secret .s-line"), 0, "つぎは また かくれる")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u3: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/g6_u3_countryposter.html")
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header #btn-app-help"), 1, "❓ 使い方 ボタン")
    t.click("#btn-app-help")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.click("#mode-poster")
    t.click('#flag-grid .flag-card[data-i="3"]')
    t.click('#see-chips .chip[data-v="the Louvre"]')
    t.click('#eat-chips .chip[data-v="cheese"]')
    t.click('#adj-chips .chip[data-v="big"]')
    t.click("#btn-make")
    t.click("#btn-check")
    t.expect_visible("#rec-poster .app-rec")
    t.click("#rec-poster .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-poster .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-poster .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-poster .app-rec-play').disabled", timeout=4000)
    log = t.click_say("#rec-poster .app-rec-model")
    t.eq(log, ["Let's go to France!", "You can see the Louvre.", "You can eat cheese.", "It's big!", "Let's go together!"], "お手本")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click(".app-board-btn")
    # 先生用せってい: ようすの ことばを かえる
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g6_u3_countryposter', l:{
        adjective:[['cool'], ['huge'], ['famous']] } })""")
    t.open("apps/g6_u3_countryposter.html#cfg=" + enc)
    t.click("#mode-poster")
    t.click('#flag-grid .flag-card[data-i="0"]')
    t.eq(t.js("() => [...document.querySelectorAll('#adj-chips .chip')].map(c => c.dataset.v)"), ["cool", "huge", "famous"], "ようすの リスト")
    t.expect_text(".app-cfg-btn", "使用中")
    t.check_390()
    t.expect_no_speech("新部品")


# ================================================================
# g6_u4 夏の思い出マップ
# ================================================================
U4 = "apps/g6_u4_summer.html"


@scenario("g6_u4: じぶんの思い出→言ってみる→日記→ピン(保存)")
def _(t):
    t.open(U4)
    t.expect_no_speech("起動")
    t.click("#mode-mine")
    t.ok(t.js("() => document.getElementById('btn-diary').disabled"), "えらぶ前は 押せない")
    t.click('#chips-place .chip[data-id="beach"]')
    t.click('#chips-act .chip[data-id="hiking"]')
    t.click('#chips-food .chip[data-id="shavedice"]')
    t.click('#chips-feel .chip[data-id="fun"]')
    t.expect_no_speech("材料えらび")
    t.click("#btn-diary")
    t.click_say("#try-list .try-line", nth=3, expect="How was it?")
    t.click("#btn-check")
    want = ["I went to the beach.", "I enjoyed hiking.", "I ate shaved ice.", "It was fun."]
    got = t.js("() => [...document.querySelectorAll('#diary-lines .d-line')].map(e => e.textContent)")
    t.eq(len(got), 4, "日記は 4行")
    for g, w in zip(got, want):
        t.ok(w in g, f"{w!r} が 日記に ない: {g!r}")
    log = t.click_say("#btn-speak-all")
    t.eq(log, want, "ぜんぶ読み上げ")
    t.click_say("#diary-lines .d-line", nth=2, expect="I ate shaved ice.")
    t.click("#btn-to-map")
    t.expect_visible("#scr-map")
    t.page.locator("#jmap").click(position={"x": 100, "y": 120})
    t.wait(200)
    pins = t.js("() => JSON.parse(localStorage.getItem('summer_map_pins_v1'))")
    t.eq(len(pins), 1, "ピンが 1本 保存")
    t.eq(pins[0]["line"], "I went to the beach.", "ピンの 文")
    t.eq(sorted(pins[0].keys()), ["emoji", "line", "x", "y"], "保存の かたち")
    t.eq(t.count("#pin-list .pin-item"), 1, "リスト")
    t.click_say("#pin-list .pin-item", expect="I went to the beach.")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u4: インタビュー→相手の日記→マップにのせる(保存)")
def _(t):
    t.open(U4)
    t.click("#mode-iv")
    t.ok(t.js("() => document.getElementById('btn-iv-make').disabled"), "はじめから つくれる")
    t.fill("#iv-who", "aya")
    t.click(".iv-name .hs[data-h=She]")
    for q, did in enumerate(["mountains", "camping", "curry", "great"]):
        t.click(f"#iv-qs .iv-q:nth-child({q + 1}) .chip[data-id='{did}']")
    t.click_say("#iv-qs .say", nth=1, expect="What did you enjoy?")
    t.expect_no_speech("インタビュー")
    t.click("#btn-iv-make")
    t.expect_text("#iv-head", "AYA'S SUMMER")
    lines = t.js("() => [...document.querySelectorAll('#iv-lines .iv-line .txt')].map(e => e.textContent)")
    t.eq(lines, ["This is Aya.", "She went to the mountains.", "She enjoyed camping.", "She ate curry and rice.", "It was great."], "しょうかい文")
    t.click_say("#iv-lines .say", nth=1, expect="She went to the mountains.")
    log = t.click_say("#btn-iv-say")
    t.eq(log, lines, "ぜんぶ きく")
    t.click("#btn-iv-pin")
    t.expect_text("#map-sub", "Aya")
    t.page.locator("#jmap").click(position={"x": 150, "y": 200})
    t.wait(200)
    pins = t.js("() => JSON.parse(localStorage.getItem('summer_map_pins_v1'))")
    t.eq([p["line"] for p in pins], ["Aya went to the mountains."], "相手の ピン")
    t.click("#btn-home")
    t.click("#mode-iv")
    t.click("#btn-iv-clear")  # 結果が まだ 出ていないとき でも 落ちない
    t.fill("#iv-who", "ken")
    for q, did in enumerate(["zoo", "fishing", "noodles", "fun"]):
        t.click(f"#iv-qs .iv-q:nth-child({q + 1}) .chip[data-id='{did}']")
    t.click("#btn-iv-make")
    t.click("#btn-iv-clear")
    t.eq(t.js("() => document.getElementById('iv-who').value"), "", "名前が のこる")
    t.ok(t.js("() => document.querySelector('.iv-name .hs[data-h=She]').classList.contains('on')"), "She が のこる")
    t.expect_hidden("#iv-result")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u4: 保存ずみの ピン(むかしの 形)が よめる・リセット")
def _(t):
    t.open(U4)
    t.js("""() => localStorage.setItem('summer_map_pins_v1', JSON.stringify([
        {x:100,y:100,emoji:'🏖️',line:'I went to the beach.'}, {x:200,y:300,emoji:'⛰️',line:'Ken went to the mountains.'}]))""")
    t.open(U4)
    t.click("#mode-map")
    t.eq(t.count("#pin-list .pin-item"), 2, "ピンが よめる")
    t.eq(t.count("#jmap .pin-g"), 2, "地図にも 出る")
    t.click_say("#pin-list .pin-item", nth=1, expect="Ken went to the mountains.")
    t.page.once("dialog", lambda d: d.accept())
    t.click("#btn-clear")
    t.eq(t.count("#pin-list .pin-item"), 0, "リセット")
    t.eq(t.js("() => localStorage.getItem('summer_map_pins_v1')"), "[]", "保存も 空")
    t.expect_no_speech("最後")


@scenario("g6_u4: 新部品(ろくおん・先生用せってい・黒板・使い方・絵カード)", mic=True)
def _(t):
    t.open(U4)
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header #btn-app-help"), 1, "❓ 使い方 ボタン")
    t.click("#btn-app-help")
    t.expect_text(".app-help-body", "インタビュー")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.click("#mode-mine")
    # 絵カード: 実在する 画像は 絵に、まだ 無い 画像(hiking など)は 絵文字に おちる
    import pwkit
    if pwkit.has_local_images():
        t.page.wait_for_timeout(300)
        ok_img = t.js("() => ['beach','mountains','reading','shavedice'].map(id => { const c = document.querySelector('.chip[data-id=\"' + id + '\"]'); return !!(c && c.querySelector('img')); })")
        want = [True, True, True, (pwkit.PD_IMAGES / "shaved ice.jpg").exists()]
        t.eq(ok_img, want, "画像が あれば 絵、無ければ 絵文字(shaved ice は 追加された 絵カード)")
    if not (pwkit.has_local_images() and (pwkit.PD_IMAGES / "hiking.jpg").exists()):
        t.ok(t.js("() => !!document.querySelector('.chip[data-id=\"hiking\"] .cemoji')"), "hiking は 絵文字に おちる")
    t.click('#chips-place .chip[data-id="museum"]')
    t.click('#chips-act .chip[data-id="reading"]')
    t.click('#chips-food .chip[data-id="noodles"]')
    t.click('#chips-feel .chip[data-id="nice"]')
    t.click("#btn-diary")
    t.click("#btn-check")
    t.expect_visible("#rec-diary .app-rec")
    t.click("#rec-diary .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-diary .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-diary .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-diary .app-rec-play').disabled", timeout=4000)
    log = t.click_say("#rec-diary .app-rec-model")
    t.eq(log, ["I went to the museum.", "I enjoyed reading.", "I ate noodles.", "It was nice."], "お手本")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click(".app-board-btn")
    # 先生用せってい: 行ったところを かえる(足した ことばにも id が つく)
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g6_u4_summer', l:{
        place:[['the beach'], ['the library', 'library.jpg', '📚'], ["Ken's house", '', '🏠']] } })""")
    t.open(U4 + "#cfg=" + enc)
    t.click("#mode-mine")
    t.eq(t.js("() => [...document.querySelectorAll('#chips-place .chip .clabel')].map(c => c.textContent)"),
         ["the beach", "the library", "Ken's house"], "行ったところ")
    t.expect_text(".app-cfg-btn", "使用中")
    t.click('#chips-place .chip[data-id="ken_s_house"]')
    t.click('#chips-act .chip[data-id="camping"]')
    t.click('#chips-food .chip[data-id="curry"]')
    t.click('#chips-feel .chip[data-id="fun"]')
    t.click("#btn-diary")
    t.click("#btn-check")
    t.expect_text("#diary-lines", "I went to Ken's house.")
    t.check_390()
    t.expect_no_speech("新部品")


# ================================================================
# g6_u5 食物連鎖
# ================================================================
U5 = "apps/g6_u5_foodchain.html"


@scenario("g6_u5: フードチェーンをつくる→英語で言う→ぜんぶきく")
def _(t):
    t.open(U5)
    t.expect_no_speech("起動")
    t.click('.mode-card[data-mode="build"]')
    t.eq(t.count("#pool .creature"), 16, "生き物は 16")
    t.ok(t.js("() => document.getElementById('btn-say').disabled"), "つなぐ前は 押せない")
    # はじめは なんでも つなげる。つぎからは 食べる側だけ
    for cid in ["grass", "grasshopper", "frog"]:
        t.click(f'#pool .creature[data-id="{cid}"]')
    t.eq(t.count("#chain-zone .chain-card"), 3, "3まいつながった")
    t.ok(t.js("() => document.querySelector('#pool .creature[data-id=snake]').classList.contains('ok')"), "snake は つなげる")
    t.ok(t.js("() => document.querySelector('#pool .creature[data-id=shark]').classList.contains('dim')"), "shark は つなげない")
    t.click('#pool .creature[data-id="snake"]')
    t.expect_no_speech("つなぐ")
    t.click("#btn-say")
    lines = t.js("() => [...document.querySelectorAll('#sent-box .sent-line')].map(e => e.textContent.replace('🔊 ', ''))")
    t.eq(lines, ["Snakes eat frogs.", "Frogs eat grasshoppers.", "Grasshoppers eat grass.", "This is a food chain!"], "文")
    t.click_say("#sent-box .sent-line", nth=1, expect="Frogs eat grasshoppers.")
    log = t.click_say("#btn-say-all")
    t.eq(log, lines, "ぜんぶ きく")
    t.check_390()
    # うしろから けす
    t.click("#chain-zone .chain-card", nth=1)
    t.eq(t.count("#chain-zone .chain-card"), 1, "うしろを けす")
    t.expect_hidden("#sent-box")
    t.click("#btn-clear")
    t.eq(t.count("#chain-zone .chain-card"), 0, "さいしょから")
    t.expect_no_speech("最後")


@scenario("g6_u5: 食物連鎖クイズ(8問・まちがい・さいごまで)")
def _(t):
    t.open(U5)
    t.click('.mode-card[data-mode="quiz"]')
    t.expect_visible("#scr-quiz")
    t.expect_no_speech("クイズ")
    t.eq(t.count("#q-opts .creature"), 4, "選択肢は 4つ")
    eater = t.js("() => cOf(quiz.qs[0].eater).en")
    t.click_say("#q-text .say-btn", expect=f"What do {eater} eat?")
    prey = t.js("() => quiz.qs[0].prey")
    wrong = t.js("(p) => [...document.querySelectorAll('#q-opts .creature')].map(e => e.dataset.id).filter(i => i !== p)[0]", prey)
    t.click(f'#q-opts .creature[data-id="{wrong}"]')
    t.expect_text("#q-msg", "もういちど")
    for i in range(8):
        t.eq(t.text("#q-progress"), f"だい{i + 1}問 / 8問", "進み")
        prey = t.js("() => quiz.qs[quiz.idx].prey")
        t.click(f'#q-opts .creature[data-id="{prey}"]')
        t.expect_text("#q-msg", "⭕")
        t.wait(1750)
    t.expect_text("#q-text", "8問中 8問 せいかい!")
    t.expect_visible(".app-overlay.show")
    t.js("() => AppUI.hideCelebrate()")
    t.expect_no_speech("最後")


@scenario("g6_u5: ペアでチェーンあて(のぞき見→つくる→こたえあわせ)")
def _(t):
    t.open(U5)
    t.click('.mode-card[data-mode="pair"]')
    t.expect_no_speech("ペア")
    t.eq(t.text("#pr-total"), "1", "1問目")
    t.eq(t.count("#pr-secret .chain-card"), 0, "はじめは かくれている")
    t.click("#pr-peek")
    t.eq(t.count("#pr-secret .chain-card"), 3, "のぞくと 3まい")
    t.eq(t.text("#pr-peek"), "👀 見ています…")
    t.wait(4300)
    t.eq(t.count("#pr-secret .chain-card"), 0, "4秒で かくれる")
    t.eq(t.text("#pr-peek"), "👀 見る")
    sec = t.js("() => prSecret.slice()")
    # わざと ぎゃくに ならべて まちがい
    for cid in reversed(sec):
        t.click(f'#pr-pool .creature[data-id="{cid}"]')
    t.click("#pr-check")
    t.expect_text("#pr-msg", "ちがう")
    t.click("#pr-clear")
    for cid in sec:
        t.click(f'#pr-pool .creature[data-id="{cid}"]')
    t.click("#pr-check")
    t.expect_text("#pr-msg", "ぴったり")
    t.eq(t.count("#pr-secret .chain-card"), 3, "正解で 見える")
    t.js("() => AppUI.hideCelebrate()")
    t.expect_visible("#pr-after")
    log = t.click_say("#pr-say")
    t.eq(len(log), 3, "お手本は 3文")
    t.eq(log[-1], "This is a food chain!", "さいごの文")
    t.eq(t.text("#pr-ok"), "1", "せいかい 1")
    t.click("#pr-next")
    t.eq(t.text("#pr-total"), "2", "2問目")
    t.eq(t.count("#pr-secret .chain-card"), 0, "つぎは また かくれる")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u5: 新部品(ろくおん・黒板・使い方・絵カード)", mic=True)
def _(t):
    import pwkit
    t.open(U5)
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header #btn-app-help"), 1, "❓ 使い方 ボタン")
    t.click("#btn-app-help")
    t.expect_text(".app-help-body", "ペアで チェーンあて")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.click('.mode-card[data-mode="build"]')
    # 絵カード: grass は 実在、plankton は まだ 無いので 絵文字
    t.wait(300)
    if pwkit.has_local_images():
        t.ok(t.js("() => !!document.querySelector('#pool .creature[data-id=grass] img')"), "grass は grass.jpg の 絵")
    if pwkit.has_local_images() and (pwkit.PD_IMAGES / "plankton.jpg").exists():
        t.ok(t.js("() => !!document.querySelector('#pool .creature[data-id=plankton] img')"), "plankton は plankton.jpg の 絵")
    else:
        t.ok(t.js("() => !!document.querySelector('#pool .creature[data-id=plankton] .pemoji')"), "plankton は 絵文字に おちる")
    t.eq(t.js("() => cOf('plankton').img"), "plankton.jpg", "plankton の 指定")
    for cid in ["grass", "mouse", "owl"]:
        t.click(f'#pool .creature[data-id="{cid}"]')
    t.expect_hidden("#rec-chain .app-rec")
    t.click("#btn-say")
    t.expect_visible("#rec-chain .app-rec")
    t.click("#rec-chain .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-chain .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-chain .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-chain .app-rec-play').disabled", timeout=4000)
    log = t.click_say("#rec-chain .app-rec-model")
    t.eq(log, ["Owls eat mice.", "Mice eat grass.", "This is a food chain!"], "お手本")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click(".app-board-btn")
    t.eq(t.count(".app-cfg-btn"), 0, "せいぶつの つながりは 先生用せっていの 対象外")
    t.check_390()
    t.expect_no_speech("新部品")


# ================================================================
# g6_u6 フードマップ
# ================================================================
U6 = "apps/g6_u6_foodmap.html"


@scenario("g6_u6: 図鑑→わたしの食事(言ってみる→たしかめる)")
def _(t):
    t.open(U6)
    t.expect_no_speech("起動")
    t.click('.mode-card[data-mode="atlas"]')
    t.eq(t.count("#atlas-pool .food"), 11, "食材は 11")
    t.click('#atlas-pool .food[data-en="Salmon"]')
    t.click_say("#detail-card .sentence", expect="Salmon is from Chile.")
    t.click('#atlas-pool .food[data-en="Bananas"]')
    t.expect_text("#detail-card .sentence", "Bananas are from the Philippines.")
    t.eq(t.count("#wmap .pin-b"), 1, "地図に ピン")
    t.expect_no_speech("図鑑")
    t.click("#btn-home")
    t.click('.mode-card[data-mode="meal"]')
    t.ok(t.js("() => document.getElementById('btn-meal-try').disabled"), "えらぶ前は 押せない")
    t.click('#meal-pool .food[data-en="Rice"]')
    t.click('#meal-pool .food[data-en="Salmon"]')
    t.click("#btn-meal-try")
    t.expect_visible("#scr-meal-try")
    t.expect_hidden("#meal-line")
    t.click_say("#btn-meal-sayq", expect="What do you usually eat?")
    t.click("#btn-meal-check")
    t.expect_text("#meal-line", "I usually eat rice and salmon.")
    t.click_say("#meal-line", expect="I usually eat rice and salmon.")
    t.click("#btn-meal-back")
    t.click("#btn-meal-clear")
    t.ok(t.js("() => document.getElementById('btn-meal-try').disabled"), "えらびなおし")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u6: 国旗仕分けクイズ(8問)")
def _(t):
    t.open(U6)
    t.click('.mode-card[data-mode="quiz"]')
    t.expect_no_speech("クイズ")
    t.eq(t.count("#q-opts .flag-btn"), 4, "選択肢は 4つ")
    qtext = t.js("() => document.getElementById('q-text').firstChild.textContent")
    t.click_say("#q-text .say-btn", expect=qtext)
    right = t.js("() => quiz.qs[0].country")
    wrong = t.js("(r) => [...document.querySelectorAll('#q-opts .flag-btn')].map(e => e.dataset.k).filter(k => k !== r)[0]", right)
    t.click(f'#q-opts .flag-btn[data-k="{wrong}"]')
    t.expect_text("#q-msg", "ちがう")
    for i in range(8):
        t.eq(t.text("#q-progress"), f"だい{i + 1}問 / 8問", "進み")
        k = t.js("() => quiz.qs[quiz.idx].country")
        t.click(f'#q-opts .flag-btn[data-k="{k}"]')
        t.expect_text("#q-msg", "⭕")
        t.wait(1750)
    t.expect_text("#q-text", "8問中 8問 せいかい!")
    t.expect_visible(".app-overlay.show")
    t.js("() => AppUI.hideCelebrate()")
    t.expect_no_speech("最後")


@scenario("g6_u6: ペア食事インタビュー(名前・He/She・地図)")
def _(t):
    t.open(U6)
    t.click('.mode-card[data-mode="iv"]')
    t.ok(t.js("() => document.getElementById('btn-iv-make').disabled"), "はじめから つくれる")
    t.fill("#iv-who", "aya")
    t.click(".iv-name .hs[data-h=She]")
    t.click('#iv-pool .food[data-en="Rice"]')
    t.click('#iv-pool .food[data-en="Salmon"]')
    t.click('#iv-pool .food[data-en="Bananas"]')
    t.click_say("#iv-say-q", expect="What do you usually eat?")
    t.expect_no_speech("インタビュー")
    t.click("#btn-iv-make")
    t.expect_text("#iv-head", "AYA'S FOOD")
    lines = t.js("() => [...document.querySelectorAll('#iv-lines .iv-line .txt')].map(e => e.textContent)")
    t.eq(lines, ["This is Aya.", "She usually eats rice, salmon and bananas.",
                 "Rice is from Japan.", "Salmon is from Chile.", "Bananas are from the Philippines."], "しょうかい文")
    t.eq(t.count("#iv-map circle[r='15']"), 3, "地図の ピン(国ごと)")
    t.click_say("#iv-lines .iv-line .say-btn", nth=3, expect="Salmon is from Chile.")
    log = t.click_say("#btn-iv-say")
    t.eq(log, lines, "ぜんぶ きく")
    t.click("#btn-iv-clear")
    t.expect_hidden("#iv-result")
    t.eq(t.js("() => document.getElementById('iv-who').value"), "aya", "名前は のこる(えらびなおしのみ)")
    t.ok(t.js("() => document.getElementById('btn-iv-make').disabled"), "食材が 空なら 押せない")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u6: 気づきメモ(保存の かたち)")
def _(t):
    t.open(U6)
    t.js("() => localStorage.setItem('g6_foodmap_memo_v1', 'むかしのメモ')")
    t.open(U6)
    t.click('.mode-card[data-mode="memo"]')
    t.eq(t.js("() => document.getElementById('memo').value"), "むかしのメモ", "保存ずみメモが よめる")
    t.fill("#memo", "サーモンはチリから来ていた")
    t.eq(t.js("() => localStorage.getItem('g6_foodmap_memo_v1')"), "サーモンはチリから来ていた", "保存")
    t.expect_no_speech("メモ")


@scenario("g6_u6: 新部品(ろくおん・先生用せってい・黒板・使い方・絵カード)", mic=True)
def _(t):
    import pwkit
    t.open(U6)
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header #btn-app-help"), 1, "❓ 使い方 ボタン")
    t.click("#btn-app-help")
    t.expect_text(".app-help-body", "インタビュー")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(250)
    # 絵カード: kiwi fruit.jpg は 実在、wheat / soybeans は まだ 無いので 絵文字
    t.click('.mode-card[data-mode="meal"]')
    t.wait(300)
    if pwkit.has_local_images():
        t.ok(t.js("() => !!document.querySelector('#meal-pool .food[data-en=\"Kiwi fruit\"] img')"), "Kiwi fruit は 絵")
    for en, f in [("Wheat", "wheat.jpg"), ("Soybeans", "soybeans.jpg")]:
        have = pwkit.has_local_images() and (pwkit.PD_IMAGES / f).exists()
        sel = 'img' if have else '.femoji'
        t.ok(t.js(f"() => !!document.querySelector('#meal-pool .food[data-en=\"{en}\"] {sel}')"), f"{en} は {'絵' if have else '絵文字'}")
    t.click('#meal-pool .food[data-en="Beef"]')
    t.click('#meal-pool .food[data-en="Corn"]')
    t.click("#btn-meal-try")
    t.expect_hidden("#rec-meal .app-rec")
    t.click("#btn-meal-check")
    t.expect_visible("#rec-meal .app-rec")
    t.click("#rec-meal .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-meal .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-meal .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-meal .app-rec-play').disabled", timeout=4000)
    log = t.click_say("#rec-meal .app-rec-model")
    t.eq(log, ["I usually eat beef and corn."], "お手本")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click(".app-board-btn")
    # 先生用せってい: 食材を かえる(産地・複数形も)
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g6_u6_foodmap', l:{ foods:[
        ['Rice'], ['Salmon'], ['Mangoes', 'mango.jpg', '🥭', 'philippines', '1'],
        ["Tom's tea", '', '🍵', 'nowhere', '']] } })""")
    t.open(U6 + "#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click('.mode-card[data-mode="atlas"]')
    t.eq(t.count("#atlas-pool .food"), 4, "食材の リスト")
    t.click('#atlas-pool .food[data-en="Mangoes"]')
    t.expect_text("#detail-card .sentence", "Mangoes are from the Philippines.")
    t.click('#atlas-pool .food[data-en="Salmon"]')
    t.expect_text("#detail-card .sentence", "Salmon is from Chile.")   # のこした 語は さいしょの 産地
    t.click("#atlas-pool .food", nth=3)
    t.expect_text("#detail-card .sentence", "Tom's tea is from Japan.")  # 産地コードが 無効 → Japan
    t.click("#btn-home")
    t.click('.mode-card[data-mode="quiz"]')
    t.eq(t.count("#q-opts .flag-btn"), 4, "クイズも うごく")
    t.check_390()
    t.expect_no_speech("新部品")


# ================================================================
# g6_u7 ベストメモリーアルバム
# ================================================================
U7 = "apps/g6_u7_memory.html"
U7_KEY = "g6_memory_album_v1"


@scenario("g6_u7: 行事→くわしく→言ってみる→お手本→アルバムにのこす")
def _(t):
    t.open(U7)
    t.expect_no_speech("起動")
    t.eq(t.count("#event-grid .pick"), 10, "行事は 10")
    t.click("#event-grid .pick", nth=0)
    t.expect_visible("#scr-detail")
    t.ok(t.js("() => document.getElementById('btn-make').disabled"), "えらぶ前は 押せない")
    t.eq(t.count("#place-chips .chip"), 7, "場所")
    t.eq(t.count("#did-chips .chip"), 8, "したこと")
    t.eq(t.count("#feel-chips .chip"), 5, "きもち")
    # 絵カードの ない 語(Kyoto)の 絵文字も 絵カードの 枠の 高さの 6割 以上(以前は 文字と 同じ 小ささ)
    em = t.js("""() => { const e = document.querySelector('#place-chips .chip .art .app-card-emoji');
        if (!e) return null; const a = e.closest('.art').getBoundingClientRect();
        return parseFloat(getComputedStyle(e).fontSize) / a.height; }""")
    t.ok(em is not None and em >= 0.6, f"絵文字の チップが 小さい: {em}")
    t.click("#place-chips .chip", nth=2)    # the mountains
    t.click("#did-chips .chip", nth=4)      # enjoyed singing
    t.click("#feel-chips .chip", nth=1)     # exciting
    t.expect_no_speech("材料えらび")
    t.click("#btn-make")
    t.click_say("#try-list .try-line", nth=1, expect="Where did you go?")
    t.click("#btn-check")
    lines = t.js("() => [...document.querySelectorAll('#ap-lines .ap-line')].map(e => e.textContent.replace('🔊 ', ''))")
    t.eq(lines, ["My best memory is the sports day.", "We went to the mountains.", "We enjoyed singing.", "It was exciting!"], "お手本")
    t.click_say("#ap-lines .ap-line", nth=2, expect="We enjoyed singing.")
    log = t.click_say("#btn-speak-all")
    t.eq(log, lines, "ぜんぶ読み上げ")
    t.page.once("dialog", lambda d: d.accept())
    t.click("#btn-save")
    album = t.js("() => JSON.parse(localStorage.getItem('g6_memory_album_v1'))")
    t.eq(album, [{"event": "the sports day", "place": "We went to the mountains.",
                  "did": "We enjoyed singing.", "feel": "It was exciting!"}], "保存の かたち")
    t.click("#btn-album")
    t.eq(t.text("#album-no"), "1 / 1", "アルバム")
    t.expect_text("#album-view", "We enjoyed singing.")
    t.click_say("#album-view .ap-line", nth=1, expect="We went to the mountains.")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u7: むかしの アルバム(保存ずみ)が よめる・ページおくり・けす")
def _(t):
    t.open(U7)
    t.js("""() => localStorage.setItem('g6_memory_album_v1', JSON.stringify([
        {event:'the sports day', place:'We went to Kyoto.', did:'We saw old temples.', feel:'It was fun!'},
        {event:'the school trip', place:'We went to the sea.', did:'We ate lunch together.', feel:'It was great!'}]))""")
    t.open(U7)
    t.click("#btn-album")
    t.eq(t.text("#album-no"), "1 / 2", "2ページ")
    t.expect_text("#album-view", "We saw old temples.")
    t.click("#btn-next")
    t.eq(t.text("#album-no"), "2 / 2", "つぎ")
    t.expect_text("#album-view", "We ate lunch together.")
    t.click_say("#album-view .ap-line", nth=0, expect="My best memory is the school trip.")
    t.page.once("dialog", lambda d: d.accept())
    t.click("#btn-clear-album")
    t.eq(t.text("#album-no"), "0 / 0", "ぜんぶ けす")
    t.eq(t.js("() => localStorage.getItem('g6_memory_album_v1')"), "[]", "保存も 空")
    t.expect_no_speech("最後")


@scenario("g6_u7: 思い出あてっこ(のぞき見→あてる)")
def _(t):
    t.open(U7)
    t.js("""() => localStorage.setItem('g6_memory_album_v1', JSON.stringify([
        {event:'the school trip', place:'We went to the sea.', did:'We ate lunch together.', feel:'It was great!'}]))""")
    t.open(U7)
    t.click("#btn-guess")
    t.expect_visible("#scr-guess")
    t.expect_no_speech("あてっこ")
    t.eq(t.text("#gs-total"), "1", "1問目")
    t.eq(t.count("#gs-secret .s-line"), 0, "はじめは かくれている")
    t.click("#gs-peek")
    t.eq(t.count("#gs-secret .s-line"), 4, "のぞくと 4行")
    t.eq(t.text("#gs-peek"), "👀 見ています…")
    t.expect_text("#gs-secret", "We went to the sea.")
    t.ok("school trip" not in t.text("#gs-secret"), "1行目の 行事名は かくす")
    t.wait(4300)
    t.eq(t.count("#gs-secret .s-line"), 0, "4秒で かくれる")
    t.eq(t.text("#gs-peek"), "👀 見る")
    t.click("#gs-grid .gcard", nth=0)   # sports day = ちがう
    t.expect_text("#gs-judge", "ちがう")
    t.click("#gs-grid .gcard", nth=1)   # school trip
    t.expect_text("#gs-judge", "せいかい")
    t.eq(t.count("#gs-secret .s-line"), 4, "正解で 見える")
    t.js("() => AppUI.hideCelebrate()")
    log = t.click_say("#gs-say")
    t.eq(log, ["My best memory is the school trip.", "We went to the sea.", "We ate lunch together.", "It was great!"], "お手本")
    t.click("#gs-next")
    t.eq(t.text("#gs-total"), "2", "2問目")
    t.eq(t.count("#gs-secret .s-line"), 0, "つぎは また かくれる")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u7: 新部品(絵カードのチップ・ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    import pwkit
    t.open(U7)
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header #btn-app-help"), 1, "❓ 使い方 ボタン")
    t.click("#btn-app-help")
    t.expect_text(".app-help-body", "あてっこ")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.click("#event-grid .pick", nth=1)
    t.wait(400)
    # チップは 絵カード(ある 画像は 絵に、Kyoto / Tokyo など 残りは 絵文字)
    t.eq(t.count("#place-chips.art-chips .chip .app-card-art"), 7, "場所チップは 絵カード")
    labels = {"place-chips": ["the mountains", "the sea", "the museum", "the gym", "the schoolyard"],
              "did-chips": ["saw old temples", "ate lunch together", "enjoyed singing", "enjoyed dancing", "enjoyed running"],
              "feel-chips": ["fun", "exciting", "great", "wonderful", "delicious"]}
    if pwkit.has_local_images():
        for box, names in labels.items():
            got = t.js("""(b) => [...document.querySelectorAll('#' + b + ' .chip')].map(c =>
                [c.querySelector('.clabel').textContent, !!c.querySelector('img')])""", box)
            have = {n for n, im in got if im}
            for n in names:
                t.ok(n in have, f"{n} は 絵カードの 絵が 出る")
    for nm in ["Kyoto", "Tokyo"]:
        t.ok(t.js("(n) => [...document.querySelectorAll('#place-chips .chip')].some(c => c.querySelector('.clabel').textContent === n && !!c.querySelector('.app-card-emoji'))", nm),
             f"{nm} は 絵文字")
    t.click("#place-chips .chip", nth=3)    # the sea
    t.click("#did-chips .chip", nth=3)      # ate lunch together
    t.click("#feel-chips .chip", nth=2)     # great
    t.ok(t.js("() => document.querySelectorAll('#place-chips .chip.on').length === 1"), "えらぶと on")
    t.click("#btn-make")
    t.click("#btn-check")
    t.expect_visible("#rec-page .app-rec")
    t.click("#rec-page .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-page .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-page .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-page .app-rec-play').disabled", timeout=4000)
    log = t.click_say("#rec-page .app-rec-model")
    t.eq(log, ["My best memory is the school trip.", "We went to the sea.", "We ate lunch together.", "It was great!"], "お手本")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click(".app-board-btn")
    t.check_390()
    # 先生用せってい: ことばを かえる(足した ことばの 完成文は 自動)。きえた 行事の ページも よめる
    t.js("""() => localStorage.setItem('g6_memory_album_v1', JSON.stringify([
        {event:'the camping trip', place:'We went to Kyoto.', did:'We saw old temples.', feel:'It was fun!'}]))""")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g6_u7_memory', l:{
        event:[['the sports day'], ['the cooking class', '', '🍳']],
        place:[['the library', '', '📚'], ['the sea']],
        did:[['read books', '', '📖'], ['enjoyed singing']],
        feel:[['fun'], ['cool', '', '😎']] } })""")
    t.open(U7 + "#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.eq(t.count("#event-grid .pick"), 2, "行事の リスト")
    t.click("#event-grid .pick", nth=1)
    t.eq(t.js("() => [...document.querySelectorAll('#place-chips .clabel')].map(c => c.textContent)"), ["the library", "the sea"], "場所")
    t.click("#place-chips .chip", nth=0)
    t.click("#did-chips .chip", nth=0)
    t.click("#feel-chips .chip", nth=1)
    t.click("#btn-make")
    t.click("#btn-check")
    t.eq(t.js("() => [...document.querySelectorAll('#ap-lines .ap-line')].map(e => e.textContent.replace('🔊 ', ''))"),
         ["My best memory is the cooking class.", "We went to the library.", "We read books.", "It was cool!"], "足した ことばの 文")
    t.click("#btn-album")   # camping trip は リストに 無いが ページは よめる
    t.expect_text("#album-view", "My best memory is the camping trip.")
    t.expect_no_speech("新部品")


# ================================================================
# g6_u8 将来の夢スピーチ
# ================================================================
U8 = "apps/g6_u8_dreamspeech.html"


@scenario("g6_u8: 材料→言ってみる→お手本→夢文集にのこす")
def _(t):
    t.open(U8)
    t.expect_no_speech("起動")
    t.eq(t.count("#club-grid .pick"), 11, "部活は 11")
    t.eq(t.count("#skill-grid .pick"), 9, "得意は 9")
    t.eq(t.count("#job-grid .pick"), 12, "夢は 12")
    t.ok(t.js("() => document.getElementById('btn-make').disabled"), "えらぶ前は 押せない")
    t.click('#club-grid .pick[data-en="the brass band"]')
    t.click('#skill-grid .pick[data-en="cooking"]')
    t.click('#job-grid .pick[data-en="an astronaut"]')
    t.expect_no_speech("材料えらび")
    t.click("#btn-make")
    t.eq(t.count("#try-list .try-line"), 3, "しつもんは 3つ")
    t.click_say("#try-list .try-line", nth=2, expect="What do you want to be?")
    t.click("#btn-check")
    lines = t.js("() => [...document.querySelectorAll('#sp-lines .sp-line')].map(e => e.textContent.replace('🔊 ', ''))")
    t.eq(lines, ["Hello, everyone.", "I want to join the brass band in junior high school.", "I'm good at cooking.",
                 "I want to be an astronaut in the future.", "I'll do my best! Thank you."], "お手本")
    t.click_say("#sp-lines .sp-line", nth=2, expect="I'm good at cooking.")
    log = t.click_say("#btn-speak-all")
    t.eq(log, lines, "ぜんぶ読み上げ")
    t.page.once("dialog", lambda d: d.accept())
    t.click("#btn-save")
    book = t.js("() => JSON.parse(localStorage.getItem('g6_dream_book_v1'))")
    t.eq(book, [{"club": "the brass band", "skill": "cooking", "job": "an astronaut"}], "保存の かたち")
    t.click("#btn-book")
    t.eq(t.count("#book-list .book-item"), 1, "文集に 1つ")
    log = t.click_say("#book-list .book-item")
    t.eq(log, ["I want to join the brass band.", "I'm good at cooking.", "I want to be an astronaut."], "文集の 文")
    t.check_390()
    t.click("#btn-new")
    t.eq(t.count("#club-grid .pick.on"), 0, "はじめから")
    t.expect_no_speech("最後")


@scenario("g6_u8: インタビュー→相手のしょうかい→夢文集(3人称)")
def _(t):
    t.open(U8)
    t.click("#btn-iv")
    t.expect_visible("#scr-iv")
    t.ok(t.js("() => document.getElementById('btn-iv-make').disabled"), "はじめから つくれる")
    t.fill("#iv-who", "aya")
    t.click(".iv-name .hs[data-h=She]")
    t.click('#iv-club .pick[data-en="the science club"]')
    t.click('#iv-skill .pick[data-en="math"]')
    t.click('#iv-job .pick[data-en="a vet"]')
    t.click_say('#scr-iv .iv-qh .say-btn', nth=1, expect="What are you good at?")
    t.expect_no_speech("インタビュー")
    t.click("#btn-iv-make")
    t.expect_text("#iv-head", "AYA'S DREAM")
    lines = t.js("() => [...document.querySelectorAll('#iv-lines .iv-line .txt')].map(e => e.textContent)")
    t.eq(lines, ["This is Aya.", "She wants to join the science club.", "She is good at math.", "She wants to be a vet."], "しょうかい文")
    t.click_say("#iv-lines .say-btn", nth=2, expect="She is good at math.")
    log = t.click_say("#btn-iv-say")
    t.eq(log, lines, "ぜんぶ きく")
    t.page.once("dialog", lambda d: d.accept())
    t.click("#btn-iv-save")
    book = t.js("() => JSON.parse(localStorage.getItem('g6_dream_book_v1'))")
    t.eq(book, [{"name": "Aya", "hs": "She", "club": "the science club", "skill": "math", "job": "a vet"}], "保存の かたち")
    t.click("#btn-iv-clear")
    t.expect_hidden("#iv-result")
    t.ok(t.js("() => document.querySelector('.iv-name .hs[data-h=She]').classList.contains('on')"), "She は のこる")
    t.click("#btn-book")
    log = t.click_say("#book-list .book-item")
    t.eq(log, ["This is Aya.", "She wants to join the science club.", "She is good at math.", "She wants to be a vet."], "文集(3人称)")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g6_u8: むかしの 夢文集(保存ずみ)が よめる・けす")
def _(t):
    t.open(U8)
    t.js("""() => localStorage.setItem('g6_dream_book_v1', JSON.stringify([
        {club:'the dance club', skill:'singing', job:'a singer'},
        {name:'Ken', hs:'He', club:'the soccer team', skill:'running', job:'a doctor'}]))""")
    t.open(U8)
    t.click("#btn-book")
    t.eq(t.count("#book-list .book-item"), 2, "2人ぶん")
    t.expect_text("#book-list", "(Ken)")
    log = t.click_say("#book-list .book-item", nth=1)
    t.eq(log[0], "This is Ken.", "名前つき")
    log = t.click_say("#book-list .book-item", nth=0)
    t.eq(log, ["I want to join the dance club.", "I'm good at singing.", "I want to be a singer."], "1人称")
    t.page.once("dialog", lambda d: d.accept())
    t.click("#btn-clear-book")
    t.eq(t.count("#book-list .book-item"), 0, "ぜんぶ けす")
    t.eq(t.js("() => localStorage.getItem('g6_dream_book_v1')"), "[]", "保存も 空")
    t.expect_no_speech("最後")


@scenario("g6_u8: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open(U8)
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header #btn-app-help"), 1, "❓ 使い方 ボタン")
    t.click("#btn-app-help")
    t.expect_text(".app-help-body", "インタビュー")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.click('#club-grid .pick[data-en="the drama club"]')
    t.click('#skill-grid .pick[data-en="math"]')
    t.click('#job-grid .pick[data-en="a nurse"]')
    t.click("#btn-make")
    t.click("#btn-check")
    t.expect_visible("#rec-speech .app-rec")
    t.click("#rec-speech .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-speech .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-speech .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-speech .app-rec-play').disabled", timeout=4000)
    log = t.click_say("#rec-speech .app-rec-model")
    t.eq(log, ["Hello, everyone.", "I want to join the drama club in junior high school.", "I'm good at math.",
               "I want to be a nurse in the future.", "I'll do my best! Thank you."], "お手本")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click(".app-board-btn")
    # 先生用せってい: 夢を かえる。文集の ページは リストから きえた ことばでも よめる
    t.js("""() => localStorage.setItem('g6_dream_book_v1', JSON.stringify([
        {club:'the dance club', skill:'singing', job:'a singer'}]))""")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g6_u8_dreamspeech', l:{
        club:[['the dance club'], ['the cooking club', '', '🍳']],
        job:[['a pilot', 'pilot.jpg', '✈️'], ['a vet']] } })""")
    t.open(U8 + "#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.eq(t.count("#club-grid .pick"), 2, "部活の リスト")
    t.eq(t.count("#skill-grid .pick"), 9, "得意は さいしょの まま")
    t.eq(t.js("() => [...document.querySelectorAll('#job-grid .plabel')].map(c => c.textContent)"), ["a pilot", "a vet"], "夢")
    t.click('#club-grid .pick[data-en="the cooking club"]')
    t.click('#skill-grid .pick[data-en="math"]')
    t.click('#job-grid .pick[data-en="a pilot"]')
    t.click("#btn-make")
    t.click("#btn-check")
    t.expect_text("#sp-lines", "I want to join the cooking club in junior high school.")
    t.expect_text("#sp-lines", "I want to be a pilot in the future.")
    t.click("#btn-book")
    t.expect_text("#book-list", "I want to join the dance club.")
    t.check_390()
    t.expect_no_speech("新部品")
