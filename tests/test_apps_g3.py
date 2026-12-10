"""3年生の アプリの 操作シナリオ(主要な 流れを 最後まで とおす)。

どの シナリオも 次を たしかめる:
  - 画面を すすめても、🔊 / data-say 以外で 勝手に しゃべらない
  - 🔊 を おすと 期待した ことばを 読む
  - 390px 幅で 横スクロールしない
  - JS エラーが 出ない(harness が 自動で 見る)
"""
from harness import scenario


# ================================================================
# 3年 Unit 1 せかいのあいさつ図鑑
# ================================================================
G3U1_SPEAK = {"こんにちは": "Japan", "Hello!": "America", "你好": "China", "안녕하세요": "Korea",
              "Namaste": "India", "Jambo!": "Kenya", "Hei!": "Finland", "Bonjour!": "France"}


@scenario("g3_u1: 図鑑→スタンプ→ミッション→クイズ")
def _(t):
    t.open("apps/g3_u1_greetings.html")
    t.expect_no_speech("起動")
    t.expect_text("#stamp-count", "0 / 8")
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "あいさつ図鑑")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.expect_no_speech("使い方")

    # 図鑑: タイルを おすと その国の あいさつを 1回 読み、スタンプ
    t.click("#mode-zukan")
    t.eq(t.count("#flag-grid .g-flag-tile"), 8, "国旗タイル")
    t.expect_no_speech("図鑑")
    t.click_say("#flag-grid .g-flag-tile", nth=0, expect="こんにちは")
    t.expect_visible("#scr-detail")
    t.expect_text("#d-greet", "こんにちは")
    t.ok(not t.visible("#d-roma"), "日本の ローマ字は 出さない")
    t.expect_text("#stamp-count", "1 / 8")
    t.click_say("#btn-d-speak", expect="こんにちは")
    t.click("#btn-back-zukan")
    t.eq(t.count("#flag-grid .g-flag-tile.got"), 1, "スタンプずみ タイル")
    t.click_say("#flag-grid .g-flag-tile", nth=2, expect="你好")
    t.expect_text("#d-roma", "Ni hao")
    t.expect_text("#stamp-count", "2 / 8")
    saved = t.js("() => Object.keys(localStorage).filter(k => k.includes('g3u1-greetings-stamps')).map(k => localStorage[k])")
    t.ok(saved and "China" in saved[0] and "Japan" in saved[0], f"スタンプが 保存されない: {saved}")
    t.check_390()

    # ミッション
    t.click("#btn-home")
    t.click("#mode-mission")
    t.expect_visible("#scr-mission")
    t.expect_no_speech("ミッション")
    country = t.text("#m-country")
    greet = t.text("#m-greet")
    # ろくおんが 使える 端末では ろくおん部品の 🔊、使えなければ 上の 🔊
    model = "#rec-mission .app-rec-model" if t.visible("#rec-mission .app-rec") else "#btn-m-speak"
    t.ok(t.visible(model) and not (t.visible("#rec-mission .app-rec") and t.visible("#btn-m-speak")),
         "おてほんの 🔊 が 2つ ならぶ / 1つも ない")
    log = t.click_say(model)
    t.eq(len(log), 1, "おてほん")
    t.ok(G3U1_SPEAK.get(log[0]) is not None, f"おてほんが あいさつでない: {log}")
    t.ok(greet.rstrip("!") in log[0] or log[0] == "Namaste", f"表示と 読みが ちがう: {greet} / {log}")
    t.click("#btn-m-done")
    t.expect_no_speech("できた")
    t.click("#btn-m-shuffle")
    t.ok(t.text("#m-country") != country, "べつの ミッションに ならない")
    t.check_390()
    t.click("#btn-back-mode-m")

    # クイズ(5もん): 🔊 で 聞いて 正しい 国を えらぶ
    t.click("#mode-quiz")
    t.expect_text("#qn-8", "8もん")
    t.click("#qn-5")
    t.expect_no_speech("クイズ 出題")
    for i in range(5):
        t.expect_text("#q-idx", str(i + 1))
        log = t.click_say("#btn-q-speak")
        en = G3U1_SPEAK[log[0]]
        t.eq(t.count("#q-opts .g-flag-tile"), 4, "えらびし")
        if i == 0:   # 1もんめは わざと まちがえる
            t.click(f"#q-opts .g-flag-tile:not([data-en='{en}'])")
            t.expect_text("#q-msg", "ちがう")
        t.click(f"#q-opts .g-flag-tile[data-en='{en}']")
        t.expect_text("#q-msg", "せいかい")
        t.expect_no_speech("こたえあわせ")
        t.wait(1650)
    t.expect_visible("#quiz-result")
    t.expect_text("#qr-sub", "5もんちゅう 5もん")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-q-mode")
    t.expect_visible("#scr-mode")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g3_u1: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/g3_u1_greetings.html")
    t.click("#mode-mission")
    t.expect_visible("#rec-mission .app-rec")
    t.click("#rec-mission .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-mission .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-mission .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-mission .app-rec-play').disabled", timeout=4000)
    # ろくおん部品の おてほんは その国の 言語で 読む(上の 🔊 は かくれる)
    t.expect_hidden("#btn-m-speak")
    langs = {"にほん": "ja-JP", "アメリカ": "en-US", "ちゅうごく": "zh-CN", "かんこく": "ko-KR", "インド": "hi-IN",
             "ケニア": "en-US", "フィンランド": "fi-FI", "フランス": "fr-FR"}
    for _i in range(4):
        jp = t.text("#m-country")
        t.reset_speech()
        t.click("#rec-mission .app-rec-model")
        t.eq(t.spoken_langs(), [langs[jp]], f"{jp} の おてほんの 言語")
        t.reset_speech()
        t.click("#btn-m-shuffle")
    t.click("#rec-mission .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-mission .app-rec').dataset.state === 'recording'", timeout=4000)
    t.click("#rec-mission .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-mission .app-rec-play').disabled", timeout=4000)
    t.click("#btn-m-shuffle")
    t.ok(t.js("() => document.querySelector('#rec-mission .app-rec-play').disabled"), "べつの ミッションで ろくおんが のこる")
    t.screenshot("g3_u1_mission")
    t.check_390()
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.check_390()
    # せまめの 画面(800px)で 黒板モードでも モード選択が 横に はみ出さない
    t.click("#btn-home")
    t.page.set_viewport_size({"width": 800, "height": 1000})
    t.wait(250)
    over = t.js("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    t.ok(over <= 1, f"800px の 黒板モードで {over}px はみ出す")
    t.page.set_viewport_size({"width": 1280, "height": 800})
    t.click(".app-board-btn")
    t.click("#btn-help")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.expect_no_speech("新部品")

    # 先生用せってい: 5か国に しぼり、ブラジルを 足す
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g3_u1_greetings', l:{ countries:[
        ['Japan'], ['America'], ['China'], ['France'],
        ['Brazil', 'Brazil.jpg', '🇧🇷', 'ブラジル', 'Olá!', null, 'pt-BR'] ] } })""")
    t.open("apps/g3_u1_greetings.html#cfg=" + enc)
    t.expect_text("#stamp-count", "0 / 5")
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-zukan")
    t.eq(t.count("#flag-grid .g-flag-tile"), 5, "国旗タイル")
    t.click_say("#flag-grid .g-flag-tile", nth=4, expect="Olá!")
    t.expect_text("#d-head", "ブラジル")
    t.ok(not t.visible("#d-roma"), "ローマ字が 空でも 出る")
    t.click("#btn-home")
    t.click("#mode-quiz")
    t.expect_text("#qn-8", "5もん")
    t.click("#qn-8")
    t.expect_text("#q-total", "5")
    log = t.click_say("#btn-q-speak")
    names = {"こんにちは": ("Japan", "にほん"), "Hello!": ("America", "アメリカ"), "你好": ("China", "ちゅうごく"),
             "Bonjour!": ("France", "フランス"), "Olá!": ("Brazil", "ブラジル")}
    en, jp = names[log[0]]
    t.click(f"#q-opts .g-flag-tile[data-en='{en}']")
    t.expect_text("#q-msg", jp + "の「")   # 以前は undefined に なっていた
    # こわれた URL は だまって 既定に もどる
    t.open("apps/g3_u1_greetings.html#cfg=zzzz")
    t.expect_text("#stamp-count", "0 / 8")
    t.expect_no_speech("最後")


# ================================================================
# 3年 Unit 2 きもちジェスチャーカード
# ================================================================
G3U2_WORDS = ["happy", "fine", "good", "sad", "angry", "tired", "hungry", "sleepy", "thirsty", "scared"]


@scenario("g3_u2: カードめくり→ペアれんしゅう→ジェスチャー")
def _(t):
    t.open("apps/g3_u2_feelings.html")
    t.expect_no_speech("起動")
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "ジェスチャーあてっこ")
    t.page.keyboard.press("Escape")
    t.wait(250)

    # カードめくり: めくっても 読まない。🔊 で I'm ○○.
    t.click("#mode-flip")
    t.eq(t.count("#flip-grid .f-fcard"), 10, "カードの 数")
    words = t.js("() => [...document.querySelectorAll('#flip-grid .f-fcard')].map(c => c.dataset.word)")
    t.eq(sorted(words), sorted(G3U2_WORDS), "きもちの ことば")
    for i in range(10):
        t.click("#flip-grid .f-fcard", nth=i, wait=60)
    t.eq(t.count("#flip-grid .f-fcard.flipped"), 10, "ぜんぶ めくれる")
    t.expect_no_speech("めくる")
    t.wait(500)
    t.expect_visible(".app-overlay.show")
    t.js("() => AppUI.hideCelebrate()")
    t.click_say("#flip-grid .f-say-mini", nth=3, expect=f"I'm {words[3]}.")
    t.eq(t.count("#flip-grid .f-fcard.flipped"), 10, "🔊 で カードが もどる")
    t.click("#flip-grid .f-fcard", nth=0)
    t.eq(t.count("#flip-grid .f-fcard.flipped"), 9, "タップで もどらない")
    t.check_390()

    # ペアれんしゅう
    t.click("#btn-home")
    t.click("#mode-pair")
    t.expect_text("#pair-turn-chip", "A さん")
    t.click_say("#pair-ask-btn", expect="How are you?")
    t.eq(t.count("#pair-emos .app-card"), 10, "きもちカード")
    t.click('#pair-emos .app-card[data-word="sleepy"]')
    t.expect_visible("#pair-say-panel")
    t.expect_text("#pair-say-sentence", "I'm sleepy.")
    t.expect_no_speech("えらぶ(子どもが 言う)")
    t.click_say("#btn-pair-say", expect="I'm sleepy.")
    t.check_390()
    t.click("#btn-pair-ok")
    t.expect_visible("#pair-next-panel")
    t.expect_text("#pair-next-sub", "B さん")
    t.click("#btn-pair-next-swap")
    t.expect_text("#pair-turn-chip", "B さん")
    t.expect_visible("#pair-pick-panel")
    t.click('#pair-emos .app-card[data-word="happy"]')
    t.click("#btn-pair-back")
    t.expect_visible("#pair-pick-panel")
    t.click("#btn-pair-swap")
    t.expect_text("#pair-turn-chip", "A さん")
    t.expect_no_speech("ペア")

    # ジェスチャー: ルーレット → スタート → せいかい
    t.click("#btn-home")
    t.click("#mode-gesture")
    t.click("#btn-ges-roll")
    t.page.wait_for_selector("#btn-ges-start", timeout=6000)
    w1 = t.text("#ges-word")
    t.ok(w1 in G3U2_WORDS, f"お題が きもちでない: {w1}")
    t.expect_text("#ges-hint", "ヒント")
    t.click("#btn-ges-start")
    t.expect_visible("#ges-count-wrap")
    t.click("#btn-ges-correct")
    t.expect_text("#ges-actions .f-correct-msg", w1)
    t.js("() => AppUI.hideCelebrate()")
    t.expect_no_speech("ジェスチャー")
    # 2回目は タイムアップまで まつ
    t.click("#btn-ges-again")
    t.page.wait_for_selector("#btn-ges-start", timeout=6000)
    w2 = t.text("#ges-word")
    t.ok(w2 != w1, "おなじ お題が つづく")
    t.click("#btn-ges-start")
    t.page.wait_for_selector("#ges-timer-wrap:not(.app-hidden)", timeout=6000)
    t.page.wait_for_selector("#btn-ges-hear", timeout=13000)
    t.expect_visible("#ges-timeup-msg")
    t.expect_no_speech("タイムアップ")
    t.click_say("#btn-ges-hear", expect=f"I'm {w2}!")
    t.check_390()
    t.click("#btn-home")
    t.expect_visible("#scr-mode")
    t.expect_no_speech("最後")


@scenario("g3_u2: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/g3_u2_feelings.html")
    t.click("#mode-pair")
    t.click('#pair-emos .app-card[data-word="hungry"]')
    t.expect_visible("#rec-pair .app-rec")
    t.click("#rec-pair .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-pair .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-pair .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-pair .app-rec-play').disabled", timeout=4000)
    t.click_say("#rec-pair .app-rec-model", expect="I'm hungry.")
    t.screenshot("g3_u2_pair")
    t.check_390()
    t.click("#btn-pair-back")
    t.click('#pair-emos .app-card[data-word="sad"]')
    t.ok(t.js("() => document.querySelector('#rec-pair .app-rec-play').disabled"), "べつの きもちで ろくおんが のこる")
    t.click_say("#rec-pair .app-rec-model", expect="I'm sad.")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.check_390()
    t.click(".app-board-btn")
    t.click("#btn-help")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.expect_no_speech("新部品")

    # 先生用せってい: 4つに しぼり、excited(ヒントなし)を 足す
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g3_u2_feelings', l:{ emotions:[
        ['happy'], ['sad'], ['hungry'], ['excited', 'excited.jpg', '🤩'] ] } })""")
    t.open("apps/g3_u2_feelings.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-flip")
    t.eq(sorted(t.js("() => [...document.querySelectorAll('#flip-grid .f-fcard')].map(c => c.dataset.word)")),
         ["excited", "happy", "hungry", "sad"], "めくりカード")
    for i in range(4):
        t.click("#flip-grid .f-fcard", nth=i, wait=60)
    t.wait(500)
    t.expect_text(".app-overlay.show", "4この")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-home")
    t.click("#mode-pair")
    t.eq(t.count("#pair-emos .app-card"), 4, "ペアの カード")
    t.click('#pair-emos .app-card[data-word="excited"]')
    t.click_say("#btn-pair-say", expect="I'm excited.")
    t.click("#btn-home")
    t.click("#mode-gesture")
    for _ in range(4):   # 4つ ぜんぶ 出す(ヒントが 空でも こわれない)
        t.click("#btn-ges-roll" if t.visible("#btn-ges-roll") else "#btn-ges-reroll")
        t.page.wait_for_selector("#btn-ges-start", timeout=6000)
        w = t.text("#ges-word")
        hint = t.text("#ges-hint")
        t.ok("undefined" not in hint, f"ヒントが undefined: {hint}")
        if w == "excited":
            t.eq(hint.strip(), "", "ヒントなし")
    t.expect_no_speech("最後")


