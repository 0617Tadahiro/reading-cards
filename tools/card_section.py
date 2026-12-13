#!/usr/bin/env python3
"""カード本体から1つの節だけを切り出して表示する（カードを丸ごと読まないため）。

使い方: python3 tools/card_section.py <カードid> <節の見出しの一部>
見出し（## か ###）に指定の文字を含む最初の節を、次の同じ階層以上の見出しの手前まで表示する。
見つからないときは、候補の見出しを表示する。
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    cid, key = sys.argv[1], sys.argv[2]
    body = json.load(open(os.path.join(ROOT, cid + ".json"), encoding="utf-8"))["body"].split("\n")
    for i, l in enumerate(body):
        if l.startswith("#") and key in l:
            level = len(l) - len(l.lstrip("#"))
            out = [l]
            for m in body[i + 1:]:
                if m.startswith("#") and len(m) - len(m.lstrip("#")) <= level:
                    break
                out.append(m)
            text = "\n".join(out)
            print(text)
            print(f"\n（{len(text)}字）", file=sys.stderr)
            return
    print("見つからない。見出しの候補:")
    for l in body:
        if l.startswith("#") and any(ch in l for ch in key):
            print(" ", l)


if __name__ == "__main__":
    main()
