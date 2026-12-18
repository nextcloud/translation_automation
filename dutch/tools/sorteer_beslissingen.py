"""Sorteert de rijen van elk domein in beslissingen.md alfabetisch op de Engelse term (vertaler, 18 dec 2026).

    python tools/sorteer_beslissingen.py            sorteert en schrijft beslissingen.md
    python tools/sorteer_beslissingen.py --controle  meldt alleen rijen die uit volgorde staan (exitcode 1)

Sorteersleutel: de eerste kolom (Engels), zonder hoofdletters, *, aanhalingstekens en haakjes. Gelijke termen
houden hun volgorde (stabiel). Alleen tabellen onder een ###-kop (de domeinen) worden gesorteerd.
"""
import pathlib
import re
import sys

PAD = pathlib.Path(__file__).resolve().parents[1] / "beslissingen.md"


def sleutel(regel):
    term = regel.split("|")[1]
    return re.sub(r"[*\"'“”‘’()…]", "", term).strip().casefold()


def rijblokken(regels):
    """Geeft (start, eind) van elk blok tabelrijen onder een ###-kop (zonder kop- en scheidingsregel)."""
    domein, i = False, 0
    while i < len(regels):
        r = regels[i]
        if r.startswith("### "):
            domein = True
        elif r.startswith("## "):
            domein = False
        if domein and r.startswith("|---"):
            j = i + 1
            while j < len(regels) and regels[j].startswith("| "):
                j += 1
            yield i + 1, j
            i = j
            continue
        i += 1


def main(args):
    regels = PAD.read_text(encoding="utf-8").split("\n")
    fout = 0
    for a, b in rijblokken(regels):
        blok = regels[a:b]
        gesorteerd = sorted(blok, key=sleutel)
        if blok != gesorteerd:
            kop = next(r for r in reversed(regels[:a]) if r.startswith("### "))
            n = sum(x != y for x, y in zip(blok, gesorteerd))
            print(f"{kop[4:]}: {n} rijen uit volgorde")
            fout += n
            regels[a:b] = gesorteerd
    if "--controle" in args:
        print("ok: alle domeinen alfabetisch" if not fout else f"{fout} rijen uit volgorde")
        return 1 if fout else 0
    if fout:
        PAD.write_text("\n".join(regels), encoding="utf-8", newline="\n")
        print("beslissingen.md gesorteerd")
    else:
        print("ok: alle domeinen alfabetisch")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