# ================================================================
# 3年 Unit 3 すうじかくれんぼゲーム
# ================================================================
G3U3_ITEMS = ["cats", "dogs", "rabbits", "birds", "apples", "bananas", "stars", "balls", "pencils", "fish"]


def g3u3_count_round(t, items=G3U3_ITEMS, wrong_first=True):
    """いくつクイズ レベル1 を 5もん とおす(かぞえて こたえる)"""
    t.click('.nq-level-card[data-lv="1"]')
    t.expect_visible("#nq-play")
    for i in range(5):
        t.expect_text("#nq-progress", f"だい{i + 1}もん / 5もん")
        ask = t.text("#nq-ask")
        item = ask[len("How many "):-1]
        t.ok(ask.startswith("How many ") and item in items, f"しつもん: {ask}")
        t.expect_no_speech("出題")
        if i == 0:
            t.click_say("#nq-say", expect=ask)
        n = t.count("#nq-field .nq-item")
        t.eq(t.count(f'#nq-opts .nq-opt[data-n="{n}"]'), 1, "こたえの ボタン")
        if i == 0 and wrong_first:
            t.click(f'#nq-opts .nq-opt:not([data-n="{n}"])')
            t.eq(t.text("#nq-score"), "0", "まちがいで 点が ふえる")
        t.click(f'#nq-opts .nq-opt[data-n="{n}"]')
        t.expect_text("#nq-msg", f"({n})")
        t.wait(1600)
    t.expect_text("#nq-msg", "5もんちゅう 5もん せいかい")
    t.eq(t.text("#nq-ask"), "Perfect!", "パーフェクト")
    t.js("() => AppUI.hideCelebrate()")


