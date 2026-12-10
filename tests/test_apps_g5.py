"""5年生の アプリ(と Small Talk の 新部品)の 操作シナリオ。

どの シナリオも 次を たしかめる:
  - 画面を すすめても、🔊 / data-say 以外で 勝手に しゃべらない
  - 🔊 を おすと 期待した 英文を 読む
  - 390px 幅で 横スクロールしない
  - JS エラーが 出ない(harness が 自動で 見る)
"""
from harness import scenario


def rec_roundtrip(t, box, n_model=None):
    """ろくおん → とめる → お手本🔊 を とおす(mic=True の シナリオで)"""
    t.expect_visible(f"{box} .app-rec")
    t.click(f"{box} .app-rec-btn", wait=300)
    t.page.wait_for_function(f"() => document.querySelector('{box} .app-rec').dataset.state === 'recording'", timeout=4000)
    t.wait(400)
    t.click(f"{box} .app-rec-btn", wait=400)
    t.page.wait_for_function(f"() => !document.querySelector('{box} .app-rec-play').disabled", timeout=4000)
    if n_model is not None:
        log = t.click_say(f"{box} .app-rec-model")
        t.eq(len(log), n_model, "お手本の 文の 数")
        return log


def board_and_help(t, help_sel, must=("先生用",)):
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board"), "on", "黒板モード")
    t.click(".app-board-btn")
    t.eq(t.js("() => document.documentElement.dataset.board || ''"), "", "黒板モード off")
    t.click(help_sel)
    t.expect_visible(".app-help-modal.show")
    for m in must:
        t.expect_text(".app-help-body", m)
    t.page.keyboard.press("Escape")
    t.wait(250)


def cfg_open(t, path, app_id, lists):
    """先生用せっていの URL を つくって ひらく。lists は { key: [ [en, img, emoji, …], … ] }"""
    t.open(path)
    enc = t.js("(a) => AppUI.codec.encode({ v:1, a:a[0], l:a[1] })", [app_id, lists])
    t.open(path + "#cfg=" + enc)
    t.ok(t.js("() => !!document.querySelector('.app-cfg-btn')"), "⚙️ 先生用 ボタンが ない")
    t.expect_text(".app-cfg-btn", "使用中")


# ================================================================
# 5年 Unit 1 名前スペリング&自己紹介カード
# ================================================================
def g5u1_card(t):
    t.open("apps/g5_u1_spelling.html")
    t.expect_no_speech("起動")
    t.click("#mode-card")
    t.ok(t.js("() => document.getElementById('btn-make').disabled"), "はじめから つくれる")
    t.fill("#name-input", "saTo shi")
    t.eq(t.count("#spell-row .spell-letter"), 7, "文字ボタン")
    t.click_say("#spell-row .spell-letter", nth=0, expect="S")
    t.click_say("#btn-spell", expect="S")
    t.wait(7 * 780)                    # 1文字ずつ つづけて 読む(ボタンを おしたので よい)
    t.eq(t.spoken(), list("ATOSHI"), "スペルを 通しで")
    t.reset_speech()
    t.click('#chips-color .chip[data-en="blue"]')
    t.click('#chips-sport .chip[data-en="tennis"]')
    t.click('#chips-food .chip[data-en="sushi"]')
    t.expect_no_speech("えらぶ")
    t.click("#btn-make")


