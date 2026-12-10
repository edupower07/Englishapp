# 共通キット API 手引き(凍結版 2026.12)

`shared/app-ui.js`(`window.AppUI`)と `shared/app-ui.css` の **新しい部品** の 使い方と、
各アプリに 手書きされている 古いコードを 新しい API に 置きかえる ための 対応表です。
次の 波(学年ごとの 載せ替え)は この 文書だけを 見て 作業できるように 書いています。

- ここに 書いた 関数名・引数・戻り値・CSS クラス名は **凍結** です(変えるときは 全アプリの 改修が 要る)。
- 既存の API(`speak` `speakSlow` `speakQueue` `sfx` `confetti` `stars` `cardImg` `cardArt`
  `help` `hideHelp` `celebrate` `hideCelebrate` `store` `shuffle` `pick` `countdown`)は 何も 変えていません。
- 動く 見本: `shared/demo.html`(全部品)、`apps/g6_u1_profile.html` と `apps/g6_u2_schoollife.html`(載せ替えずみ)。
- 守る 約束は 今までと 同じ: **アプリは 勝手に 読まない**(発話は 🔊 か `data-say` の 操作子だけ)、
  語彙に 日本語訳を 併記しない、カードは 大きく、2人組の 情報差。

---

## 0. 早見表(新しい API)

| API | ひとことで | 戻り値 |
|---|---|---|
| `AppUI.sayButton(text, opts)` | 押したときだけ 読む 🔊 ボタンを つくる | `<button>` |
| `AppUI.sayLines(container, lines, opts)` | 行ごとに 🔊 が つく 英文リストを 描く | 行要素の 配列 |
| `AppUI.peek(opts)` | 👀 で 4秒だけ 見える お題(のぞき見)。`ms:0` で 時間で とじない 🙈/👀 切りかえ | `{ open, close, isOpen, button, ms }` |
| `AppUI.setupHelp(html, opts)` | 「❓ 使い方」ボタン+モーダルを 1回で | `{ open, button }` |
| `AppUI.interview(container, opts)` | インタビューの 名前らん(名前 + He/She) | `{ el, input, name, hs, his, reset }` |
| `AppUI.romanName(str)` | 名前を 英字だけ・先頭大文字に | 文字列 |
| `AppUI.recorder(container, opts)` | じぶんの声 ろくおん→さいせい→お手本🔊 | `{ el, start, stop, play, clear, hide, has, blob, state }` |
| `AppUI.whiteOut(el?)` / `.app-card-art.keyed` | 絵カードの 白い紙だけ すかす | `'url(#app-white-out)'` |
| `AppUI.boardMode(opts)` | 電子黒板モード(大きく)トグル。`onChange` で 切りかえを 知る | `{ on, set, toggle, onChange, button }` |
| `AppUI.zoomOf(el)` / `AppUI.rectIn(el, box)` | 黒板モード(CSS zoom)の 倍率 / zoom を もどした 位置・大きさ | 数 / `{ left, top, width, height, right, bottom, zoom }` |
| `AppUI.config(opts)` | 先生用せってい(語彙リストの 上書き・URL・QR) | `{ list, defaults, active, error, url, encode, open, close, … }` |
| `AppUI.codec.encode(obj)` / `.decode(str)` | URL に のせる 圧縮 JSON | 文字列 / オブジェクト or `null` |
| `AppUI.qr(text, opts)` / `AppUI.qrSvg(text, opts)` | 依存ゼロの QR コード | `{ size, version, mask, ecl, get, rows, svg }` / SVG 文字列 or `null` |
| `AppUI.registerSW()` | オフライン用 sw.js の 登録(自動で 呼ばれる) | 真偽 |
| `AppUI.VERSION` | キットの 版 | `'2026.12'` |

---

## 1. 🔊 ボタン と 行ごとの 🔊 つき 英文 — `sayButton` / `sayLines`