def g3u3_hidden(t):
    t.page.wait_for_function("() => !document.querySelector('#nm-keys .nm-key').disabled", timeout=5000)
    return t.js("() => [...document.querySelectorAll('#nm-board .nm-cell.flipped')].map(c => +c.dataset.n)")


@scenario("g3_u3: いくつクイズ→ミッシングナンバー(ひとり・こうはく戦)")
def _(t):
    t.open("apps/g3_u3_numbers.html")
    t.expect_no_speech("起動")
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "ミッシングナンバー")
    t.page.keyboard.press("Escape")
    t.wait(250)

    t.click('.app-mode-card[data-mode="count"]')
    t.eq(t.count(".nq-level-card"), 3, "レベル")
    g3u3_count_round(t)
    t.check_390()
    t.click("#nq-changelv2")
    t.expect_visible("#nq-level")

    # ミッシングナンバー(ひとり)
    t.click("#btn-home")
    t.click('.app-mode-card[data-mode="missing"]')
    t.eq(t.count("#nm-board .nm-cell"), 10, "1〜10")
    hidden = g3u3_hidden(t)
    t.eq(len(hidden), 3, "かくす数")
    t.expect_no_speech("ミッシング")
    shown = [n for n in range(1, 11) if n not in hidden]
    names = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
    t.click_say(f'#nm-board .nm-cell[data-n="{shown[0]}"]', expect=names[shown[0]])
    t.click(f'#nm-keys .nm-key[data-n="{shown[1]}"]')
    t.expect_text("#nm-solo-score", "0")
    for n in hidden:
        t.click(f'#nm-keys .nm-key[data-n="{n}"]')
    t.expect_text("#nm-status", "ぜんぶ みつけた")
    t.expect_text("#nm-solo-score", "3")
    t.js("() => AppUI.hideCelebrate()")
    # はんい 1〜20・かくす数 5
    t.click('#nm-setup [data-range="20"]')
    t.click('.seg-row [data-hide="5"]')
    t.eq(t.count("#nm-board .nm-cell"), 20, "1〜20")
    t.eq(len(g3u3_hidden(t)), 5, "かくす数 5")
    t.check_390()
    # こうはく戦: あか → しろ と こうたい
    t.click("#nm-team-toggle")
    t.expect_text("#nm-team-toggle", "ON")
    hidden = g3u3_hidden(t)
    t.expect_text("#nm-turn", "あか")
    t.click(f'#nm-keys .nm-key[data-n="{hidden[0]}"]')
    t.expect_text("#nm-red-score", "1")
    t.expect_text("#nm-turn", "しろ")
    t.click(f'#nm-keys .nm-key[data-n="{hidden[1]}"]')
    t.expect_text("#nm-white-score", "1")
    t.expect_text("#nm-lead", "同点")
    t.click("#nm-reset-score")
    t.expect_text("#nm-red-score", "0")
    t.click("#nm-newround")
    t.eq(len(g3u3_hidden(t)), 5, "あたらしい もんだい")
    t.check_390()
    t.click("#btn-home")
    t.expect_visible("#scr-mode")
    t.expect_no_speech("最後")


