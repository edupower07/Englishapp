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
    # データの 指定を 見る(画像が 無い CI では 絵文字に おちて <img> が 消えるため)
    t.eq(t.js("() => (SUBJECTS.find(s => s.en === 'P.E.') || {}).img"), "PE.jpg", "P.E. の 絵カード名")
    import pwkit
    if pwkit.has_local_images():
        src = pe.locator("img").first.get_attribute("src") if pe.locator("img").count() else ""
        t.ok("PE.jpg" in (src or ""), f"P.E. の 絵が 出ない: {src}")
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



# ================================================================
# 5年 道案内マップ
# ================================================================
G5U5_MAP3 = "station:1,5;conv:0,0;school:5,0;police:2,1;park:5,5;rest:2,3;flower:4,5;hospital:2,4"
G5U5_MAP17 = "post:0,2;fire:2,3;flower:0,4;police:5,1;super:5,3;hospital:4,3;library:2,4;school:5,4;park:1,5"


def g5u5_route(gx, gy):
    """★(2,5) 上むき から (gx, gy) までの 指示(straight/right/left)"""
    prog = ["straight"] * (5 - gy)
    if gx > 2:
        prog += ["right"] + ["straight"] * (gx - 2)
    elif gx < 2:
        prog += ["left"] + ["straight"] * (2 - gx)
    return prog


def g5u5_wait_msg(t, pat, timeout=15000):
    """道を あるきおわって #msg に pat が 出るまで まつ"""
    try:
        t.page.wait_for_function("(p) => !running && new RegExp(p).test(document.getElementById('msg').textContent)",
                                 arg=pat, timeout=timeout)
    except Exception:
        raise AssertionError(f"#msg に {pat!r} が 出ない(実際: {t.text('#msg')!r} running={t.js('() => running')})")


def g5u5_code(t):
    return t.js("() => town.map(t => t.id + ':' + t.x + ',' + t.y).join(';')")


