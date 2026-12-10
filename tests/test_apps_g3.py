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
    log = t.click_say("#btn-m-speak")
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
    t.eq(t.count("#rec-mission .app-rec-model"), 0, "おてほんは 上の 🔊(言語が 国ごとに ちがう)")
    t.click("#btn-m-shuffle")
    t.ok(t.js("() => document.querySelector('#rec-mission .app-rec-play').disabled"), "べつの ミッションで ろくおんが のこる")
    t.screenshot("g3_u1_mission")
    t.check_390()
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.check_390()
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
