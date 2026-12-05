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

## 読書カード新聞（news.html）
既読の本に関係するニュースを、本を振り返りながら読むための紙面。見た目は日経電子版に寄せている。Hotel Insight（mybiz-news-data/hotel）と同じく、Claudeが記事JSONを作ってコミットし、ページがそれを読む方式。

### 構成
- `news.html` … 紙面本体。記事の追加では触らない
- `news/articles.json` … 最新号。`{generated_at, app, version, note, articles:[...]}`
- `news/archive/<YYYY-MM-DD>.json` と `news/archive/index.json` … 過去の号（あれば紙面上部で号を選べる。1週間分を残す）
- 記事の「読書カードを開く」は `./?id=<カードID>` で、そのカードを直接開く

### 記事1本の形
```
{
 "id": "n001",
 "headline": "見出し（日経の見出しの長さ・語調。全角30字前後）",
 "summary_short": "リード（2文程度）",
 "body": "## 何が起きたか\n…\n\n## 背景\n…\n\n## 仕組みと数字\n…（必要なときだけ）\n\n## 本で読み解く\n…\n\n## 考えどころ\n…",
 "book": {"id": "<カードJSONのid>", "title": "書名", "author": "著者"},
 "recall": [{"section": "第N章 節名", "text": "その節の要点（カードに書いてある内容だけ）"}],
 "reread": ["読み返すとよい章"],
 "category": "M&A・投資 / 大学・教育 / 地域・社会 など",
 "tags": ["..."],
 "datetime": "出来事の日時（ISO 8601、+09:00）",
 "sources": [{"name": "媒体名（記事名）", "url": "https://..."}],
 "quote_photos": [{"img": "https://（画像そのもののURL）", "page": "https://（その画像が載っている公式ページ）", "site": "〇〇 公式サイト", "credit": "権利者名", "caption": "写っているものの説明（1〜2文）", "section": "差し込む見出し名（空なら記事冒頭の大きな写真）", "kind": "引用", "render": false}],
 "media": {"type": "youtube", "id": "（11文字の動画ID）", "url": "", "owner": "公式チャンネル名"},
 "photo_link": {"url": "https://（写真が多い公式ページ）", "site": "〇〇 公式サイト"}
}
```
- 本文の記法：`##` 見出し、`**太字**`、`==マーカー==`、`**用語**：〈語〉説明`、`**補足**：〈題〉説明`（用語・補足は囲みで表示）

### 写真のルール（Hotel Insight と同じ）
- 写真は、記事の当事者（会社・大学・自治体・施設など）の公式サイトやプレスリリース素材にある画像を、出典付きで引用する。quote_photos の最初の1枚が一覧のサムネイルと記事冒頭の大きな写真になる
- 公式YouTubeの動画があれば media に入れてよい（埋め込み表示）
- 新聞社・通信社などの報道写真、無料素材サイトの写真、人物が大きく写った写真（著名人の宣材など）は使わない。完成予想図は render を true にする
- caption は画像を実際に見て、写っているものを書く。画像のURLが表示できるか確かめてから入れる
- 公式の写真が見つからない記事は quote_photos を空にする（一覧では色付きの札になる）。写真の多い公式ページがあれば photo_link に入れる
- 写真探しはWeb検索とページ取得で行い、ブラウザは使わない

### 毎日の作り方（定期タスク）
1. `cards.json` の全カードを読み、既読の本（タグに「読書中」があるものも、読んだ章の範囲だけ対象）を把握する
2. 本ごとに、直近1週間ほどのニュースをWeb検索で探す。本の主題に直接関係するものを優先し、毎日同じ本に偏らないよう、ここ数日の号で扱っていない本を優先する。実務寄りに限らず、本に関係すれば分野は問わない
3. 1号あたり2〜4本。各記事は、事実（何が起きたか・背景・数字）を報道や公式発表から、自分の言葉で書く（原文の転載・長い引用はしない）。「本で読み解く」「この本で振り返る（recall）」はカードJSONに実際に書いてある内容だけを使い、本にない主張を本のものとして書かない
4. 数字・日付・社名・施設名は出典で確認する。ホテルや会社の現在の持ち主・運営会社に触れるときは最新の状況を調べる
5. 新しい `news/articles.json` を置いたら、git add の前に `python3 tools/archive.py news/articles.json` を実行する。直前の号（HEAD の内容）が `news/archive/<その号の日付>.json` に移り、`news/archive/index.json`（`{app, today, dates:[{date,count}]}`）が作り直され、7日分だけ残る（同じ日付の号は上書き。mybiz-news-data の `tools/archive.py` と同じもの）
6. JSONの妥当性を確認してから、`news/articles.json`・`news/archive` を commit / push（作成者は Claude <noreply@anthropic.com>、メッセージは `news: update articles YYYY-MM-DD`）