@scenario("g3_u3: 新部品(先生用せってい・黒板・使い方)")
def _(t):
    t.open("apps/g3_u3_numbers.html")
    t.click("#btn-help")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.expect_visible("#scr-mode #btn-cfg[data-teacher]")
    t.eq(t.count(".app-cfg-btn"), 1, "⚙️ 先生用 は 1つ")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click('.app-mode-card[data-mode="count"]')
    t.click('.nq-level-card[data-lv="2"]')
    # 黒板モードでも 絵は フィールドの 中に おさまる
    t.wait(600)
    inside = t.js("""() => { const f = document.getElementById('nq-field'), W = f.clientWidth, H = f.clientHeight;
        return [...f.querySelectorAll('.nq-item')].every(e => { const m = e.style.transform.match(/translate\\(([-\\d.]+)px,\\s*([-\\d.]+)px\\)/);
            return m && +m[1] >= 0 && +m[2] >= 0 && +m[1] + e.offsetWidth <= W + 1 && +m[2] + e.offsetHeight <= H + 1; }); }""")
    t.ok(inside, "絵が フィールドの 外に 出る " + str(t.js("() => { const f = document.getElementById('nq-field'); return [f.clientWidth, f.clientHeight, [...f.querySelectorAll('.nq-item')].map(e => e.style.transform + ' ' + e.offsetWidth)]; }")))
    t.check_390()
    t.click(".app-board-btn")
    t.click("#btn-home")
    t.expect_no_speech("新部品")

    # 先生用せってい: 絵を 2つに かえる(1つは 新しい ことば)
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g3_u3_numbers', l:{ items:[
        ['apples'], ['cars', 'car.jpg', '🚗'] ] } })""")
    t.open("apps/g3_u3_numbers.html#cfg=" + enc)
    t.expect_text("#btn-cfg", "使用中")
    t.click('.app-mode-card[data-mode="count"]')
    g3u3_count_round(t, items=["apples", "cars"], wrong_first=False)
    t.expect_no_speech("最後")


# ================================================================
# 3年 Unit 4-5 すきなもの アンケート
# ================================================================
@scenario("g3_u45: インタビュー→けっか / クラスしゅうけい→はっぴょう")
def _(t):
    st = lambda: t.js("() => ({ records: window.__survey.records.slice(), tally: Object.assign({}, window.__survey.tally) })")  # noqa: E731
    t.page.on("dialog", lambda d: d.accept())
    t.open("apps/g3_u45_survey.html")
    t.expect_no_speech("起動")
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "クラスしゅうけい")
    t.page.keyboard.press("Escape")
    t.wait(250)

    # インタビュー
    t.click("#mode-interview")
    t.eq(t.js("() => [...document.querySelectorAll('#i-cats .app-mode-card')].map(b => b.dataset.cat)"),
         ["color", "sport", "food"], "なかま")
    t.click('#i-cats .app-mode-card[data-cat="sport"]')
    t.eq(t.js("() => [...document.querySelectorAll('#i-items .app-card')].map(b => b.dataset.item)"),
         ["baseball", "soccer", "tennis", "swimming", "basketball", "dodgeball"], "スポーツの ことば")
    t.click('#i-items .app-card[data-item="soccer"]')
    t.expect_text("#i-question", "Do you like soccer?")
    t.expect_no_speech("きろく画面")
    t.click_say("#btn-i-speak", expect="Do you like soccer?")
    t.click_say("#btn-i-speak-slow", expect="Do you like soccer?")
    for yes in (True, True, False, True):
        t.click("#btn-yes" if yes else "#btn-no")
    t.expect_text("#i-item-yes", "3")
    t.expect_text("#i-item-no", "1")
    t.click('#i-strip button[data-item="tennis"]')
    t.expect_text("#i-question", "Do you like tennis?")
    t.click("#btn-no")
    t.expect_text("#i-flash", "5にん")
    t.expect_text("#i-total", "5")
    t.click("#btn-i-undo")
    t.expect_text("#i-total", "4")
    t.click("#btn-yes")
    t.eq(len(st()["records"]), 5, "きろく")
    t.expect_no_speech("インタビュー")
    t.check_390()
    t.click("#btn-i-change-cat")
    t.click('#i-cats .app-mode-card[data-cat="color"]')
    t.click('#i-items .app-card[data-item="blue"]')
    t.expect_visible("#i-visual .sv-swatch")
    t.click("#btn-yes")
    t.click("#btn-i-result-2")
    t.expect_text("#i-result-total", "6")
    t.eq(t.count("#i-charts .sv-chart"), 2, "グラフ(いろ・スポーツ)")
    t.eq(t.js("() => [...document.querySelectorAll('#i-charts .sv-chart[data-cat=sport] .sv-row')].map(r => r.dataset.item)"),
         ["soccer", "tennis"], "スポーツの グラフ")
    t.check_390()
    t.click("#btn-i-reset")
    t.expect_text("#i-result-total", "まだ")
    t.eq(len(st()["records"]), 0, "さいしょから")

    # クラスしゅうけい
    t.click("#btn-home")
    t.click("#mode-class")
    t.click('#c-cats .app-mode-card[data-cat="color"]')
    t.eq(t.count("#c-tiles .sv-tile"), 8, "いろの タイル")
    for en in ("blue", "blue", "red", "blue", "green", "green"):
        t.click(f'#c-tiles .sv-tile[data-item="{en}"]', wait=60)
    t.click('#c-tiles .sv-minus[data-minus="red"]')
    t.expect_text("#c-total", "5")
    t.expect_text("#c-head-word", "green")
    t.eq(st()["tally"], {"color|blue": 3, "color|red": 0, "color|green": 2}, "しゅうけい")
    t.eq(t.js("() => document.querySelector('#c-chart .sv-row').dataset.item"), "blue", "グラフの 1い")
    t.check_390()
    t.click("#btn-c-announce")
    t.expect_visible("#rank-overlay.show")
    t.page.wait_for_function("() => document.querySelector('#rank-podium .sv-pod.r1.on')", timeout=5000)
    t.expect_text("#rank-sub", "1いは blue!")
    t.expect_text("#rank-say", "We like blue!")
    t.eq(t.count("#rank-podium .sv-pod"), 2, "ひょうしょうだい")
    t.expect_no_speech("はっぴょう")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-rank-close")
    t.click("#btn-c-reset")
    t.expect_text("#c-total", "0")
    t.click("#btn-c-change-cat")
    t.click('#c-cats .app-mode-card[data-cat="food"]')
    t.eq(t.js("() => [...document.querySelectorAll('#c-tiles .sv-tile')].map(b => b.dataset.item)"),
         ["apples", "bananas", "pizza", "curry and rice", "ice cream", "melons"], "たべもの")
    t.click("#btn-home")
    t.expect_no_speech("最後")


@scenario("g3_u45: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/g3_u45_survey.html")
    t.click("#mode-interview")
    t.click('#i-cats .app-mode-card[data-cat="food"]')
    t.click('#i-items .app-card[data-item="pizza"]')
    t.expect_visible("#rec-ask .app-rec")
    t.click("#rec-ask .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-ask .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-ask .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-ask .app-rec-play').disabled", timeout=4000)
    t.click_say("#rec-ask .app-rec-model", expect="Do you like pizza?")
    t.screenshot("g3_u45_ask")
    t.check_390()
    t.click('#i-strip button[data-item="melons"]')
    t.ok(t.js("() => document.querySelector('#rec-ask .app-rec-play').disabled"), "べつの ことばで ろくおんが のこる")
    t.click_say("#rec-ask .app-rec-model", expect="Do you like melons?")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.check_390()
    t.click(".app-board-btn")
    t.click("#btn-help")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.expect_no_speech("新部品")

    # 先生用せってい: いろに orange(色は 空 → 色名を そのまま)を 足し、たべものを 3つに
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g3_u45_survey', l:{
        color:[['red'], ['blue'], ['orange']],
        food:[['pizza'], ['sushi', 'sushi.jpg', '🍣'], ['apples']] } })""")
    t.open("apps/g3_u45_survey.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-class")
    t.expect_text('#c-cats .app-mode-card[data-cat="color"]', "3この")
    t.expect_text('#c-cats .app-mode-card[data-cat="sport"]', "6この")
    t.click('#c-cats .app-mode-card[data-cat="color"]')
    t.eq(t.js("() => [...document.querySelectorAll('#c-tiles .sv-tile')].map(b => b.dataset.item)"),
         ["red", "blue", "orange"], "いろ")
    bg = t.js("() => getComputedStyle(document.querySelector('#c-tiles .sv-tile[data-item=orange] .sv-swatch')).backgroundColor")
    t.eq(bg, "rgb(255, 165, 0)", "orange の 色")
    t.click('#c-tiles .sv-tile[data-item="orange"]')
    t.expect_text("#c-head-word", "orange")
    t.click("#btn-c-change-cat")
    t.click('#c-cats .app-mode-card[data-cat="food"]')
    t.eq(t.js("() => [...document.querySelectorAll('#c-tiles .sv-tile')].map(b => b.dataset.item)"),
         ["pizza", "sushi", "apples"], "たべもの")
    t.expect_no_speech("最後")


# ================================================================
# 3年 Unit 6 アルファベット大文字かるた
# (かるたは 読み上げが ゲームの 中心。モードカード(data-say)を おすと 出題を 読む)
# ================================================================
def g3u6_play_karuta(t, n, wrong_first=False):
    ks = lambda: t.js("() => window.__karutaState()")  # noqa: E731
    for i in range(n):
        t.page.wait_for_function("() => window.__karutaState().target", timeout=4000)
        tgt = ks()["target"]
        t.eq(t.spoken(), [tgt], f"{i + 1}まいめの よみあげ")
        t.reset_speech()
        if i == 0 and wrong_first:
            t.click(f'#board .k-tile:not([data-l="{tgt}"]):not(.k-taken)')
            t.eq(ks()["combo"], 0, "お手つき")
            t.expect_no_speech("お手つき")
        t.click(f'#board .k-tile[data-l="{tgt}"]', wait=40)
        t.page.wait_for_function(f"() => window.__karutaState().remaining === {n - i - 1}", timeout=4000)


@scenario("g3_u6: ひとりで れんしゅう(A〜M)→じこベスト")
def _(t):
    ks = lambda: t.js("() => window.__karutaState()")  # noqa: E731
    t.open("apps/g3_u6_alphabet.html")
    t.expect_no_speech("起動")
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "もじさがし")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.expect_no_speech("使い方")
    t.click('.k-range-btn[data-r="first"]')
    t.expect_no_speech("はんい")
    t.click("#mode-personal")
    t.eq(t.count("#board .k-tile"), 13, "A〜M の カード")
    t.eq(sorted(t.js("() => [...document.querySelectorAll('#board .k-tile')].map(b => b.dataset.l)")),
         list("ABCDEFGHIJKLM"), "カードの 文字")
    t.wait(800)
    tgt = ks()["target"]
    t.click_say("#btn-repeat", expect=tgt)
    t.click_say("#btn-repeat", expect=tgt)   # 2回目も 同じ 文字
    t.js("() => { window.__speakLog.length = 0; window.__speakLog.push(window.__karutaState().target); }")
    t.check_390()
    g3u6_play_karuta(t, 13, wrong_first=True)
    t.page.wait_for_function("() => window.__karutaState().screen === 'result'", timeout=4000)
    t.expect_text("#res-title", "じこベスト")
    t.ok(ks()["comboBest"] >= 12, "コンボ")
    t.ok(ks()["best"] and ks()["best"]["ms"] > 0, "じこベストが 保存されない")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-home2")
    t.expect_text("#best-badge", "A〜M")
    t.click('.k-range-btn[data-r="all"]')
    t.expect_hidden("#best-badge")
    t.expect_no_speech("最後")