```js
AppUI.sayButton(text, {
  label: '🔊',              // ボタンの 文字(既定 🔊)
  className: 'app-say-btn', // 既存アプリの 見た目に あわせるなら 'say' など
  aria: 'きく 🔊',          // aria-label(🔊 が なければ 自動で 足す)
  rate: 0.85,               // 読む 速さ(省略で キット既定)
  lang: 'fr-FR',            // 読む 言語(省略で 'en-US')。押した 瞬間に きめたいときは 関数 () => 'ko-KR'
  sfx: 'tap'                // 押したときの 効果音(false で なし)
}) → <button data-say>
```
- `text` は 文字列 / 文字列の 配列(`speakQueue` で つづけて 読む)/ それを 返す 関数(押した 瞬間の 値を 読む)。
- ボタンには `data-say` が つく(check_app の 「押したら鳴る 操作子」の 印)。

```js
AppUI.sayLines(container, lines, {
  lineClass: 'app-say-line', btnClass: 'app-say-btn', textClass: 'app-say-text',
  buttonAfter: false,   // true で 🔊 を 文の 右に
  append: false,        // true で 中身を 消さずに 足す
  aria: 'この文を きく 🔊', rate, lang
}) → [行要素, …]
```
- `lines` は 文字列 か `{ text:'表示する文', say:'読ませる文', lang:'it-IT' }` の 配列(行の `lang` は opts.lang より 優先)。
- 既存の 見た目を 変えないために、行・ボタン・文の クラス名を アプリの ものに できる。

## 2. のぞき見 — `peek`

```js
const pk = AppUI.peek({
  button: '#btn-peek',              // 👀 ボタン(要素 か セレクタ)
  render: open => drawSecret(open), // 見せる/かくす を 自分で 描く …(A)
  target: '#quiz-target',           // または この 要素を キットが かくす …(B)
  maskClass: 'masked',              // (B)で アプリの クラスを つけはずし したいとき
  ms: 4000,                         // 見えている 時間。0 なら 時間で とじない 切りかえ(下を 見よ)
  idleLabel: '👀 見る',
  openLabel: '👀 見ています…',      // toggle:true なら 既定 '🙈 かくす'
  toggle: false,                    // true: 見えている間に もう一度 押すと すぐ かくす
  enabled: () => !!secret,          // false の 間は 押しても 何もしない
  onOpen, onClose,
  initial: 'close'                  // 'none' で 作った 直後に close() を 呼ばない
});
pk.open(); pk.close(); pk.isOpen();
```
- 作った 直後に `close()` が 1回 走る(= `render(false)` / target を かくす)。
- **`ms:0`(または `Infinity`)= 時間で とじない 🙈 かくす / 👀 見る の 切りかえ。** 既定で `toggle:true`・
  `openLabel:'🙈 かくす'` に なる。はじめ 見えている お題は `initial:'none'` で 作って `pk.open()` を よぶ
  (4年 u5/u7/u7b の お題カード、u8 の 目的地、u3 の ひみつの 時間割が この 形)。
  ```js
  const orderPeek = AppUI.peek({ button:'#btn-eye', ms:0, idleLabel:'👀 見る', openLabel:'🙈 かくす',
    initial:'none', render: open => { orderShown = open; renderOrder(); } });
  orderPeek.open();   // 新しい お題(見えた 状態から)
  ```
- (B)で `maskClass` を 指定しない ときは `.app-peek-target.app-peek-masked` で 中身を かくし、
  `data-peek-mask="…"` 属性の 文字(既定「🙈 かくれています」)を 出す。

## 3. 使い方 — `setupHelp`

```js
AppUI.setupHelp(html, {
  title: 'このアプリの使い方',  // モーダルの 見出し
  icon: '❓',                   // 見出しの 前の 絵文字(既定 📖)
  button: '#btn-help',          // 既存の ボタンを 使うとき。無ければ 作って ヘッダへ
  label: '❓ 使い方',           // 作る ボタンの 文字
  id: 'btn-app-help'            // 作る ボタンの id
}) → { open(), button }
```
- 作る ボタンは `.app-nav-btn.app-help-nav`。置き場は `.app-header-actions` → 「ポータルへ」リンクの 左 → `header` の 順に さがす。
- `html` は 文字列 か 関数。旧式モーダルの 中身(`<h4>` `<ol>` `.ah-tip`)は そのまま 渡せる(同じ 見た目の CSS を キットに 入れた)。

