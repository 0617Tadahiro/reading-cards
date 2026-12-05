#!/usr/bin/env python3
"""読書カード新聞の記事の分量を数えて、CLAUDE.md の基準に合うかを確かめる。

使い方: python3 tools/news_length.py [news/articles.json]
文字数 = 見出し行と ** を除いた、空白以外の文字数。
ニュース部分 = 「## 本で読み解く」より前の全部（用語・補足の箱を含む）。
基準: 通常 = ニュース2000字以上・本で読み解く300〜600字
      豆知識 = ニュース1000字以上・本で読み解く200〜400字、1号に3〜5本
問題があれば終了コード1。
"""
import json, re, sys

RULES = {"通常": (2000, 300, 600), "豆知識": (1000, 200, 400)}
ALLOWED_H = ["何が起きたか", "背景", "仕組みと数字", "本で読み解く"]


def count(t):
    t = re.sub(r"^\s*#+\s.*$", "", t, flags=re.M).replace("**", "")
    return len(re.sub(r"\s", "", t))


def split(body):
    i = body.find("## 本で読み解く")
    if i < 0:
        return body, ""
    return body[:i], body[i:]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "news/articles.json"
    arts = json.load(open(path, encoding="utf-8"))["articles"]
    bad = []
    n_trivia = 0
    print(f"{'id':5} {'種類':4} {'ニュース':>6} {'本で読み解く':>6}  見出し")
    for a in arts:
        t = a.get("article_type")
        news, book = split(a["body"])
        cn, cb = count(news), count(book)
        heads = re.findall(r"^## (.+)$", a["body"], flags=re.M)
        flag = []
        if t not in RULES:
            flag.append("article_type が 通常/豆知識 でない")
        else:
            mn, bl, bh = RULES[t]
            if cn < mn:
                flag.append(f"ニュース部分 {cn} < {mn}")
            if not (bl <= cb <= bh):
                flag.append(f"本で読み解く {cb} が {bl}〜{bh} の外")
        if t == "豆知識":
            n_trivia += 1
        extra = [h for h in heads if h not in ALLOWED_H]
        if extra:
            flag.append("想定外の見出し " + "/".join(extra))
        order = [h for h in heads if h in ALLOWED_H]
        if order != [h for h in ALLOWED_H if h in order] or "本で読み解く" not in order or order[:2] != ALLOWED_H[:2]:
            flag.append("見出しの順番・欠け " + "/".join(heads))
        print(f"{a['id']:5} {t or '?':4} {cn:>6} {cb:>6}  {a['headline'][:28]}" + ("  ← " + "；".join(flag) if flag else ""))
        bad += flag
    print(f"豆知識 {n_trivia} 本（1号3〜5本まで）")
    if n_trivia > 5:
        bad.append("豆知識が5本を超えている")
        print("← 豆知識が5本を超えている")
    if len(arts) >= 20 and n_trivia < 3:
        print("（参考）豆知識は3本未満")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
