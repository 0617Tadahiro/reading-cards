# reading-cards（読書カード公開サイト）

公開URL: https://0617tadahiro.github.io/reading-cards/ （GitHub Pages / main / root）

## 構成
- `index.html` … サイト本体。カード追加では触らない
- `cards.json` … `{"files": [...]}`。表示するカードJSONのファイル名一覧（この順で表示）
- `<id>.json` … カード1冊 = 1ファイル。`{"id","title","author","tags":[],"body","cover"}`
- `covers/<id>.jpg` … 表紙画像（幅600px以下のJPEG）。カードの `"cover": "covers/<id>.jpg"` で紐づける。無ければ書名入りの仮表紙が出る

## カードの追加
1. `<id>.json` を作る（idは半角英数字とハイフン。bodyはMarkdown：`##`章、`###`節、`**太字**`、`==ハイライト==`、各章末に`### この章のまとめ`）
2. 表紙画像があれば `covers/<id>.jpg` に置き、`cover` を設定
3. `cards.json` の `files` 末尾にファイル名を追加
4. JSONの妥当性を確認してから commit / push（コミット作成者は Claude <noreply@anthropic.com>）
5. 1〜2分後に公開URLと `<id>.json` が200で返るか確認

## 読書カード新聞（news/）
既読の本に関係するニュースを、本を振り返りながら読むための自分専用アプリ。公開URLは https://0617tadahiro.github.io/reading-cards/news/ 。**Hotel Insight（mybiz-news-data の `hotel/`）をそのまま真似た作り**で、見た目・動き・データの形・毎朝の作り方を Hotel Insight にそろえる。Claudeが記事JSONを作ってコミットし、ページがそれを読む方式。

### 構成（Hotel Insight の hotel/ と同じ並び）
- `news/index.html` … アプリ本体。hotel/index.html を土台にしたもの。記事の追加では触らない。違いは、ブランド名・データの置き場所・保存などのキー名と、読書カード用の部分（記事の「関連書籍」、記事の下の「この本で振り返る」、本文に差し込む自作の図）だけ。Hotel Insight 側の見た目や動きを変えたら、同じ変更をこちらにも入れる
- `news/figs/<号の日付>-<記事id>-<番号>.svg` … 記事に差し込む自作の図・グラフ（下の「図・グラフのルール」）
- `news/manifest.webmanifest`・`news/sw.js`・`news/icon-192.png`・`news/icon-512.png`・`news/icon-maskable.png` … PWA（ホーム画面に追加して使う）。Hotel Insight と同じ形
- `news/articles.json` … 最新号。`{generated_at, app, version, note, articles:[...]}`
- `news/archive/<YYYY-MM-DD>.json` と `news/archive/index.json` … 過去の号（上部の日付で切り替える。7日分）。同じ日に2号あるときは `2026-12-05-am` のように添え字を付ける（`am` は「朝」と表示）
- `news.html`（ルート）… `news/` へ移動するだけのページ。読書カードの「ニュース」リンクはここを指している
- 記事の「読書カードを開く」は `../?id=<カードID>` で、そのカードを直接開く