## 4. インタビューの 名前らん — `interview` / `romanName`

```js
const who = AppUI.interview('#iv-name', {
  placeholder: 'Kenta', maxLength: 12, inputId: 'iv-who',
  aria: '相手の名前をローマ字で入力', initial: 'He',
  onChange: () => ivUpdate()       // 名前入力・He/She 切りかえの たびに
});
who.name()   // 'Kenta'(英字以外を けし、先頭だけ 大文字)
who.hs()     // 'He' / 'She'
who.his()    // 'His' / 'Her'
who.reset()  // 名前だけ 空に(He/She は のこす)
AppUI.romanName(' saTO-shi ') // 'Satoshi'
```
- 置き場に `.iv-name.app-iv-name` を つけ、`<input id="iv-who">` と `<button class="hs app-iv-hs" data-h="He|She">` を 作る。
  既存アプリの `.iv-name …` の CSS が そのまま きく。

## 5. ろくおん — `recorder`

```js
const rec = AppUI.recorder('#rec-box', {
  model: () => cardLines(),   // 🔊 お手本(文字列 / 配列 / 関数)。省略で お手本ボタン なし
  lang: () => country.lang,   // お手本の 言語(文字列 / 関数。省略で 英語)。g3_u1 の ミッションが 例
  maxSec: 30,                 // これを こえたら 自動で 止める
  labels: { rec:'🎙 ろくおん', stop:'■ とめる', play:'▶ じぶんの声', model:'🔊 お手本' },
  className: '',
  onState: s => {},           // 'idle' | 'asking' | 'recording' | 'playing'
  onRecorded: blob => {}      // 録り おわったとき(保存したい アプリは ここで)
});
rec.start(); rec.stop(); rec.play(); rec.clear(); rec.has(); rec.blob(); rec.state();
```
- **録音は メモリ上の Blob だけ。どこにも 送らない・保存しない**(ページを 閉じると 消える)。
- `MediaRecorder` / `getUserMedia` が ない、`file://` など 安全でない 文脈、マイクの 許可が `denied`、
  `getUserMedia` が 失敗 → **何も 言わずに 隠れる**(そのページの 全 recorder が 隠れる。エラーも 出さない)。
- 録音を 始める / 自分の声を 再生する ときは 読み上げを 止める。

## 6. 白ぬき — `whiteOut` / `.app-card-art.keyed`

```js
const a = AppUI.cardArt('cap.jpg', '🧢');
a.classList.add('keyed');      // または AppUI.whiteOut(a)
```
- `<img>` 自身に SVG フィルタ `url(#app-white-out)` を かける。フィルタ本体は キットが ページに 1つだけ 自動で 入れる。
- `.cutout`(乗算)と ちがい、祖先の `transform / filter / opacity / z-index` で 壊れない。暗い 背景でも 絵が 沈まない。
- `.cutout` は そのまま 残っている(明るい 背景の 器に 盛る 場面は 今まで どおり `.cutout` で よい)。

## 7. 電子黒板モード — `boardMode`

```js
AppUI.boardMode();                       // ヘッダに「🖥 大きく」ボタン
AppUI.boardMode({ button:false });       // ボタンなし(保存された 状態を 当てるだけ)
AppUI.boardMode({ button:'#my-btn', label:'🖥 大きく', offLabel:'🖥 もとの大きさ' });
AppUI.boardMode({ onChange: on => relayout() });   // 切りかえの たびに よばれる(2回目 以降の 呼び出しでも 足せる)
const off = AppUI.boardMode().onChange(fn);        // あとから 足す。off() で とりけし
addEventListener('appui:board', e => e.detail.on); // 同じ 知らせを イベントでも
```
- on で `<html data-board="on">`。はば 700px 以上の とき `body > main` と `.app-board-zoom` を
  `zoom: var(--app-board-zoom)`(既定 1.3)で 大きく する。アプリ側で `--app-board-zoom` を 上書きできる。
