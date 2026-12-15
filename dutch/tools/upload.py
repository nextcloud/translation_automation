"""Uploadt goedgekeurde rijen van een ronde naar Transifex, markeert ze als gereviewd, leest terug en plaatst
de toelichting als opmerking.

    python tools/upload.py mark-approved <proposals.json> "<letterlijke goedkeuring van de vertaler>"
    python tools/upload.py mark-approved <proposals.json> "<akkoord>" --ongereviewd   # uploaden zonder reviewed-status;
                                     # alleen rijen met "reviewen": true worden gereviewd
    python tools/upload.py plan <proposals.json> [...]         # proefrun: alles lezen en controleren, niets schrijven
    python tools/upload.py run <proposals.json> [...]          # echt uploaden; meerdere bladen in één keer mag

Eén toestemmingsvraag per upload (vertaler, 11 dec 2026): de proefrun heet "plan" (geen vraag), "run" neemt
meerdere goedgekeurde bladen tegelijk, en tijdelijke serverfouten (502/503/504, time-outs) bij lezen en
wegschrijven worden binnen de run herhaald, net als mislukte opmerkingen (twee extra rondes).

Veiligheden:
- weigert zonder approved.json in de rondemap, of als proposals.json na de goedkeuring is gewijzigd (sha256);
- weigert als check.py nog een ERROR geeft;
- controleert dat de resource vertalingen accepteert;
- haalt elke string opnieuw op en slaat hem over als hij sinds fetched.json is veranderd;
- zet alleen strings + reviewed=true; nooit proofread, nooit un-review;
- opmerkingen alleen voor geüploade, teruggelezen rijen; nooit twee keer dezelfde.
Alles wordt in de rondemap geschreven: upload_plan.json, upload_payload.json, upload_results.json,
readback.json, comments.json.
"""
import datetime
import hashlib
import json
import pathlib
import sys
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import tx_api  # noqa: E402
from check import check_row  # noqa: E402

LANG = "nl"
ORG = "o:nextcloud"
from dagelijks import EIGEN, PROJECT  # noqa: E402
BULK_FROM = 10        # meer rijen dan dit per resource: controle en teruglezen in bulk
COMMENT_WORKERS = 4   # opmerkingen tegelijk plaatsen


def _load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _save(p, obj):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def _sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def _strings(v):
    return v if isinstance(v, dict) else {"other": v}


def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def mark_approved(proposals, quote, ongereviewd=False):
    rows = _load(proposals)
    errors = [r["nr"] for r in rows if check_row(r).startswith("ERROR")]
    if errors:
        sys.exit(f"Niet goed te keuren: rijen met ERROR: {errors}")
    folder = pathlib.Path(proposals).parent
    _save(folder / "approved.json", {
        "proposals": pathlib.Path(proposals).name,
        "sha256": _sha(proposals),
        "approved_ids": [r["id"] for r in rows],
        "approval_quote": quote,
        "datetime": _now(),
        # Uploaden zonder reviewed-status; alleen rijen met "reviewen": true worden gereviewd.
        "ongereviewd": ongereviewd,
    })
    n_rev = sum(1 for r in rows if r.get("reviewen")) if ongereviewd else len(rows)
    print(f"Goedkeuring vastgelegd voor {len(rows)} rijen in {folder / 'approved.json'}"
          + (f" (ONGEREVIEWD uploaden; {n_rev} rijen wel reviewen)" if ongereviewd else ""))


def _current(rows):
    """Huidige vertaling per id. Bij veel rijen de hele resource in bulk (tot 1000 per pagina),
    bij een handvol rijen één voor één (dan is dat sneller)."""
    by_res = {}
    for r in rows:
        by_res.setdefault(r["id"].split(":s:")[0], []).append(r["id"])
    out = {}

    def een(i):
        # Een string die sinds het ophalen uit de bron is verwijderd geeft 404: niet stoppen, maar overslaan en melden
        # (11 dec 2026, android-notes). Andere fouten blijven fataal.
        try:
            return tx_api.translation(i)
        except tx_api.TxError as e:
            if e.status == 404:
                return {"_verwijderd": True}
            raise

    for res, ids in by_res.items():
        if len(ids) <= BULK_FROM:
            for i in ids:
                out[i] = een(i)
        else:
            data, _ = tx_api.get_all("/resource_translations", {
                "filter[resource]": res, "filter[language]": f"l:{LANG}", "limit": 1000})
            alle = {t["id"]: t["attributes"] for t in data}
            for i in ids:
                out[i] = alle[i] if i in alle else een(i)
    return out


