"""Leeslijst voor een volledige correctieronde (check.py + lezen): alle bestaande vertalingen van één resource
die nog in de code staan, ongereviewd én gereviewd door anderen (vertaler, 6 dec 2026: oude reviews tellen niet).
Alleen strings die de vertaler sinds 30 nov 2026 zelf op een blad heeft goedgekeurd (reviewed vanaf die datum)
blijven eruit. Gereviewde rijen krijgen in lijst.txt de markering [gereviewd <datum>].

    python tools/leeslijst.py <resource> <rondemap> server:<map>[,<map>]     # bv. server:apps/files
    python tools/leeslijst.py <resource> <rondemap> app:<naam>[@<release>]   # bv. app:deck@v1.19.3
    python tools/leeslijst.py <resource> <rondemap> geen                     # zonder in-gebruik-controle
    --alleen-oud-gereviewd   alleen de door anderen gereviewde strings (inhaalronde, 6 dec 2026)
    --eigen=<gebruiker>      reviewronde (vertaler, 14 dec 2026): alles behalve wat deze Transifex-gebruiker
                             (bv. u:naam) zelf heeft gereviewd; reviews van anderen worden opnieuw gelezen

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
EIGEN_REVIEWS_VANAF = "2026-11-30"  # reviews vanaf deze datum zijn van de vertaler zelf (via bladen)


def main(resource, folder, spec, alleen_oud=False, eigen=None):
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
            if not x["translation"]:
                continue
            dt = (x.get("datetime_reviewed") or "")[:10]
            oud = x["reviewed"] and dt < EIGEN_REVIEWS_VANAF
            if eigen:
                oud = x["reviewed"] and x.get("reviewer") != eigen
            if (x["reviewed"] and not oud) or (alleen_oud and not oud):
                continue
            if code is not None and not code.where(x["source"]["other"]):
                continue
            n += 1
            s = x["source"] if x["pluralized"] else x["source"]["other"]
            t = x["translation"] if x["pluralized"] else x["translation"]["other"]
            m = check.check_row({"source": s, "proposed": t})
            m = "" if m == "ok" else " | " + m[:90]
            if oud:
                m += f" [gereviewd {dt} {x.get('reviewer') or ''}]".replace(" ]", "]")
            out.write(f"{i}|{json.dumps(s, ensure_ascii=False)[:220]} => {json.dumps(t, ensure_ascii=False)[:240]}{m}\n")
    soort = "oud gereviewd" if alleen_oud else "te lezen (ongereviewd + oud gereviewd)"
    print(f"{resource}: {len(rows)} strings, {n} {soort} en in gebruik → {folder / 'lijst.txt'}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 3:
        sys.exit(__doc__)
    eigen = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--eigen=")), None)
    main(*args, alleen_oud="--alleen-oud-gereviewd" in sys.argv, eigen=eigen)