@scenario("g5_u5: チャレンジ→どこにつくかな→ペア→マップづくり", height=1100)
def _(t):
    t.open("apps/g5_u5_map.html")
    t.expect_no_speech("起動")
    t.eq(t.js("() => presetTown(3).map(t => t.id + ':' + t.x + ',' + t.y).join(';')"), G5U5_MAP3, "No.3 の 町")
    t.eq(t.js("() => presetTown(17).map(t => t.id + ':' + t.x + ',' + t.y).join(';')"), G5U5_MAP17, "No.17 の 町")
    t.click(".mode-card[data-mode=challenge]")
    t.select("#map-no", "3")
    t.eq(g5u5_code(t), G5U5_MAP3, "マップ番号で 町が かわる")
    t.eq(t.js("() => localStorage.getItem('g5_map_no_v1')"), "3", "マップ番号の 保存")
    t.eq(t.count("#grid .cell"), 36, "6x6")
    t.expect_no_speech("チャレンジ")
    goal = t.js("() => goal.en")
    t.expect_text("#quest-en", f"Where is the {goal}?")
    t.click_say("#btn-quest-say", expect=f"Where is the {goal}?")
    pos = t.js("() => town.find(x => x.id === goal.id)")
    prog = g5u5_route(pos["x"], pos["y"])
    for b in prog:
        t.click(f"#block-btns .block-btn[data-b={b}]", wait=40)
    t.eq(t.count("#program .p-chip"), len(prog), "ブロック")
    t.expect_no_speech("ブロック(読まない)")
    en = {"straight": "Go straight.", "right": "Turn right.", "left": "Turn left."}
    t.click_say("#btn-route-say", expect=" ".join(en[b] for b in prog))
    t.click("#btn-run")
    g5u5_wait_msg(t, "You made it")
    t.eq(t.js("() => [walker.x, walker.y]"), [pos["x"], pos["y"]], "とうちゃく")
    # ブロックを タップで けす → かべに ぶつかる
    t.click("#btn-clear")
    t.eq(t.count("#program .p-chip"), 0, "ぜんぶけす")
    for b in ["right"] + ["straight"] * 6:
        t.click(f"#block-btns .block-btn[data-b={b}]", wait=40)
    t.click("#program .p-chip", nth=0)
    t.eq(t.count("#program .p-chip"), 6, "チップを タップで けす")
    t.click("#btn-run")
    g5u5_wait_msg(t, "かべ")
    t.check_390()
    t.click("#btn-next")
    t.eq(t.count("#program .p-chip"), 0, "つぎの お題で リセット")
    t.expect_no_speech("チャレンジ おわり")

    # どこにつくかな
    t.click("#btn-home")
    t.click(".mode-card[data-mode=guess]")
    t.eq(t.js("() => mapNo"), "3", "マップ番号を おぼえている")
    t.ok(t.count("#program .p-chip") >= 3, "道案内が ない")
    t.click("#block-btns .block-btn[data-b=right]")
    prog = t.js("() => program.slice()")
    t.eq(t.count("#program .p-chip"), len(prog), "あてっこ中は ブロックを たせない")
    t.click_say("#btn-route-say", expect=" ".join(en[b] for b in prog))
    end = t.js("""() => { let x = 2, y = 5, d = 0; const DXX=[0,1,0,-1], DYY=[-1,0,1,0];
        program.forEach(b => { if(b==='right') d=(d+1)%4; else if(b==='left') d=(d+3)%4; else { x+=DXX[d]; y+=DYY[d]; } });
        return [x, y]; }""")
    t.click(f"#grid .cell[data-x='{end[0]}'][data-y='{end[1]}']")
    t.expect_text("#msg", "よそう")
    t.click("#btn-run")
    g5u5_wait_msg(t, "せいかい")
    t.expect_no_speech("あてっこ")

    # ペア
    t.click("#btn-home")
    t.click(".mode-card[data-mode=pair]")
    t.expect_text("#quest-en", "ひみつの ばしょ")
    t.expect_text("#quest-ja", "[お題 1]")
    t.eq(t.js("() => goal.id"), "school", "No.3 お題1 は どの端末でも 同じ")
    t.click("#btn-peek")
    t.expect_text("#quest-en", "school")
    t.click("#btn-peek")
    t.expect_text("#quest-en", "ひみつの ばしょ")
    t.click("#btn-next")
    t.expect_text("#quest-ja", "[お題 2]")
    t.eq(t.js("() => goal.id"), "flower", "No.3 お題2")
    pos = t.js("() => town.find(x => x.id === goal.id)")
    t.click("#walk-btns .block-btn[data-w=fwd]")   # 1歩 前へ(4,5 は 右へ 2 なので いったん もどる)
    t.click("#btn-arrived")
    t.expect_text("#msg", "つづけよう")
    t.click("#walk-btns .block-btn[data-w=right]")
    t.click("#walk-btns .block-btn[data-w=right]")
    t.click("#walk-btns .block-btn[data-w=fwd]")   # (2,5) 下むき
    t.click("#walk-btns .block-btn[data-w=fwd]")
    t.expect_text("#msg", "かべ")
    t.click("#walk-btns .block-btn[data-w=left]")  # 右むき
    for _ in range(pos["x"] - 2):
        t.click("#walk-btns .block-btn[data-w=fwd]")
    t.click("#btn-arrived")
    t.expect_text("#msg", "You made it")
    t.check_390()
    t.expect_no_speech("ペア")

    # マップづくり
    t.click("#btn-home")
    t.click(".mode-card[data-mode=edit]")
    t.eq(t.js("() => mapNo"), "own", "じぶんの町")
    t.eq(g5u5_code(t), "post:1,0;hospital:4,0;library:0,2;park:3,2;super:5,2;station:1,4;school:4,4;conv:5,5", "はじめの じぶんの町")
    t.click("#palette .pal-btn[data-id=fire]")
    t.click("#grid .cell[data-x='0'][data-y='5']")
    t.click("#palette .pal-btn[data-id=post]")
    t.click("#grid .cell[data-x='3'][data-y='3']")      # 同じ 建物は 1つだけ(うつる)
    t.click("#palette .pal-btn[data-id=erase]")
    t.click("#grid .cell[data-x='4'][data-y='0']")
    t.click("#grid .cell[data-x='2'][data-y='5']")      # ★は けせない
    code = "library:0,2;park:3,2;super:5,2;station:1,4;school:4,4;conv:5,5;fire:0,5;post:3,3"
    t.eq(g5u5_code(t), code, "へんしゅう")
    t.eq(t.js("() => JSON.parse(localStorage.getItem('g5_map_town_v1')).length"), 8, "保存")
    t.click("#btn-code-out")
    t.wait(200)
    t.eq(t.js("() => document.getElementById('share-code').value"), code, "マップコード")
    t.fill("#share-code", "post:1,1; zoo:2,2; park:2,5; school:9,9; hospital:3,3; post:4,4")
    t.click("#btn-code-in")
    t.expect_text("#share-msg", "建物 2こ")
    t.eq(g5u5_code(t), "post:1,1;hospital:3,3", "コードの 読みこみ")
    t.fill("#share-code", "でたらめ")
    t.click("#btn-code-in")
    t.expect_text("#share-msg", "読み取れません")
    t.check_390()
    t.expect_no_speech("最後")



