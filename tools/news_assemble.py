#!/usr/bin/env python3
"""担当が書いた記事をまとめて1号にし、機械チェックする。

使い方: python3 tools/news_assemble.py <作業フォルダ> <号の日付 YYYY-MM-DD> [A B C ...]
  <作業フォルダ>/<記号>.json（{"articles":[...]}）を読む。記号を省くと、作業フォルダの大文字1字の .json を全部
  （在庫から入れる記事は S.json などにして渡す）。
  担当ごとに1本ずつ交互に並べ、通常→豆知識の順にして id を n001… に振り直す。
  source_name / source_url は sources の先頭に合わせる。
  図は figures の src（作業フォルダからの相対パス、または stock/figs/…）を figs/<号の日付>-<id>-<番号>.svg に付け替える。
出力: <作業フォルダ>/issue.json（そのまま news/articles.json に置ける形）と figmap.json（[元のパス, 置き先]）
English 版（en）も tools/en_check.py で調べる（news/en_style.md）。
問題があれば PROB 行を出して終了コード1（issue.json は書く）。
"""
import json, glob, os, re, subprocess, sys, datetime, shutil
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import en_check, story

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = ROOT + "/"
KEYS = ["id", "headline", "original_title", "summary_short", "summary_long", "article_type", "body", "structure",
        "source_name", "source_url", "sources", "region", "country", "category", "tags", "datetime", "image_url",
        "image_credit", "image_source_url", "media", "quote_photos", "photo_link", "note_logos", "figures", "book",
        "book_hook", "recall", "reread", "story"]


def past_urls():
    used = set()
    paths = [R + "news/articles.json"] + [p for p in glob.glob(R + "news/archive/*.json") if not p.endswith("index.json")]
    for p in paths:
        for a in json.load(open(p, encoding="utf-8"))["articles"]:
            for s in a.get("sources", []):
                used.add(s["url"])
    return used