@scenario("g3_u6: でんしこくばん(N〜Z)→もじさがし")
def _(t):
    ks = lambda: t.js("() => window.__karutaState()")  # noqa: E731
    t.open("apps/g3_u6_alphabet.html")
    t.click('.k-range-btn[data-r="second"]')
    t.click("#mode-board")
    t.expect_visible("#scorebar")
    t.expect_hidden("#hud-time")
    g3u6_play_karuta(t, 13)
    t.eq(ks()["teamScore"], {"red": 7, "white": 6}, "あか・しろ こうごに")
    t.page.wait_for_function("() => document.getElementById('res-title').textContent.includes('かち')", timeout=4000)
    t.expect_text("#res-title", "あかチームの かち")
    t.js("() => AppUI.hideCelebrate()")
    t.expect_no_speech("けっか")

    # もじさがし(N〜Z: 8もん)
    t.click("#btn-home2")
    t.click("#mode-search")
    t.eq(t.count("#board2 .k-tile"), 13, "N〜Z の カード")
    for i in range(8):
        t.page.wait_for_function(f"() => window.__karutaState().sIdx === {i}", timeout=4000)
        word = t.text("#search-word").split(" starts with")[0]
        t.ok(word[0].upper() in "NOPQRSTUVWXYZ", f"N〜Z の ことばでない: {word}")
        t.eq(t.spoken(), [f"{word}! {word} starts with..."], "もじさがしの よみあげ")
        t.reset_speech()
        if i == 0:
            t.click_say("#btn-repeat2", expect=f"{word}! {word} starts with...")
            t.click(f'#board2 .k-tile:not([data-l="{word[0].upper()}"])')
            t.expect_no_speech("まちがい")
        t.click(f'#board2 .k-tile[data-l="{word[0].upper()}"]', wait=60)
    t.page.wait_for_function("() => window.__karutaState().screen === 'result'", timeout=4000)
    t.expect_text("#res-title", "8もん中 8もん")
    t.js("() => AppUI.hideCelebrate()")
    t.check_390()
    t.click("#btn-home2")
    t.expect_no_speech("最後")


@scenario("g3_u6: 新部品(先生用せってい・黒板・使い方)")
def _(t):
    ks = lambda: t.js("() => window.__karutaState()")  # noqa: E731
    t.open("apps/g3_u6_alphabet.html")
    t.click("#btn-help")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.expect_visible("#scr-mode #btn-cfg[data-teacher]")
    t.eq(t.count(".app-cfg-btn"), 1, "⚙️ 先生用 は 1つ")
    t.expect_no_speech("新部品")
    # 黒板モードでも 26まいの 盤面が 画面に おさまり、タップできる
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click("#mode-personal")
    t.wait(900)
    t.screenshot("g3_u6_board")
    fit = t.js("""() => { const r = [...document.querySelectorAll('#board .k-tile')].map(e => e.getBoundingClientRect());
        return { bottom: Math.max(...r.map(x => x.bottom)), right: Math.max(...r.map(x => x.right)), vh: innerHeight, vw: innerWidth }; }""")
    t.ok(fit["bottom"] <= fit["vh"] + 1 and fit["right"] <= fit["vw"] + 1, f"盤面が 画面から はみ出す: {fit}")
    tgt = ks()["target"]
    t.click(f'#board .k-tile[data-l="{tgt}"]')
    t.page.wait_for_function("() => window.__karutaState().remaining === 25", timeout=4000)
    t.check_390()
    t.click("#btn-home")
    # もじさがしも 黒板モードで 横に はみ出さない(列を ふやしすぎない)
    t.click("#mode-search")
    t.wait(300)
    over = t.js("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    t.ok(over <= 1, f"もじさがしが 横に {over}px はみ出す")
    t.click("#btn-home")
    t.click(".app-board-btn")
    t.reset_speech()
    # 高さの ひくい 画面でも 横に はみ出さない(以前は 1024x600 で はみ出していた)
    t.page.set_viewport_size({"width": 1024, "height": 600})
    t.click("#mode-search")
    t.wait(300)
    over = t.js("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    t.ok(over <= 1, f"1024x600 で もじさがしが 横に {over}px はみ出す")
    t.click("#btn-home")
    t.page.set_viewport_size({"width": 1280, "height": 800})
    t.reset_speech()

    # 先生用せってい: もじさがしの ことばを 5つに(小文字で 足した ことば・頭文字が 文字でない ことばも)
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g3_u6_alphabet', l:{ words:[
        ['Apple'], ['Cat'], ['bear', 'bear.jpg', '🐻'], ['Monkey'], ['3D glasses', '', '🕶'] ] } })""")
    t.open("apps/g3_u6_alphabet.html#cfg=" + enc)
    t.expect_text("#btn-cfg", "使用中")
    t.click('.k-range-btn[data-r="first"]')
    t.click("#mode-search")
    seen = []
    for i in range(4):
        t.page.wait_for_function(f"() => window.__karutaState().sIdx === {i}", timeout=4000)
        word = t.text("#search-word").split(" starts with")[0]
        seen.append(word)
        t.reset_speech()
        t.click(f'#board2 .k-tile[data-l="{word[0].upper()}"]', wait=60)
    t.eq(sorted(seen), ["Apple", "Cat", "Monkey", "bear"], "先生の ことば(頭文字が 文字でない ものは つかわない)")
    t.page.wait_for_function("() => window.__karutaState().screen === 'result'", timeout=4000)
    t.expect_text("#res-title", "4もん中 4もん")
    t.js("() => AppUI.hideCelebrate()")
    t.reset_speech()


# ================================================================
# 3年 Unit 7 This is for you カードメーカー
# ================================================================
def g3u7_drag(t, src_sel, dst_sel):
    s = t.page.locator(src_sel).first.bounding_box()
    d = t.page.locator(dst_sel).first.bounding_box()
    t.page.mouse.move(s["x"] + s["width"] / 2, s["y"] + s["height"] / 2)
    t.page.mouse.down()
    for k in range(1, 9):
        t.page.mouse.move(s["x"] + s["width"] / 2 + (d["x"] + d["width"] / 2 - s["x"] - s["width"] / 2) * k / 8,
                          s["y"] + s["height"] / 2 + (d["y"] + d["height"] / 2 - s["y"] - s["height"] / 2) * k / 8)
    t.page.mouse.up()
    t.wait(150)


def g3u7_shop(t):
    """おみせやさん: メモの 3つを たなから トレイへ"""
    cs = lambda: t.js("() => window.__cardState()")  # noqa: E731
    t.click("#mode-shop")
    t.eq(t.count("#shelf .c-item"), 24, "たなの かたち")
    t.eq(t.count("#memo .c-memo-item"), 3, "おかいものメモ")
    t.expect_no_speech("おみせ")
    memo = t.js("() => [...document.querySelectorAll('#memo .c-memo-item span')].map(s => s.textContent)")
    for i, m in enumerate(memo):
        if i == 0:
            art = "An" if m[0] in "aeiou" else "A"
            t.click_say(f'#memo .c-memo-item[data-memo="{i}"]', expect=f"{art} {m}, please.")
        idx = t.js("(m) => [...document.querySelectorAll('#shelf .c-item')].findIndex(b => b.getAttribute('aria-label') === m && !b.classList.contains('taken'))", m)
        t.ok(idx >= 0, f"たなに {m} が ない")
        g3u7_drag(t, f'#shelf .c-item[data-i="{idx}"]', "#tray")
        t.expect_visible(".c-bubble")
    t.eq(t.count("#memo .c-memo-item.done"), 3, "メモが ぜんぶ ✓ に")
    t.eq(len(cs()["tray"]), 3, "トレイ")
    t.expect_text("#tray-count", "3")
    t.js("() => AppUI.hideCelebrate()")
    t.click_say(".c-bubble", expect="Here you are.")
    return memo


@scenario("g3_u7: おみせやさん→カードをつくる→かんせい", height=1100)
def _(t):
    cs = lambda: t.js("() => window.__cardState()")  # noqa: E731
    t.open("apps/g3_u7_card.html")
    t.expect_no_speech("起動")
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "おみせやさん")
    t.page.keyboard.press("Escape")
    t.wait(250)

    memo = g3u7_shop(t)
    t.click_say('.c-line[data-say="Hello. What do you want?"]', expect="Hello. What do you want?")
    t.click_say('.c-line[data-say="Thank you."]', expect="Thank you.")
    t.click('#tray-grid [data-tdel="2"]')
    t.eq(len(cs()["tray"]), 2, "トレイから けす")
    t.check_390()
    t.click("#btn-to-make")
    t.eq(cs()["screen"], "make", "つくる画面")
    t.eq(len(cs()["purchased"]), 2, "かってきた かたち")
    t.expect_visible("#tab-bought")
    t.click('#pal-shapes [data-bought="0"]')
    t.eq(len(cs()["objs"]), 1, "かってきた かたちを おく")
    t.expect_no_speech("つくる")

    # ぜんぶの かたち: 青い 星 → 🔊
    t.click("#tab-all")
    t.click('#pal-colors [data-color="#3498db"]')
    t.click('#pal-shapes [data-shape="star"]')
    o = cs()["objs"][-1]
    t.eq((o["shape"], o["color"]), ("star", "#3498db"), "あおい ほし")
    t.click_say("#btn-say", expect="A blue star, please.")
    t.click('#pal-colors [data-color="#e67e22"]')   # えらんでいる 星が オレンジに
    t.eq(cs()["objs"][-1]["color"], "#e67e22", "いろを かえる")
    t.click_say("#btn-say", expect="An orange star, please.")
    t.click("#btn-copy")
    t.eq(len(cs()["objs"]), 3, "コピー")
    t.click("#btn-del")
    t.eq(len(cs()["objs"]), 2, "さくじょ")
    t.click("#btn-undo")
    t.eq(len(cs()["objs"]), 3, "もどす")
    t.click('#pal-bg [data-bg="#e3f2fd"]')
    t.eq(cs()["bg"], "#e3f2fd", "カードの いろ")
    t.expect_no_speech("つくる 操作")
    t.check_390()

    # かんせい: To / From を かく
    t.click("#btn-done")
    t.eq(cs()["screen"], "done", "かんせい画面")
    t.js("() => AppUI.hideCelebrate()")
    t.wait(200)
    b = t.page.locator("#write").bounding_box()
    t.page.mouse.move(b["x"] + b["width"] * 0.3, b["y"] + b["height"] * 0.8)
    t.page.mouse.down()
    t.page.mouse.move(b["x"] + b["width"] * 0.5, b["y"] + b["height"] * 0.85, steps=5)
    t.page.mouse.up()
    t.eq(cs()["strokes"], 1, "手書き")
    t.click("#btn-wundo")
    t.eq(cs()["strokes"], 0, "ひともじ もどす")
    t.click_say("#btn-say-done", expect="This is for you.")
    t.check_390()
    t.click("#btn-reedit")
    t.eq(cs()["screen"], "make", "つくりなおす")
    t.click("#btn-clear")
    t.eq(len(cs()["objs"]), 0, "ぜんぶけす")
    t.click("#btn-home")
    t.expect_visible("#scr-mode")
    t.expect_no_speech("最後")


@scenario("g3_u7: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True, height=1100)
def _(t):
    cs = lambda: t.js("() => window.__cardState()")  # noqa: E731
    t.open("apps/g3_u7_card.html")
    t.click("#mode-make")
    t.click("#btn-done")
    t.js("() => AppUI.hideCelebrate()")
    t.expect_visible("#rec-done .app-rec")
    t.click("#rec-done .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-done .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-done .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-done .app-rec-play').disabled", timeout=4000)
    t.click_say("#rec-done .app-rec-model", expect="This is for you.")
    t.screenshot("g3_u7_done")
    t.check_390()
    t.click("#btn-help")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(250)

    # 黒板モード: カードの 上で かたちを ドラッグすると ゆびの 下に ついてくる
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click("#btn-reedit")
    t.click('#pal-shapes [data-shape="heart"]')
    o = cs()["objs"][-1]
    box = t.page.locator("#card").bounding_box()
    sx = box["x"] + o["x"] / 900 * box["width"]
    sy = box["y"] + o["y"] / 660 * box["height"]
    t.page.mouse.move(sx, sy)
    t.page.mouse.down()
    t.page.mouse.move(sx + box["width"] * 0.2, sy - box["height"] * 0.1, steps=6)
    t.page.mouse.up()
    o2 = cs()["objs"][-1]
    t.ok(abs((o2["x"] - o["x"]) - 180) < 12 and abs((o2["y"] - o["y"]) + 66) < 12, f"ドラッグが ずれる: {o} → {o2}")
    t.check_390()
    t.click(".app-board-btn")
    t.click("#btn-home")
    t.expect_no_speech("新部品")

    # 先生用せってい: いろを 3つに(brown は 色が 空 → 色名を そのまま)
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g3_u7_card', l:{ colors:[
        ['red'], ['brown'], ['orange', '#ff8800'] ] } })""")
    t.open("apps/g3_u7_card.html#cfg=" + enc)
    t.expect_text(".app-cfg-btn", "使用中")
    t.click("#mode-make")
    t.eq(t.js("() => [...document.querySelectorAll('#pal-colors [data-color]')].map(b => b.dataset.color)"),
         ["#e74c3c", "brown", "#ff8800"], "いろの パレット")
    t.click('#pal-colors [data-color="brown"]')
    t.click('#pal-shapes [data-shape="moon"]')
    t.click_say("#btn-say", expect="A brown moon, please.")
    t.click('#pal-colors [data-color="#ff8800"]')
    t.click_say("#btn-say", expect="An orange moon, please.")
    t.click("#btn-home")
    t.click("#mode-shop")
    cols = t.js("() => [...document.querySelectorAll('#shelf .c-item')].map(b => b.getAttribute('aria-label').split(' ')[0])")
    t.ok(set(cols) <= {"red", "brown", "orange"} and len(cols) == 24, f"たなの いろ: {set(cols)}")
    t.expect_no_speech("最後")