@scenario("g5_u5: 新部品(のぞき見4秒・ろくおん・先生用せってい・黒板・使い方)", mic=True, height=1100)
def _(t):
    t.open("apps/g5_u5_map.html")
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header.app-header .app-header-actions #btn-app-help"), 1, "❓ 使い方 ボタン")
    board_and_help(t, "#btn-app-help", must=("先生用", "ろくおん"))
    # ペア: 👀 は 4秒で かくれる
    t.click(".mode-card[data-mode=pair]")
    t.ok(not t.visible("#rec-route .app-rec"), "ペアでは ろくおん なし")
    t.click("#btn-peek")
    t.expect_text("#btn-peek", "🙈 かくす")
    t.ok(t.text("#quest-en") != "ひみつの ばしょ", "👀 で 見えない")
    t.wait(4300)
    t.expect_text("#quest-en", "ひみつの ばしょ")
    t.expect_text("#btn-peek", "👀 見る")
    t.click("#btn-peek")
    t.click("#btn-next")
    t.expect_text("#quest-en", "ひみつの ばしょ")    # つぎの お題で かくれる
    # チャレンジ: ろくおん(お手本は 組み立てた 道案内)
    t.click("#btn-home")
    t.click(".mode-card[data-mode=challenge]")
    for b in ["straight", "right", "straight"]:
        t.click(f"#block-btns .block-btn[data-b={b}]", wait=40)
    log = rec_roundtrip(t, "#rec-route", n_model=3)
    t.eq(log, ["Go straight.", "Turn right.", "Go straight."], "お手本")
    t.expect_no_speech("新部品")
    t.check_390()
    # 先生用せってい: 建物を 5つに(1つは 先生が 足した ことば)
    t.js("() => localStorage.setItem('g5_map_town_v1', JSON.stringify([{id:'post',x:1,y:0},{id:'hospital',x:4,y:0},{id:'park',x:3,y:2}]))")
    cfg_open(t, "apps/g5_u5_map.html", "g5_u5_map", {
        "building": [["park"], ["post office"], ["station"], ["library"], ["book store", "", "📖"]]})
    ids = t.js("() => BUILDINGS.map(b => b.id)")
    t.eq(ids, ["park", "post", "station", "library", "bookstore"], "建物の リスト")
    t.click(".mode-card[data-mode=challenge]")
    t.select("#map-no", "5")
    t.ok(t.count("#grid .cell .bname") == 5, "No.5 の 町に 5けん")
    t.ok(t.js("() => town.every(x => BUILDINGS.some(b => b.id === x.id))"), "町に ない 建物")
    t.click("#btn-home")
    t.click(".mode-card[data-mode=edit]")
    t.eq(g5u5_code(t), "post:1,0;park:3,2", "けされた 建物は じぶんの町から のぞく")
    t.eq(t.count("#palette .pal-btn"), 6, "パレット(+けす)")
    t.click("#palette .pal-btn[data-id=bookstore]")
    t.click("#grid .cell[data-x='0'][data-y='0']")
    t.click("#btn-code-out")
    t.wait(150)
    t.expect_text("#grid", "book store")
    t.ok("bookstore:0,0" in t.js("() => document.getElementById('share-code').value"), "マップコードに 足した 建物")
    t.click("#btn-home")
    t.click(".mode-card[data-mode=pair]")
    t.click("#btn-peek")
    t.ok(t.text("#quest-en") in ["park", "post office", "station", "library", "book store"], "ペアの お題")



# ================================================================
# 5年 レストラン(注文)
# ================================================================
def g5u6_pick(t, en):
    t.page.locator("#menu-area .menu-item", has=t.page.locator(f".mlabel:text-is('{en}')")).click()
    t.wait(60)


@scenario("g5_u6: ひとりで注文→ペア→よさん")
def _(t):
    t.open("apps/g5_u6_restaurant.html")
    t.expect_no_speech("起動")
    t.click("#mode-order")
    t.eq(t.count("#menu-area .menu-cat"), 3, "カテゴリ")
    t.eq(t.count("#menu-area .menu-item"), 18, "メニュー")
    t.click_say("#btn-clerk-say", expect="Hello! What would you like?")
    t.ok(t.js("() => document.getElementById('btn-checkout').disabled"), "はじめから 注文できる")
    g5u6_pick(t, "pizza")
    g5u6_pick(t, "a hamburger")       # 同じ カテゴリは 1つ(かわる)
    g5u6_pick(t, "tea")
    g5u6_pick(t, "a donut")
    t.expect_text("#order-items", "a hamburger / tea / a donut")
    t.expect_text("#order-total", "540 yen")
    t.expect_no_speech("えらぶ")
    t.js("() => window.scrollTo(0, 0)")
    t.wait(300)
    t.click_say("#menu-area .menu-item .whelp", nth=1, expect="pizza")
    t.check_390()
    t.click("#btn-checkout")
    t.expect_visible("#scr-say")
    t.eq(t.count("#say-tray .titem"), 3, "トレイ")
    t.expect_no_speech("注文タイム")
    t.click_say("#say-tray .titem", nth=1, expect="tea")
    t.click_say("#btn-ask-again", expect="What would you like?")
    t.click("#btn-said")
    t.expect_visible("#scr-bill")
    t.ok(not t.visible("#bill-total-row"), "合計が はじめから 見える")
    t.expect_text("#bill-lines", "300 yen")
    t.click_say("#bill-lines .say", nth=2, expect="a donut")
    t.click("#btn-ask-price")
    t.expect_text("#bill-total", "It's 540 yen.")
    t.click_say("#btn-total-say", expect="It's 540 yen.")
    t.click_say("#btn-speak-order", expect="I'd like a hamburger, tea, and a donut, please.")
    t.check_390()
    t.expect_no_speech("会計")

    # ペア: 合計は かくれていて 店員が 暗算
    t.click("#btn-home")
    t.click("#mode-pair")
    g5u6_pick(t, "steak")
    g5u6_pick(t, "water")
    t.eq(t.text("#order-total"), "", "ペアでは 合計を 出さない")
    t.click("#btn-checkout")
    t.click("#btn-said")
    t.expect_visible("#sum-quiz")
    t.ok(not t.visible("#ask-price-wrap"), "ペアで ねだんボタン")
    t.eq(t.js("() => [...document.querySelectorAll('#bill-lines .bill-line')].map(r => r.lastElementChild.textContent)"), ["?", "?"], "ねだんは ?")
    t.fill("#sum-guess", "400")
    t.click("#btn-sum-check")
    t.expect_text("#bill-msg", "こたえは 500 円")
    t.eq(t.js("() => [...document.querySelectorAll('#bill-lines .bill-line')].map(r => r.lastElementChild.textContent)"), ["500 yen", "0 yen"], "こたえあわせで ねだん")
    t.fill("#sum-guess", "500")
    t.click("#btn-sum-check")
    t.expect_text("#bill-msg", "せいかい")
    t.click_say("#btn-speak-order", expect="I'd like steak, and water, please.")
    t.click("#btn-again")
    t.expect_visible("#scr-order")
    t.eq(t.count("#menu-area .menu-item.on"), 0, "もういちど で リセット")

    # よさん
    t.click("#btn-home")
    t.click("#mode-budget")
    t.expect_visible("#budget-tag")
    g5u6_pick(t, "steak")
    g5u6_pick(t, "soda")
    t.expect_text("#order-total", "630 / 500 yen")
    t.click("#btn-checkout")
    t.click("#btn-said")
    t.click("#btn-ask-price")
    t.expect_text("#bill-msg", "130 円 オーバー")
    t.click("#btn-again")
    g5u6_pick(t, "soup")
    g5u6_pick(t, "milk")
    g5u6_pick(t, "yogurt")
    t.click("#btn-checkout")
    t.click("#btn-said")
    t.click("#btn-ask-price")
    t.expect_text("#bill-msg", "のこり 150 円")
    t.expect_no_speech("最後")