### 記事1本の形（Hotel Insight の項目名そのまま＋本の項目）
```
{
 "id": "n001",
 "headline": "日本語の新聞風見出し（35字程度まで）",
 "original_title": "主たる元記事の原題（英語なら英語のまま）",
 "summary_short": "1〜2行の要約",
 "summary_long": "4〜6文の要約（アプリの記事画面には出さないが、データとして残す）",
 "body": "## 何が起きたか\n…\n\n## 背景\n…\n\n## 仕組みと数字\n…\n\n## 本で読み解く\n…\n\n## 考えどころ\n…",
 "structure": "（会社・ホテルの体制の話があるときだけ。Hotel Insight と同じ書き方。なければ \"\"）",
 "source_name": "主要出典の媒体名", "source_url": "主要出典のURL",
 "sources": [{"name": "媒体名（記事名）", "url": "https://..."}],
 "region": "国内|海外", "country": "海外なら主な国・地域（国内は \"\"）",
 "category": "M&A・投資 / 大学・教育 / 地域・社会 など（今はタブを出さないが、配分の管理に使う）",
 "tags": ["一覧に #タグ として先頭だけ出る", "..."],
 "datetime": "出来事・元記事の日時（ISO 8601、+09:00）",
 "image_url": "", "image_credit": "", "image_source_url": "",
 "media": {"type": "youtube|instagram|x|", "id": "YouTubeの動画ID", "url": "", "owner": "公式チャンネル名"},
 "quote_photos": [{"img": "https://（画像そのもののURL）", "page": "https://（その画像が載っている公式ページ）", "site": "〇〇 公式サイト", "credit": "権利者名", "caption": "写っているものの説明", "section": "差し込む見出し名（1枚目は記事冒頭）", "kind": "引用|プレス素材", "render": false}],
 "photo_link": {"url": "https://（写真が多い公式ページ）", "site": "〇〇 公式サイト"},
 "figures": [{"src": "figs/<号の日付>-<記事id>-<番号>.svg", "caption": "図が示していることの説明", "source": "〇〇、△△（「出典：〇〇をもとに作成」と表示される）", "section": "差し込む見出し名"}],
 "book": {"id": "<カードJSONのid>", "title": "書名", "author": "著者"},
 "recall": [{"section": "第N章 節名", "text": "その節の要点（カードに書いてある内容だけ）"}],
 "reread": ["読み返すとよい章"]
}
```
- 本文の記法は Hotel Insight と同じ：`##` 見出し、`**太字**`、`**用語**：〈語〉説明`（段落の直後。続けて並べると1つの枠になる）、`**補足**：〈題〉説明`、体制の枠を置く位置に `**体制**` だけの行。`==マーカー==` は使わない（表示されない）
- image_url・image_credit・image_source_url は Hotel Insight と同じく常に空文字

### 写真のルール（Hotel Insight と同じ）
- 写真は、記事の当事者（会社・大学・自治体・施設など）の公式サイトやプレスリリース素材にある画像を、出典付きで引用する。quote_photos の最初の1枚が一覧のサムネイルと記事冒頭の大きな写真になる
- 公式YouTubeの動画があれば media に入れてよい（埋め込み表示）
- 新聞社・通信社などの報道写真、無料素材サイトの写真、人物が大きく写った写真（著名人の宣材など）は使わない。完成予想図は render を true にする
- caption は画像を実際に見て、写っているものを書く。画像のURLが表示できるか確かめてから入れる
- 公式の写真が見つからない記事は無理に付けず、quote_photos を空にする（Hotel Insight と同じく、一覧にも記事にも写真の代わりの絵は出ない）。主役の施設・会社の公式サイトに写真の多いページがあれば photo_link に入れる（記事に「公式サイトで写真を見る」が出る）
- img は curl -sI で HTTP 200 かつ Content-Type が image/ のものだけ使う。直リンクを拒否するサイト・ボット確認が出るサイトは使わない
- 写真探しはWeb検索とページ取得で行い、ブラウザは使わない