- 状態は `localStorage['appui:board']`(全アプリ 共通)。**`boardMode()` を 呼んだ アプリだけ** に きく。
- `main` の 外に ある 大事な 部品を 大きく したいときは その要素に `.app-board-zoom` を つける
  (fixed の シートなどは **シート 自体ではなく 中身の 箱** に つけると、画面から はみ出さない。g4_u9 の `.m-sheet-in`)。
- `onChange(on)` は `data-board` が かわった **あと**(zoom が きいた あと)に よばれる。同じ 値の `set()` では よばれない。
  MutationObserver で `data-board` を 見張る 必要は ない(g3_u9 は onChange に 置きかえた)。

### 7.1 zoom の 下で px を 測る とき(だいじ)

CSS `zoom` の 下では **`getBoundingClientRect()` は 拡大「後」の 値**(画面の 上の px)を かえす。
いっぽう `style.left / width / transform: translateY()` や CSS 変数に 書く px は 拡大「前」の CSS px。
測った 値を そのまま 書くと 1.3 倍 ずれる。

```js
const z = AppUI.zoomOf(el);              // el に かかっている 倍率(main の 中で 黒板モードなら 1.3、ふだん 1)
const w = el.getBoundingClientRect().width / z;   // CSS px に もどす
const r = AppUI.rectIn(cell, stage);     // cell の 位置・大きさを stage の 中の CSS px で(stage の 枠線の 内がわが 0,0)
walker.style.left = r.left + 'px';  walker.style.width = r.width + 'px';
```
- **補正が いらない もの**: `stars(x, y)`・`position:fixed` で body に 足す ゴースト・`elementFromPoint` など、
  画面の 座標どうしで くらべる / body(zoom なし)に 置く もの。比(`(clientX - r.left) / r.width`)で つかう もの。
- **補正が いる もの**: main の 中の 要素に 測った px を 書く もの(盤面の マスの 大きさ・キャラクターの 位置・
  ドラッグ中の translateY・`--fx-w` のような CSS 変数)。
- `offsetLeft / offsetWidth` は もともと CSS px(補正 不要)。ただし CSS Grid の 子の `offsetParent` には 注意(g4_u8 の コメント)。
- 2026.12 時点で 補正している アプリ: g3_u6(fitGrid)、g3_u9(layoutGrid)、g4_u2(天気の 粒の 範囲)、
  g4_u3 / g4_u9(ドラッグの ならべかえ)、g4_u6(神経衰弱の 盤面)、g4_u8(キャラクターの 位置)。
  黒板モードで 実際に 操作する テストが tests/ に ある。

## 8. 先生用せってい — `config`(+ `codec` / `qr`)