@scenario("g5_u6: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/g5_u6_restaurant.html")
    t.click("#mode-order")
    g5u6_pick(t, "spaghetti")
    g5u6_pick(t, "milk")
    t.click("#btn-checkout")
    t.click("#btn-said")
    log = rec_roundtrip(t, "#rec-order", n_model=1)
    t.eq(log, ["I'd like spaghetti, and milk, please."], "お手本")
    board_and_help(t, "#btn-help", must=("先生用", "ろくおん"))
    t.eq(t.count("#btn-app-help"), 0, "使い方ボタンが 2つ")
    t.expect_no_speech("新部品")
    cfg_open(t, "apps/g5_u6_restaurant.html", "g5_u6_restaurant", {
        "food": [["pizza", None, None, "450"], ["a hot dog", "", "🌭", "220"], ["fried rice", "", "🍚"]],
        "dessert": [["cake"], ["a crepe", "", "🥞", "abc"]]})
    t.click("#mode-budget")
    t.eq(t.count("#menu-area .menu-item"), 3 + 5 + 2, "メニューの 数")
    t.eq(t.js("() => [...document.querySelectorAll('#menu-area .menu-cat:first-child .mprice')].map(e => e.textContent)"),
         ["450 yen", "220 yen", "100 yen"], "ねだん(空は 100円)")
    t.eq(t.js("() => [...document.querySelectorAll('#menu-area .menu-cat:last-child .mprice')].map(e => e.textContent)"),
         ["250 yen", "0 yen"], "ねだんが 数でないときは 0円")
    g5u6_pick(t, "a hot dog")
    g5u6_pick(t, "a crepe")
    t.expect_text("#order-total", "220 / 500 yen")
    t.check_390()



# ================================================================
# 5年 季節と行事すごろく
# ================================================================
def g5u7_roll(t, n):
    """つぎの サイコロを n に して ふる"""
    t.js("(n) => { window.__realRandom = window.__realRandom || Math.random; Math.random = () => (n - 1) / 6 + 0.01; }", n)
    t.click("#btn-dice", wait=750)
    t.js("() => { if(window.__realRandom) Math.random = window.__realRandom; }")


