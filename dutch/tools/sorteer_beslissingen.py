"""Sorteert de rijen van elk domein in beslissingen.md op beslisdatum (oudste eerst).

    python tools/sorteer_beslissingen.py            sorteert en schrijft beslissingen.md
    python tools/sorteer_beslissingen.py --controle  meldt alleen rijen die uit volgorde staan (exitcode 1)

Sorteersleutel: de eerste datum (dd-mm-jjjj) in de laatste kolom; "aangevuld …" telt niet mee. Gelijke datums
houden hun volgorde (stabiel). Alleen tabellen onder een ###-kop (de domeinen) worden gesorteerd.
"""
import pathlib
import re
import sys

PAD = pathlib.Path(__file__).resolve().parents[1] / "beslissingen.md"
DATUM = re.compile(r"(\d\d)-(\d\d)-(\d{4})")


def sleutel(regel):
    m = DATUM.search(regel.rstrip().rstrip("|").rsplit("|", 1)[-1])
    if not m:
        raise SystemExit(f"Geen datum in de laatste kolom: {regel[:80]}")
    return (m[3], m[2], m[1])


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
        print("ok: alle domeinen op datum" if not fout else f"{fout} rijen uit volgorde")
        return 1 if fout else 0
    if fout:
        PAD.write_text("\n".join(regels), encoding="utf-8", newline="\n")
        print("beslissingen.md gesorteerd")
    else:
        print("ok: alle domeinen op datum")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