@scenario("g5_u1: カードづくり→スペリングクイズ")
def _(t):
    g5u1_card(t)
    t.expect_text("#card-name", "Satoshi")
    t.expect_text("#card-spell", "S - A - T - O - S - H - I")
    lines = t.js("() => [...document.querySelectorAll('#card-lines .m-line .txt')].map(e => e.textContent)")
    t.eq(lines, ["Hello. I'm Satoshi.", "S-A-T-O-S-H-I. Satoshi.", "I like blue.", "I like tennis.",
                 "I like sushi.", "Nice to meet you!"], "カードの 文")
    t.expect_no_speech("カード かんせい")
    t.click_say("#card-lines .m-line .say", nth=3, expect="I like tennis.")
    t.eq(t.count("#card-likes .ml-item"), 3, "すきなもの 3つ")
    t.check_390()
    t.click("#btn-again")
    t.ok(not t.visible("#step-done"), "えらび直す で かくれない")

    t.click("#btn-home")
    t.click("#mode-quiz")
    t.ok(t.js("() => document.getElementById('quiz-target').classList.contains('masked')"), "お題が かくれていない")
    t.expect_text("#btn-mask", "👀 見る")
    t.click("#btn-mask")
    t.ok(not t.js("() => document.getElementById('quiz-target').classList.contains('masked')"), "👀 で 見えない")
    t.expect_text("#btn-mask", "🙈 かくす")
    t.click("#btn-mask")
    t.ok(t.js("() => document.getElementById('quiz-target').classList.contains('masked')"), "🙈 で かくれない")
    t.click("#btn-mask")
    t.wait(4300)
    t.ok(t.js("() => document.getElementById('quiz-target').classList.contains('masked')"), "4秒で かくれない")
    t.expect_text("#btn-mask", "👀 見る")
    target = t.js("() => document.getElementById('quiz-target').textContent")
    t.ok(target.isalpha() and target.isupper(), f"お題が へん: {target}")
    t.ok(not t.visible("#quiz-after"), "こたえあわせ前に お手本")
    t.fill("#quiz-answer", target.lower())
    t.click("#btn-check")
    t.ok(t.js("() => document.getElementById('quiz-judge').classList.contains('ok')"), "せいかい に ならない")
    t.eq(t.text("#sc-ok"), "1", "せいかい数")
    t.eq(t.text("#sc-combo"), "1", "れんぞく")
    t.click_say("#btn-quiz-say", expect=", ".join(target))
    t.click("#btn-next")
    t.eq(t.text("#quiz-judge"), "", "判定が のこる")
    t.ok(t.js("() => document.getElementById('quiz-target').classList.contains('masked')"), "つぎの お題が 見えている")
    t.fill("#quiz-answer", "zzz")
    t.click("#btn-check")
    t.ok(t.js("() => document.getElementById('quiz-judge').classList.contains('ng')"), "まちがいに ならない")
    t.eq(t.text("#sc-total"), "2", "出した問題")
    t.eq(t.text("#sc-combo"), "0", "れんぞく リセット")
    t.click("#btn-deck-mine")
    t.eq(t.js("() => document.getElementById('quiz-target').textContent"), "SATOSHI", "じぶんの名前")
    t.check_390()
    t.expect_no_speech("最後")


@scenario("g5_u1: 名前なしで じぶんの名前クイズ")
def _(t):
    t.open("apps/g5_u1_spelling.html")
    t.click("#mode-quiz")
    t.click("#btn-deck-mine")
    t.expect_text("#quiz-target", "カードづくり")
    t.ok(not t.js("() => document.getElementById('quiz-target').classList.contains('masked')"), "説明が かくれる")
    t.click("#btn-mask")
    t.expect_text("#btn-mask", "👀 見る")
    t.click("#btn-deck-names")
    t.ok(t.js("() => document.getElementById('quiz-target').classList.contains('masked')"), "お題が 見えている")