def run(proposals, dry_run):
    folder = pathlib.Path(proposals).parent
    appr_path = folder / "approved.json"
    if not appr_path.exists():
        sys.exit("Geen approved.json: dit blad is niet goedgekeurd. Upload geweigerd.")
    appr = _load(appr_path)
    if appr["sha256"] != _sha(proposals):
        sys.exit("proposals.json is gewijzigd na de goedkeuring. Upload geweigerd; opnieuw laten goedkeuren.")
    rows = [r for r in _load(proposals) if r["id"] in set(appr["approved_ids"])]
    ongereviewd = bool(appr.get("ongereviewd"))

    def want(r):
        return not ongereviewd or bool(r.get("reviewen"))

    if ongereviewd:
        print(f"Modus ONGEREVIEWD: {sum(map(want, rows))} van {len(rows)} rijen worden gereviewd")
    bad =[r["nr"] for r in rows if check_row(r).startswith("ERROR")]
    if bad:
        sys.exit(f"check.py geeft ERROR voor rijen {bad}. Upload geweigerd.")

    fetched = {x["id"]: x for x in _load(folder / "fetched.json")}
    resources = {tid.split(":s:")[0] for tid in (r["id"] for r in rows)}
    for res in resources:
        attrs = tx_api.get("/resources/" + res)["data"]["attributes"]
        if not attrs.get("accept_translations"):
            sys.exit(f"Resource {res} accepteert geen vertalingen (gesloten). Upload geweigerd.")

    t0 = time.time()

    # 1. concurrency-controle
    current = _current(rows)
    to_send, skipped, hervat = [], [], []
    for r in rows:
        now = current[r["id"]]
        then = fetched[r["id"]]
        if now.get("_verwijderd"):
            skipped.append({"nr": r["nr"], "id": r["id"], "reden": "string bestaat niet meer op Transifex (uit de bron verwijderd)",
                            "toen": then.get("translation"), "nu": None, "reviewed_nu": None})
        elif now.get("strings") == _strings(r["proposed"]) and (now.get("reviewed") or not want(r)):
            # Hervatten na een onderbroken upload (time-out, 8 dec 2026): de string bevat al precies de goedgekeurde
            # tekst en is gereviewd, dus dit is ons eigen werk. Opnieuw sturen is onschadelijk en zorgt voor
            # terugleescontrole en opmerking.
            hervat.append(r["nr"])
            to_send.append(r)
        elif now.get("strings") != then.get("translation") or bool(now.get("reviewed")) != bool(then.get("reviewed")):
            skipped.append({"nr": r["nr"], "id": r["id"], "reden": "gewijzigd sinds ophalen",
                            "toen": then.get("translation"), "nu": now.get("strings"),
                            "reviewed_nu": now.get("reviewed")})
        else:
            to_send.append(r)
    plan = {"datetime": _now(), "dry_run": dry_run, "te_uploaden": [r["nr"] for r in to_send],
            "overgeslagen": skipped}
    _save(folder / "upload_plan.json", plan)
    print(f"Te uploaden: {len(to_send)} rijen" + (f" (waarvan {len(hervat)} al eerder aangekomen, hervat)" if hervat else "")
          + f"; overgeslagen (gewijzigd): {len(skipped)}  [{time.time() - t0:.1f} s]")
    for s in skipped:
        print(f"  OVERGESLAGEN rij {s['nr']}: " + (s["reden"] if s["nu"] is None and s["reviewed_nu"] is None
                                                     else f"nu {s['nu']!r} (reviewed={s['reviewed_nu']})"))
    if dry_run:
        print("Dry run: niets geschreven naar Transifex.")
        return

    # 2. schrijven
    items = [(r["id"], _strings(r["proposed"]), want(r)) for r in to_send]
    _save(folder / "upload_payload.json", [{"id": i, "strings": s, "reviewed": rv} for i, s, rv in items])
    results = tx_api.patch_translations(items)
    _save(folder / "upload_results.json", {"datetime": _now(), "results": results, "skipped": skipped})

    # 3. terugleescontrole (+ reviewed opnieuw zetten waar nodig)
    readback, ok_rows = [], []
    current = _current(to_send)
    for r in to_send:
        now = current[r["id"]]
        text_ok = now.get("strings") == _strings(r["proposed"])
        if text_ok and want(r) and not now.get("reviewed"):
            tx_api.patch_translations([(r["id"], None, True)])
            now = tx_api.translation(r["id"])
        status = "ok" if text_ok and (now.get("reviewed") or not want(r)) else "AFWIJKING"
        readback.append({"nr": r["nr"], "id": r["id"], "status": status, "strings": now.get("strings"),
                         "reviewed": now.get("reviewed"), "upload": results.get(r["id"])})
        if status == "ok":
            ok_rows.append(r)
    _save(folder / "readback.json", readback)
    print(f"Teruggelezen: {len(ok_rows)} ok, {len(to_send) - len(ok_rows)} afwijkend  [{time.time() - t0:.1f} s]")
    for b in readback:
        if b["status"] != "ok":
            print(f"  AFWIJKING rij {b['nr']}: {b}")

    # 4. opmerkingen (idempotent)
    cpath = folder / "comments.json"
    comments = _load(cpath) if cpath.exists() else {}
    # opnieuw proberen wat nog geen opmerking heeft (ook na een fout of time-out, 9 dec 2026)
    todo = [r for r in ok_rows if (r.get("note") or "").strip() and not comments.get(r["id"], {}).get("comment_id")]

    def post(r):
        """Eén opmerking per string (vertaler, 8 dec 2026): de nieuwe, goedgekeurde toelichting vervangt onze eerdere
        toelichtingen op die string. Eigen berichten met een @-vermelding (gesprek met collega's) blijven staan."""
        note = r["note"].strip()
        try:
            oud, _ = tx_api.get_all("/resource_string_comments", {
                # project uit de string zelf (ook andere projecten, zoals de handleiding; 14 dec 2026)
                "filter[organization]": ORG, "filter[project]": r["string_id"].split(":r:")[0] or PROJECT,
                "filter[resource_string]": r["string_id"], "filter[author]": EIGEN})
            oud = [c for c in oud if (c["relationships"].get("language") or {}).get("data", {}).get("id") == f"l:{LANG}"
                   and "@" not in c["attributes"]["message"]]
            resp = tx_api.post_comment(r["string_id"], LANG, note)
            entry = {"nr": r["nr"], "comment_id": (resp or {}).get("data", {}).get("id"),
                     "message": note, "datetime": _now()}
        except (tx_api.TxError, OSError) as e:
            # OSError omvat time-outs; bij opnieuw draaien vervangt de nieuwe opmerking een eventueel toch geplaatste
            return r, {"nr": r["nr"], "fout": str(e) or type(e).__name__}
        vervangen = []
        for c in oud:
            try:
                tx_api._request("DELETE", tx_api._url("/resource_string_comments/" + urllib.parse.quote(c["id"], safe="")))
                vervangen.append(c["attributes"]["message"])
            except (tx_api.TxError, OSError) as e:
                entry["fout_vervangen"] = str(e) or type(e).__name__
        if vervangen:
            entry["vervangen"] = vervangen
        return r, entry

    posted = 0
    # Transifex kent geen bulk voor opmerkingen; een paar tegelijk blijft ruim onder 500 verzoeken/minuut.
    # Mislukte opmerkingen nog twee keer proberen binnen dezelfde run (één toestemmingsvraag per upload, 11 dec 2026).
    # Geen dubbele: post() haalt eerst onze eigen opmerkingen op en verwijdert die na het plaatsen van de nieuwe,
    # dus ook een opmerking die bij een fout toch was aangekomen.
    for ronde in range(3):
        if ronde:
            todo = [r for r in todo if "fout" in comments.get(r["id"], {})]
            if not todo:
                break
            time.sleep(10 * ronde)
        with ThreadPoolExecutor(max_workers=COMMENT_WORKERS) as pool:
            for r, entry in pool.map(post, todo):
                comments[r["id"]] = entry
                posted += "fout" not in entry
                _save(cpath, comments)
    fouten = [e for e in comments.values() if "fout" in e or "fout_vervangen" in e]
    n_verv = sum(1 for r in todo if comments.get(r["id"], {}).get("vervangen"))
    print(f"Opmerkingen geplaatst: {posted}" + (f" (waarvan {n_verv} ter vervanging van een eerdere)" if n_verv else "")
          + (f"; fouten: {len(fouten)}" if fouten else "")
          + f"  [{time.time() - t0:.1f} s]")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) >= 3 and args[0] == "mark-approved":
        pos = [a for a in args[1:] if not a.startswith("--")]
        mark_approved(pos[0], pos[1], ongereviewd="--ongereviewd" in args)
    elif len(args) >= 2 and args[0] in ("run", "plan"):
        # plan = proefrun (valt niet onder de toestemmingsvraag); run mag meerdere bladen tegelijk krijgen,
        # zodat één upload één vraag is (vertaler, 11 dec 2026). Elk blad wordt los gecontroleerd en goedgekeurd.
        paths = [a for a in args[1:] if not a.startswith("--")]
        dry = args[0] == "plan" or "--dry-run" in args
        for p in paths:
            if len(paths) > 1:
                print(f"== {p}")
            run(p, dry)
    else:
        sys.exit(__doc__)
