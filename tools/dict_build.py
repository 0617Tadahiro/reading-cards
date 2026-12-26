#!/usr/bin/env python3
"""英語版の単語タップで引く辞書（news/dict/）を作る。Hotel Insight（hotel/dict/）にも同じものを置く。

使い方: python3 tools/dict_build.py <EJDict のフォルダ> [出力先 …]   （出力先を省くと news/dict）
  EJDict は https://github.com/kujirahand/EJDict （パブリックドメイン CC0 の英和辞書）を git clone したもの。
  tools/dict_terms.txt（手書きの「ニュースでよく出る意味」）を直したときも、これを実行し直す。
出力:
  a.json〜z.json … {"単語": ["発音", ["意味", …], "元の形"（went → go のようなとき）]}
  phrases.json   … {"t": {"単語": "ニュースでの意味"}, "p": {"語幹をそろえた熟語": ["熟語", "意味", 1=手書き]}}
"""
import collections, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IRR = {}   # took → take など（辞書の「〇〇の過去」から作る）


def stem(w):
    """アプリの stem() と同じ規則。熟語の語形の違い（offers / offered）をそろえるためだけに使う。"""
    w = re.sub(r"['’]s?$", "", w.lower())
    w = IRR.get(w, w)
    if len(w) > 4 and re.search(r"(ies|ied)$", w): return w[:-3] + "y"
    if len(w) > 5 and w.endswith("ing"): w = w[:-3]
    elif len(w) > 4 and w.endswith("ed"): w = w[:-2]
    elif len(w) > 4 and re.search(r"(ss|sh|ch|x)es$", w): w = w[:-2]
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"): w = w[:-1]
    if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeiouls": w = w[:-1]
    if len(w) > 3 and w.endswith("e"): w = w[:-1]
    return w


def clean(s):
    s = re.sub(r"《[^》]*》|【[^】]*】", "", s)
    s = re.sub(r"\((?=[^()]*…)[^()]*\)", "", s)          # (…に) のような形の説明
    s = re.sub(r"[〈〉『』]", "", s).replace("~", "〜")
    s = re.sub(r"\s+", " ", s).replace(",", "、").replace(";", "；").strip(" 、；")
    s = re.sub(r"^…(を|に|の|と|から|で|が|は)?(?=.)", lambda m: "〜" + (m.group(1) or ""), s)
    s = re.sub(r"^\([^()]{10,}\)(?=.)", "", s)                  # 頭の長い説明は小窓では省く
    return re.sub(r"；\s*", "；", s).strip()


def main():
    src = sys.argv[1]
    outs = sys.argv[2:] or [os.path.join(ROOT, "news", "dict")]
    raw = collections.OrderedDict()
    for f in sorted(glob.glob(os.path.join(src, "src", "?.txt"))):
        for l in open(f, encoding="utf-8"):
            if "\t" not in l: continue
            k, v = l.rstrip("\n").split("\t", 1)
            for w in k.split(","):
                w = w.strip()
                if w: raw.setdefault(w, []).append(v)
    words, phr = {}, {}
    ref = re.compile(r"([A-Za-z]{2,})(?:\([^)]*\))?の(?:過去|複数|比較級|最上級|現在分詞|三人称|3人称)")
    ents = {}
    for w, vs in raw.items():
        ipa, imp, oth, base = "", [], [], ""
        for v in vs:
            for s in v.split(" / "):
                m = re.search(r"【([^】]*)】", s)
                if m and not ipa: ipa = m.group(1).split("|")[0].strip()
                m = ref.search(s)
                if m:
                    base = base or m.group(1).lower(); continue
                c = clean(s)
                if not c or c in imp or c in oth: continue
                (imp if "『" in re.sub(r"《[^》]*》", "", s) else oth).append(c)
        ents[w] = (ipa, [y for y in (x if len(x) <= 46 else re.split(r"[；(]", x)[0][:46] for x in imp + oth) if y][:6], base)
    for w, (ipa, sen, base) in ents.items():
        k = w.lower()
        if " " in w: continue
        if not sen and not base: continue
        if k in words and w != k: continue                # 小文字の見出し語を優先（March より march の順はそのまま両方載せる）
        words[k] = [ipa, sen] + ([base] if base and base != k else [])
        if base and base != k and not sen: IRR[k] = base
    for a, b in (("took", "take"), ("went", "go"), ("left", "leave"), ("made", "make"), ("paid", "pay"), ("sold", "sell"), ("ran", "run"), ("cut", "cut"), ("led", "lead"), ("laid", "lay"), ("held", "hold"), ("put", "put"), ("set", "set"),
                 ("taken", "take"), ("bought", "buy"), ("brought", "bring"), ("gave", "give"), ("given", "give"), ("came", "come"), ("gone", "go"),
                 ("got", "get"), ("found", "find"), ("written", "write"), ("wrote", "write"), ("drew", "draw"), ("drawn", "draw"), ("fell", "fall"),
                 ("fallen", "fall"), ("grew", "grow"), ("broke", "break"), ("broken", "break"), ("drove", "drive"), ("driven", "drive"),
                 ("kept", "keep"), ("stood", "stand"), ("spun", "spin"), ("wound", "wind"), ("spoke", "speak"), ("caught", "catch"), ("kicked", "kick"),
                 ("going", "go"), ("thrown", "throw"), ("threw", "throw"), ("goes", "go"), ("done", "do"), ("ran", "run")): IRR[a] = b
    for w, (ipa, sen, base) in ents.items():
        if " " in w and w == w.lower() and sen and len(w.split()) <= 4 and re.fullmatch(r"[a-z' -]+", w):
            phr[" ".join(stem(x) for x in w.split())] = [w, "；".join(sen[:2])]
    terms, sep = {}, {}
    for l in open(os.path.join(ROOT, "tools", "dict_terms.txt"), encoding="utf-8"):
        if l.startswith("#") or "\t" not in l: continue
        k, v = l.rstrip("\n").split("\t")
        if " ~ " in k:                                     # 間に言葉が入る熟語（sort it out）
            key = " ".join(stem(x) for x in k.split() if x != "~")
            sep[key] = 1
            phr[key] = [k.replace("~", "〜"), v, 1]
        elif " " in k: phr[" ".join(stem(x) for x in k.split())] = [k, v, 1]
        else: terms[k.lower()] = v
    by = collections.defaultdict(dict)
    for k, v in words.items():
        if re.match(r"[a-z]", k): by[k[0]][k] = v
    for o in outs:
        os.makedirs(o, exist_ok=True)
        for c, d in by.items():
            json.dump(d, open(os.path.join(o, c + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        json.dump({"t": terms, "p": phr, "s": sep, "i": IRR}, open(os.path.join(o, "phrases.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("単語 %d・熟語 %d・手書き %d・不規則 %d" % (len(words), len(phr), len(terms), len(IRR)))


if __name__ == "__main__":
    main()