@scenario("g5_u7: すごろく(2人)→行事紹介カード")
def _(t):
    t.open("apps/g5_u7_sugoroku.html")
    t.expect_no_speech("起動")
    t.ok(t.js("() => document.querySelector('.pl-btn[data-n=\"2\"]').classList.contains('on')"), "はじめは 2人")
    t.click(".mode-card[data-mode=game]")
    t.eq(t.count("#board .cell"), 20, "20マス")
    t.eq(t.count("#scores .score-chip"), 2, "2人")
    t.expect_text("#turn-who", "プレイヤー1")
    g5u7_roll(t, 3)                                   # P1 → 3(行事)
    t.eq(t.js("() => pos"), [3, 0], "コマ")
    t.expect_text("#task-box", "We have the Doll Festival in spring.")
    t.expect_no_speech("マスに とまる")
    t.click_say("#task-box .en", expect="We have the Doll Festival in spring.")
    t.click("#t-ok")
    t.expect_text("#turn-who", "プレイヤー2")
    t.expect_text("#game-msg", "プレイヤー2")
    g5u7_roll(t, 5)                                   # P2 → 5(ラッキー)
    t.expect_text("#task-box", "ラッキー")
    t.click("#t-next")
    g5u7_roll(t, 1)                                   # P1 → 4(季節 spring)
    t.click_say("#task-box .en", expect="What season do you like? I like spring.")
    t.click("#t-next")                                # パス
    g5u7_roll(t, 6)                                   # P2 → 11(winter)
    t.expect_text("#task-box", "I like winter.")
    t.click("#t-ok")
    g5u7_roll(t, 6)                                   # P1 → 10(ラッキー)
    t.click("#t-next")
    g5u7_roll(t, 6)                                   # P2 → 17(summer)
    t.expect_text("#task-box", "I like summer.")
    t.click("#t-next")
    g5u7_roll(t, 6)                                   # P1 → 16(spring)
    t.click("#t-ok")
    t.eq(t.js("() => pts"), [3, 2], "ポイント")
    t.check_390()
    g5u7_roll(t, 4)                                   # P2 → ゴール
    t.eq(t.js("() => pos"), [16, 19], "ゴール")
    t.eq(t.js("() => pts"), [3, 5], "ゴールで +3")
    t.expect_text("#task-box", "ゴール")
    t.expect_text("#turn-who", "ゲームしゅうりょう")
    t.ok(t.js("() => document.getElementById('btn-dice').disabled"), "おわっても ふれる")
    t.expect_no_speech("ゲーム")
    t.click("#btn-restart-game")
    t.eq(t.js("() => pos"), [0, 0], "もういちど")
    t.click("#btn-home")
    t.click(".pl-btn[data-n='4']")
    t.click(".mode-card[data-mode=game]")
    t.eq(t.count("#scores .score-chip"), 4, "4人")
    t.click("#btn-home")

    t.click(".mode-card[data-mode=intro]")
    t.eq(t.count("#event-row .sel-chip"), 9, "行事")
    t.page.locator("#event-row .sel-chip", has_text="Setsubun").click()
    t.wait(100)
    lines = t.js("() => [...document.querySelectorAll('#intro-card .intro-line')].map(e => e.textContent.replace('🔊', '').trim())")
    t.eq(lines, ["Welcome to Japan!", "We have Setsubun in winter.", "We throw beans.", "It's fun!"], "紹介文")
    t.eq(t.count("#act-row .sel-chip"), 7, "すること")
    t.page.locator("#act-row .sel-chip", has_text="visit shrines").click()
    t.wait(100)
    t.expect_text("#intro-card", "We visit shrines.")
    t.expect_no_speech("紹介カード")
    t.click_say("#intro-card .intro-line", nth=1, expect="We have Setsubun in winter.")
    t.check_390()
    t.expect_no_speech("最後")



@scenario("g5_u7: 新部品(キットのヘッダ・ろくおん・先生用せってい・黒板・使い方・行事の絵)", mic=True)
def _(t):
    import pwkit
    t.open("apps/g5_u7_sugoroku.html")
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header.app-header .app-header-actions #btn-app-help"), 1, "❓ 使い方 ボタン")
    board_and_help(t, "#btn-app-help", must=("先生用", "ろくおん"))
    # 行事マスの お題に undefined が 出ない
    t.click(".mode-card[data-mode=game]")
    g5u7_roll(t, 3)
    t.ok("undefined" not in t.text("#task-box"), "お題に undefined")
    t.expect_text("#task-box", "この行事を英語で紹介しよう")
    t.click("#btn-home")
    # 行事紹介: 絵カード(Halloween.jpg は まだ ないうちは 絵文字)
    t.click(".mode-card[data-mode=intro]")
    t.ok(not t.visible("#rec-intro .app-rec"), "行事を えらぶ前に ろくおん")
    t.page.locator("#event-row .sel-chip", has_text="Halloween").click()
    t.wait(500)
    has_img = pwkit.has_local_images() and (pwkit.PD_IMAGES / "Halloween.jpg").is_file()
    if has_img:
        t.ok(t.js("() => { const i = document.querySelector('#intro-card .ie img'); return !!i && /Halloween\\.jpg/.test(i.src) && i.naturalWidth > 0; }"), "Halloween.jpg が 出ない")
    else:
        t.expect_text("#intro-card .ie .app-card-emoji", "🎃")
    t.page.locator("#event-row .sel-chip", has_text="Christmas").click()
    t.wait(500)
    if not (pwkit.has_local_images() and (pwkit.PD_IMAGES / "Christmas.jpg").is_file()):
        t.expect_text("#intro-card .ie .app-card-emoji", "🎄")
    t.page.locator("#event-row .sel-chip", has_text="Setsubun").click()
    t.wait(500)
    if pwkit.has_local_images():
        t.ok(t.js("() => { const i = document.querySelector('#intro-card .ie img'); return !!i && i.naturalWidth > 0; }"), "setsubun.jpg が 出ない")
    log = rec_roundtrip(t, "#rec-intro", n_model=4)
    t.eq(log, ["Welcome to Japan!", "We have Setsubun in winter.", "We throw beans.", "It's fun!"], "お手本")
    t.expect_no_speech("新部品")
    t.check_390()
    # 先生用せってい
    cfg_open(t, "apps/g5_u7_sugoroku.html", "g5_u7_sugoroku", {
        "event": [["Setsubun"], ["Children's Day", "", "🎏", "Spring", "fly koinobori"], ["Sports Day", "", "🏃", "autumn", ""]],
        "activity": [["sing songs"]]})
    t.click(".mode-card[data-mode=intro]")
    t.eq(t.count("#event-row .sel-chip"), 3, "行事の リスト")
    t.page.locator("#event-row .sel-chip", has_text="Children's Day").click()
    t.wait(100)
    t.eq(t.js("() => [...document.querySelectorAll('#act-row .sel-chip')].map(e => e.textContent)"), ["fly koinobori", "sing songs"], "すること")
    t.expect_text("#intro-card", "We have Children's Day in spring.")
    t.page.locator("#event-row .sel-chip", has_text="Sports Day").click()
    t.wait(100)
    t.expect_text("#intro-card", "We have Sports Day in spring.")   # 季節が へんなら spring
    t.expect_text("#intro-card", "We have fun.")
    t.click("#btn-home")
    t.click(".mode-card[data-mode=game]")
    t.eq(t.js("() => BOARD.filter(c => c.type === 'event').map(c => c.event.en)"),
         ["Setsubun", "Children's Day", "Sports Day", "Setsubun", "Children's Day"], "すごろくの 行事マス")



