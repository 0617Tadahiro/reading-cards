#!/usr/bin/env python3
"""号を作る前の下ごしらえ。担当に渡す小さなファイルを作業フォルダに作る。

使い方: python3 tools/news_prep.py <作業フォルダ>
作るもの:
  <作業フォルダ>/hooks/<カードid>.txt … その本で過去の号（最新号・archive の7号・stock）に使った細部の一覧
      1行 = 号の日付 | book_hook.section | book_hook.detail | 見出し
  <作業フォルダ>/used_urls.txt … 過去の号と在庫の sources の URL（1行1件）
  <作業フォルダ>/funds.txt … 投資ファンドの買収・売却・出資の新着と報道の見出し（tools/fund_feeds.py。1分ほどかかる）
  <作業フォルダ>/prev_stories.txt … 続報の飛び先にできる記事（tools/story.py）。1行 = 号/id | 見出し | 要約
"""
import json, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story, fund_feeds

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def issues():
    yield json.load(open(os.path.join(ROOT, "news/articles.json"), encoding="utf-8"))
    for p in sorted(glob.glob(os.path.join(ROOT, "news/archive/*.json"))):
        if not p.endswith("index.json"):
            yield json.load(open(p, encoding="utf-8"))
    for p in sorted(glob.glob(os.path.join(ROOT, "news/stock/*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        d["generated_at"] = "stock:" + os.path.basename(p)[:-5]
        yield d


def main():
    work = sys.argv[1]
    os.makedirs(os.path.join(work, "hooks"), exist_ok=True)
    hooks, urls = {}, set()
    for d in issues():
        date = str(d.get("generated_at", ""))[:16]
        for a in d["articles"]:
            h = a.get("book_hook") or {}
            hooks.setdefault(a["book"]["id"], []).append(
                f"{date} | {h.get('section','')} | {h.get('detail','')} | {a['headline']}")
            for s in a.get("sources", []):
                urls.add(s["url"])
    for b, lines in hooks.items():
        open(os.path.join(work, "hooks", b + ".txt"), "w", encoding="utf-8").write("\n".join(sorted(lines, reverse=True)) + "\n")
    open(os.path.join(work, "used_urls.txt"), "w").write("\n".join(sorted(urls)) + "\n")
    print(f"hooks: {len(hooks)} 冊 / used_urls: {len(urls)} 件 → {work}")

    story.write_list("news", work)
    try:
        fund_feeds.run(work, 7)
    except Exception as e:   # 取れなくても号づくりは続ける
        print("  funds.txt を作れなかった:", e)


if __name__ == "__main__":
    main()
