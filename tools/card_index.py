#!/usr/bin/env python3
"""カードの索引を作る（読書カード新聞の担当がカード本体を丸ごと読まずに済むように）。

使い方: python3 tools/card_index.py
cards.json の全カードについて news/card_index/<id>.md を作り直す。
中身は、章・節の見出し、補足の題（〈〉の中）、Q&Aの質問文だけ（機械的に抜き出す）。
カードを足したり直したりしたら実行し直す。
"""
import json, re, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "news", "card_index")
GENERIC = re.compile(r"^(考えどころ|数字の例|実際に計算すると|先取りすると|最新データ|本書の記述の確認|計算の中身|用語の確認)$")
PREFIX = re.compile(r"^(考えどころ|数字の例|最新データ|本書の記述の確認|実際に計算すると)[：:]")


def clean(s):
    return re.sub(r"\*\*|==", "", s).strip()


def main():
    os.makedirs(OUT, exist_ok=True)
    files = json.load(open(os.path.join(ROOT, "cards.json"), encoding="utf-8"))["files"]
    for f in files:
        c = json.load(open(os.path.join(ROOT, f), encoding="utf-8"))
        tags = "・".join(c.get("tags", []))
        L = [f"# {c['title']}（{c['author']}） id={c['id']}", f"タグ: {tags}",
             "（索引は見出し・補足の題・Q&Aの質問だけ。記事に使う節はカード本体から切り出して確かめる）"]
        for l in c["body"].split("\n"):
            if l.startswith("## ") or l.startswith("### "):
                if "この章のまとめ" in l:
                    continue
                L.append(("\n" if l.startswith("## ") else "") + clean(l))
                continue
            m = re.match(r"^\*\*補足\*\*：〈([^〉]+)〉", l)
            if m and not GENERIC.match(m.group(1)):
                L.append("  補足〈" + PREFIX.sub("", m.group(1)) + "〉")
                continue
            m = re.match(r"^\*\*Q[\.．]?\s*([^*]+)\*\*", l)
            if m:
                L.append("  Q " + clean(m.group(1))[:70])
        open(os.path.join(OUT, c["id"] + ".md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"{len(files)} 冊の索引を {OUT} に作った")


if __name__ == "__main__":
    main()