@scenario("g5_u1: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    g5u1_card(t)
    rec_roundtrip(t, "#rec-card", n_model=6)
    board_and_help(t, "#btn-help", must=("先生用", "ろくおん"))
    t.eq(t.count("#btn-app-help"), 0, "使い方ボタンが 2つ")
    t.expect_no_speech("新部品")
    cfg_open(t, "apps/g5_u1_spelling.html", "g5_u1_spelling", {
        "color": [["red"], ["brown"], ["sky blue", "#87ceeb"]],
        "names": [["Mei-Li"], ["KAI"]]})
    t.click("#mode-card")
    t.eq(t.js("() => [...document.querySelectorAll('#chips-color .chip')].map(c => c.dataset.en)"),
         ["red", "brown", "sky blue"], "色の リスト")
    t.eq(t.js("() => getComputedStyle(document.querySelector('#chips-color .chip[data-en=brown] .sw')).backgroundColor"),
         "rgb(165, 42, 42)", "色名で 色が つく")
    t.eq(t.count("#chips-sport .chip"), 6, "スポーツは さいしょの まま")
    t.click("#btn-home")
    t.click("#mode-quiz")
    seen = set()
    for _ in range(4):
        seen.add(t.js("() => document.getElementById('quiz-target').textContent"))
        t.click("#btn-next")
    t.eq(seen, {"MEILI", "KAI"}, "クイズの 名前が 先生の リストに")
    t.click(".app-cfg-btn")
    t.eq(t.count(".app-cfg-modal.show .app-cfg-sec"), 4, "先生用パネルの リスト")
    t.page.keyboard.press("Escape")
    t.check_390()



# ================================================================
# 5年 Unit 2 バースデーカレンダー
# ================================================================
def g5u2_bdays(t):
    return t.js("() => JSON.parse(localStorage.getItem('g5_birthday_list_v1') || '[]')")


@scenario("g5_u2: インタビュー→カレンダー→クイズ→カード→登録")
def _(t):
    t.open("apps/g5_u2_birthday.html")
    t.expect_no_speech("起動")
    t.click("#mode-int")
    t.click_say("#btn-int-say", expect="When is your birthday?")
    t.click("#btn-int-add")
    t.expect_text("#int-msg", "出席番号")
    t.fill("#int-num", "5")
    t.select("#int-month", "4")
    t.select("#int-day", "15")
    t.click("#btn-int-add")
    t.expect_text("#int-msg", "5ばんさん")
    t.fill("#int-num", "12")
    t.select("#int-month", "12")
    t.select("#int-day", "1")
    t.click("#btn-int-add")
    t.eq(g5u2_bdays(t), [{"num": 5, "month": 4, "day": 15}, {"num": 12, "month": 12, "day": 1}], "保存")
    t.eq(t.count("#int-list .reg-chip"), 2, "チップ")
    t.expect_no_speech("記録")
    t.click_say("#int-list .reg-chip .say", nth=0, expect="My birthday is April 15th.")
    t.check_390()

    t.click("#btn-home")
    t.click("#mode-cal")
    t.eq(t.count("#year-grid .month-box"), 12, "12か月")
    t.expect_text("#year-grid .month-box:nth-child(4)", "5ばん 15th")
    t.expect_text("#year-grid .month-box:nth-child(12)", "12ばん 1st")
    t.click_say("#year-grid .month-box .say", nth=11, expect="December")
    t.expect_no_speech("カレンダー")
    t.check_390()

    t.click("#btn-home")
    t.click("#mode-quiz")
    t.expect_no_speech("クイズ")
    q = t.text("#q-text")
    ans = {"5": "April 15th", "12": "December 1st"}[q.split("ばん")[0]]
    t.eq(t.count("#q-opts .q-opt"), 4, "せんたくし")
    t.click_say("#btn-q-say", expect="When is your birthday?")
    t.page.locator("#q-opts .q-opt", has_text=ans).first.click()
    t.wait(150)
    t.expect_text("#q-msg", f"My birthday is {ans}.")
    t.expect_no_speech("クイズ 正解")
    t.click("#btn-next-q")
    t.eq(t.text("#q-msg"), "", "つぎの クイズ")

    t.click("#btn-home")
    t.click("#mode-card")
    t.click_say("#btn-want-say", expect="What do you want for your birthday?")
    t.ok(not t.visible("#bcard"), "はじめから カード")
    n_gift = t.count("#gift-grid .gift-card")
    t.eq(n_gift, 11, "ほしいもの")
    t.page.locator("#gift-grid .gift-card", has_text="a racket").click()
    t.wait(120)
    t.expect_visible("#bcard")
    t.expect_text("#bc-want", "I want a racket for my birthday.")
    t.expect_no_speech("カード")
    t.click_say("#btn-bc-hb", expect="Happy birthday!")
    t.click_say("#btn-bc-want", expect="I want a racket for my birthday.")
    t.check_390()

    t.click("#btn-home")
    t.click("#mode-reg")
    t.eq(t.count("#reg-list .reg-chip"), 2, "登録 一覧")
    t.fill("#reg-bulk", "3,7,7\n8、2、29\nだめな行")
    t.click("#btn-bulk")
    t.expect_text("#reg-msg", "2件")
    t.eq(len(g5u2_bdays(t)), 4, "まとめて 登録")
    t.click("#btn-export")
    t.wait(200)
    t.eq(t.js("() => document.getElementById('reg-bulk').value"), "3,7,7\n5,4,15\n8,2,29\n12,12,1", "書き出し")
    t.click("#reg-list .reg-chip", nth=0)   # 月順の さいしょ(8ばん 2/29)を けす
    t.eq(len(g5u2_bdays(t)), 3, "タップで 削除")
    t.expect_no_speech("最後")


@scenario("g5_u2: きょうの 誕生日バナー")
def _(t):
    t.open("apps/g5_u2_birthday.html")
    t.js("() => { const d = new Date(); localStorage.setItem('g5_birthday_list_v1', JSON.stringify([{num:7, month:d.getMonth()+1, day:d.getDate()}])); }")
    t.open("apps/g5_u2_birthday.html")
    t.expect_text("#today-area", "7ばん")
    t.expect_no_speech("バナー")
    t.click_say("#today-area .say", expect="Happy birthday!")



@scenario("g5_u2: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/g5_u2_birthday.html")
    t.click("#mode-card")
    t.page.locator("#gift-grid .gift-card", has_text="a cap").click()
    t.wait(120)
    log = rec_roundtrip(t, "#rec-card", n_model=2)
    t.eq(log, ["Happy birthday!", "I want a cap for my birthday."], "お手本")
    board_and_help(t, "#btn-help", must=("先生用", "ろくおん"))
    t.eq(t.count("#btn-app-help"), 0, "使い方ボタンが 2つ")
    t.expect_no_speech("新部品")
    cfg_open(t, "apps/g5_u2_birthday.html", "g5_u2_birthday", {
        "gift": [["a cake"], ["a bike", "bicycle.jpg", "🚲"], ["a book", "", "📚"]]})
    t.click("#mode-card")
    t.eq(t.js("() => [...document.querySelectorAll('#gift-grid .gift-card .gl')].map(c => c.textContent)"),
         ["a cake", "a bike", "a book"], "ほしいもの が 先生の リストに")
    t.page.locator("#gift-grid .gift-card", has_text="a book").click()
    t.wait(120)
    t.click_say("#btn-bc-want", expect="I want a book for my birthday.")
    t.check_390()



# ================================================================
# 5年 将来の夢マッチング
# ================================================================
def g5u3_dream(t, job="vet", subject="science"):
    t.open("apps/g5_u3_dreams.html")
    t.expect_no_speech("起動")
    t.click("#mode-match")
    t.click_say("#btn-ask-be", expect="What do you want to be?")
    t.page.locator("#job-grid .pick", has=t.page.locator(f".plabel:text-is('{job}')")).click()
    t.wait(120)
    t.expect_visible("#scr-subject")
    t.click_say("#btn-ask-study", expect="What do you want to study?")
    t.page.locator("#subject-grid .pick", has=t.page.locator(f".plabel:text-is('{subject}')")).click()
    t.wait(120)
    t.expect_visible("#scr-try")
    t.expect_no_speech("えらぶ")
    t.click("#btn-check")
    t.expect_visible("#scr-done")


@scenario("g5_u3: 夢をつくる→ヒントクイズ→ひとりクイズ")
def _(t):
    g5u3_dream(t, "astronaut", "math")
    t.expect_text("#dc-study", "I want to study math.")
    t.expect_text("#dc-be", "I want to be an astronaut.")
    t.expect_no_speech("できあがり")
    t.click_say("#btn-say-be", expect="I want to be an astronaut.")
    t.click_say("#btn-say-study", expect="I want to study math.")
    t.check_390()
    t.click("#btn-redo")
    t.expect_visible("#scr-job")
    # ⭐ おすすめ(doctor → science)
    t.page.locator("#job-grid .pick", has=t.page.locator(".plabel:text-is('doctor')")).click()
    t.wait(120)
    t.eq(t.js("() => [...document.querySelectorAll('#subject-grid .pick.hint .plabel')].map(e => e.textContent)"),
         ["science"], "おすすめ")
    t.eq(t.count("#subject-grid .pick"), 10, "教科の 数")
    t.click("#btn-back-job")
    t.expect_visible("#scr-job")

    # ヒントクイズ(2人)
    t.click("#btn-home")
    t.click("#mode-pair")
    t.ok(t.js("() => document.getElementById('p-secret').classList.contains('masked')"), "お題が 見えている")
    t.click("#btn-peek")
    t.ok(not t.js("() => document.getElementById('p-secret').classList.contains('masked')"), "👀 で 見えない")
    t.expect_text("#btn-peek", "🙈 かくす")
    t.click("#btn-peek")
    t.ok(t.js("() => document.getElementById('p-secret').classList.contains('masked')"), "🙈 で かくれない")
    t.click("#btn-peek")
    t.wait(4300)
    t.ok(t.js("() => document.getElementById('p-secret').classList.contains('masked')"), "4秒で かくれない")
    t.expect_text("#btn-peek", "👀 見る")
    target = t.js("() => pTarget.en")
    t.eq(t.count("#p-opts .pick"), 6, "せんたくし")
    t.page.locator("#p-opts .pick", has=t.page.locator(f".plabel:text-is('{target}')")).click()
    t.wait(120)
    t.expect_text("#p-msg", target + ".")
    t.eq(t.text("#p-ok"), "1", "せいかい")
    t.ok(not t.js("() => document.getElementById('p-secret').classList.contains('masked')"), "こたえの あとは 見える")
    t.click("#btn-peek")   # こたえの あとは 何もしない
    t.ok(not t.js("() => document.getElementById('p-secret').classList.contains('masked')"), "こたえの あとに かくれる")
    t.click("#btn-p-next")
    t.ok(t.js("() => document.getElementById('p-secret').classList.contains('masked')"), "つぎの お題が 見えている")
    wrong = t.js("() => [...document.querySelectorAll('#p-opts .plabel')].map(e => e.textContent).find(x => x !== pTarget.en)")
    t.page.locator("#p-opts .pick", has=t.page.locator(f".plabel:text-is('{wrong}')")).click()
    t.wait(120)
    t.expect_text("#p-msg", "こたえは")
    t.eq(t.text("#p-total"), "2", "出した問題")
    t.check_390()
    t.expect_no_speech("ヒントクイズ")

    # ひとりクイズ 5問
    t.click("#btn-home")
    t.click("#mode-quiz")
    t.expect_no_speech("クイズ")
    for i in range(5):
        t.eq(t.text("#q-progress"), str(i + 1), "だい○問")
        subj = t.js("() => quiz.qs[quiz.idx].related[0]")
        t.click_say("#btn-q-say", expect=f"I want to study {subj.rstrip('.')}.")
        ans = t.js("() => quiz.qs[quiz.idx].en")
        t.eq(t.count("#q-opts .pick"), 4, "せんたくし")
        if i == 0:
            other = t.js("() => [...document.querySelectorAll('#q-opts .plabel')].map(e => e.textContent).find(x => x !== quiz.qs[quiz.idx].en)")
            t.page.locator("#q-opts .pick", has=t.page.locator(f".plabel:text-is('{other}')")).click()
            t.expect_text("#q-msg", "ちがう")
        t.page.locator("#q-opts .pick", has=t.page.locator(f".plabel:text-is('{ans}')")).click()
        t.page.wait_for_timeout(1600)
    t.expect_text("#q-line", "パーフェクト")
    t.expect_text("#q-hint", "5問中 5問")
    t.expect_no_speech("最後")



@scenario("g5_u3: 新部品(ろくおん・先生用せってい・黒板・使い方・P.E.の 絵)", mic=True)
def _(t):
    import pwkit
    g5u3_dream(t, "soccer player", "P.E.")
    log = rec_roundtrip(t, "#rec-dream", n_model=2)
    t.eq(log, ["I want to study P.E.", "I want to be a soccer player."], "お手本")
    board_and_help(t, "#btn-help", must=("先生用", "ろくおん"))
    t.eq(t.count("#btn-app-help"), 0, "使い方ボタンが 2つ")
    t.expect_no_speech("新部品")
    # P.E. は 絵カード PE.jpg
    t.click("#btn-redo")
    t.page.locator("#job-grid .pick", has=t.page.locator(".plabel:text-is('cook')")).click()
    t.wait(400)
    pe = t.page.locator("#subject-grid .pick", has=t.page.locator(".plabel:text-is('P.E.')"))
    src = pe.locator("img").first.get_attribute("src") if pe.locator("img").count() else ""
    t.ok("PE.jpg" in (src or ""), f"P.E. の 絵カード名: {src}")
    if pwkit.has_local_images():
        t.ok(t.js("() => [...document.querySelectorAll('#subject-grid img')].some(i => /PE\\.jpg/.test(i.src) && i.naturalWidth > 0)"),
             "PE.jpg が 出ない")
    # 先生用せってい: 職業を 4つに(1つは 先生が 足した ことば)
    cfg_open(t, "apps/g5_u3_dreams.html", "g5_u3_dreams", {
        "job": [["teacher"], ["doctor"], ["cook"], ["engineer", "", "🛠️", "", "science, math", "ものを つくる しくみを 考えるよ"]]})
    t.click("#mode-match")
    t.eq(t.js("() => [...document.querySelectorAll('#job-grid .plabel')].map(e => e.textContent)"),
         ["teacher", "doctor", "cook", "engineer"], "職業の リスト")
    t.page.locator("#job-grid .pick", has=t.page.locator(".plabel:text-is('engineer')")).click()
    t.wait(120)
    t.eq(t.js("() => [...document.querySelectorAll('#subject-grid .pick.hint .plabel')].map(e => e.textContent)"),
         ["math", "science"], "足した 職業の おすすめ")
    t.page.locator("#subject-grid .pick", has=t.page.locator(".plabel:text-is('math')")).click()
    t.wait(120)
    t.click("#btn-check")
    t.expect_text("#dc-be", "I want to be an engineer.")
    t.click("#btn-home")
    t.click("#mode-quiz")
    t.eq(t.count("#q-opts .pick") >= 1, True, "クイズが 出ない")
    t.click("#btn-home")
    t.click("#mode-pair")
    t.eq(t.count("#p-opts .pick"), 4, "ヒントクイズの せんたくし")
    t.check_390()



# ================================================================
# 5年 マイヒーロー紹介ジェネレーター
# ================================================================
def g5u4_pick_person(t, en):
    t.page.locator("#person-grid .pick", has=t.page.locator(f".plabel:text-is('{en}')")).click()
    t.wait(120)


def g5u4_tap_ability(t, en, times=1):
    for _ in range(times):
        t.page.locator("#ability-grid .pick", has=t.page.locator(f".plabel:text-is('{en}')")).click()
        t.wait(60)


def g5u4_lines(t):
    return t.js("() => [...document.querySelectorAll('#card-lines .hc-line')].map(e => e.textContent.replace('🔊', '').trim())")


@scenario("g5_u4: ヒーロー→言ってみる→お手本→クイズ")
def _(t):
    t.open("apps/g5_u4_hero.html")
    t.expect_no_speech("起動")
    t.eq(t.count("#person-grid .pick"), 9, "人物")
    g5u4_pick_person(t, "my grandmother")
    t.expect_visible("#step-ability")
    t.ok(t.js("() => document.getElementById('btn-make').disabled"), "はじめから すすめる")
    g5u4_tap_ability(t, "swim")                 # ○
    g5u4_tap_ability(t, "run fast", 2)          # ×
    g5u4_tap_ability(t, "cook well", 3)         # ○→×→なし
    g5u4_tap_ability(t, "play the piano")       # ○
    t.eq(t.js("() => sel.can"), ["swim", "piano"], "できる")
    t.eq(t.js("() => sel.cant"), ["runfast"], "できない")
    t.expect_no_speech("えらぶ")
    t.click("#btn-make")
    t.expect_visible("#step-try")
    t.expect_text("#try-icons", "⭕🏊")
    t.expect_text("#try-icons", "❌🏃")
    t.click(".aud-chip[data-a=f]")
    t.click("#btn-check")
    t.expect_visible("#step-card")
    lines = g5u4_lines(t)
    t.eq(lines, ["This is my grandmother.", "She can swim.", "She can play the piano.",
                 "She can't run fast.", "My grandmother is my hero!"], "しょうかい文")
    t.expect_no_speech("お手本 画面")
    t.click_say("#card-lines .hc-line", nth=3, expect="She can't run fast.")
    log = t.click_say("#btn-speak-all")
    t.eq(log, [" ".join(lines)], "ぜんぶ読み上げ")
    t.check_390()
    t.click("#btn-again-try")
    t.expect_visible("#step-try")
    t.ok(t.text("#retry-mission").startswith("🎯"), "ミッション")
    t.click("#btn-check")
    t.click("#btn-to-quiz")
    t.expect_visible("#step-quizshow")
    t.click_say("#btn-who-say", expect="Who is this?")
    for i in range(3):
        t.click("#btn-hint")
    t.eq(t.count("#hint-area .hint-line"), 3, "ヒント")
    t.ok(t.js("() => document.getElementById('btn-hint').disabled"), "ヒントが おわらない")
    t.expect_no_speech("ヒントを 出す")
    t.click_say("#hint-area .hint-line", nth=2, expect="She can't run fast.")
    t.click("#btn-reveal")
    t.expect_text("#reveal-line", "This is my grandmother!")
    t.expect_no_speech("せいかい発表")
    t.click_say("#reveal-line", expect="This is my grandmother!")
    t.check_390()
    t.click("#btn-back2")
    t.expect_visible("#step-ability")
    t.click("#btn-restart")
    t.expect_visible("#step-person")
    t.expect_no_speech("最後")


@scenario("g5_u4: 友だち(He/She を えらぶ)と じぶん")
def _(t):
    t.open("apps/g5_u4_hero.html")
    g5u4_pick_person(t, "my friend")
    t.expect_visible("#step-pron")
    t.click("#step-pron .pron-row button[data-p=She]")
    t.expect_visible("#step-ability")
    g5u4_tap_ability(t, "dance well")
    t.click("#btn-make")
    t.click("#btn-check")
    t.eq(g5u4_lines(t), ["This is my friend.", "She can dance well.", "She is my hero!"], "友だち")
    t.click("#btn-restart")
    g5u4_pick_person(t, "me")
    g5u4_tap_ability(t, "jump rope", 2)
    t.click("#btn-quiz")
    t.click("#btn-hint")
    t.expect_text("#hint-area", "I can't jump rope.")
    t.click("#btn-reveal")
    t.expect_text("#reveal-line", "This is me!")
    t.click("#btn-back2")
    t.ok(t.js("() => document.getElementById('btn-make').disabled"), "えらびなおすと リセット")
    g5u4_tap_ability(t, "swim")
    t.click("#btn-make")
    t.click("#btn-check")
    t.eq(g5u4_lines(t), ["This is me!", "I can swim."], "じぶん")
    t.expect_no_speech("最後")



@scenario("g5_u4: 新部品(キットのヘッダ・ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/g5_u4_hero.html")
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header.app-header .app-header-actions #btn-app-help"), 1, "❓ 使い方 ボタン")
    t.eq(t.count("header.app-header .app-board-btn"), 1, "🖥 大きく ボタン")
    board_and_help(t, "#btn-app-help", must=("先生用", "ろくおん"))
    g5u4_pick_person(t, "my father")
    g5u4_tap_ability(t, "sing well")
    t.click("#btn-make")
    t.click("#btn-check")
    log = rec_roundtrip(t, "#rec-hero", n_model=3)
    t.eq(log, ["This is my father.", "He can sing well.", "My father is my hero!"], "お手本")
    t.expect_no_speech("新部品")
    t.check_390()
    cfg_open(t, "apps/g5_u4_hero.html", "g5_u4_hero", {
        "person": [["my father"], ["my uncle", "", "🧔", "He"], ["my coach", "", "🏅", ""], ["Doraemon", "", "🤖", "He"]],
        "ability": [["swim"], ["skate", "", "⛸️"], ["fly", "", "🕊️"]]})
    t.eq(t.js("() => [...document.querySelectorAll('#person-grid .plabel')].map(e => e.textContent)"),
         ["my father", "my uncle", "my coach", "Doraemon"], "人物の リスト")
    g5u4_pick_person(t, "my uncle")
    t.expect_visible("#step-ability")
    g5u4_tap_ability(t, "skate")
    t.click("#btn-make")
    t.click("#btn-check")
    t.eq(g5u4_lines(t), ["This is my uncle.", "He can skate.", "My uncle is my hero!"], "足した 人")
    t.click("#btn-restart")
    g5u4_pick_person(t, "my coach")
    t.expect_visible("#step-pron")
    t.click("#step-pron .pron-row button[data-p=She]")
    g5u4_tap_ability(t, "fly", 2)
    t.click("#btn-make")
    t.click("#btn-check")
    t.eq(g5u4_lines(t), ["This is my coach.", "She can't fly.", "She is my hero!"], "He/She を えらぶ 人")
    t.click("#btn-restart")
    g5u4_pick_person(t, "Doraemon")
    g5u4_tap_ability(t, "fly")
    t.click("#btn-make")
    t.click("#btn-check")
    t.eq(g5u4_lines(t), ["This is Doraemon.", "He can fly.", "Doraemon is my hero!"], "my の つかない 人")
