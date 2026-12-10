# 小学校外国語アプリポータル (English App Portal)

小学校3〜6年生の外国語活動・外国語科の授業でそのまま使える無料Webアプリ集と、そのポータルサイトです。

- **インストール不要**:ブラウザで開くだけで動きます
- **Chromebook対応**:GIGAスクール端末のChromeブラウザ・タッチ操作を前提に設計
- **プライバシー配慮**:スコア等の記録は端末内のみで保持し、外部送信しません

## 構成

```
index.html          ← ポータルサイト本体(アプリ一覧)
cards.html          ← 絵カードライブラリ(862枚の検索・閲覧・保存)
apps/               ← 各アプリ(単一HTMLファイル、全33本+Small Talk)
  smalltalk.html    ← Small Talk トレーナー(5・6年)
  g3_*.html         ← 3年生向けアプリ(8本)
  g4_*.html         ← 4年生向けアプリ(9本)
  g5_*.html         ← 5年生向けアプリ(8本)
  g6_*.html         ← 6年生向けアプリ(8本)
shared/             ← 共通デザインキット(app-ui.css / app-ui.js / demo.html)
  img/              ← アプリで使う画像(天気アプリのキャラクターなど)
sw.js               ← オフライン対応の service worker
docs/KIT_API.md     ← 共通キットの API 手引き(旧コード → 新API の対応表つき)
tools/              ← アプリ改修の受け入れ検査(check_app.py / pwkit.py)
tests/              ← アプリごとの操作シナリオのテスト(run.py)
.github/workflows/  ← PR と main への push で 検査とテストを走らせる CI
```

## 共通キット(shared/app-ui.js)の API

くわしい 引数・使用例・旧コードからの 置きかえ表は **[docs/KIT_API.md](docs/KIT_API.md)**。
動く見本は `shared/demo.html`。

| API | 用途 |
|---|---|
| `AppUI.speak / speakSlow / speakQueue` | 読み上げ(声は自動で聞き取りやすいものに) |
| `AppUI.sfx.*` `confetti` `stars` `celebrate` | 効果音・演出 |
| `AppUI.cardImg / cardArt` | 絵カード(画像が無ければ絵文字)。`cardArt` に `.cutout`(乗算)/`.keyed`(白ぬき) |
| `AppUI.help / setupHelp` | 使い方モーダル / ヘッダの「❓ 使い方」ボタンまで1回で |
| `AppUI.sayButton / sayLines` | 押したときだけ読む 🔊 ボタン / 行ごとの 🔊 つき英文(`lang` で英語以外も) |
| `AppUI.peek` | 👀 で4秒だけ見えるお題(2人組の情報差)。`ms:0` で時間で閉じない 🙈/👀 切りかえ |
| `AppUI.interview / romanName` | インタビューの名前らん(名前 + He/She) |
| `AppUI.recorder` | じぶんの声を録音→再生→お手本と聞きくらべ(端末のメモリ内だけ。お手本の `lang` も指定可) |
| `AppUI.whiteOut` | 絵カードの白い紙だけをすかす SVG フィルタ |
| `AppUI.boardMode` | 電子黒板モード(文字・カードを大きく)。`onChange` / `appui:board` イベントで切りかえを知る |
| `AppUI.zoomOf / rectIn` | 黒板モード(CSS zoom)で px を測るときの補正(getBoundingClientRect は拡大後の値) |
| `AppUI.config / codec / qr / qrSvg` | 先生用せってい(語彙の差しかえ → URL と QR で配布)。長い文の欄(`multiline`)・空のまま(`keepEmpty`)も |
| `AppUI.store / shuffle / pick / countdown` | 保存・乱数・タイマー |

## アプリ改修の受け入れ検査

3年生から順に、各アプリを次の方針で改修しています。**3〜6年生の全33本と Small Talk は改修ずみで、下の検査 13 項目すべてに合格します。**

- **アプリは かってに 読み上げない**(🔊 を押したときだけ発音する)
- 語彙カードに**日本語の訳を併記しない**
- `shared/` の共通キットを使う(声の統一・効果音・絵カード)
- カードを大きくする
- 一人で完結する操作ではなく、**2人組の やりとり**(情報差のある活動)にする

これを機械的に確かめるスクリプトが `tools/check_app.py` です。

```bash
pip install playwright && python3 -m playwright install chromium   # 初回のみ
python3 tools/check_app.py                            # 引数なしなら apps/*.html 全部(4並列で 約1分)
python3 tools/check_app.py apps/g6_u1_profile.html    # 1本だけ
python3 tools/check_app.py -q apps/g6_*.html          # まとめて・合格項目は 表示しない
python3 tests/run.py                                  # 操作シナリオのテスト(約1分半)
python3 tests/run.py -k g6_u1                         # 名前で しぼる
```

- 静的サーバは 自動で 立ちます(8000番で 動いていれば それを使います。`BASE_URL` で指定も可)。
- ブラウザは Playwright の既定 → `/opt/pw-browsers/` → `~/.cache/ms-playwright/` の順に さがします。`CHROME_PATH` で指定も可。
- 絵カードは、`/home/user/picturedictionary/images/`(`PD_IMAGES` で変更可)が あればテストで使い、無ければ絵文字フォールバックで検査します(CI はこちら)。

