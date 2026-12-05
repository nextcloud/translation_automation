"""Leeslijst voor een volledige correctieronde (check.py + lezen): alle bestaande, ongereviewde vertalingen
van één resource die nog in de code staan.

    python tools/leeslijst.py <resource> <rondemap> server:<map>[,<map>]     # bv. server:apps/files
    python tools/leeslijst.py <resource> <rondemap> app:<naam>[@<release>]   # bv. app:deck@v1.19.3
    python tools/leeslijst.py <resource> <rondemap> geen                     # zonder in-gebruik-controle

Schrijft <rondemap>/fetched.json en <rondemap>/lijst.txt (nr|bron => huidig | check-melding).
Daarna: fill.py met V = {nr: (voorstel of [[oud, nieuw]], groep, toelichting)}, make_proposals --ids, build,
check.py en sheet.py write --correctie. Alleen lezen van Transifex; het token verschijnt nergens.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import check  # noqa: E402
import tx_api  # noqa: E402

PROJECT = "o:nextcloud:p:nextcloud"


def main(resource, folder, spec):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    rows = tx_api.translations(f"{PROJECT}:r:{resource}", "nl")
    for x in rows:
        x["_res"] = resource
    with open(folder / "fetched.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    code = None
    if spec != "geen":
        from incode import Code
        kind, arg = spec.split(":", 1)
        if kind == "server":
            code = Code.server(arg.split(","))
        else:
            name, _, rel = arg.partition("@")
            code = Code.app(name, release=rel or None)
    n = 0
    with open(folder / "lijst.txt", "w", encoding="utf-8", newline="\n") as out:
        for i, x in enumerate(rows, 1):
            if x["reviewed"] or not x["translation"]:
                continue
            if code is not None and not code.where(x["source"]["other"]):
                continue
            n += 1
            s = x["source"] if x["pluralized"] else x["source"]["other"]
            t = x["translation"] if x["pluralized"] else x["translation"]["other"]
            m = check.check_row({"source": s, "proposed": t})
            m = "" if m == "ok" else " | " + m[:90]
            out.write(f"{i}|{json.dumps(s, ensure_ascii=False)[:220]} => {json.dumps(t, ensure_ascii=False)[:240]}{m}\n")
    print(f"{resource}: {len(rows)} strings, {n} ongereviewd en in gebruik → {folder / 'lijst.txt'}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
