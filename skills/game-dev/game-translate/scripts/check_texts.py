"""Compare a translated text file with the original.

    python check_texts.py en.json ar.json [--font Font.ttf] [--longer 1.6]
Both files: {"id": "text"}; nested groups are fine. Exit 1 when something is broken, 2 when a file can't be read.
"""
import argparse, json, re, sys, unicodedata
from collections import Counter

SLOT = re.compile(r"\{[^{}]*\}|%(?:\d+\$)?[-+0 #]*\d*(?:\.\d+)?[sdifuxX]|</?[A-Za-z][^<>]*>|\\n|\n")


def flat(d, pre=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict): out.update(flat(v, f"{pre}{k}."))
        elif isinstance(v, str): out[pre + k] = v
        else: sys.exit(f"ERROR: {pre}{k} is not text")
    return out


def load(p):
    try:
        with open(p, encoding="utf-8-sig") as f: d = json.load(f)
        if not isinstance(d, dict): raise ValueError("not a list of ids")
        return flat(d)
    except (OSError, ValueError) as e:
        print(f"ERROR: {p}: {e}"); sys.exit(2)


def main():
    a = argparse.ArgumentParser(); a.add_argument("source"); a.add_argument("target")
    a.add_argument("--font"); a.add_argument("--longer", type=float, default=1.6)
    a = a.parse_args(); s, t = load(a.source), load(a.target); bad, look = [], []
    bad += [f"missing: {k}" for k in s if k not in t] + [f"not in the original: {k}" for k in t if k not in s]
    for k in s.keys() & t.keys():
        x, y = s[k], t[k]
        if x.strip() and not y.strip(): bad.append(f"empty: {k}"); continue
        p, q = Counter(SLOT.findall(x)), Counter(SLOT.findall(y))
        if p != q: bad.append(f"placeholder or tag: {k}: lost {list((p - q).elements())}, new {list((q - p).elements())}")
        if x == y and re.search(r"[^\W\d_]{3}", SLOT.sub("", x)): look.append(f"same as the original: {k}")
        if len(x) >= 8 and len(y) > a.longer * len(x): look.append(f"long ({len(y)} against {len(x)} letters): {k}")
    if a.font:
        try:
            from fontTools.ttLib import TTFont
            have = TTFont(a.font, fontNumber=0).getBestCmap() or {}
        except ImportError: print("ERROR: --font needs: pip install fonttools"); sys.exit(2)
        except Exception as e: print(f"ERROR: {a.font}: {e}"); sys.exit(2)
        need = {c for v in t.values() for c in SLOT.sub("", v) if unicodedata.category(c)[0] not in "CZ"}
        gone = sorted(c for c in need if ord(c) not in have)
        if gone: bad.append("letters not in the font: " + " ".join(f"{c} (U+{ord(c):04X})" for c in gone[:40]))
    for l in sorted(bad): print("FAIL ", l)
    for l in sorted(look): print("LOOK ", l)
    print(f"{len(s)} texts, {len(bad)} broken, {len(look)} to look at"); return 1 if bad else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.exit(main())