# ================================================================
# 3年 Unit 8 What's this? なぞなぞビルダー
# ================================================================
def g3u8_make_cat(t):
    """cat の なぞなぞを つくって プレビューまで(ヒントは 3→1→4 の じゅん)"""
    ws = lambda: t.js("() => window.__wtState()")  # noqa: E731
    t.click("#mode-make")
    t.eq(t.count("#word-grid .app-card"), 12, "こたえの ことば")
    t.click('#word-grid .app-card[data-w="cat"]')
    t.expect_text("#hints-sub", "cat")
    t.eq(t.count("#hint-list .q-hint-opt"), 4, "ヒントの こうほ")
    t.ok(t.js("() => document.getElementById('btn-to-preview').disabled"), "3つ えらぶ まえに すすめる")
    t.click_say('#hint-list .q-hint-say[data-i="2"]', expect="It says 'meow.'")
    t.eq(ws()["making"]["hints"], [], "🔊 で えらばれる")
    for i in (0, 2, 3, 1):          # 4つめは 入らない
        t.click(f'#hint-list .q-hint-opt[data-i="{i}"] .q-hint-text')
    t.eq(ws()["making"]["hints"], [0, 2, 3], "えらんだ ヒント")
    t.click('#hint-order [data-down="0"]')      # 0 と 2 を いれかえ
    t.eq(ws()["making"]["hints"], [2, 0, 3], "じゅんばん")
    t.click('#hint-order [data-del="1"]')
    t.click('#hint-list .q-hint-opt[data-i="0"] .q-hint-text')
    t.eq(ws()["making"]["hints"], [2, 3, 0], "はずして えらびなおす")
    t.expect_no_speech("ヒントえらび")
    t.click("#btn-to-preview")
    t.expect_text("#preview-answer-box", "cat")
    texts = t.js("() => [...document.querySelectorAll('#preview-hints .q-preview-hint-text')].map(e => e.textContent)")
    t.eq(texts, ["It says 'meow.'", "It starts with C.", "It's an animal."], "プレビューの ヒント(日本語の そえがきは 出さない)")
    t.expect_no_speech("プレビュー")
    return texts