検査するのは次の13項目です。

1. `shared/app-ui.css` を読み込んでいる
2. `shared/app-ui.js` を読み込んでいる
3. 独自の声パッチが残っていない
4. 語彙データに `ja:` の併記がない
5. 発話はキット経由(直接 `SpeechSynthesisUtterance` を作っていない)
6. 起動しただけでは発話しない
7. 主要操作でも発話しない(🔊 と `data-say` は除外)
8. 🔊 の操作子がある
9. キットの発話経路が生きている
10. 絵カードに日本語の訳が出ていない
11. `cutout` の合成が祖先で壊れていない
12. 390px幅で横スクロールしない
13. JSエラーが出ていない

先生用せってい(`AppUI.config`)の操作子には キットが `data-teacher` を付け、検査では押しません(子どもの操作ではないため)。

「押したときだけ鳴る」操作子には `data-say` 属性を付けてください(🔊 の文字がある要素は自動で除外されます)。この印が無い要素が発話すると不合格になります。かるたの読み上げのように、音が出ること自体がその活動の中心である操作子にも `data-say` を付けます。

### 2人組の やりとりの 作り方

情報差は「1台を2人でのぞきこむ」前提で作っています。お題は既定でかくしておき、**👀 ボタンで4秒だけ見えて、自動でまたかくれる**という形です。出す人だけが見て、あとは口で伝えるしかなくなります(`g6_u1` `g6_u3` `g6_u5` `g6_u7`)。

もう1つの型が**インタビュー**です。相手にしか答えられない質問をして、答えを絵カードで記録します。アプリは答えを持っていないので、たずねないと埋まりません(`g6_u2` `g6_u4` `g6_u6` `g6_u8`)。

アプリ一覧の表示は `index.html` 冒頭の `APPS` 配列で管理しています。アプリを追加したら `status: "live"` と `file` を設定してください。

## テスト(tests/)

`tests/test_*.py` に `@scenario("名前")` を付けた関数を書くと `tests/run.py` が走らせます。
`t.click_say(sel, expect="Hello")`(🔊 で期待どおり読むか)、`t.expect_no_speech()`(勝手に読んでいないか)、
`t.check_390()`(390px で横スクロールしないか)などの道具は `tests/harness.py` にあります。
JSエラーは自動で集め、最後に 0件か確かめます。

## オフライン対応(sw.js)

一度ひらいたアプリ・shared・絵カードは端末にためられ、ネットが切れても ひらけます
(ためたものを すぐ出し、うらで新しいものを取りにいく方式)。

**更新の手順**

1. アプリや shared/ を直して公開するときは、`sw.js` の `VERSION` を1つ上げる(`'v1'` → `'v2'`)。古い入れ物は自動で消えます。
   上げ忘れても、次にひらいたときには うらで取ってきた新しい版になります(1回おくれる)。
   (いまは `'v2'`)
2. アプリを足したら `sw.js` の `PRECACHE` にパスを足す(足りないと `tests/test_kit.py` が失敗します)。
3. 絵カードは `englishapp-img-v1` という別の入れ物で、VERSION を上げても消えません。

**ローカル開発では service worker を登録しません**(`localhost` / `127.0.0.1`)。前に登録されたものがあれば外し、
アプリ本体の入れ物も消すので、開発中に古いファイルが出て混乱しません。オフラインをためすときは
URL に `?sw=1` を付けるか、`localStorage['appui:sw'] = 'on'` にしてください。

## 先生用せってい(ことばの差しかえ)

`AppUI.config` に対応したアプリ(34本のうち `g3_u8` `g6_u5` 以外の32本)は、ヘッダの「⚙️ 先生用」
(3年 `u3` `u6` `u9` はモード選択の画面)から
ことばを ふやす・へらす・ならべかえる・絵カード名を指定する ことができ、「URLとQRをつくる」で
子どもの端末に配れます。せっていは URL(`#cfg=…`)の中にだけ入り、どこにも送信しません。

## 公開方法(GitHub Pages)

1. このリポジトリの **Settings → Pages → Branch** を `main`(root)に設定
2. `https://edupower07.github.io/Englishapp/` がポータルのURLになります

### 絵カード画像について

一部のアプリは [PictureDictionary](https://github.com/edupower07/PictureDictionary) リポジトリの絵カード画像を
`https://edupower07.github.io/PictureDictionary/images/` から参照します。
**PictureDictionary 側でも GitHub Pages を有効にしてください。**
画像が読み込めない環境でも、絵文字にフォールバックして動作します。

## 関連リポジトリ

- [PictureDictionary](https://github.com/edupower07/PictureDictionary) — 絵じてんアプリ(絵カード860枚以上)
- [5thgrades](https://github.com/edupower07/5thgrades) — 全力ツールズ(5年生向け授業・学級経営アプリ集)

## 利用について

- 学校・自治体の教育目的での利用・共有は自由です(申請不要)
- 営利目的での再配布はご遠慮ください
- 不具合報告・リクエストは X [@Edupower07](https://x.com/Edupower07) へ