# ================================================================
# 5年 マイヒーロー投票&スピーチカード
# ================================================================
def g5u8_pick(t, grid, en):
    t.page.locator(f"#{grid} .pick[data-en=\"{en}\"]").click()
    t.wait(60)


def g5u8_lines(t):
    return t.js("() => [...document.querySelectorAll('#sp-lines .sp-line')].map(e => e.textContent.replace('🔊', '').trim())")


def g5u8_tally(t):
    return t.js("() => JSON.parse(localStorage.getItem('g5_hero_tally_v1') || 'null')")


@scenario("g5_u8: ヒーロー→せいかく・とくい→言ってみる→お手本→集計")
def _(t):
    t.open("apps/g5_u8_herospeech.html")
    t.expect_no_speech("起動")
    t.eq(t.count("#hero-grid .pick"), 10, "ヒーロー")
    g5u8_pick(t, "hero-grid", "my mother")
    t.expect_visible("#scr-traits")
    t.ok(t.js("() => document.getElementById('btn-make').disabled"), "はじめから すすめる")
    g5u8_pick(t, "trait-grid", "kind")
    g5u8_pick(t, "trait-grid", "funny")
    g5u8_pick(t, "trait-grid", "smart")        # 3つめは 入らない
    t.eq(t.count("#trait-grid .pick.on"), 2, "せいかくは 2つまで")
    g5u8_pick(t, "skill-grid", "cooking")
    g5u8_pick(t, "trait-grid", "funny")        # はずす
    t.expect_no_speech("えらぶ")
    t.click("#btn-make")
    t.expect_visible("#scr-try")
    t.expect_text("#try-body", "💗")
    t.expect_text("#try-body", "🍳")
    t.click(".aud-chip[data-a=h]")
    t.click("#btn-check")
    t.expect_visible("#scr-speech")
    lines = g5u8_lines(t)
    t.eq(lines, ["Who is your hero?", "My hero is my mother.", "She is kind.", "She is good at cooking.",
                 "She always helps me.", "Thank you, my hero!"], "スピーチ")
    t.expect_no_speech("お手本 画面")
    t.click_say("#sp-lines .sp-line", nth=3, expect="She is good at cooking.")
    log = t.click_say("#btn-speak-all")
    t.eq(log, [" ".join(lines)], "ぜんぶ読み上げ")
    t.eq(g5u8_tally(t), {"traits": {"kind": 1}, "skills": {"cooking": 1}, "count": 1}, "集計")
    t.check_390()
    # もういちど → 再確認では 二重に 数えない
    t.click("#btn-again-try")
    t.ok(t.text("#retry-mission").startswith("🎯"), "ミッション")
    t.click("#btn-check")
    t.eq(g5u8_tally(t)["count"], 1, "二重に 数える")
    t.click("#btn-back-traits")
    t.expect_visible("#scr-try")
    t.click("#btn-back-try")
    t.expect_visible("#scr-traits")
    t.click("#btn-make")
    t.click("#btn-check")
    t.eq(g5u8_tally(t)["count"], 2, "えらびなおしたら 数える")

    # 友だち: He/She は confirm で えらぶ(キャンセル=She)
    t.click("#btn-restart")
    t.page.once("dialog", lambda d: d.dismiss())
    g5u8_pick(t, "hero-grid", "a soccer player")
    g5u8_pick(t, "trait-grid", "brave")
    g5u8_pick(t, "skill-grid", "running")
    g5u8_pick(t, "skill-grid", "swimming")
    t.click("#btn-make")
    t.click("#btn-check")
    t.eq(g5u8_lines(t)[1:5], ["My hero is a soccer player.", "She is brave.", "She is good at running.",
                              "She is good at swimming."], "She を えらぶ")

    # 集計
    t.click("#btn-dash")
    t.expect_visible("#scr-dash")
    t.expect_text("#dash", "のべ 3人分")      # さいしょから えらびなおした ヒーローも 数える
    t.eq(t.count("#dash .bar-row"), 16, "グラフの 行")
    t.ok(t.js("() => document.querySelector('#dash .bar-row .bar-count').textContent") == "2", "kind が 2 で いちばん上")
    t.ok("undefined" not in t.text("#dash"), "グラフに undefined")
    t.expect_text("#dash .bar-row", "kind")
    t.check_390()
    t.page.once("dialog", lambda d: d.accept())
    t.click("#btn-reset-dash")
    t.eq(g5u8_tally(t), {"traits": {}, "skills": {}, "count": 0}, "リセット")
    t.click("#btn-dash-back")
    t.expect_visible("#scr-traits")
    t.expect_no_speech("最後")