@scenario("g3_u8: つくる→なぞなぞ帳→なぞなぞ大会")
def _(t):
    ws = lambda: t.js("() => window.__wtState()")  # noqa: E731
    t.page.on("dialog", lambda d: d.accept())
    t.open("apps/g3_u8_whatsthis.html")
    t.expect_no_speech("起動")
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "なぞなぞ大会")
    t.page.keyboard.press("Escape")
    t.wait(250)

    texts = g3u8_make_cat(t)
    t.click_say("#btn-say-whatsthis", expect="What's this?")
    t.click_say("#preview-hints .q-mini-say", nth=1, expect="It starts with C.")
    t.check_390()
    t.click("#btn-save")
    t.eq(ws()["screen"], "scr-book", "なぞなぞ帳へ")
    t.eq(ws()["myQuizzes"], 1, "ほぞん")
    saved = t.js("() => Object.keys(localStorage).filter(k => k.includes('g3_whatsthis_quizzes_v2')).map(k => JSON.parse(localStorage[k]))")
    t.ok(saved and saved[0][0]["word"] == "cat" and saved[0][0]["hints"] == [2, 3, 0], f"localStorage: {saved}")
    t.js("() => AppUI.hideCelebrate()")
    t.eq(t.count("#quiz-list .q-quiz-item"), 3, "サンプル2 + じぶん1")
    t.eq(t.count("#quiz-list .q-del-btn"), 1, "けせるのは じぶんの だけ")

    # じぶんの なぞなぞ(3ばんめ)から 大会
    t.click("#quiz-list .q-quiz-item", nth=2)
    t.eq(ws()["screen"], "scr-contest", "大会")
    t.expect_text("#hud-total", "3")
    t.click_say("#btn-say-title", expect="What's this?")
    for k in range(3):
        t.click("#btn-next-hint", wait=200)
        t.expect_text(f"#slot-{k} .q-slot-text", texts[k])
    t.expect_no_speech("ヒントを 出す(出題者が 言う)")
    t.ok(t.js("() => document.getElementById('btn-next-hint').disabled"), "ヒントが 4つめも 出る")
    t.click_say("#slot-0 .q-mini-say", expect=texts[0])
    t.click("#btn-correct")
    t.wait(1100)
    t.expect_text("#contest-reveal", "It's a cat!")
    t.expect_text("#hud-score", "1")
    t.js("() => AppUI.hideCelebrate()")
    t.click("#btn-next-quiz")
    t.expect_text("#hud-idx", "2")
    t.click("#btn-giveup")
    t.expect_text("#contest-reveal", "It's an elephant!")
    t.click("#btn-next-quiz")
    t.click("#btn-next-hint")
    t.click("#btn-giveup")
    t.expect_text("#contest-reveal", "It's a banana!")
    t.expect_text("#btn-next-quiz", "けっか")
    t.click("#btn-next-quiz")
    t.eq(ws()["screen"], "scr-contest-end", "おわり")
    t.expect_text("#end-score", "1")
    t.expect_text("#end-total", "3")
    t.check_390()
    t.expect_no_speech("大会")
    t.click("#btn-end-book")
    t.click("#quiz-list .q-del-btn")
    t.eq(ws()["myQuizzes"], 0, "けす")
    t.eq(t.count("#quiz-list .q-quiz-item"), 2, "サンプルは のこる")
    t.click("#btn-home")
    t.click("#mode-contest")
    t.expect_text("#hud-total", "2")
    t.expect_no_speech("最後")


