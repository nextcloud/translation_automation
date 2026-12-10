"""Dagblad: recent werk van anderen, automatisch ingevulde strings (TM) en nieuwe strings op één of meer bladen.

    python tools/dagelijks.py ophalen   <rondemap> --sinds 2026-12-03T00:00:00Z [--vorige-stats <stats.json>] [--zonder libresign,...]
    python tools/dagelijks.py sjabloon  <rondemap>
    python tools/dagelijks.py toepassen <rondemap> <wijzigingen.json>

ophalen:   haalt per resource de niet-gereviewde vertalingen sinds --sinds op die door een andere vertaler zijn gemaakt
           (groep "andere vertaler") of door het vertaalgeheugen zijn ingevuld (groep "auto-filled"), plus nieuwe
           onvertaalde strings (groep "nieuw") die sinds --sinds zijn aangemaakt of waarvan de bron is gewijzigd
           (Transifex wist dan de vertaling), in resources die gegroeid of bijgewerkt zijn. Schrijft
           <rondemap>/fetched.json en een nieuwe momentopname stats.json. --zonder slaat nieuwe strings van grote,
           nog grotendeels onvertaalde apps over (groep C).
sjabloon:  verdeelt de rijen over blad1, blad2, … (max. 100 per blad; andere vertalers en nieuw eerst, daarna auto-filled)
           en schrijft per blad fetched.json, ids.json en drafts.json. Bestaande vertalingen staan vooraf ingevuld als
           "<groep>: ongewijzigd, alleen reviewen" (paars op het blad); de melding van check.py staat erbij.
toepassen: neemt wijzigingen.json over ({"<nr in fetched.json>": {"voorstel"|"vervang", "groep", "toelichting", "vraag"}};
           voor ongewijzigde rijen mag alleen "toelichting" staan). Bij een gewijzigde rij van een andere vertaler komt
           de vaste regel met de link naar beslissingen.md achter de toelichting (CLAUDE.md regel 2).
Daarna per blad zoals altijd: make_proposals.py build → check.py → sheet.py write --correctie.
Alleen lezen van Transifex; het token verschijnt nergens.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tx_api  # noqa: E402

PROJECT = "o:nextcloud:p:nextcloud"
LANG = "nl"
EIGEN = "u:bram.stoelinga"
REGEL = ("Aangepast aan de Nederlandse taalafspraken: "
         "https://github.com/nextcloud/translation_automation/blob/main/dutch/beslissingen.md")
MAX = 100


def _load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _save(p, obj):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def _empty(t):
    return not t or not any((v or "").strip() for v in t.values())


def _flat(t, s, groep):
    a, sa = t["attributes"], s.get("attributes", {})
    tr = (t["relationships"].get("translator") or {}).get("data") or {}
    return {"id": t["id"], "string_id": s.get("id"), "key": sa.get("key"), "context": sa.get("context"),
            "source": sa.get("strings"), "pluralized": sa.get("pluralized"),
            "developer_comment": sa.get("developer_comment"), "occurrences": sa.get("occurrences"),
            "character_limit": sa.get("character_limit"), "string_hash": sa.get("string_hash"),
            "translation": a.get("strings"), "reviewed": a.get("reviewed"), "proofread": a.get("proofread"),
            "finalized": a.get("finalized"), "datetime_translated": a.get("datetime_translated"),
            "datetime_reviewed": a.get("datetime_reviewed"),
            "_translator": tr.get("id"), "_origin": a.get("origin"), "_created": sa.get("datetime_created"),
            "_groep": groep}


def ophalen(folder, sinds, vorige=None, zonder=()):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    stats = tx_api.language_stats(PROJECT, LANG)
    _save(folder / "stats.json", stats)
    # Alleen resources waarin sinds --sinds iets vertaald is (scheelt ~250 API-aanroepen; 4 dec 2026)
    res = sorted(x["id"].rsplit(":l:", 1)[0] for x in stats
                 if (x["attributes"].get("last_translation_update") or "") > sinds)
    print(f"{len(res)} van {len(stats)} resources met vertalingen sinds {sinds}", file=sys.stderr)
    rows = []
    for r in res:
        data, inc = tx_api.get_all("/resource_translations", {
            "filter[resource]": r, "filter[language]": f"l:{LANG}", "filter[date_translated][gt]": sinds,
            "include": "resource_string", "limit": 1000})
        strings = {s["id"]: s for s in inc}
        for t in data:
            a = t["attributes"]
            if a.get("reviewed") or _empty(a.get("strings")):
                continue
            tr = ((t["relationships"].get("translator") or {}).get("data") or {}).get("id")
            groep = "auto-filled" if a.get("origin") == "TM" else ("andere vertaler" if tr != EIGEN else None)
            if groep:
                rows.append(_flat(t, strings.get(t["relationships"]["resource_string"]["data"]["id"], {}), groep))
    if vorige:
        # Gegroeid, of meer onvertaald dan vorige keer: een gewijzigde bronstring (bv. %@ → %1$@) wist de
        # vertaling zonder dat het totaal groeit (Bestanden iOS, 8 dec 2026).
        def _open(a):
            return a["total_strings"] - a["translated_strings"]
        old = {x["id"]: x["attributes"] for x in _load(vorige)}
        grown = [x["id"].rsplit(":l:", 1)[0] for x in stats
                 if x["id"] not in old or x["attributes"]["total_strings"] > old[x["id"]]["total_strings"]
                 or _open(x["attributes"]) > _open(old[x["id"]])
                 or (_open(x["attributes"]) and (x["attributes"].get("last_update") or "") > sinds)]
        for r in grown:
            if r.split(":r:")[1] in zonder:
                continue
            data, inc = tx_api.get_all("/resource_translations", {
                "filter[resource]": r, "filter[language]": f"l:{LANG}", "include": "resource_string", "limit": 1000})
            strings = {s["id"]: s for s in inc}
            for t in data:
                s = strings.get(t["relationships"]["resource_string"]["data"]["id"], {})
                sa = s.get("attributes", {})
                nieuw = max(sa.get("datetime_created") or "", sa.get("strings_datetime_modified") or "")
                if _empty(t["attributes"].get("strings")) and nieuw > sinds:
                    rows.append(_flat(t, s, "nieuw"))
    _save(folder / "fetched.json", rows)
    # Nieuwe vertalers (handmatig werk, niet het vertaalgeheugen) melden voor een welkomstbericht (4 dec 2026)
    reg_path = pathlib.Path(__file__).parent.parent / "vertalers.json"
    reg = _load(reg_path) if reg_path.exists() else {}
    actief = sorted({x["_translator"] for x in rows if x["_groep"] == "andere vertaler"})
    nieuw = [v for v in actief if v not in reg]
    zonder_welkom = [v for v in actief if v in reg and not reg[v].get("welkom")]
    if nieuw:
        print("Nieuwe vertaler(s), nog niet in vertalers.json: " + ", ".join(nieuw)
              + " (welkomstbericht: concepten/welkom_nieuwe_vertaler.md)")
    if zonder_welkom:
        print("Actief zonder welkomstbericht: " + ", ".join(zonder_welkom))
    count = {}
    for x in rows:
        count[x["_groep"]] = count.get(x["_groep"], 0) + 1
    print(f"{len(rows)} rijen in {folder / 'fetched.json'}: {count}")


def sjabloon(folder):
    from check import check_row
    folder = pathlib.Path(folder)
    fetched = _load(folder / "fetched.json")
    nrs = list(range(1, len(fetched) + 1))
    nrs.sort(key=lambda n: (fetched[n - 1]["_groep"] == "auto-filled", n))
    bladen = [nrs[i:i + MAX] for i in range(0, len(nrs), MAX)]
    for b, keys in enumerate(bladen, 1):
        d = folder / f"blad{b}"
        d.mkdir(exist_ok=True)
        if (d / "drafts.json").exists():
            sys.exit(f"{d / 'drafts.json'} bestaat al; niets overschreven.")
        _save(d / "fetched.json", fetched)
        _save(d / "ids.json", [fetched[n - 1]["id"] for n in keys])
        drafts = []
        for n in keys:
            x = fetched[n - 1]
            src = x["source"] if x["pluralized"] else (x["source"] or {}).get("other")
            cur = None if _empty(x["translation"]) else (x["translation"] if x["pluralized"] else x["translation"]["other"])
            row = {"id": x["id"], "nr_fetched": n, "bron": src, "huidig": cur, "vraag": "", "overslaan": False,
                   "melding": check_row({"source": src, "proposed": cur, "character_limit": x.get("character_limit")}) if cur else ""}
            if cur is None:
                row.update(voorstel="", groep="nieuw", toelichting="")
            else:
                row.update(voorstel=cur, groep=f"{x['_groep']}: ongewijzigd, alleen reviewen", toelichting="")
            drafts.append(row)
        _save(d / "drafts.json", drafts)
        print(f"blad{b}: {len(drafts)} rijen")


def toepassen(folder, wijzigingen):
    folder = pathlib.Path(folder)
    w = {int(k): v for k, v in _load(wijzigingen).items()}
    fetched = _load(folder / "fetched.json")
    used = set()
    for d in sorted(folder.glob("blad*/drafts.json")):
        drafts = _load(d)
        for r in drafts:
            n = r["nr_fetched"]
            if n not in w:
                continue
            used.add(n)
            c = w[n]
            veranderd = "voorstel" in c or "vervang" in c
            for k in ("voorstel", "vervang", "groep", "toelichting", "vraag"):
                if k in c:
                    r[k] = c[k]
            if veranderd:
                r.pop("vervang" if "voorstel" in c else "voorstel", None)
                if fetched[n - 1]["_groep"] == "andere vertaler":
                    if not (r.get("toelichting") or "").strip():
                        sys.exit(f"nr {n}: correctie van een andere vertaler zonder toelichting; noem de afspraak.")
                    r["groep"] = "andere vertaler; " + r.get("groep", "")
                    r["toelichting"] = (r["toelichting"].strip() + " " + REGEL).strip()
        _save(d, drafts)
    onbekend = sorted(set(w) - used)
    if onbekend:
        sys.exit(f"nummers niet op een blad: {onbekend}")
    print(f"{len(used)} rijen bijgewerkt")


def main(a):
    if not a:
        sys.exit(__doc__)
    cmd = a[0]
    if cmd == "ophalen":
        sinds = a[a.index("--sinds") + 1]
        vorige = a[a.index("--vorige-stats") + 1] if "--vorige-stats" in a else None
        zonder = tuple(a[a.index("--zonder") + 1].split(",")) if "--zonder" in a else ()
        ophalen(a[1], sinds, vorige, zonder)
    elif cmd == "sjabloon":
        sjabloon(a[1])
    elif cmd == "toepassen":
        toepassen(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