@scenario("g5_u8: 新部品(キットのヘッダ・ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/g5_u8_herospeech.html")
    t.eq(t.count("#app-help-overlay"), 0, "旧式モーダルが のこっている")
    t.eq(t.count("header.app-header .app-header-actions #btn-app-help"), 1, "❓ 使い方 ボタン")
    board_and_help(t, "#btn-app-help", must=("先生用", "ろくおん"))
    g5u8_pick(t, "hero-grid", "my father")
    g5u8_pick(t, "trait-grid", "strong")
    g5u8_pick(t, "skill-grid", "singing")
    t.click("#btn-make")
    t.click("#btn-check")
    log = rec_roundtrip(t, "#rec-speech", n_model=6)
    t.eq(log[2:4], ["He is strong.", "He is good at singing."], "お手本")
    t.expect_no_speech("新部品")
    t.check_390()
    cfg_open(t, "apps/g5_u8_herospeech.html", "g5_u8_herospeech", {
        "hero": [["my father"], ["my aunt", "", "👩", "She"], ["a doctor", "doctor.jpg", "🧑‍⚕️"]],
        "trait": [["kind"], ["honest", "", "😇"]],
        "skill": [["cooking"], ["math", "math.jpg", "➗"]]})
    t.eq(t.count("#hero-grid .pick"), 3, "ヒーローの リスト")
    g5u8_pick(t, "hero-grid", "my aunt")
    g5u8_pick(t, "trait-grid", "honest")
    g5u8_pick(t, "skill-grid", "math")
    t.click("#btn-make")
    t.click("#btn-check")
    t.eq(g5u8_lines(t)[1:4], ["My hero is my aunt.", "She is honest.", "She is good at math."], "足した ことば")
    t.click("#btn-restart")
    t.page.once("dialog", lambda d: d.accept())
    g5u8_pick(t, "hero-grid", "a doctor")
    t.expect_visible("#scr-traits")
    t.click("#btn-dash")
    t.eq(t.count("#dash .bar-row"), 4, "集計は 先生の リストで")
    t.expect_text("#dash", "honest")



# ================================================================
# Small Talk トレーナー(tests/test_apps.py の シナリオに ないところ)
# ================================================================
@scenario("smalltalk: 学年の きりかえ・トークタイムの お題ガチャ・タイマー")
def _(t):
    t.open("apps/smalltalk.html")
    t.expect_no_speech("起動")
    t.ok(t.js("() => document.querySelector('.gp-btn[data-g=g5]').classList.contains('on')"), "はじめは 5年")
    t.click("#mode-model")
    t.click("#btn-gacha")
    t.page.wait_for_function("() => !document.getElementById('btn-topic-say').disabled", timeout=5000)
    g5 = t.js("() => TOPICS.g5.map(x => x.en)")
    t.ok(t.text("#topic-en") in g5, "5年の お題")
    t.eq(t.count("#dialog-area .d-line"), 4, "お手本の 行")
    t.eq(t.js("() => [...document.querySelectorAll('#dialog-area .d-line .who')].map(e => e.textContent)"), ["A", "B", "A", "B"], "A/B")
    t.eq(t.count("#react-chips button"), 12, "つなぐ ひとこと")
    t.click_say("#react-chips button", nth=4, expect="Sounds good!")
    t.expect_no_speech("ガチャ")
    # 学年を かえると お題は えらびなおし
    t.click("#btn-home")
    t.click('.gp-btn[data-g="g6"]')
    t.click("#mode-model")
    t.expect_text("#topic-en", "Let's talk!")
    t.ok(not t.visible("#step-dialog"), "お手本が のこる")
    t.ok(t.js("() => document.getElementById('btn-topic-say').disabled"), "🔊 が のこる")
    # トークタイムから お題ガチャ
    t.click("#btn-home")
    t.click("#mode-talk")
    t.expect_text("#talk-en", "Let's talk!")
    t.click("#btn-talk-gacha")
    t.expect_visible("#scr-model")
    t.page.wait_for_function("() => !document.getElementById('btn-topic-say').disabled", timeout=5000)
    g6 = t.js("() => TOPICS.g6.map(x => x.en)")
    topic = t.text("#topic-en")
    t.ok(topic in g6, "6年の お題")
    t.click("#btn-go-talk")
    t.expect_text("#talk-en", topic)
    t.click_say("#btn-talk-say", expect=topic)
    t.click("#btn-talk-start")
    t.wait(1200)
    t.ok(t.text("#talk-timer") != "1:00", "タイマーが うごかない")
    t.click("#btn-talk-reset")
    t.expect_text("#talk-timer", "1:00")
    t.click('.tsel[data-t="120"]')
    t.expect_text("#talk-timer", "2:00")
    t.eq(t.count("#talk-chips button"), 12, "トークの ひとこと")
    t.click("#btn-q-next")
    q = t.text("#q-en")
    pool = t.js("() => questionPool()")
    t.ok(q in pool and q.endswith("?"), "しつもんカード")
    t.check_390()
    t.expect_no_speech("最後")



