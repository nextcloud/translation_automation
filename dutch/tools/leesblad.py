"""Correctieblad maken uit een leesronde: keuzes.py (V = {nr: (voorstel of [[oud, nieuw]], groep, toelichting)}) in de
rondemap → drafts → proposals → check → blad(en) van max. 100 rijen (zonder openen).

    python tools/leesblad.py <rondemap> [<rondemap> …] --naam <bladnaam> [--uit <map>] [--zonder <proposals.json> …]

--zonder laat rijen weg die al apart zijn geüpload (op id; de optie mag vaker voorkomen).

Meerdere rondemappen (bv. kleine apps) komen samen op één reeks bladen; de groep krijgt de resource erbij.
Alleen lokaal; uploaden gaat zoals altijd met upload.py na goedkeuring per blad.
"""
import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys

TOOLS = pathlib.Path(__file__).parent
PY = sys.executable
sys.path.insert(0, str(TOOLS))
from dagelijks import EIGEN, REGEL  # noqa: E402
RECENT_VANAF = "2026-11-30"  # werk van anderen vanaf deze datum geldt als recent (CLAUDE.md regel 2)


def _keuzes(folder):
    spec = importlib.util.spec_from_file_location("keuzes", folder / "keuzes.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.V


def main(folders, naam, uit, zonder=()):
    weg = {r["id"] for z in zonder for r in json.load(open(z, encoding="utf-8"))}
    rows_all, fetched_all = [], []
    for folder in folders:
        V = _keuzes(folder)
        if not V:
            continue
        fetched = json.load(open(folder / "fetched.json", encoding="utf-8"))
        ids = [fetched[n - 1]["id"] for n in sorted(V)]
        json.dump(ids, open(folder / "ids.json", "w", encoding="utf-8"))
        (folder / "drafts.json").unlink(missing_ok=True)
        subprocess.run([PY, str(TOOLS / "make_proposals.py"), "template", str(folder), "--ids", str(folder / "ids.json")],
                       check=True, capture_output=True)
        nr = {x["id"]: i for i, x in enumerate(fetched, 1)}
        drafts = json.load(open(folder / "drafts.json", encoding="utf-8"))
        for r in drafts:
            n = nr[r["id"]]
            v = V[n]
            if isinstance(v[0], list):
                r["vervang"] = v[0]
            else:
                r["voorstel"] = v[0]
            r["groep"] = v[1] + " (" + fetched[n - 1].get("_res", folder.name) + ")"
            r["toelichting"] = v[2]
            r["vraag"] = v[3] if len(v) > 3 else ""
            r["overslaan"] = False
        json.dump(drafts, open(folder / "drafts.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        res = subprocess.run([PY, str(TOOLS / "make_proposals.py"), "build", str(folder)], capture_output=True, text=True)
        if res.returncode:
            sys.exit(f"{folder}: build mislukt:\n{res.stdout}\n{res.stderr}")
        # recent werk van een andere vertaler (CLAUDE.md regel 2, 3 dec 2026): vaste regel achter de toelichting
        props = json.load(open(folder / "proposals.json", encoding="utf-8"))
        by_id = {x["id"]: x for x in fetched}
        for r in props:
            x = by_id.get(r["id"], {})
            anders = x.get("translator") not in (None, EIGEN) and x.get("origin") != "TM"
            recent = (x.get("datetime_translated") or "")[:10] >= RECENT_VANAF
            if anders and recent and r.get("current") and r.get("proposed") != r.get("current"):
                note = (r.get("note") or "").strip()
                if not note:
                    sys.exit(f"{folder}: correctie van recent werk van een ander zonder toelichting ({r['source']!r}); noem de afspraak.")
                if REGEL not in note:
                    r["note"] = note + " " + REGEL
                r["group"] = "andere vertaler; " + r.get("group", "")
        json.dump(props, open(folder / "proposals.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        rows_all += [r for r in props if r["id"] not in weg]
        fetched_all += fetched
    uit.mkdir(parents=True, exist_ok=True)
    n_err = 0
    n_bladen = max(1, -(-len(rows_all) // 100))
    size = -(-len(rows_all) // n_bladen)
    for k in range(n_bladen):
        part = [dict(r, nr=i) for i, r in enumerate(rows_all[k * size:(k + 1) * size], 1)]
        d = uit / f"blad{k + 1}"
        d.mkdir(exist_ok=True)
        json.dump(part, open(d / "proposals.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        json.dump(fetched_all, open(d / "fetched.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False)
        chk = subprocess.run([PY, str(TOOLS / "check.py"), str(d / "proposals.json")], capture_output=True, text=True)
        last = chk.stdout.strip().splitlines()[-1] if chk.stdout.strip() else ""
        errs = [l for l in chk.stdout.splitlines() if "ERROR" in l]
        subprocess.run([PY, str(TOOLS / "sheet.py"), "write", str(d / "proposals.json"),
                        str(d / f"{naam}_blad{k + 1}.xlsx"), "--correctie", "--geen-open"], check=True, capture_output=True)
        print(f"{d}: {len(part)} rijen | {last}")
        for e in errs:
            print("   ", e)
        n_err += sum("ERROR:" in e for e in errs)  # niet de samenvattingsregel "… 0 met ERROR"
    print(f"Totaal {len(rows_all)} rijen op {n_bladen} blad(en).")
    if n_err:
        # Een blad met ERROR mag niet ter goedkeuring (CLAUDE.md §9); niet alleen melden maar hard stoppen.
        sys.exit(f"STOP: {n_err} regel(s) met ERROR. Eerst herstellen, dit blad niet voorleggen.")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--naam" not in a:
        sys.exit(__doc__)
    naam = a[a.index("--naam") + 1]
    uit = pathlib.Path(a[a.index("--uit") + 1]) if "--uit" in a else None
    zonder = [a[i + 1] for i, x in enumerate(a) if x == "--zonder"]
    skip = {a.index("--naam") + 1} | ({a.index("--uit") + 1} if "--uit" in a else set()) | {i + 1 for i, x in enumerate(a) if x == "--zonder"}
    folders = [pathlib.Path(x) for i, x in enumerate(a) if not x.startswith("--") and i not in skip]
    main(folders, naam, uit or folders[0], zonder)
