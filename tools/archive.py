#!/usr/bin/env python3
"""読書カード新聞の過去の号を news/archive/ に残す（消さずに全部残す。2026-12-24から）。
mybiz-news-data の tools/archive.py と同じもの（並べ順だけ generated_at 基準に変更）。

使い方（新しい articles.json を置いたあと、git add の前に実行する）:
    python3 tools/archive.py news/articles.json

直前の版（HEAD の内容）を news/archive/<その日の日付>.json として保存し、
archive/index.json を作り直す。KEEP に数を入れると、その数の号だけ残して古いものを消す。
"""
import json, os, subprocess, sys

KEEP = None   # None = 消さない
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main(path):
    adir = os.path.join(REPO, os.path.dirname(path), "archive")
    os.makedirs(adir, exist_ok=True)
    new = json.load(open(os.path.join(REPO, path), encoding="utf-8"))
    today = new["generated_at"][:10]

    prev_raw = subprocess.run(["git", "show", f"HEAD:{path}"], cwd=REPO,
                              capture_output=True, text=True).stdout
    try:
        prev = json.loads(prev_raw)
    except Exception:
        prev = None
    if prev and prev.get("articles"):
        day = prev["generated_at"][:10]
        if day != today:
            with open(os.path.join(adir, day + ".json"), "w", encoding="utf-8") as f:
                json.dump(prev, f, ensure_ascii=False, separators=(",", ":"))
            print(f"archived {day} ({len(prev['articles'])}件)")

    # 新しい号から順に並べる（同じ日に2号ある「2026-12-05-am」のような名前もあるので、
    # ファイル名ではなく各号の generated_at で並べる）
    docs = {}
    for f in os.listdir(adir):
        if f.endswith(".json") and f != "index.json":
            docs[f[:-5]] = json.load(open(os.path.join(adir, f), encoding="utf-8"))
    days = sorted(docs, key=lambda k: (docs[k].get("generated_at", ""), k), reverse=True)
    for old in (days[KEEP:] if KEEP else []):
        os.remove(os.path.join(adir, old + ".json"))
        print(f"removed {old}")
    days = days[:KEEP]

    idx = [{"date": day, "count": len(docs[day].get("articles", []))} for day in days]
    with open(os.path.join(adir, "index.json"), "w", encoding="utf-8") as f:
        json.dump({"app": new.get("app", ""), "today": today, "dates": idx},
                  f, ensure_ascii=False, indent=1)
    print(f"{path}: 過去{len(idx)}版 {idx[-1]['date'] if idx else ''}〜{idx[0]['date'] if idx else ''}")

if __name__ == "__main__":
    main(sys.argv[1])