@scenario("smalltalk: 新部品(ろくおん・先生用せってい・黒板・使い方)", mic=True)
def _(t):
    t.open("apps/smalltalk.html")
    board_and_help(t, "#btn-help", must=("先生用", "ろくおん"))
    t.eq(t.count("#btn-app-help"), 0, "使い方ボタンが 2つ")
    t.click("#mode-model")
    t.click("#btn-gacha")
    t.page.wait_for_function("() => !document.getElementById('btn-topic-say').disabled", timeout=5000)
    lines = t.js("() => [...document.querySelectorAll('#dialog-area .d-line .en')].map(e => e.textContent)")
    log = rec_roundtrip(t, "#rec-dialog", n_model=4)
    t.eq(log, lines, "お手本は やりとりの 4行")
    t.expect_no_speech("新部品")
    t.check_390()
    # 先生用せってい: 5年の お題を 2つ(1つは せりふを かえる・1つは 先生が 足す)、ひとことを 3つ
    cfg_open(t, "apps/smalltalk.html", "smalltalk", {
        "topic5": [["What do you like?", None, None, None, None, "I like baseball. How about you?"],
                   ["What's your favorite season?", "すきな季節", "What's your favorite season?", "I like summer.", "Why?", "I can swim in the sea!"]],
        "reaction": [["Cool!"], ["Me too!"], ["Really?"]]})
    t.eq(t.js("() => TOPICS.g5.map(x => x.en)"), ["What do you like?", "What's your favorite season?"], "5年の お題")
    t.eq(t.js("() => TOPICS.g6.length"), 8, "6年は さいしょの まま")
    t.eq(t.js("() => TOPICS.g5[0].d.map(l => l[0] + ':' + l[1])"),
         ["A:Hello! What sport do you like?", "B:I like soccer. It's exciting! How about you?",
          "A:I like swimming. I can swim fast!", "B:I like baseball. How about you?"], "せりふを かえた お題")
    t.eq(t.js("() => TOPICS.g5[1].jp"), "すきな季節", "足した お題の 日本語")
    t.click("#mode-model")
    t.click("#btn-gacha")
    t.page.wait_for_function("() => !document.getElementById('btn-topic-say').disabled", timeout=5000)
    t.ok(t.text("#topic-en") in ["What do you like?", "What's your favorite season?"], "ガチャの お題")
    t.eq(t.js("() => [...document.querySelectorAll('#react-chips button')].map(b => b.textContent)"), ["Cool!", "Me too!", "Really?"], "つなぐ ひとこと")
    t.click_say("#react-chips button", nth=0, expect="Cool!")
    t.click("#btn-home")
    t.click("#mode-talk")
    t.eq(t.count("#talk-chips button"), 3, "トークの ひとこと")
    t.click("#btn-q-next")
    t.ok(t.text("#q-en") in t.js("() => questionPool()"), "しつもんカード")
    t.click(".app-cfg-btn")
    t.eq(t.count(".app-cfg-modal.show .app-cfg-sec"), 3, "先生用パネルの リスト")
    t.check_390()


@scenario("smalltalk: 先生用せっていの やりとりは 長い らん(1行に 1つ)・前の URL も 読める")
def _(t):
    t.open("apps/smalltalk.html")
    first = t.js("() => TOPICS.g5[0].d.map(l => l[1])")
    t.click(".app-cfg-btn")
    sec = '.app-cfg-sec[data-cfg-key="topic5"]'
    t.eq(t.count(f"{sec} .app-cfg-l1"), 0, "前の せりふらんが 見えている")
    t.eq(t.count(f"{sec} .app-cfg-thumb"), 0, "絵の ない リストに サムネイル欄")
    ta = t.page.locator(f"{sec} textarea.app-cfg-talk").nth(0)
    t.eq(ta.input_value().split("\n"), first, "長い らんに 既定の やりとり")
    new = ["Hello! What sport do you like?", "I like soccer. How about you?", "I like tennis.",
           "Why?", "Because it's exciting! I play it every Sunday with my father and my sister."]
    ta.fill("\n".join(new))
    t.click(".app-cfg-make")
    url = t.js("() => document.querySelector('.app-cfg-url').value")
    t.page.goto(url)
    t.page.reload()
    t.wait(300)
    t.eq(t.js("() => TOPICS.g5[0].d.map(l => l[0] + ':' + l[1])"),
         [("B:" if i % 2 else "A:") + x for i, x in enumerate(new)], "5行の やりとり(80字を こえる 行も)")
    t.eq(t.js("() => TOPICS.g5[1].d[0][2] !== ''"), True, "かえていない お題は 日本語訳つきの まま")
    # 前の 形の URL(せりふ 1〜4。1つめを 空に した ものは B から はじまる)
    t.open("apps/smalltalk.html")
    enc = t.js("""() => AppUI.codec.encode({ v:1, a:'smalltalk', l:{ topic5:[
        ['What do you like?', null, '', null, null, 'I like baseball.'],
        ['New topic', 'あたらしい', 'Hi!', 'Hello!'] ] } })""")
    t.open("apps/smalltalk.html#cfg=" + enc)
    t.eq(t.js("() => TOPICS.g5.map(x => x.d.map(l => l[0] + ':' + l[1]))"), [
        ["B:I like soccer. It's exciting! How about you?", "A:I like swimming. I can swim fast!", "B:I like baseball."],
        ["A:Hi!", "B:Hello!"]], "前の 形の URL")
    # パネルの 長い らんにも 前の URL の せりふが 出る
    t.click(".app-cfg-btn")
    t.eq(t.page.locator(f"{sec} textarea.app-cfg-talk").nth(1).input_value(), "Hi!\nHello!", "前の URL の せりふ")
    t.expect_no_speech("最後")
