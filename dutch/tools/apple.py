"""Zoekt in Apple's localization glossaries (Nederlands) voor macOS en iOS.

Eerste keer: zet de uitgepakte .lg-bestanden in sources/apple/ios/ en sources/apple/macos/ om naar
sources/apple/apple.tsv (platform, Engels, Nederlands, bestand). Daarna:

    python tools/apple.py "Login Items"           # Engelse tekst bevat de woorden (hoofdletterongevoelig)
    python tools/apple.py --exact "Settings"      # Engelse tekst is precies dit
    python tools/apple.py --nl "inlogonderdelen"  # zoek op de Nederlandse kant
    python tools/apple.py --ios ...  / --macos ...  # alleen één platform

Bron: Apple Localization Glossaries (developer.apple.com), door de vertaler gedownload op 7 dec 2026.
iOS-lijst van mei 2025; macOS-lijst van januari 2020 (Catalina: nieuwere namen zoals Systeeminstellingen ontbreken).
"""
import collections
import pathlib
import sys
import xml.etree.ElementTree as ET

DIR = pathlib.Path(__file__).resolve().parent.parent / "sources" / "apple"
TSV = DIR / "apple.tsv"


def build():
    rows = set()
    for platform in ("ios", "macos"):
        for lg in sorted((DIR / platform).rglob("*.lg")):
            try:
                root = ET.parse(lg).getroot()
            except ET.ParseError:
                continue
            for ts in root.iter("TranslationSet"):
                b, t = ts.find("base"), ts.find("tran")
                if b is None or t is None or not (b.text or "").strip() or not (t.text or "").strip():
                    continue
                en = " ".join(b.text.split())
                nl = " ".join(t.text.split())
                if len(en) > 300:
                    continue
                rows.add((platform, en, nl, lg.stem))
    with open(TSV, "w", encoding="utf-8", newline="\n") as f:
        for r in sorted(rows):
            f.write("\t".join(r) + "\n")
    print(f"{len(rows)} regels naar {TSV}")


def search(term, exact=False, nl=False, platform=None):
    if not TSV.exists():
        build()
    term_l = term.lower()
    hits = collections.Counter()
    for line in open(TSV, encoding="utf-8"):
        p, en, tr, src = line.rstrip("\n").split("\t")
        if platform and p != platform:
            continue
        hay = tr if nl else en
        ok = hay.lower() == term_l if exact else term_l in hay.lower()
        if ok:
            hits[(p, en, tr)] += 1
    for (p, en, tr), n in sorted(hits.items(), key=lambda kv: (-kv[1], len(kv[0][1])))[:25]:
        print(f"[{p}] {en}\n   NL: {tr}" + (f"   ({n}×)" if n > 1 else ""))
    print(f"({len(hits)} treffers)")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["build"]:
        build()
    elif args:
        plat = "ios" if "--ios" in args else "macos" if "--macos" in args else None
        words = [a for a in args if not a.startswith("--")]
        search(" ".join(words), exact="--exact" in args, nl="--nl" in args, platform=plat)
    else:
        sys.exit(__doc__)