def main():
    work, date = sys.argv[1].rstrip("/") + "/", sys.argv[2]
    order = sys.argv[3:] or sorted(os.path.basename(p)[:-5] for p in glob.glob(work + "*.json")
                                   if re.fullmatch(r"[A-Z]", os.path.basename(p)[:-5]))
    groups = [json.load(open(work + k + ".json", encoding="utf-8"))["articles"] for k in order if os.path.exists(work + k + ".json")]
    rr = []
    for i in range(max(map(len, groups)) if groups else 0):
        for g in groups:
            if i < len(g):
                rr.append(g[i])
    arts = [a for a in rr if a.get("article_type") == "通常"] + [a for a in rr if a.get("article_type") == "豆知識"]
    cards = {json.load(open(R + f, encoding="utf-8"))["id"] for f in json.load(open(R + "cards.json"))["files"]}
    used = past_urls()
    tg = story.targets("news")
    led = json.load(open(R + "news/logos/sources.json", encoding="utf-8"))["logos"]
    lfiles = {l["file"] for l in led}
    figmap, probs, hooks, books, srcs, out = [], [], set(), {}, set(), []
    for n, a in enumerate(arts, 1):
        tid = a.get("id")
        miss = [k for k in KEYS if k not in a]
        if miss:
            probs.append((tid, "項目が足りない", miss))
        src = a
        a = {k: a.get(k) for k in KEYS}
        if src.get("en"):
            a["en"] = src["en"]
        if src.get("prev"):
            a["prev"] = src["prev"]
        for x in story.check("news", a, tg):
            probs.append((tid, x))
        story.resolve("news", a, tg)
        for x in en_check.check_en(a):
            probs.append((tid, "English 版: " + x))
        a["id"] = f"n{n:03d}"
        a["source_name"], a["source_url"] = a["sources"][0]["name"], a["sources"][0]["url"]
        dump = json.dumps(a, ensure_ascii=False)
        if "考えどころ" in dump:
            probs.append((tid, "「考えどころ」がある"))
        if "ブランドレジデンス" in dump:
            probs.append((tid, "「ブランドレジデンス」→「ブランデッド・レジデンス」"))
        if a["book"]["id"] not in cards:
            probs.append((tid, "book.id がカードにない"))
        h = a["book_hook"] or {}
        if not h.get("section") or not h.get("detail"):
            probs.append((tid, "book_hook が空"))
        key = (a["book"]["id"], h.get("section"), h.get("detail"))
        if key in hooks:
            probs.append((tid, "book_hook が号の中で重複"))
        hooks.add(key)
        books[a["book"]["id"]] = books.get(a["book"]["id"], 0) + 1
        if a["source_url"] in srcs:
            probs.append((tid, "主要出典が号の中で重複"))
        srcs.add(a["source_url"])
        for s in a["sources"]:
            if s["url"] in used:
                probs.append((tid, "過去号で使ったURL", s["url"]))
        if "==" in a["body"]:
            probs.append((tid, "== が残っている"))
        if a["image_url"] or a["image_credit"] or a["image_source_url"]:
            probs.append((tid, "image_* が空でない"))
        if a["note_logos"]:
            probs.append((tid, "note_logos は [] にする（ロゴはやめた）"))
        if len(a["figures"] or []) > 2:
            probs.append((tid, "図は2枚まで"))
        if not a["figures"] and not any(q.get("section") for q in (a["quote_photos"] or [])[1:]):
            probs.append((tid, "文中に画像がない（tools/fig_make.py で図を1枚作るか、2枚目の写真を section つきで入れる）"))
        for q in (a["quote_photos"] or []):
            if not q.get("caption_en"):
                probs.append((tid, "写真に caption_en がない", q["caption"]))
        for nl in a["note_logos"] or []:
            if "〈" + nl["note"] + "〉" not in a["body"] or nl["file"] not in lfiles:
                probs.append((tid, "note_logos が本文の題・台帳と合わない", nl))
        for q in a["quote_photos"] or []:
            r = subprocess.run(["curl", "-sL", "-m", "40", "-e", "https://0617tadahiro.github.io/", "-o", "/dev/null", "-w", "%{http_code} %{content_type}", q["img"]],
                               capture_output=True, text=True).stdout
            if not (r.startswith("200") and "image/" in r):
                probs.append((tid, "写真が 200/image でない", q["img"], r))
        for k, fg in enumerate(a["figures"] or [], 1):
            src = fg["src"]
            p = (R + "news/" + src) if src.startswith("stock/") else work + src
            if not os.path.exists(p):
                probs.append((tid, "図のファイルがない", src))
                continue
            new = f"figs/{date}-{a['id']}-{k}.svg"
            figmap.append((p, R + "news/" + new))
            fg["src"] = new
            pe = work + (fg.get("src_en") or "-")
            if not os.path.exists(pe) or not fg.get("caption_en"):
                probs.append((tid, "英語の図（src_en）か caption_en がない", fg.get("src_en")))
            else:
                figmap.append((pe, R + "news/" + new[:-4] + "-en.svg"))
                fg["src_en"] = new[:-4] + "-en.svg"
            for lg in fg.get("logos") or []:
                if lg["name"] not in {l["company"] for l in led} and not any(lg["name"] in l["company"] for l in led):
                    probs.append((tid, "図のロゴが台帳にない", lg["name"]))
        if a["category"] == "M&A・投資":
            for need in ["〈なぜ", "## 仕組みと数字", "お金の流れをまとめると"]:
                if need not in a["body"]:
                    probs.append((tid, "投資の記事に足りない", need))
        for m in re.finditer(r"のようなもの|に近い", a["body"]):
            probs.append((tid, "たとえ？（本文で文字どおりの意味なら可）", a["body"][max(0, m.start() - 30):m.end() + 5].replace("\n", " ")))
        out.append(a)
    for b, c in books.items():
        if c > 6:
            probs.append((b, "1冊が6本を超えている（目安は5本まで）"))
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec="seconds")
    base = json.load(open(R + "news/articles.json", encoding="utf-8"))
    issue = {"generated_at": now, "app": base["app"], "version": base["version"], "note": base["note"], "articles": out}
    json.dump(issue, open(work + "issue.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(figmap, open(work + "figmap.json", "w"))
    for src, dst in figmap:
        try:
            ET.parse(src)
        except Exception as e:
            print("PROB 図が読めない", src, e); probs.append(("fig", src)); continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
    ew = [en_check.stats(a) for a in out if a.get("en")]
    print("articles", len(out), "books", books, "figs", len(figmap))
    print("顛末", {k: sum(1 for a in out if a.get("story") == k) for k in story.KINDS})
    print("English 版 %d本・合計%d語" % (len(ew), sum(x[0] for x in ew)))
    for p in probs:
        print("PROB", p)
    sys.exit(1 if [p for p in probs if not str(p[1]).startswith("たとえ")] else 0)


if __name__ == "__main__":
    main()