### 図・グラフのルール（読書カード新聞だけの追加）
- 記事の数字や関係をもとに自分で作った図を、本文の該当する見出しの下（その見出しの節の末尾）に差し込める。記事データの `figures` に入れ、なければ `[]`
- 1本の記事に0〜2枚。図があったほうが分かりやすいときだけ作る（例：TOB価格の引き上げの推移、買い手・売り手・ファンドの関係図、交付金や最低賃金などの推移、本の考え方と今回のニュースの対応関係）。文章をなぞるだけの図は作らない
- 数字は記事の出典で確かめたものだけを使い、記事本文と食い違わせない。日付や途中の値が分からないところは線でつながず、図の中に「※途中は省略」などと書く。軸を0から始めない棒グラフは、そのことを図の中に書く
- SVG を手で（Pythonなどで）書き、`news/figs/<号の日付>-<記事id>-<番号>.svg` に置く（例：`news/figs/2026-12-05-n001-1.svg`）。過去号から参照されるので、figs の古いファイルは消さない
- 見た目：横 600 前後の viewBox、背景は白、色は紙面に合わせて紺 #12383d・緑 #1b7a74・金 #b5833a・灰 #9aa0a6 を中心に落ち着いた色、文字は大きめ（本文 20px 以上・見出し 26px 程度。スマホ幅でも読める大きさ）、日本語フォントは "Hiragino Sans","Noto Sans JP",sans-serif。外部の画像やフォントは読み込まない
- 図の上部に短い題、図の下（記事データの caption）に何を示す図かの説明、source に元にした出典名を書く（アプリが「出典：〇〇をもとに作成」と表示する）
- 作ったら Playwright でスマホ幅（390px程度）の表示を画像にして、文字の重なり・はみ出しがないかを目で確かめる
- 一覧のサムネイルには図を使わない（縮小すると文字が読めず、写真だけが並ぶ Hotel Insight の一覧から見た目が大きくずれるため）。写真がない記事は、Hotel Insight と同じくサムネイルなし

### 毎日の作り方（定期タスク）
1. `cards.json` の全カードを読み、既読の本（タグに「読書中」があるものも、読んだ章の範囲だけ対象）を把握する
2. 本の選び方（ローテーション）：`cards.json` の既読の本を順番に回す。`news/articles.json` と `news/archive/` の直近の号で扱った本（各記事の `book.id`）を確かめ、しばらく出ていない本から選ぶ。**1号の中で同じ本は使わない**（1本の記事＝1冊）。M&A系（敵対的買収・買収ファンド）や教育系の本ばかりが続かないようにする
   - まず本の主題そのもののニュース（直近1週間ほど）をWeb検索で探す
   - 見つからなければ、本の考え方で読み解ける身近なニュースでよい。例：『サヨナラ、学校化社会』→入試・偏差値・不登校、『職業としての学問』→研究者の雇用や研究費、『予想どおりに不合理』→値付け・セール・ポイント施策など消費者の行動。分野は問わない
   - どちらの場合も「本で読み解く」は、本がそのニュースを直接論じていないなら、そう書いたうえで本の考え方を当てはめる。本にない主張を本のものとして書かない
   - 「読書中」の本は、カードに書いてある（読んだ）章の範囲だけを使う
3. 1号あたり2〜4本。各記事は Hotel Insight と同じく、元記事の翻訳や段落の言い換えではなく、事実（何が起きたか・背景・数字）を報道や公式発表から、自分の言葉で書く（原文の転載・長い引用はしない）。「本で読み解く」「この本で振り返る（recall）」はカードJSONに実際に書いてある内容だけを使い、本にない主張を本のものとして書かない
4. 数字・日付・社名・施設名は出典で確認する。ホテルや会社の現在の持ち主・運営会社に触れるときは最新の状況を調べる
5. 上の「記事1本の形」の項目をすべてそろえる（source_name・source_url は sources の先頭と同じ）。新しい `news/articles.json` を置いたら、git add の前に `python3 tools/archive.py news/articles.json` を実行する。直前の号（HEAD の内容）が `news/archive/<その号の日付>.json` に移り、`news/archive/index.json`（`{app, today, dates:[{date,count}]}`）が作り直され、7日分だけ残る（同じ日付の号は上書き。mybiz-news-data の `tools/archive.py` と同じもので、並べ順だけ generated_at 基準）
6. JSONの妥当性を確認してから、`news/articles.json`・`news/archive`・`news/figs`（その号で作った図）を commit / push（作成者は Claude <noreply@anthropic.com>、メッセージは `news: update articles YYYY-MM-DD`）