```js
const CFG = AppUI.config({
  id: 'g6_u2_schoollife',            // 必須。URL を ほかの アプリと 取りちがえない ため(ファイル名と 同じに)
  title: 'スクールライフ比較',
  button: undefined,                  // 既定: ヘッダの 操作子の 列に「⚙️ 先生用」。false で 出さない / '#id' で 指定
  place: 'header',                    // 'footer' で 前の 置き場(フッタの すぐ下)
  lists: {
    activity: {
      label: '放課後の 活動',         // パネルの 見出し
      items: [ { en:'play soccer', img:'soccer.jpg', emoji:'⚽', third:'plays soccer' }, … ], // 既定の 語
      base: ['en', 'img', 'emoji'],   // 先生が 編集する 基本の 項目(既定)
      fields: { third: '3人称の形' }, // それ以外に 編集させたい 項目(見出しの 文字列 か、下の オブジェクト)
      derive: it => ({ third: … }),   // 先生が 足した 語の 空の 項目を おぎなう(任意)
      min: 2, max: 16,                // 数の 下限・上限(範囲外の URL は その リストだけ 無視)
      thumb: true,                    // false で ❓ の サムネイル欄を 出さない(img も emoji も ない リストは 自動で 出ない)
      migrate: (it, isDefault) => it  // URL から 読んだ 語を 今の 形に よみかえる(古い URL の 互換。任意)
    }
  }
});
const ACTIVITIES = CFG.list('activity');  // URL の 上書き か 既定。毎回 新しい コピー
CFG.defaults('activity');                 // 既定の コピー
CFG.active;  CFG.error;                   // 上書き中か / 読めなかったときの 説明
CFG.url(lists); CFG.encode(lists);        // 任意の リストから 配布URL / #cfg 文字列
CFG.open(); CFG.close();                  // パネル
```
- **fields の 項目の 型**(オブジェクトで 書くと 使える):
  ```js
  fields: {
    talk:    { label:'A / B の やりとり(1行に 1つ)', multiline:true, max:400, rows:4 }, // 複数行の らん(textarea)
    article: { label:'a / an(つけないなら 空らん)', keepEmpty:true },             // 空らん = 空の まま
    l1:      { label:'A のせりふ 1', hidden:true }                                 // パネルに 出さない(古い URL を 読む ため)
  }
  ```
  - `max` … 字数の 上限(既定 80、`multiline` は 400)。URL から 読む ときも この 数で 切る。
  - `multiline` … 1行を まるごと つかう textarea。改行は そのまま 入る(`\n`)。
  - `keepEmpty` … 先生が 空に した ときは **derive で うめない**。パネルでは 足した 語の `en` を 入れると
    derive の 案が その らんに 入る(空に すれば 空の まま)。URL には 印 `e:1` が つき、印の ない 古い URL の 空らんは
    今までどおり derive で うめる(互換)。g4_u5 の a / an が 例(前の 約束の `-` も 空と 同じに 読む)。
  - `hidden` … パネルに 出さないが、URL の 位置は のこる。項目を 作りかえた ときに 古い URL を 読む ために 使う。
    smalltalk は せりふ 4らん(80字)→ 長い らん 1つ に したので、l1〜l4 を hidden で のこし、`migrate` で 長い らんに うつしている。
- URL は `…/apps/xxx.html#cfg=<codec 文字列>`。中身は `{ v:1, a:id, l:{ key:[ [en, img, emoji, …extra], … ] } }`
  (keepEmpty の 項目が ある アプリは `e:1` も)。
  既定の 語と 同じ 項目は `null`(短く するため)。`en` が 既定に ある 語は、書かれていない 項目を 既定から 補う。
- **壊れた・よその アプリの・数が 範囲外の cfg は だまって 無視して 既定に 戻る**(JS エラーを 出さない)。
  文字列は 項目ごとの `max`(既定 80字)、件数は `max` で 切りつめ、同じ `en` の 2つめ以降は 捨てる。
- パネル(`.app-cfg-modal`、`data-teacher` 付き)で 追加・削除・並べかえ・絵カード名(プレビュー付き)を 編集し、
  「URLとQRをつくる」で URL と QR(キット内蔵)を 出す。「この せっていで ためす」で その URL を 開きなおす。
- 設定は **URL の 中だけ**。localStorage にも サーバにも 保存しない。
- **アプリ側の 注意**: 語彙を 参照する ほかの データ(例: g6_u1 の FRIENDS が 'koalas' を 指す)は、
  先生が その語を 消しても 落ちない ように `CFG.defaults()` も さがす(g6_u1 の `byEn` を 見よ)。
- `AppUI.codec.encode(obj)` は LZW+base64url(`z…`)と 素の base64url(`j…`)の 短い ほうを 返す。`decode` は 失敗で `null`。
- `AppUI.qr(text, { ecl:'M'|'L', mask:0-7, minVersion })` は バイトモード・型番1〜40。入らなければ `null`。
  `q.svg({ scale:4, margin:4 })`、`AppUI.qrSvg(text, opts)`。