@scenario("g3_u8: 新部品(ろくおん・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/g3_u8_whatsthis.html")
    t.eq(t.count(".app-cfg-btn"), 0, "先生用せっていは なし(ヒントの 構造を もつ ため)")
    texts = g3u8_make_cat(t)
    t.expect_visible("#rec-preview .app-rec")
    t.click("#rec-preview .app-rec-btn", wait=300)
    t.page.wait_for_function("() => document.querySelector('#rec-preview .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(500)
    t.click("#rec-preview .app-rec-btn", wait=400)
    t.page.wait_for_function("() => !document.querySelector('#rec-preview .app-rec-play').disabled", timeout=4000)
    log = t.click_say("#rec-preview .app-rec-model")
    t.eq(log, ["What's this?"] + texts, "おてほんは What's this? と ヒント3つ")
    t.screenshot("g3_u8_preview")
    t.check_390()
    t.click("#btn-preview-back")
    t.click('#hint-order [data-up="2"]')
    t.click("#btn-to-preview")
    t.ok(t.js("() => document.querySelector('#rec-preview .app-rec-play').disabled"), "ヒントを かえても ろくおんが のこる")
    log = t.click_say("#rec-preview .app-rec-model")
    t.eq(log, ["What's this?", texts[0], texts[2], texts[1]], "じゅんばんを かえた おてほん")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.check_390()
    t.click(".app-board-btn")
    t.click("#btn-help")
    t.expect_text(".app-help-body", "ろくおん")
    t.page.keyboard.press("Escape")
    t.expect_no_speech("新部品")


# ================================================================
# 3年 Unit 9 どうぶつ・からだ神経衰弱
# ================================================================
G3U9_ANIMALS = ["cat", "dog", "rabbit", "bird", "elephant", "lion", "monkey", "panda", "tiger", "bear"]
G3U9_BODY = ["head", "eye", "ear", "nose", "mouth", "hand", "leg", "shoulder"]


def g3u9_match_all(t, say_first=False):
    us = lambda: t.js("() => window.__u9State()")  # noqa: E731
    keys = t.js("() => [...new Set([...document.querySelectorAll('#grid .mcard')].map(c => c.dataset.key))]")
    for n, k in enumerate(keys):
        t.page.wait_for_function("() => !document.querySelector('#grid .mcard.flipped:not(.matched)')", timeout=3000)
        t.click(f'#grid .mcard[data-key="{k}"]:not(.matched)', nth=0, wait=60)
        if say_first and n == 0:
            t.click_say(f'#grid .mcard[data-key="{k}"].flipped .mcard-say', expect=k)
            t.click_say(f'#say-words .u9-say-chip[data-say="{k}"]', expect=k)
        t.click(f'#grid .mcard[data-key="{k}"]:not(.flipped)', nth=0, wait=60)
        t.page.wait_for_function(f"() => window.__u9State().matchedPairs === {n + 1}", timeout=3000)
    return keys


@scenario("g3_u9: ふたりで どうぶつ6ペア→じゅんい / ひとりで からだ")
def _(t):
    us = lambda: t.js("() => window.__u9State()")  # noqa: E731
    t.open("apps/g3_u9_animals.html")
    t.expect_no_speech("起動")
    t.click("#btn-help")
    t.expect_visible(".app-help-modal.show")
    t.expect_text(".app-help-body", "神経衰弱")
    t.page.keyboard.press("Escape")
    t.wait(250)
    # からだ(8語)では 10ペアは えらべない
    t.click('.u9-cat-btn[data-cat="body"]')
    t.ok(t.js("() => document.querySelector('#size-row [data-n=\"10\"]').disabled"), "10ペアが えらべる")
    t.click('#size-row [data-n="8"]')
    t.click('.u9-cat-btn[data-cat="animal"]')
    t.click('#size-row [data-n="6"]')
    t.eq((us()["category"], us()["pairCount"], us()["playerCount"]), ("animal", 6, 2), "せってい")
    t.click("#btn-start")
    t.wait(200)
    t.eq(us()["cardsInGrid"], 12, "12まい")
    keys = t.js("() => [...new Set([...document.querySelectorAll('#grid .mcard')].map(c => c.dataset.key))]")
    t.ok(set(keys) <= set(G3U9_ANIMALS) and len(keys) == 6, f"どうぶつの カード: {keys}")
    t.expect_text("#turn-text", "プレイヤー1")
    # はずれ → プレイヤー2 の ばん
    t.click(f'#grid .mcard[data-key="{keys[0]}"]', nth=0)
    t.click(f'#grid .mcard[data-key="{keys[1]}"]', nth=0)
    t.eq(t.count("#say-words .u9-say-chip"), 2, "言ってみようバー")
    t.expect_no_speech("めくる(子どもが 言う)")
    t.page.wait_for_function("() => window.__u9State().turn === 1", timeout=3000)
    t.expect_text("#turn-text", "プレイヤー2")
    t.check_390()
    g3u9_match_all(t, say_first=True)
    t.eq(us()["scores"], [0, 6], "プレイヤー2が ぜんぶ")
    t.page.wait_for_function("() => window.__u9State().screen === 'result'", timeout=3000)
    t.expect_text("#result-box", "プレイヤー2 の かち")
    t.wait(1200)
    t.js("() => AppUI.hideCelebrate()")
    t.expect_no_speech("けっか")

    # ひとりで からだ 8ペア
    t.click("#btn-setup")
    t.click('.u9-cat-btn[data-cat="body"]')
    t.click('#size-row [data-n="8"]')
    t.click('#player-row [data-p="1"]')
    t.click("#btn-start")
    t.wait(200)
    t.expect_visible("#solo-hud")
    t.expect_hidden("#turn-banner")
    t.expect_text("#solo-total", "8")
    keys = g3u9_match_all(t)
    t.eq(sorted(keys), sorted(G3U9_BODY), "からだの カード")
    t.expect_text("#solo-tries", "8")
    t.page.wait_for_function("() => window.__u9State().screen === 'result'", timeout=3000)
    t.expect_text("#result-box", "めくった かいすう: 8かい")
    t.check_390()
    t.click("#btn-again")
    t.eq(us()["cardsInGrid"], 16, "もういっかい")
    t.click("#btn-home")
    t.eq(us()["screen"], "setup", "せっていへ")
    t.expect_no_speech("最後")


@scenario("g3_u9: 新部品(先生用せってい・黒板・使い方)")
def _(t):
    us = lambda: t.js("() => window.__u9State()")  # noqa: E731
    t.open("apps/g3_u9_animals.html")
    t.click("#btn-help")
    t.expect_text(".app-help-body", "先生用")
    t.page.keyboard.press("Escape")
    t.wait(250)
    t.expect_visible("#scr-setup #btn-cfg[data-teacher]")
    t.eq(t.count(".app-cfg-btn"), 1, "⚙️ 先生用 は 1つ")
    t.expect_text('.u9-cat-btn[data-cat="animal"] .app-mode-sub', "cat, dog, elephant...")
    # 黒板モード: 10ペアの 盤面が 画面に おさまる
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click('#size-row [data-n="10"]')
    t.click("#btn-start")
    t.wait(400)
    t.screenshot("g3_u9_board")
    fit = t.js("""() => { const r = [...document.querySelectorAll('#grid .mcard')].map(e => e.getBoundingClientRect());
        return { bottom: Math.max(...r.map(x => x.bottom)), right: Math.max(...r.map(x => x.right)), vh: innerHeight, vw: innerWidth,
                 sw: document.documentElement.scrollWidth }; }""")
    t.ok(fit["right"] <= fit["vw"] + 1 and fit["sw"] <= fit["vw"] + 1, f"盤面が 横に はみ出す: {fit}")
    t.ok(fit["bottom"] <= fit["vh"] + 1, f"盤面が 下に はみ出す: {fit}")
    t.check_390()
    # ゲームの とちゅうで 大きさを きりかえても ならべなおす(もどす → また 大きく)
    t.click(".app-board-btn")
    t.wait(300)
    t.click(".app-board-btn")
    t.wait(300)
    right = t.js("() => Math.max(...[...document.querySelectorAll('#grid .mcard')].map(e => e.getBoundingClientRect().right))")
    t.ok(right <= 1281, f"とちゅうで 大きく すると はみ出す: {right}")
    t.click(".app-board-btn")
    t.click("#btn-home")
    t.expect_no_speech("新部品")

    # 先生用せってい: どうぶつを 4つ(koala を 足す)、からだに knee を 足す
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g3_u9_animals', l:{
        animal:[['cat'], ['dog'], ['koala', 'koala.jpg', '🐨'], ['lion']],
        body:[['head'], ['eye'], ['ear'], ['nose'], ['mouth'], ['hand'], ['leg'], ['shoulder'], ['knee', 'knee.jpg', '🦵']] } })""")
    t.open("apps/g3_u9_animals.html#cfg=" + enc)
    t.expect_text("#btn-cfg", "使用中")
    t.expect_text('.u9-cat-btn[data-cat="animal"] .app-mode-sub', "cat, dog, koala...")
    t.ok(t.js("() => document.querySelector('#size-row [data-n=\"6\"]').disabled"), "4語で 6ペアが えらべる")
    t.click('#player-row [data-p="1"]')
    t.click("#btn-start")
    t.wait(200)
    t.eq(us()["cardsInGrid"], 8, "4ペア")
    keys = g3u9_match_all(t)
    t.eq(sorted(keys), ["cat", "dog", "koala", "lion"], "先生の どうぶつ")
    t.page.wait_for_function("() => window.__u9State().screen === 'result'", timeout=3000)
    t.click("#btn-setup")
    t.click('.u9-cat-btn[data-cat="mix"]')
    t.ok(not t.js("() => document.querySelector('#size-row [data-n=\"10\"]').disabled"), "ミックスは 13語")
    t.click('.u9-cat-btn[data-cat="body"]')
    t.ok(not t.js("() => document.querySelector('#size-row [data-n=\"8\"]').disabled"), "からだ 9語で 8ペア")
    t.expect_no_speech("最後")


@scenario("g3_u6: 黒板モードの もじさがしが 1280x800 に おさまる・ことばの ない 範囲は えらべない")
def _(t):
    t.open("apps/g3_u6_alphabet.html")
    fit_js = """(sel) => { const r = [...document.querySelectorAll(sel + ' .k-tile')].map(e => e.getBoundingClientRect());
        return { bottom: Math.max(...r.map(x => x.bottom)), right: Math.max(...r.map(x => x.right)),
                 vh: innerHeight, vw: innerWidth, sw: document.documentElement.scrollWidth }; }"""
    t.click(".app-board-btn")
    for w, h in ((1280, 800), (1366, 768), (1024, 768), (1920, 1080)):
        t.page.set_viewport_size({"width": w, "height": h})
        t.click("#mode-search")
        t.wait(400)
        f = t.js(fit_js, "#board2")
        t.ok(f["bottom"] <= f["vh"] + 1, f"{w}x{h} 黒板モードの もじさがしが 下に はみ出す: {f}")
        t.ok(f["right"] <= f["vw"] + 1 and f["sw"] <= f["vw"] + 1, f"{w}x{h} 横に はみ出す: {f}")
        # とちゅうで 黒板モードを きりかえても ならべなおす
        t.click(".app-board-btn")
        t.click(".app-board-btn")
        t.wait(200)
        f = t.js(fit_js, "#board2")
        t.ok(f["bottom"] <= f["vh"] + 1, f"{w}x{h} きりかえた あと はみ出す: {f}")
        t.click("#btn-home")
    t.page.set_viewport_size({"width": 1280, "height": 800})
    t.click(".app-board-btn")
    t.reset_speech()
    # 先生の ことばが A〜M だけ → N〜Z では もじさがしが えらべず、案内が 出る
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'g3_u6_alphabet', l:{ words:[ ['Apple'], ['Cat'], ['Dog'], ['Egg'] ] } })""")
    t.open("apps/g3_u6_alphabet.html#cfg=" + enc)
    t.expect_hidden("#search-note")
    t.ok(not t.js("() => document.getElementById('mode-search').disabled"), "A〜Z で えらべない")
    t.click('.k-range-btn[data-r="second"]')
    t.ok(t.js("() => document.getElementById('mode-search').disabled"), "N〜Z で えらべる")
    t.expect_visible("#search-note")
    t.expect_text("#search-note", "N〜Z")
    t.js("() => document.getElementById('mode-search').click()")
    t.eq(t.js("() => window.__karutaState().screen"), "mode", "ことばが ないのに はじまる")
    t.ok(t.js("() => !!document.getElementById('mode-personal') && !document.getElementById('mode-personal').disabled"),
         "かるたは えらべる")
    t.click('.k-range-btn[data-r="first"]')
    t.expect_hidden("#search-note")
    t.click("#mode-search")
    t.eq(t.js("() => window.__karutaState().sQuizLen"), 4, "A〜M の 4もん")
    t.click("#btn-home")
