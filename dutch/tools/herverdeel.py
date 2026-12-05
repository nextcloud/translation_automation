"""Bestaande (nog niet geüploade) correctiebladen samenvoegen en herverdelen over bladen van ongeveer 100 rijen.

    python tools/herverdeel.py <proposals.json> [<proposals.json> …] --naam <bladnaam> --uit <map>

Leest eerst elk bestaand blad terug (sheet.py read), zodat correcties van de vertaler meegaan. Daarna gaan alle rijen
in de opgegeven volgorde op bladen in <uit>/bladNN/, elk met eigen proposals.json + fetched.json, check en .xlsx
(--correctie --geen-open). Weigert als een blad openstaat (lockbestand) of al is goedgekeurd (approved.json).
"""
import json
import pathlib
import subprocess
import sys

TOOLS = pathlib.Path(__file__).parent
PY = sys.executable


def _res(row):
    return row["id"].split(":r:")[1].split(":")[0]


def main(props, naam, uit):
    rows, fetched = [], {}
    for p in props:
        folder = p.parent
        if (folder / "approved.json").exists():
            sys.exit(f"{folder}: al goedgekeurd, niet herverdelen")
        for x in folder.glob("*.xlsx"):
            if any(folder.glob(f".~lock.{x.name}#")) or (folder / f"~${x.name}").exists():
                sys.exit(f"{x}: staat open")
        sheets = [x for x in folder.glob("*.xlsx") if not x.stem.endswith("_goedgekeurd")]
        if len(sheets) == 1:
            subprocess.run([PY, str(TOOLS / "sheet.py"), "read", str(sheets[0]), str(p)], check=True)
        part = json.load(open(p, encoding="utf-8"))
        for r in part:
            if "(" not in r.get("group", ""):
                r["group"] = f'{r.get("group", "")} ({_res(r)})'.strip()
        rows += part
        for x in json.load(open(folder / "fetched.json", encoding="utf-8")):
            fetched[x["id"]] = x
    n = max(1, -(-len(rows) // 100))
    size = -(-len(rows) // n)
    uit.mkdir(parents=True, exist_ok=True)
    for k in range(n):
        part = [dict(r, nr=i) for i, r in enumerate(rows[k * size:(k + 1) * size], 1)]
        d = uit / f"blad{k + 1:02d}"
        d.mkdir(exist_ok=True)
        json.dump(part, open(d / "proposals.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        ids = {r["id"] for r in part}
        json.dump([x for i, x in fetched.items() if i in ids], open(d / "fetched.json", "w", encoding="utf-8", newline="\n"),
                  ensure_ascii=False)
        chk = subprocess.run([PY, str(TOOLS / "check.py"), str(d / "proposals.json")], capture_output=True, text=True)
        subprocess.run([PY, str(TOOLS / "sheet.py"), "write", str(d / "proposals.json"),
                        str(d / f"{naam}_blad{k + 1:02d}.xlsx"), "--correctie", "--geen-open"], check=True, capture_output=True)
        apps = sorted({_res(r) for r in part})
        print(f"blad{k + 1:02d}: {len(part)} rijen | {chk.stdout.strip().splitlines()[-1]} | {', '.join(apps)}")
    print(f"Totaal {len(rows)} rijen op {n} bladen.")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--naam" not in a or "--uit" not in a:
        sys.exit(__doc__)
    skip = {a.index("--naam") + 1, a.index("--uit") + 1}
    props = [pathlib.Path(x) for i, x in enumerate(a) if not x.startswith("--") and i not in skip]
    main(props, a[a.index("--naam") + 1], pathlib.Path(a[a.index("--uit") + 1]))