## 9. オフライン — `sw.js`

- `shared/app-ui.js` を 読みこんだ ページ と `index.html` が `sw.js`(リポジトリの ルート)を 登録する。
  `file://`・未対応 ブラウザ・`window.APPUI_NO_SW = true` では 何もしない。
- **ローカル開発(`localhost` / `127.0.0.1` / `*.localhost`)では 登録しない。** 前に 登録された sw.js が あれば 外し、
  アプリ本体の 入れ物(`englishapp-app-*`)も 消す(cache-first なので、開発中に 古い ファイルが 出て 混乱する ため)。
  開発中に オフラインを ためすときは URL に `?sw=1`、または `localStorage['appui:sw'] = 'on'`、または `window.APPUI_SW = true`。
- 戦略: アプリ本体・ポータル・shared を install 時に ためる。同じ サイトの GET と 絵カード(PictureDictionary)・Google Fonts は
  **cache-first + 背景で 更新**。絵カードは 別の 入れ物(`englishapp-img-v1`)で 版を 上げても 残る。
- **アプリを 足したら `sw.js` の `PRECACHE` に 足す**(`tests/test_kit.py` が apps/*.html と 照合して 足りないと 失敗する)。
- **公開内容を 変えたら `VERSION` を 1つ 上げる**(古い 入れ物は activate 時に 消える)。上げ忘れても 背景更新で 次回には 新しく なる。

---

## 10. 旧コード → 新 API 対応表(載せ替えの 手引き)

| # | 旧コード(各アプリに ある 形) | 新しい 呼び出し | 例 |
|---|---|---|---|
| 1 | 末尾の `<style>#app-help-overlay{…}.ah-box{…}</style>` + `<div id="app-help-overlay"><div class="ah-box">…<h3>❓ このアプリの使い方</h3>本文</div></div>` + ボタンを ヘッダに 差しこむ `<script>(function(){ … btn-app-help … })()</script>`(g5_u4〜g6_u8 の 11本) | 3つとも 消して `AppUI.setupHelp('本文', { title:'このアプリの使い方', icon:'❓' });` `<h3>` は title に なるので 本文から 外す。`.ah-tip` は そのまま | g6_u2 |
| 2 | `$("btn-help").addEventListener("click", () => { sfx("tap"); AppUI.help(HELP, { title:"つかいかた" }); });` | `AppUI.setupHelp(HELP, { button:"#btn-help", title:"つかいかた" });` | g6_u1 |
| 3 | `const PEEK_MS = 4000; let peekTimer;` `function maskNow(){ clearTimeout(peekTimer); btn.textContent="👀 見る"; drawSecret(solved); }` `btn.onclick = () => { if(!secret) return; sfx("tap"); clearTimeout(peekTimer); drawSecret(true); btn.textContent="👀 見ています…"; peekTimer = setTimeout(maskNow, PEEK_MS); }`(g6_u1/u3/u5/u7。名前は `QZ_PEEK_MS` `GS_PEEK_MS` など) | `const pk = AppUI.peek({ button:"#btn-peek", enabled:() => !!secret, render: open => drawSecret(open \|\| solved) });` 以後 `maskNow()` → `pk.close()`、「次の お題」で `pk.close()`、正解時の `clearTimeout+drawSecret(true)` → `solved=true; pk.close()` | g6_u1 |
| 4 | クラスで かくす 型: `t.classList.add("masked")` と 🙈 かくす トグル(g5_u1, g5_u3) | `AppUI.peek({ button:"#btn-mask", target:"#quiz-target", maskClass:"masked", toggle:true, enabled:() => !!target })` | demo |
| 5 | `const b = document.createElement("button"); b.className="say"; b.textContent="🔊"; b.setAttribute("aria-label","しつもんを きく 🔊"); b.addEventListener("click",()=>{ sfx("tap"); say(q); });` | `AppUI.sayButton(q, { className:"say", aria:"しつもんを きく 🔊" })` | g6_u1, g6_u2 |
| 6 | `lines.forEach(t => { 行div + 🔊ボタン + span.txt を 作って 足す })`(pc-line / iv-line / qline など) | `AppUI.sayLines("#pc-lines", lines, { lineClass:"pc-line", btnClass:"say", textClass:"txt" })` 🔊 が 文の 右なら `buttonAfter:true` | g6_u1, g6_u2 |
| 7 | 「ぜんぶ きく」: `sayLines(lines)`(アプリ内 ラッパ) | `AppUI.speakQueue(lines)`(ラッパは 消してよい)。🔊 ボタンごと 作るなら `AppUI.sayButton(lines, { className:"app-big-btn blue", label:"🔊 ぜんぶ きく" })` | g6_u1 |
| 8 | `<div class="iv-name"><input id="iv-who" …><button class="hs on" data-h="He">…</div>` + `function ivName(){ …replace(/[^a-zA-Z]/g,"")… }` + `.hs` の click で `iv.hs = …`(g6_u2/u4/u6/u8) | HTML は `<div id="iv-name"></div>` だけに して `const who = AppUI.interview("#iv-name", { placeholder:"Kenta", onChange: ivUpdate });` `ivName()` → `who.name()`、`iv.hs` → `who.hs()`、クリア時 `who.reset()` | g6_u2 |
| 9 | 名前の 正規化 `n.replace(/[^a-zA-Z]/g,""); n.charAt(0).toUpperCase()+…`(cleanName など) | `AppUI.romanName(value)` | — |
| 10 | g4_u2 の `<svg><filter id="w-white-out">…</svg>` と CSS `…img{ filter:url(#w-white-out) }` | SVG を 消し、`art.classList.add("keyed")`(または CSS を `filter:url(#app-white-out)` に) | demo |
| 11 | g4_u9 の ろくおん(MediaRecorder + IndexedDB 保存、文ごと) | **そのまま 置きかえ られない**(キットの recorder は 保存しない)。g4_u9 は 現状維持、または `onRecorded: blob => saveRec(id, blob)` で 保存を アプリ側に 残して 部品だけ 使う | — |
| 12 | データ部 `const LIKES = [ … ];`(「先生へ: ここを書きかえると…」の コメント) | `const CFG = AppUI.config({ id:"<ファイル名>", lists:{ likes:{ label:"…", items:[ … ] } } }); const LIKES = CFG.list("likes");` 他の データから 参照される 語は `CFG.defaults()` も さがす | g6_u1, g6_u2 |
| 13 | (なし) | 起動部に `AppUI.boardMode();` を 1行 | g6_u1, g6_u2 |
| 14 | (なし)ろくおん したい 画面 | HTML に `<div id="rec-xxx"></div>`、JS で `AppUI.recorder("#rec-xxx", { model: () => 文 or 文の配列 })` | g6_u1, g6_u2 |
| 15 | `function say(t){ try{ if(window.AppUI && AppUI.speak) AppUI.speak(t); }catch(e){} }` 等の 防御ラッパ | キットは 必ず 読みこまれる 前提に して `AppUI.speak` を 直接 呼んで よい(残しても 害は ない) | — |
| 16 | 時間制限の ない 🙈 かくす / 👀 見る: `shown = !shown; btn.textContent = shown ? '🙈 かくす' : '👀 見る'; render();` | `AppUI.peek({ button, ms:0, idleLabel:'👀 見る', openLabel:'🙈 かくす', initial:'none', render: open => { shown = open; render(); } })`。ボタンの 文字は peek が もつ | g4_u5 |
| 17 | `new MutationObserver(…).observe(document.documentElement, { attributeFilter:['data-board'] })` | `AppUI.boardMode({ onChange: on => relayout() })` | g3_u9 |
| 18 | `var z = el.offsetWidth ? r.width / el.offsetWidth : 1;` | `var z = AppUI.zoomOf(el);`(または `AppUI.rectIn(el, box)`) | g3_u6, g3_u9 |

### 載せ替えの 手順(1本ごと)
1. `git diff` が 小さく なる ように、上の 表の 該当 箇所だけを 置きかえる(見た目・流れは 変えない)。
2. `AppUI.config` の `id` は ファイル名(拡張子なし)。`AppUI.boardMode()` を 起動部に。
3. `python3 tools/check_app.py apps/<そのアプリ>.html` で 13/13。
4. 主な 流れの シナリオを `tests/test_apps.py` に 足して `python3 tests/run.py -k <名前>`。
5. 使い方の 本文に「⚙️ 先生用」「🖥 大きく」「🎙 ろくおん(端末の中だけ)」を 1〜2行 足す。

## 11. 検査・テストとの 約束

- `data-say` … 押すと 鳴る 操作子の 印(`sayButton` は 自動で つける)。check_app は これを 押さない。
- `data-teacher` … 先生用せってい の 操作子(`config` が 自動で つける)。check_app は これを 押さない
  (押すと せってい URL へ 読みなおして 検査が 途中で 切れるため)。子ども向けの 操作子に つけては いけない。
- テストの 書き方は `tests/harness.py` の 冒頭を 見よ。`t.expect_no_speech()` `t.click_say(sel, expect=…)` `t.check_390()`。
  `@scenario(..., mic=True)` で にせの マイクが 許可ずみに なる。`sw=True` で service worker を 有効に する
  (テストの サーバは 127.0.0.1 なので、登録させるには `t.ctx.add_init_script("window.APPUI_SW = true;")` も)。
- `t.spoken_langs()` … 発話ごとの 言語(`t.spoken()` と 同じ 順)。`lang` の テストに。

## 12. わかっている 制限

- QR は 次の 3つで 確かめている(`tests/test_kit.py` の「QR の 第三者検証」、`tests/qr_vectors.py`)。
  1. 公開されている 誤り訂正語の 例(ISO/IEC 18004 付録 I の "01234567" 1-M、広く 引用される "HELLO WORLD" 1-M)を、
     生成器とは 別に 書いた 素朴な 多項式の わり算で 再現し、その わり算で キットの 1ブロックの 型番
     (1-L/1-M/2-L/2-M/3-L/3-M/4-L/5-L)の 誤り訂正語と データ語を 突き合わせた。
  2. 形式情報(L/M/Q/H × マスク 8)・型番情報(7〜40)の BCH 符号を 規格の 表の 値と 計算の 両方で 確かめ、
     キットの ます目の 2か所ずつが その 値で ある ことを 確かめた。
  3. このマシンに もとから ある 別の 実装(npm 同梱の qrcode-terminal が もつ Kazuhiko Arase 氏の
     QRCode for JavaScript、MIT)で 同じ 文字列・型番・レベル・マスクの ます目を 作り、76 件(型番 1〜40 の 20 種、
     L/M、全マスク、UTF-8 の 文字を ふくむ)が **1ます残らず 一致** した(見つからない 環境では この 項目だけ とばす)。
  - **カメラ / 画像からの 読みとり(デコーダ)での 確認は まだ**。OpenCV・zbar・Chromium の BarcodeDetector は
    この 環境に なく(BarcodeDetector は Linux の Chromium では 使えない)、新しく 入れることも できなかった。
    3. で 別の 実装と ビット単位で 一致して いるので、その 実装の QR が 読める 端末なら 読める はず、という 間接の 確認。
  - キットは バイトモード・L/M だけ(数字・英数字モード、Q/H は ない)。
- `boardMode` は CSS `zoom` を 使う(Chrome 128 以降で 標準化。Chromebook は 対象)。古い Safari では 位置が ずれる 可能性が ある。
- `recorder` の 録音形式は ブラウザ任せ(Chrome は webm/opus、Safari は mp4)。
- `config` の 上書きは 語彙リストだけ。お手本の 文型・海外の子の 文(g6_u2 の OVERSEAS)などは 対象外。
