"""Mechanische controle van voorstellen tegen de bron en tegen beslissingen.md.

Gebruik: python tools/check.py <proposals.json>
Schrijft per rij 'check' = 'ok', 'LET OP: …' of 'ERROR: …' terug in hetzelfde bestand.
ERROR  = opmaak/code wijkt af van de bron (maakt de app mogelijk kapot): eerst oplossen.
LET OP = mogelijk in strijd met een beslissing; de vertaler beoordeelt het.
Elke rij heeft minstens: source (str of {vorm: str}) en proposed (idem).
"""
import collections
import json
import re
import sys

NBSP = " "
_EXC = __import__("pathlib").Path(__file__).with_name("check_exceptions.json")
EXCEPTIONS = {k: v for k, v in json.loads(_EXC.read_text(encoding="utf-8")).items() if k != "_uitleg"} \
    if _EXC.exists() else {}

# --- wat exact gelijk moet blijven -------------------------------------------
PLACEHOLDER = re.compile(
    r"%%|(?<![\d}])%(?:\d+\$)?[-+ 0#]*\d*(?:\.\d+)?[sdfuxXoeEgGc]"                  # printf / python
    r"|(?<=[\d}])%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[sdfuxXoeEgGc]"  # na een cijfer of {placeholder}: geen spatievlag (50% of, {percent}% used = percentage)
    r"|%n|%\([A-Za-z_]\w*\)[sd]"
    r"|\$\{[A-Za-z0-9_.-]+\}"                                                    # ${name} (JS-template; ≠ {name})
    r"|\{\{\s*[^{}]+?\s*\}\}"                                                     # {{ user }}
    r"|\{[A-Za-z0-9_.$-]+\}"                                                      # {name}, {0}
    r"|\$[A-Za-z_]\w*\$"                                                         # $FIELDNAME$ (WebExtension-berichten, 14 dec 2026)
    r"|\$[A-Za-z_]\w*"                                                            # $user
)
HTML_TAG = re.compile(r"<(/?)([a-zA-Z][\w:-]*)([^<>]*?)(/?)>")
HTML_ATTR_KEEP = re.compile(r"\b(href|src|class|id|target|rel|style|data-[\w-]+)\s*=\s*(\"[^\"]*\"|'[^']*')")
ENTITY = re.compile(r"&(?:[a-zA-Z]+|#\d+|#x[0-9a-fA-F]+);")
BACKTICK = re.compile(r"`[^`\n]+`")
MD_LINK_TARGET = re.compile(r"\]\(([^)\s]+)\)")
MD_BOLD = re.compile(r"\*\*|__")
MD_ITALIC = re.compile(r"(?<![*\w])\*(?![*\s])|(?<![_\w])_(?![_\s])")
URL = re.compile(r"(?:https?|ftp)://[^\s<>\"')\]\\]*[^\s<>\"')\]\\.,;:!?]|www\.[^\s<>\"')\]\\]*[^\s<>\"')\]\\.,;:!?]")  # \ stopt de URL (Android \n, 6 dec 2026); leesteken aan het eind hoort bij de zin (14 dec 2026)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
LITERAL_ESCAPE = re.compile(r"\\[ntr\\\"']")
QUOTE_MARKS = re.compile(r"[“”„»«\"]")  # aanhalingstekens zoals de bron (beslissingen.md); ' en ’ (apostrof) tellen niet
LINE_PREFIX = re.compile(r"^(\s*(?:[-*+]|\d+[.)]|#{1,6}|>)\s+)")

# --- vastgelegde beslissingen (beslissingen.md) ---------------------------------
ERRORS_NL = [
    (re.compile(r"\b(u|uw|U|Uw)\b"), "aanspreekvorm: je/jij/jouw, niet u/uw"),
    (re.compile(r"\.\.\."), "beletselteken: gebruik het teken …"),
    (re.compile(r"Één"), "spelling: Eén (accent alleen op de tweede e bij een hoofdletter)"),
    (re.compile(r"(?<=\S) {2,}(?=\S)"), "dubbele spatie midden in de tekst"),
]
WARN_NL = [
    (re.compile(r"(?<![Nn][Ff][Cc]-)(?<!incheck-)\b[Tt]ags?\b"), "tag → label (behalve HTML-, Git- en NFC-tags)"),
    (re.compile(r"\b[Ss]hares?\b"), "share (zn.) → deling (behalve SMB-share)"),
    (re.compile(r"\s&\s"), "& → en (behalve merknamen en code)"),
    (re.compile(r"\b(ge)?encrypt\w*|\bencryptie\w*", re.I), "encryption → versleuteling"),
    (re.compile(r"(?<![Rr]oot-)\b[Hh]ulpscript|\broot[- ]?helper|\bafstemtip\w*|\btuning\b", re.I), "root helper → root-hulpscript; tuning hint → optimalisatietip"),
    (re.compile(r"\bpaginering\b", re.I), "pagination → paginanavigatie"),
    (re.compile(r"\b(groepmap\w*|team[- ]map\w*)", re.I), "group folder → groepsmap; team folder → teammap (aaneen)"),
    (re.compile(r"\b(hoofdlijn|koplijn)\w*", re.I), "headline (profiel) → kopregel"),
    (re.compile(r"\bsub-?admin\w*|\bsubbeheerder\w*", re.I), "sub-admin → groepsbeheerder"),
    (re.compile(r"\blog[- ]?niveau\w*|\blog ?level\w*", re.I), "log level → logboekniveau"),
    (re.compile(r"\bpoll(en|t|ing)\b", re.I), "polling → automatisch vernieuwen"),
    (re.compile(r"\bdata[- ]?load\w*|\bdatalading\w*", re.I), "data load (Analytics) → gegevensimport"),
    (re.compile(r"registr(y|ies)", re.I), "registry → register (Docker-register, registerdomein)"),
    (re.compile(r"\ber een(?=\s+(van|vanuit|uit|aan|voor|in|toe|bij)\b|[.,!?]|$)"), "telwoord: er één (Taalunie: accenten bij verwarring met het lidwoord)"),
    (re.compile(r"\bHub \d+ (Summer|Spring|Fall|Autumn)\b"), "releasenaam: seizoen vertalen (Zomer/Winter/Lente/Herfst)"),
    (re.compile(r"\b(af(ge)?dwing\w*|afgedwongen)\b|\b(geforceerd|forceren|forceer\w*)\b(?!\s+(ingeschakeld|inschakelen|activer))", re.I),
     "enforce (beleid) → verplicht / verplichten; force enable → geforceerd inschakelen"),
    (re.compile(r"\b[Dd]eploy[- ]?[Dd]aemon|\b[Uu]itrol-[Dd]aemon|\b[Dd]eploy[- ](test|opties|configuratie|methode)"), "deploy daemon → uitroldaemon; deploy → uitrol"),
    (re.compile(r"\b(QR|PDF|URL|IP|CSV|PNG|JPG|HTML|SMS|LDAP|SSL|TLS) (code|codes|bestand|bestanden|adres|adressen|sleutel|link|links|bericht|berichten|formaat|document|documenten|certificaat|server|verbinding)\b"), "afkorting + woord: koppelteken (QR-code)"),
    (re.compile(r"provisi\w*|\b(ge)?(de)?provision\w*", re.I), "provisioning → inrichten / inrichting"),
    (re.compile(r"\b(server|client)[- ]side\b|\bfull[- ]disk\b", re.I), "server-side → aan serverzijde; full-disk → volledige schijf…"),
    (re.compile(r"\b[Aa]pp-[a-z]"), "app-samenstelling aaneen (appwachtwoord)"),
    (re.compile(r"\bAI(?=[a-z])|\bAI (apps?|taken|taak|functies?|functionaliteit|modellen?|providers?|integraties?|chat|tekst|afbeeldingen?)\b"), "afkorting + woord: AI-… met koppelteken"),
    (re.compile(r"\b[Ll]ogin(naam)?\b|\b[Ii]nlognaam\b"), "Login (zn.) → gebruikersnaam"),
    (re.compile(r"\b([Ii]nput|[Oo]utput)\b"), "input/output → invoer/uitvoer"),
    (re.compile(r"a\.u\.b\.|\balsjeblieft\b|\balstublieft\b", re.I), "please: weglaten of herschrijven"),
    (re.compile(r"\bNextcloud (?!(?:niet|te|mag|mogen|heeft|hebben|is|zijn|wordt|worden|werkt|werken|weer|kan|kunnen|"
                r"moet|moeten|zal|zullen|ziet|gebruikt|biedt|de|het|een|en|of|in|op|om|voor|met|naar|via|van|die|dat|als|"
                r"aan|bij|tot|uit|ook|nog|al|wel|zelf|core)\b)[a-z]"),
     "samenstelling: Nextcloud-… met koppelteken?"),
    (re.compile(r"\b(ge)?extrahe\w*", re.I), "extract: herkennen/bepalen/halen uit, niet extraheren"),
    (re.compile(r"\bgereedschap\w*", re.I), "tool → tool (AI)"),
    (re.compile(r"\b(aan(ge)?maken|aangemaakt|aanmaak\w*|creëer\w*|creëren|gecreëerd)\b", re.I), "create → maken"),
    (re.compile(r"\w*plank\w*", re.I), "board → bord (Deck)"),
    (re.compile(r"\bde sjabloon\b", re.I), "template → het sjabloon"),
    (re.compile(r"\bpersoonlijke voornaamwoorden\b", re.I), "pronouns → voornaamwoorden"),
    (re.compile(r"\bmoderatoren\b", re.I), "moderator → meervoud moderators"),
    (re.compile(r"\b(klonen|kloon|gekloond)\b", re.I), "clone → dupliceren"),
    (re.compile(r"\w*kalender\w*", re.I), "calendar → agenda"),
    (re.compile(r"\b(gebeurtenis\w*|evenement\w*)", re.I), "event: agenda → afspraak; festival e.d. → evenement; systeem/Flow → gebeurtenis"),
    (re.compile(r"\b(genodigde\w*|aanwezigen)\b", re.I), "attendee → deelnemer"),
    (re.compile(r"\bkamer(s|naam|type)?\b", re.I), "room → ruimte"),
    (re.compile(r"\b(embed|insluit)[- ]?code\b", re.I), "embed code → invoegcode"),
    (re.compile(r"\brijke tekst\b", re.I), "rich text → opgemaakte tekst"),
    (re.compile(r"\b(ge)?(sluimer\w*|snooze\w*|gesnoozed)", re.I), "snooze → uitstellen"),
    (re.compile(r"\b(ge)?transcribe(er|ert|erd|erde|ren)\w*", re.I), "transcribe → transcriptie (werkwoord vermijden)"),
    (re.compile(r"(?<!recht )\bcontacten\b", re.I), "contact → contactpersoon"),  # uitzondering: Android-recht Contacten (6 dec 2026)
    (re.compile(r"vergaderruimte", re.I), "breakout room → aparte ruimte, room → ruimte"),
    (re.compile(r"voice[- ]?rooms?|spraak room", re.I), "voice room → spraakruimte"),
    (re.compile(r"\bster gegeven\b", re.I), "starred → met ster"),
    (re.compile(r"—|\s–\s"), "gedachtestreepje (em/en dash) → haakjes of komma (Microsoft)"),
    (re.compile(r"\bsnelle schakelaars?\b|\bsnelkeuzes?\b", re.I), "quick toggles / quick settings → snelle instellingen"),
    (re.compile(r"\w*werkblad\w*", re.I), "spreadsheet → spreadsheet (werkblad alleen voor worksheet)"),
    (re.compile(r"\w*proofsleutel\w*|\bproof[- ]?keys?\b", re.I), "proof key → verificatiesleutel"),
    (re.compile(r"syntax(is)?(accentuering|kleuring|hervorhebung)|syntax highlighting", re.I), "syntax highlighting → syntaxismarkering"),
    (re.compile(r"\b(opent|open|openen|sluit|sluiten) (de )?lade\b|\bnavigatielade\b|\bdrawer\b", re.I), "navigation drawer → navigatiemenu"),
    (re.compile(r"\w*machtiging\w*|\btoestemming \"|\w+toestemming\w*", re.I), "permission → recht/rechten (Android: Google; server: deelrechten)"),
    (re.compile(r"\bconversatie", re.I), "conversation → gesprek; thread → thread"),
    (re.compile(r"\btelefoongesprek", re.I), "call → oproep"),
    (re.compile(r"\b(@-)?benoeming|\bvernoem", re.I), "mention → vermelden / vermelding"),
    (re.compile(r"\bmarkering(en)?\b", re.I), "tag → label"),
    (re.compile(r"\bremote[- ]?adres\w*", re.I), "remote address → extern adres"),
    (re.compile(r"\bregionale instelling(en)?\b", re.I), "locale → landinstelling"),
    (re.compile(r"\b(eerste|laatste) (login|aanmelding)\b", re.I), "login (moment) → ingelogd"),
    (re.compile(r"\bbruteforce[- ]?(begrenzing|begrensd)|\bafgeremd\b", re.I), "throttle → vertraagd/vertraging"),
    (re.compile(r"\btwee[- ]?factor\w*|\btweede[- ]factor[- ]?(authenticatie|verificatie)|\btweetraps\w*", re.I),
     "two-factor authentication → tweestapsverificatie"),
    (re.compile(r"^admin$|\badmins?\b(?!-)", re.I), "admin → beheerder"),
    (re.compile(r"\bupdaten\b|\bgeüpdatet\b", re.I), "update → bijwerken (Microsoft-terminologie)"),
    (re.compile(r"\b(leegmaken|schoonmaken) op afstand\b|\btoestel(len)?\b", re.I), "wissen op afstand / apparaat"),
    (re.compile(r"\bmappings?\b|\w+mapping\w*", re.I), "mapping (LDAP) → koppeling"),
    (re.compile(r"\bquota's\b|\bquotas\b|\bquotum's\b", re.I), "quota → quotum, meervoud quota"),
    (re.compile(r"\bshortcuts?\b|\btoetsenbordsnelkoppeling\w*|\bsnelkoppelingstoets\w*", re.I), "shortcut key → sneltoets"),
    (re.compile(r"\bthuismap\w*|\bhome[- ]?map\w*|\bhome[- ]?folder\b|\bthuisdirector\w*", re.I), "home folder → basismap"),
    (re.compile(r"\b(latitude|longitude)\b", re.I), "latitude/longitude → breedtegraad/lengtegraad"),
    (re.compile(r"\w*aankoppel\w*", re.I), "mount → koppelen; mount point → koppelpunt"),
    (re.compile(r"\b(on)?gesorteerde lijst\b", re.I), "ordered/unordered list → geordende/ongeordende lijst"),
    (re.compile(r"\broot[- ]?map\w*|\broot[- ]?director\w*", re.I), "root directory/folder → hoofdmap"),
    (re.compile(r"\w*back-?links?\w*", re.I), "backlink → terugverwijzing"),
    (re.compile(r"\b(dik|schuin)gedrukt\w*", re.I), "bold/italic → vet/cursief"),
    (re.compile(r"\w*activiteitenkana\w*|\b(rss|atom)[- ]?kana\w*|\bkanaal ?lezer\w*", re.I), "feed → feed (RSS-feed, activiteitenfeed)"),
    (re.compile(r"(?<!van )\btoepassing(en)?\b", re.I), "application → applicatie (extern) / app (Nextcloud)"),
    (re.compile(r"\blive[- ]?foto", re.I), "Live Photo → bewegende foto (iOS: Live Photo)"),
    (re.compile(r"\w*governance\w*", re.I), "governance → gegevensbeheer"),
    (re.compile(r"(gedegradeerd|degraderen) (als|van) moderator|als moderator gedegradeerd", re.I), "demote from moderator → de moderatorrol afnemen"),
    (re.compile(r"\bna(ge)?boots\w*", re.I), "impersonate → zich voordoen als"),
    (re.compile(r"\b(gps|gpx)[- ]?spo(o|re)\w*|\bspoor\b", re.I), "track (GPS/GPX) → track"),
    (re.compile(r"\brouting\w*|\brouterings?\w*|\broute[- ]?service\w*", re.I), "routing → routeplanning (routing engine → routeplanner)"),
    (re.compile(r"peiling(?!s|en\b|e\b)[a-z]", re.I), "tussen-s: peilings- (peilingsgroep, peilingsinstellingen)"),
    (re.compile(r"\bshuffel\w*|\bin willekeurige volgorde (af)?spelen\b", re.I), "shuffle → shufflen (Woordenlijst)"),
]


def _forms(v):
    return v if isinstance(v, dict) else {"other": v}


def _multiset(rx, s, group=0):
    return collections.Counter(m.group(group) if group else m.group(0) for m in rx.finditer(s))


def _html_sig(s):
    sig = collections.Counter()
    for m in HTML_TAG.finditer(s):
        attrs = tuple(sorted(a.group(0).replace(" ", "") for a in HTML_ATTR_KEEP.finditer(m.group(3))))
        sig[(m.group(1), m.group(2).lower(), attrs, m.group(4))] += 1
    return sig


def _diff(name, a, b):
    if a == b:
        return None
    missing = list((a - b).elements())
    extra = list((b - a).elements())
    parts = []
    if missing:
        parts.append(f"mist {missing}")
    if extra:
        parts.append(f"extra {extra}")
    return f"{name}: " + ", ".join(parts)


DOCS_LANG = re.compile(r"(docs\.nextcloud\.com/server/[^/\s]+/(?:user|admin)_manual/)(?:en|nl)/")

# --- reStructuredText (gebruikershandleiding, 14 dec 2026) ---------------------
# Wat vast blijft: rolnaam, linkdoel, ``literal``-tekens, |vervanging|, :kbd:-toetsen, :doc:/:ref:-labels.
# Wat vertaald wordt: de tekst van een link of rol met <doel>, en :guilabel:/:menuselection: (interfacenaam).
RST_LITERAL = re.compile(r"``([^`]+?)``")
RST_ROLE = re.compile(r":([\w-]+):`([^`]*?)`")
RST_LINK = re.compile(r"(?<![`:\w])`([^`]+?)`(__?)")
RST_SUBST = re.compile(r"\|\w[\w -]*\|")
RST_TARGET = re.compile(r"^(.*?)\s*<([^<>]+)>$", re.S)
RST_ANY = re.compile(r"``|:[\w-]+:`|`__?(?!\w)|\|\w[\w -]*\|")
# `tekst` zonder _ erachter: in de handleiding de standaardrol van rst (cursief, vaak interfacetekst), geen code (14 dec 2026)
RST_INTERP = re.compile(r"(?<![`:\w])`([^`]+?)`(?![_`\w])")
RST_UI_ROLES = {"guilabel", "menuselection"}
# Toetsnamen in :kbd: volgens de Microsoft-stijlgids (nl); andere toetsen (Ctrl, Shift, Enter, Tab …) blijven gelijk
KBD_NL = {"left arrow": "Pijl-links", "right arrow": "Pijl-rechts", "up arrow": "Pijl-omhoog",
          "down arrow": "Pijl-omlaag", "space": "Spatiebalk", "spacebar": "Spatiebalk", "escape": "Esc",
          "del": "Delete"}


def _kbd(body):
    return "+".join(KBD_NL.get(k.strip().lower(), k.strip()) for k in body.split("+"))


def _rst(s, docs=False):
    """Vaste delen (Counter), literal-inhoud (Counter) en tekst met de constructies vervangen door §."""
    fixed, literals = collections.Counter(), collections.Counter()

    def lit(m):
        fixed["``…``"] += 1
        literals[m.group(1)] += 1
        return "§"

    def role(m):
        name, body = m.group(1), m.group(2)
        t = RST_TARGET.match(body)
        if t:
            fixed[f":{name}:`… <{t.group(2)}>`"] += 1
        elif name in RST_UI_ROLES:
            fixed[f":{name}:`…`"] += 1
        elif name == "kbd":
            fixed[f":kbd:`{_kbd(body)}`"] += 1
        else:
            fixed[f":{name}:`{body}`"] += 1
        return "§"

    def link(m):
        t = RST_TARGET.match(m.group(1))
        # `tekst`_ zonder <doel>: Sphinx koppelt de vertaalde tekst aan de oorspronkelijke verwijzing
        fixed[f"`… <{t.group(2)}>`{m.group(2)}" if t else f"`…`{m.group(2)}"] += 1
        return "§"

    def subst(m):
        fixed[m.group(0)] += 1
        return "§"

    def lit_interp(m):
        fixed["`…`"] += 1
        literals[m.group(1)] += 1
        return "§"

    s = RST_LITERAL.sub(lit, s)
    s = RST_ROLE.sub(role, s)
    s = RST_LINK.sub(link, s)
    s = RST_SUBST.sub(subst, s)
    if docs:
        s = RST_INTERP.sub(lit_interp, s)
    return fixed, literals, s


def check_pair(src, tr, docs=False):
    errs, warns = [], []
    # Beslissing vertaler 01-12-2026: links naar de Nextcloud-handleiding mogen naar de Nederlandse versie (/nl/)
    src, tr = DOCS_LANG.sub(r"\1nl/", src), DOCS_LANG.sub(r"\1nl/", tr)
    if docs:
        # rst: "::" aan het eind kondigt een codeblok aan; "```" breekt de opmaak (14 dec 2026)
        if src.rstrip().endswith("::") != tr.rstrip().endswith("::"):
            errs.append("reStructuredText: '::' aan het eind (codeblok) moet zoals de bron")
        if tr.count("```") > src.count("```"):
            errs.append("reStructuredText: drie backticks (```) breken de opmaak")
    if RST_ANY.search(src) or RST_ANY.search(tr) or (docs and (RST_INTERP.search(src) or RST_INTERP.search(tr))):
        # inline-opmaak in rst moet aan een spatie of leesteken grenzen: **Push**meldingen of ``x``en breekt
        def glued(s):
            n = 0
            for m in re.finditer(r"``[^`]+?``|\*\*[^*]+?\*\*", s):
                before, after = s[m.start() - 1: m.start()], s[m.end(): m.end() + 1]
                n += bool(before and before.isalnum()) + bool(after and after.isalnum())
            return n
        if glued(tr) > glued(src):
            errs.append("reStructuredText: ** of `` direct tegen een woord (opmaak wordt niet getoond)")
        fs, ls_, src = _rst(src, docs)
        ft, lt_, tr = _rst(tr, docs)
        d = _diff("reStructuredText", fs, ft)
        if d:
            errs.append(d)
        elif ls_ != lt_:
            # ``literal`` vertaald: alleen goed als het interface- of voorbeeldtekst is, geen code
            warns.append("``literal`` wijkt af van de bron: alleen bij interface- of voorbeeldtekst, nooit bij code")
    for name, rx in (("placeholder", PLACEHOLDER), ("code tussen backticks", BACKTICK),
                     ("HTML-entiteit", ENTITY), ("URL", URL), ("e-mailadres", EMAIL),
                     ("escape-teken", LITERAL_ESCAPE), ("vet (**/__)", MD_BOLD), ("cursief (*/_)", MD_ITALIC),
                     ("aanhalingstekens", QUOTE_MARKS)):
        d = _diff(name, _multiset(rx, src), _multiset(rx, tr))
        if d:
            errs.append(d)
    d = _diff("link-doel", _multiset(MD_LINK_TARGET, src, 1), _multiset(MD_LINK_TARGET, tr, 1))
    if d:
        errs.append(d)
    # Witruimte tussen twee placeholders die in de bron naast elkaar staan (bv. "{temperature} {unit}")
    for m in re.finditer(r"(?=(" + PLACEHOLDER.pattern + r")(\s*)(" + PLACEHOLDER.pattern + r"))", src):
        p1, p2 = m.group(1), m.groups()[-1]
        sep = src[m.start() + len(p1):].split(p2, 1)[0]
        if sep.strip():
            continue
        t = re.search(re.escape(p1) + r"(\s*)" + re.escape(p2), tr)
        if t and t.group(1) != sep:
            errs.append(f"witruimte tussen {p1} en {p2} wijkt af van de bron")
    if _html_sig(src) != _html_sig(tr):
        errs.append("HTML-tags wijken af (tags, href/src/class of zelfsluitend)")

    # regels: aantal, lege regels, inspringing en lijst-/kopteken per regel
    ls, lt = src.split("\n"), tr.split("\n")
    if len(ls) != len(lt):
        errs.append(f"aantal regels {len(ls)} ≠ {len(lt)}")
    else:
        for i, (a, b) in enumerate(zip(ls, lt), 1):
            if (a.strip() == "") != (b.strip() == ""):
                errs.append(f"regel {i}: lege regel wijkt af")
            ia, ib = a[: len(a) - len(a.lstrip())], b[: len(b) - len(b.lstrip())]
            if ia != ib:
                errs.append(f"regel {i}: inspringing wijkt af")
            pa, pb = LINE_PREFIX.match(a), LINE_PREFIX.match(b)
            if (pa and pa.group(1)) != (pb and pb.group(1)):
                errs.append(f"regel {i}: lijst-/kopteken wijkt af")
    lead_s, lead_t = src[: len(src) - len(src.lstrip())], tr[: len(tr) - len(tr.lstrip())]
    trail_s, trail_t = src[len(src.rstrip()):], tr[len(tr.rstrip()):]
    if lead_s != lead_t or trail_s != trail_t:
        errs.append("witruimte aan begin/eind wijkt af")

    # beletselteken met harde spatie
    if re.search(r"[  ](…|\.\.\.)", src) and not re.search(NBSP + "…", tr):
        errs.append("beletselteken: bron heeft spatie vóór …, gebruik harde spatie + …")
    if re.search(r" …", tr):
        errs.append("gewone spatie vóór …: gebruik een harde spatie")

    # eindteken en beginhoofdletter
    end_s, end_t = src.rstrip()[-1:], tr.rstrip()[-1:]
    if (end_s in ".:!?…") != (end_t in ".:!?…") or (end_s in ".:!?" and end_s != end_t):
        warns.append(f"eindteken bron '{end_s}' vs voorstel '{end_t}'")
    fs = next((c for c in PLACEHOLDER.sub("", src) if c.isalpha()), "")
    ft = next((c for c in PLACEHOLDER.sub("", tr) if c.isalpha()), "")
    starts_special = re.match(r"\s*(" + PLACEHOLDER.pattern + r"|@|\d)", tr) or re.match(r"\s*(@|\d)", src)
    if fs and ft and fs.isupper() != ft.isupper() and not starts_special:
        warns.append("beginhoofdletter wijkt af van de bron")

    # dubbele accolade die niet in de bron staat (gemiste tikfout: {{linkstart}, 5 dec 2026)
    if tr.count("{{") > src.count("{{") or tr.count("}}") > src.count("}}"):
        errs.append("opmaak: dubbele accolade {{ of }} die niet in de bron staat")

    # beslissingen
    plain =BACKTICK.sub("§", PLACEHOLDER.sub("§", tr))
    for rx, msg in ERRORS_NL:
        if rx.search(plain):
            # dubbele spaties die ook in de bron staan (Markdown-lijsten als "*  **Note**") horen erbij (14 dec 2026)
            if msg.startswith("dubbele spatie") and len(rx.findall(plain)) <= len(rx.findall(src)):
                continue
            errs.append(msg)
    for rx, msg in WARN_NL:
        if rx.search(plain):
            # beschrijving van een afbeelding: een afgebeelde kalender blijft kalender (besluit vertaler 26 dec 2026)
            if msg.startswith("calendar →") and re.search(r"\bon an? [\w -]*(gradient|background)\b|\b(image|picture|illustration|drawing) of\b", src, re.I):
                continue
            warns.append(msg)
    # beslissingen die van de bron afhangen (9 dec 2026)
    if re.search(r"\brespondents?\b", src, re.I) and re.search(r"\brespondent", tr, re.I):
        warns.append("respondent → invuller")
    if re.search(r"\bupload inactivity\b", src, re.I) and re.search(r"uitblijvend|inactiviteit", tr, re.I):
        warns.append("upload inactivity → omschrijven (als er een tijd niets wordt geüpload)")
    if re.search(r"\bplaceholders?\b", src, re.I) and re.search(r"tijdelijke aanduiding|plaatshouder", tr, re.I):
        warns.append("placeholder → placeholder (blijft Engels)")
    # inquiry → onderwerp (Agora; besluit vertaler 13 dec 2026)
    if re.search(r"\binquir(y|ies)\b", src, re.I) and not re.search(r"onderwerp", plain, re.I):
        warns.append("inquiry → onderwerp (Agora)")
    if re.search(r"\bhover(ing|s)?\b", src, re.I) and not re.search(r"aanwijz|wijs .*aan", tr, re.I):
        warns.append("hover → aanwijzen (met de muis)")
    # compromised → gecompromitteerd (besluit vertaler 11 dec 2026)
    if re.search(r"\bcompromised\b", src, re.I) and not re.search(r"gecompromitteerd", plain, re.I):
        warns.append("compromised → gecompromitteerd")
    # federated → gefedereerd, niet federatief (besluit vertaler 11 dec 2026)
    if re.search(r"\bfederated\b", src, re.I) and re.search(r"federatie[fv]", plain, re.I):
        warns.append("federated → gefedereerd (niet federatief)")
    # interfere → botsen met (of omschrijven), niet interfereren (besluit vertaler 11 dec 2026)
    if re.search(r"\binterfer", src, re.I) and re.search(r"interfer", plain, re.I):
        warns.append("interfere → botsen met (niet interfereren)")
    # LibreSign-termen (besluit vertaler 12 dec 2026)
    plain_sign = re.sub(r"\bhet tekenen\b", "", plain, flags=re.I) if re.search(r"\bdraw", src, re.I) else plain
    if re.search(r"\bsign(s|ed|ing|er|ers)?\b", src, re.I) and re.search(r"\b(ge)?(tekend|tekenen|teken|tekent)\b|\bsigne(er|ren|ert|erd)\w*", plain_sign, re.I) \
            and not re.search(r"\bteken(en|t)? (?:je )?(?:een |de |je )?(?:handtekening|vorm|lijn)", plain, re.I):
        warns.append("sign → ondertekenen (niet tekenen/signeren); signer → ondertekenaar")
    if re.search(r"\bsigners?\b", src, re.I) and re.search(r"signeerder|(?<!onder)tekenaar\b|ondertekende\b(?! document)", plain, re.I):
        warns.append("signer → ondertekenaar")
    if re.search(r"\benvelopes?\b", src, re.I) and not re.search(r"envelop", plain, re.I):
        warns.append("envelope → envelop")
    if re.search(r"\bpolic(y|ies)\b", src, re.I) and not re.search(r"beleid", plain, re.I):
        warns.append("policy → beleid")
    if re.search(r"\bfooters?\b", src, re.I) and not re.search(r"voettekst", plain, re.I):
        warns.append("footer → voettekst")
    if re.search(r"\binitials\b", src, re.I) and not re.search(r"avatar|profile picture|user name", src, re.I) \
            and re.search(r"initialen", plain, re.I):
        warns.append("initials (bij ondertekenen) → paraaf")
    if re.search(r"\btimestamps?\b", src, re.I) and re.search(r"\btimestamp|tijdsaanduiding", plain, re.I):
        warns.append("timestamp → tijdstempel")
    # sign in / log in / authenticated (ingelogd) → inloggen, niet aanmelden (beslissing sign in; regel 12 dec 2026)
    if re.search(r"\b(sign(ed|s)?[- ]in|log(ged|s)?[- ]?in|authenticated)\b", src, re.I) \
            and re.search(r"\baan(ge)?meld", re.sub(r"eenmalige aanmelding", "", plain, flags=re.I), re.I):
        warns.append("sign in / log in → inloggen (niet aanmelden)")
    # App-naam Tables → Tabellen (uitgangspunt App-namen, aangevuld 12 dec 2026)
    if re.search(r"\bTables\b", src) and re.search(r"\bTables\b", tr):
        warns.append("app-naam Tables → Tabellen")
    # guild (Discord) → server; alleen als de bron of context Discord noemt (besluit vertaler 12 dec 2026)
    if re.search(r"\bguilds?\b", src, re.I) and re.search(r"\bgilde", plain, re.I):
        warns.append("guild (Discord) → server")
    # Pantry-termen (besluit vertaler 12 dec 2026)
    if re.search(r"\bhouses?\b", src, re.I) and re.search(r"\bhuis(?!houd)", plain, re.I) and not re.search(r"huishoud", plain, re.I):
        warns.append("house (Pantry) → huishouden")
    if re.search(r"\binventor(?:y|ies)\b", re.sub(r"\{[^{}]*\}", "", src), re.I) and not re.search(r"voorraadlijst", plain, re.I):
        warns.append("inventory (Pantry) → voorraadlijst")
    if re.search(r"\btrips?\b", src, re.I) and not re.search(r"rondes?\b", plain, re.I):
        warns.append("shopping trip (Pantry) → boodschappenronde")
    if re.search(r"\bstaples?\b", src, re.I) and not re.search(r"basisproduct", plain, re.I):
        warns.append("staple (Pantry) → basisproduct")
    # Forum-termen (besluit vertaler 12 dec 2026); thread blijft thread in Talk en Mail
    if re.search(r"\bthreads?\b", src, re.I) and re.search(r"\bdra(?:ad|adje|adjes|den)\b", plain, re.I):
        warns.append("thread → thread (Talk, Mail) of onderwerp (Forum), niet draad")
    if re.search(r"\bposts?\b", src, re.I) and re.search(r"\bposts\b", plain, re.I):
        warns.append("post (Forum) → bericht")
    if re.search(r"\brepl(?:y|ies)\b", src, re.I) and re.search(r"\breactie", plain, re.I):
        warns.append("reply → antwoord (reactie is reaction of comment)")
    if re.search(r"\bcategor(?:y|ies) header|\bheader\b.*\bcategor", src, re.I) and re.search(r"header", plain, re.I):
        warns.append("header (Forum, kopje boven categorieën) → kop")
    # slug → URL-naam (besluit vertaler 12 dec 2026); placeholders zoals {slug} tellen niet
    if re.search(r"\bslugs?\b", re.sub(r"\{[^{}]*\}", "", src), re.I) and not re.search(r"URL-naam|URL-vriendelijk", plain, re.I):
        warns.append("slug → URL-naam")
    # OIDC (besluit vertaler 12 dec 2026): access/refresh token en redirect URI vertalen; namen van standaarden blijven
    if re.search(r"\b(?:access|refresh) tokens?\b", src, re.I) and re.search(r"\b(?:access|refresh) tokens?\b", plain, re.I):
        warns.append("access/refresh token → toegangstoken/vernieuwingstoken")
    if re.search(r"\bredirect(?:ion)? ur[il]s?\b", src, re.I) and re.search(r"redirect|doorverwijz|omeiding", plain, re.I):
        warns.append("redirect URI → omleidings-URI")
    for naam in ("Token Exchange", "Back-Channel Logout", "Front-Channel Logout", "WebFinger"):
        if naam in src and naam not in tr:
            warns.append(f"{naam} blijft Engels (naam van een standaard)")
    # account in Money (boekhouding) → rekening (besluit vertaler 12 dec 2026); alleen bij boekhoudcontext in de bron
    if re.search(r"\baccounts?\b", src, re.I) and re.search(r"\b(?:transactions?|books?|balances?|income|liabilit|equity|splits?)\b", src, re.I) \
            and re.search(r"\baccount", plain, re.I):
        warns.append("account (Money, boekhouding) → rekening")
    # issue, pull request, merge request, repository blijven Engels; meervoud repository's (besluit vertaler 13 dec 2026)
    for term in ("pull request", "merge request"):
        if re.search(rf"\b{term}", src, re.I) and not re.search(rf"\b{term}", tr, re.I):
            warns.append(f"{term} blijft Engels")
    if re.search(r"\brepositor", src, re.I) and re.search(r"repositories", tr, re.I):
        warns.append("meervoud repository's (Woordenlijst)")
    # audience (OAuth/OIDC) → doelgroep (besluit vertaler 12 dec 2026, Microsoft-terminologie)
    if re.search(r"\baudience\b", src, re.I) and re.search(r"\b(?:tokens?|identity provider|oidc|oauth|jwt|client)\b", src, re.I) \
            and not re.search(r"doelgroep", plain, re.I):
        warns.append("audience (OAuth/OIDC) → doelgroep")
    # finalize (Gestion) → definitief maken (besluit vertaler 12 dec 2026)
    if re.search(r"\bfinali[sz]", src, re.I) and not re.search(r"definitie", plain, re.I):
        warns.append("finalize → definitief maken")
    for naam in ("GST", "QST"):
        if re.search(rf"\b{naam}\b", src) and not re.search(rf"\b{naam}\b", tr):
            warns.append(f"{naam} blijft Engels (Canadese belasting)")
    # expose (modellen/providers) → beschikbaar maken (besluit vertaler 12 dec 2026)
    if re.search(r"\bexpos(?:e|es|ed|ing)\b", src, re.I) and re.search(r"\bmodels?\b|\bas (?:an? )?providers?\b", src, re.I) \
            and not re.search(r"beschikbaar", plain, re.I):
        warns.append("expose (modellen/providers) → beschikbaar maken")
    # provider → provider, niet aanbieder/leverancier (besluit vertaler 12 dec 2026); bedrijven: aanbieder
    # uitzondering: providers als bedrijven (API-, dienst-, externe aanbieders) mogen aanbieders heten
    if re.search(r"provider", src, re.I) and re.search(r"aanbieder|leverancier", plain, re.I) \
            and not re.search(r"\b(?:API|service|third[- ]party|these) providers?\b", src, re.I):
        warns.append("provider → provider (niet aanbieder)")
    # LibreSign, besluit vertaler 12 dec 2026 (tweede ronde)
    if re.search(r"\bworkers?\b", src, re.I) and (re.search(r"\bworker", plain, re.I) or not re.search(r"proces", plain, re.I)):
        warns.append("(background) worker → achtergrondproces")
    if re.search(r"\bdevice[- ]reported\b", src, re.I) and not re.search(r"doorgegeven", plain, re.I):
        warns.append("device-reported location → door het apparaat doorgegeven locatie")
    if re.search(r"\bidentification factors?\b", src, re.I) and not re.search(r"identificatiestap", plain, re.I):
        warns.append("identification factor → identificatiestap")
    # deploy → uitrol / uitrollen (AppAPI; regel toegevoegd 11 dec 2026, ontbrak bij de beslissing)
    if re.search(r"\bdeploy(s|ed|ing|ment)?\b", src, re.I) and re.search(r"implement|\bdeploy|inzet", plain, re.I):
        warns.append("deploy → uitrol / uitrollen")
    if re.search(r"\bpasskeys?\b", src, re.I) and not re.search(r"toegangssleutel", tr, re.I):
        warns.append("passkey → toegangssleutel")
    if re.search(r"\breminders?\b", src, re.I) and not re.search(r"herinner", tr, re.I):
        warns.append("reminder → herinnering")
    # notify / notification → melden / melding (besluit vertaler 21 dec 2026); warning/alert blijft waarschuwing
    if (re.search(r"\bnotif", src, re.I) and re.search(r"waarschuw|notificatie", tr, re.I)
            and not re.search(r"\bwarn|\balert", src, re.I)):
        warns.append("notify / notification → melden / melding, niet waarschuwen of notificatie")
    # message expiration (Talk) → berichtverval (besluit vertaler 21 dec 2026)
    if re.search(r"\bmessage expiration\b", src, re.I) and not re.search(r"berichtverval", tr, re.I):
        warns.append("message expiration → berichtverval")
    # collapse / expand → samenvouwen / uitvouwen (besluit vertaler 21 dec 2026)
    if re.search(r"\bcollaps|\bexpand", src, re.I) and re.search(r"(in|uit)(ge)?klap|\bklap\b", tr, re.I):
        warns.append("collapse / expand → samenvouwen / uitvouwen")
    # mark as …: zonder object "Markeren als …", met object "… als … markeren" (besluit vertaler 27 dec 2026)
    if re.match(r"mark (as\b|read\b|unread\b|not\b)", src.strip(), re.I) and re.match(r"(niet meer )?als\b.*\bmarkeren\b", tr.strip(), re.I):
        warns.append("mark as … zonder object → Markeren als …")
    if (re.search(r"\bmark (?!as\b|read\b|unread\b|not\b)[^.\"]{1,60}?\b(as \S|unread\b|read\b)", src, re.I)
            and re.search(r"\bmarkeren als\b", tr, re.I)):
        warns.append("mark … as … met object → … als … markeren")
    # poll draft → peilingsconcept (besluit vertaler 23 dec 2026)
    if re.search(r"\bpoll drafts?\b", src, re.I) and re.search(r"concept(en)? van (een |de )?peiling|peilingconcept", tr, re.I):
        warns.append("poll draft → peilingsconcept")
    # uncategorized → niet gecategoriseerd (besluit vertaler 23 dec 2026)
    if re.search(r"\buncategori[sz]ed\b", src, re.I) and not re.search(r"\bniet[- ]gecategoriseerd", tr, re.I):
        warns.append("uncategorized → niet gecategoriseerd")
    # storage pool → opslagpool (besluit vertaler 26 dec 2026)
    if re.search(r"\bstorage pools?\b", src, re.I) and re.search(r"opslaggroep|opslag-?\s?poule|storage pool|opslag[ -]pool", tr, re.I):
        warns.append("storage pool → opslagpool")
    # PDF → pdf; begin van de tekst Pdf; namen blijven (besluit vertaler 29 dec 2026)
    if re.search(r"(?<![\w./`{])PDF(?![\w}])(?! Downloader)", tr):
        warns.append("PDF → pdf (begin van een tekst: Pdf)")
    # appearance → uiterlijk; weergave = view (besluit vertaler 29 dec 2026)
    if re.search(r"\bappearance\b", src, re.I) and not re.search(r"\b(view|display)", src, re.I) and re.search(r"weergave", tr, re.I):
        warns.append("appearance → uiterlijk (weergave = view)")
    # command → opdracht; chatcommando's in Talk blijven commando (besluit vertaler 29 dec 2026)
    if re.search(r"\bcommands?\b", src, re.I) and re.search(r"commando", tr, re.I) and not re.search(r"\bTalk\b|chat|/help", src):
        warns.append("command → opdracht (commando alleen in de chat van Talk)")
    # live + zelfstandig naamwoord aaneen (Woordenlijst: livemuziek, maar live-uitzending; besluit vertaler 21 dec 2026)
    if re.search(r"\blive", src, re.I) and re.search(r"\blive[- ](vertaling|transcriptie|weergave|voorbeeld|ondertitel|muziek|verslag)", tr, re.I):
        warns.append("live + zelfstandig naamwoord aaneen (livevertaling)")
    # pin / unpin → vastmaken / losmaken (besluit vertaler 21 dec 2026); startscherm van een telefoon: vastzetten
    if (re.search(r"\b(un)?pin(s|ned|ning)?\b", src) or re.search(r"^(Un)?pin(ned)?\b", src, re.I)) and not re.search(r"home ?screen", src, re.I) \
            and re.search(r"vast(ge)?zet|vast(ge)?prik|\b(ge)?pin(nen|d)\b", tr, re.I):
        warns.append("pin / unpin → vastmaken / losmaken")
    # screen sharing (zn.) → schermdelen; share screen (ww.) → scherm delen (besluit vertaler 21 dec 2026)
    if re.search(r"\bscreen[ -]?sharing\b|\bdisable screenshare\b", src, re.I) and re.search(r"\bscherm delen\b", tr, re.I):
        warns.append("screen sharing (zn.) → schermdelen")
    # joined the call/conversation → neemt/nemen deel (uitzondering op de voltooide tijd, besluit vertaler 21 dec 2026)
    if re.search(r"\bjoined the (call|conversation)\b", src, re.I) and re.search(r"\bnam(en)? deel\b|deelgenomen", tr, re.I):
        warns.append("joined the call/conversation → neemt/nemen deel (tegenwoordige tijd)")
    # Federated Cloud ID → gefedereerde cloud-ID (besluit vertaler 21 dec 2026)
    if re.search(r"\bcloud ids?\b", src, re.I) and (re.search(r"Federated Cloud|\bcloud ID|(?<!^)(?<![.!?] )Cloud-ID", tr)
                                                     or (re.search(r"\bfederated cloud", src, re.I) and not re.search(r"gefedereerde cloud-ID", tr, re.I))):
        warns.append("Federated Cloud ID → gefedereerde cloud-ID")
    if (re.search(r"\bcomments?\b", src, re.I) and re.search(r"\bcommentaar", tr, re.I)
            and not re.search(r"\bcode\b", src, re.I)):
        # opmerking is goed in documenten en notitievelden; commentaar alleen voor code (9 dec 2026)
        warns.append("comment → reactie (discussie) of opmerking (document, notitieveld); commentaar alleen bij code")
    if (re.search(r"\blogin\b", src, re.I) and re.search(r"\buser ?name\b", src, re.I)
            and re.search(r"\binlognaam\b", tr, re.I) and not re.search(r"\b[Ll]ogin\b", tr)):
        # Login en Username in één string: Login → inlognaam (uitzondering in de Login-rij)
        warns = [w for w in warns if w != "Login (zn.) → gebruikersnaam"]
    if is_imperative_button(src, tr):
        warns.append("knop/label in gebiedende wijs: infinitief gebruiken")
    return errs, warns


# Gebiedende wijs als eerste woord van een korte knop/label (geen instructie in lopende tekst)
IMP_NL = re.compile(
    r"(Toon|Verberg|Bewerk|Verwijder|Hernoem|Verplaats|Kies|Selecteer|Sorteer|Deel|Draai|Bewaar|Download|"
    r"Upload|Zoek|Maak|Voeg|Open|Sluit|Kopieer|Annuleer|Stel|Ga|Zet|Herstel|Wis|Laad|Bekijk|Start|Stop|"
    r"Markeer|Pas|Vernieuw|Ververs|Creëer|Wijzig|Sla|Leeg|Schakel|Activeer|Deactiveer|Genereer|Vertaal|"
    r"Beheer|Exporteer|Importeer|Registreer|Verstuur|Verzend|Stuur|Plan|Beantwoord|Speel|Pauzeer|Spiegel|"
    r"Hef|Verlaat|Word|Koppel|Ontkoppel|Blokkeer|Deblokkeer|Archiveer|Dupliceer|Vergroot|Verklein|Verberg|"
    r"Bevestig|Probeer|Verbind|Accepteer|Weiger|Neem|Geef|Meld|Vind|Kopieer|Plak|Knip|Print|Druk)\b")
IMP_EN = re.compile(r"[A-Z][a-z]+\b")
# Vertaler 03-12-2026: *Upload* + voltooid deelwoord of *is/van* is het zelfstandig naamwoord, geen gebiedende wijs
UPLOAD_NOUN = re.compile(r"Upload (is |van |ge\w+|afgerond|voltooid|overgeslagen)")


def is_imperative_button(src, tr):
    """Kort label (≤ 60 tekens, geen zin): bron begint met een werkwoord, vertaling met een gebiedende wijs."""
    s, t = src.strip(), tr.strip()
    if not t or len(s) > 60 or "\n" in s or s.endswith((".", "?", "!", ":")):
        return False
    if re.search(r",| to | so | if | om | zodat | als | die | dat ", t):
        return False  # waarschijnlijk een instructie in lopende tekst
    if UPLOAD_NOUN.match(t):
        return False  # "Upload gestart", "Upload is geannuleerd": zelfstandig naamwoord, geen opdracht
    return bool(IMP_NL.match(t) and IMP_EN.match(s))


def _length(src, tr, limit):
    """Lengte: harde grens uit Transifex (character_limit) = ERROR; korte UI-tekst veel langer dan de bron = LET OP."""
    if limit and len(tr) > limit:
        return [f"te lang: {len(tr)} tekens, maximum {limit}"], []
    if len(src) <= 25 and len(tr) > max(len(src) * 1.6, len(src) + 12):
        return [], [f"veel langer dan de bron ({len(src)} → {len(tr)} tekens): past het in de interface?"]
    return [], []


def check_row(row):
    if not row.get("proposed"):
        return "ERROR: geen voorstel"
    src, prop = _forms(row["source"]), _forms(row["proposed"])
    errs, warns = [], []
    for form, t in prop.items():
        e, w = _length(src.get(form) or src.get("other") or "", t, row.get("character_limit"))
        errs += e
        warns += w
    if len(src) > 1 and set(prop) != {"one", "other"}:
        errs.append(f"meervoud: Nederlands heeft vormen one + other, voorstel heeft {sorted(prop)}")
    for form, t in prop.items():
        s = src.get(form) or src.get("other") or next(iter(src.values()))
        e, w = check_pair(s, t, docs=":p:nextcloud-user-documentation:" in (row.get("id") or ""))
        errs += [f"[{form}] {x}" if len(prop) > 1 else x for x in e]
        warns += [f"[{form}] {x}" if len(prop) > 1 else x for x in w]
    src_key = src.get("other") if isinstance(row["source"], dict) else row["source"]
    # beslissingen die van de resource afhangen (besluit vertaler 14 dec 2026)
    res = row.get("id") or ""
    src_all = " ".join(src.values())
    prop_all = " ".join(prop.values())
    # keychain: Apple-teksten (macOS, iOS) → sleutelhanger, de rest blijft keychain (besluit vertaler 14 dec 2026)
    apple = re.search(r"\b(macOS|iOS|iPhone|iPad|Apple|Mac)\b", src_all)
    if re.search(r"\bkeychain", src_all, re.I):
        if apple and not re.search(r"sleutelhanger", prop_all, re.I):
            warns.append("keychain (Apple: macOS/iOS) → sleutelhanger")
        if not apple and re.search(r"\bsleutel(hanger|ketting|keten|bos)", prop_all, re.I):
            warns.append("keychain blijft keychain (alleen Apple: sleutelhanger)")
    # Lijnen voor meldingen (vertaler, 14 dec 2026)
    if re.match(r"\s*(Could not|Couldn't|Unable to|Failed to|Cannot|Can't)\b", src_all) \
            and not re.search(r"\b(kan|kunnen)\b[^.!?]*\b(niet|geen)\b", prop_all, re.I):
        warns.append("lijn: Could not / Unable to / Failed to → Kan … niet")
    if re.search(r"\bAn? (internal )?error (has )?occurred", src_all, re.I) \
            and not re.search(r"fout opgetreden", prop_all, re.I):
        warns.append("lijn: An error occurred → Er is een fout opgetreden")
    # Uitzondering (15-12-2026): knop die iets anders doet (Bestanden: sjabloonvelden → "Bestand maken")
    # Uitzondering (16-12-2026): Forms houdt "Insturen" (inzending)
    submit_ok = ("Verzenden", "Bestand maken", "Hernoemen") + (("Insturen",) if ":r:forms:" in res else ())
    if src_all.strip() == "Submit" and prop_all.strip() not in submit_ok:
        warns.append("Submit → Verzenden")
    if re.search(r"permanently|\bdelete[ds]? permanent|\bpermanent delet", src_all, re.I) \
            and re.search(r"delet|remov|eras|clear", src_all, re.I) and re.search(r"\bpermanent\b", prop_all, re.I):
        warns.append("permanently delete → definitief verwijderen")
    # 18-12-2026 (herzien, besluit vertaler): activiteitszinnen altijd in de voltooide tijd, ongeacht de tijd in de bron
    # (You created {file} → Je hebt {file} gemaakt). Waarschuwt als de Nederlandse zin met een verleden-tijdsvorm begint.
    if not isinstance(row["source"], dict):
        subj = r"(?:You|\{[\w-]+\}|%\d?\$?s)"
        m_nl = re.match(r"^(?:Je|Jij|\{[\w-]+\}|%\d?\$?s)\s+(\w+)", prop_all)
        sterk = {"nam", "ontnam", "wees", "verliet", "verzond", "trok", "ontving", "stond", "vroeg", "gaf", "deed", "kreeg",
                 "sloot", "begon", "werd", "liet", "stak", "hief", "droeg", "sloeg", "bracht", "onderbrak", "overschreed",
                 "verliep", "ging", "kwam", "schreef", "zond", "koos", "vond"}
        if m_nl and re.match(subj + r" (?:(?:have|has) )?(?:\w+ed|shared|made|sent|set|left|wrote|written|did|done|took|gave)\b", src_all) \
                and (m_nl.group(1) in sterk or re.fullmatch(r"\w{2,}(?:de|te)n?", m_nl.group(1))):
            warns.append("activiteitszin: voltooide tijd (Je hebt … gemaakt, … heeft … gedeeld), niet de verleden tijd")
    # 16-12-2026: show → weergeven (Microsoft; niet tonen/getoond/toont)
    if re.search(r"\b[Ss]how(s|n|ing)?\b", src_all) and re.search(r"\b(tonen|toon|getoond|toont|tonend|tonende)\b", prop_all, re.I):
        warns.append("show → weergeven (weergegeven, geeft … weer), niet tonen")
    # request (zn.) → verzoek; ww. aanvragen, bestandsaanvraag en certificaataanvraag mogen (besluit vertaler 29 dec 2026)
    # in files_sharing is "the request" altijd een bestandsaanvraag
    if (":r:files_sharing:" not in res and re.search(r"\brequests?\b", src_all, re.I) and not re.search(r"\bfile requests?\b|certificate|signing request", src_all, re.I)
            and re.search(r"aanvraag(?!t)|(?<!te )(?<!kunnen )\b(te veel|langzame|bij|op) aanvragen\b|\w+aanvragen\b", prop_all, re.I)):
        warns.append("request (zn.) → verzoek (niet aanvraag; wel bestandsaanvraag)")
    # 16-12-2026: werkwoordlijnen (besluit vertaler): send, reset, refresh/reload, select/choose, configure/set up, view, discard
    def _bron(rx):
        return re.search(rx, src_all, re.I)
    def _nl(rx):
        return re.search(rx, prop_all, re.I)
    if _bron(r"\bsen(d|ds|t|ding)\b") and _nl(r"\bverstu(ur|ren)\w*|\bverstuurd"):
        warns.append("send → verzenden (niet versturen)")
    if _bron(r"\breset") and _nl(r"(?<!\{)\bresett?\w*|\bgereset|\w*reset\b|herstel\w*|\bhersteld") and not _bron(r"\brestor"):
        warns.append("reset → opnieuw instellen, terugzetten of wissen (niet resetten/herstellen)")
    # 17-12-2026: reset in drie betekenissen; opnieuw instellen alleen als je het daarna echt opnieuw instelt
    if _nl(r"opnieuw (in te stellen|instel\w*|ingesteld)|stel\w* .*opnieuw in"):
        if _bron(r"\breset\w* (\w+ ){0,3}to (the )?(default|original|server|initial)|\breset\w* (\w+ )?(zoom|order|colou?r|size|dimensions|log level)\b|\breset to\b"):
            warns.append("reset naar standaard/oorspronkelijke stand → terugzetten")
        elif _bron(r"\breset\w* (\w+ ){0,2}(filters?|search|votes?|faces|tags|check-in|signatories|cache)\b"):
            warns.append("reset die iets weghaalt → wissen")
    if _nl(r"\bherla(den|ad|adt)\b|\bherlaa?d|\bgeherlaad"):
        warns.append("reload → opnieuw laden, refresh → vernieuwen (niet herladen)")
    elif _bron(r"\brefresh") and not _bron(r"\breload") and _nl(r"\bopnieuw (ge)?la(den|dt|ad)\b"):
        warns.append("refresh → vernieuwen")
    elif _bron(r"\breload") and not _bron(r"\brefresh") and _nl(r"\bvernieuw"):
        warns.append("reload → opnieuw laden")
    if _bron(r"\bselect(s|ed|ing)?\b") and not _bron(r"\b(choos|chose|pick)") and _nl(r"\b(kies|kiezen|gekozen|koos|kozen)\b"):
        warns.append("select → selecteren (choose/pick → kiezen)")
    if _bron(r"\b(choos|chose|pick)") and not _bron(r"\bselect") and _nl(r"\bselecte"):
        warns.append("choose/pick → kiezen (select → selecteren)")
    if _bron(r"\b(pre-?)?configur(e|es|ed|ing)\b") and not _bron(r"\bset(ting)?[ -]?up\b") and _nl(r"\b(instel(len|t|de|den)?|ingesteld\w*|stel(t|de|den)? (\w+ )?in)\b(?! staat)"):
        warns.append("configure → configureren (set up → instellen)")
    if _bron(r"\bset(ting)?[ -]?up\b") and not _bron(r"\bconfigur(e|es|ed|ing)\b") and _nl(r"\bconfigur(eer|eren|eert|eerde|eerden|ering)\b|\bgeconfigureerd"):
        warns.append("set up → instellen, setup (zn.) → configuratie")
    if _bron(r"(^|[.:!?]\s+)View\b|\bto view\b") and _nl(r"\bweer(ge)?geven\b|\bweergegeven\b"):
        warns.append("view (ww.) → bekijken (show → weergeven)")
    if _bron(r"\bdiscard") and _nl(r"\bweg(ge)?go?oi|\bverwerp|\bverworpen"):
        warns.append("discard → negeren (wijzigingen), verwijderen (een object)")
    # 17-12-2026: landscape/portrait als oriëntatie (bijsnijformaat, afdrukstand) → liggend/staand (Microsoft, Apple, Google);
    # als onderwerp van een foto (Recognize-labels) blijft het landschap/portret
    if ":r:recognize:" not in res and (re.fullmatch(r"\W*(landscape|portrait)\W*", src_all, re.I)
                                       or _bron(r"\b(landscape|portrait) (mode|orientation)\b")) \
            and _nl(r"\blandschap\b|\bportret(modus|stand)?\b"):
        warns.append("landscape/portrait (oriëntatie) → liggend/staand")
    # 18-12-2026: brute-force protection → bescherming tegen bruteforce-aanvallen; bruteforce aaneen
    if _bron(r"brute[- ]?force") and _nl(r"brute-force|brute force|bruteforce-?beveiliging|bruteforce-vertraging"):
        warns.append("brute-force protection → bescherming tegen bruteforce-aanvallen")
    # 18-12-2026: landnamen volgens de Taalunie (namen.taalunie.org/landen); bekende afwijkende vormen
    if _nl(r"\b(Filippijnen|Tunisië|Mauretanië|Guinea-Bissau|Micronesia|Saint Barthélemy)\b") or (_bron(r"^Guinea$") and _nl(r"^Guinea$")):
        warns.append("landnaam: volg de Taalunie (namen.taalunie.org/landen)")
    # 18-12-2026: office suite → officepakket; niet kantoorpakket of office-suite
    if _bron(r"\boffice[ -]suites?\b") and _nl(r"kantoorpakket|office-?suite"):
        warns.append("office suite → officepakket")
    # 20-12-2026: delegate → gedelegeerde / delegeren; niet gemachtigde of overgedragen
    if _bron(r"\bdelegat") and _nl(r"\bgemachtigd|\bovergedragen\b"):
        warns.append("delegate → gedelegeerde, delegated → gedelegeerd")
    # 19-12-2026: changelog → wijzigingsoverzicht (niet wijzigingslog/wijzigingslogboek); CHANGELOG.md als bestandsnaam mag
    if _bron(r"\bchange ?logs?\b") and _nl(r"wijzigings?(en)?log|(?<![/.\w])changelog(?!\.md)"):
        warns.append("changelog → wijzigingsoverzicht")
    # 18-12-2026: What's new → Wat is er nieuw (Microsoft); niet het letterlijke "Wat is nieuw"
    if _bron(r"\bwhat['’]s new\b") and _nl(r"\bwat is nieuw\b"):
        warns.append("What's new → Wat is er nieuw")
    # 17-12-2026: discard bij een object (concept, bericht, antwoord, onderwerp, bestand) → verwijderen, niet negeren
    if _bron(r"\bdiscard(ed|s|ing)?\b(?! (all |the |your |any |unsaved |local |current |my )*(changes|edits))") \
            and not _bron(r"\bchanges?\b|\bedits\b") and not re.fullmatch(r"\W*discard\W*", src_all, re.I) and _nl(r"\bnege(er|ren|ert|erde|erden)\b|\bgenegeerd"):
        warns.append("discard bij een object → verwijderen (negeren alleen voor wijzigingen)")
    # 16-12-2026: team agent → teamagent (aaneen)
    if re.search(r"team agent", src_all, re.I) and not re.search(r"teamagent", prop_all, re.I):
        warns.append("team agent → teamagent")
    if src_all.strip() == "they/them" and prop_all.strip() != "hen/hun":
        warns.append("they/them → hen/hun")
    if re.search(r"unified search", src_all, re.I) and not re.search(r"centraal zoeken", prop_all, re.I):
        warns.append("Unified search → centraal zoeken")
    if ":r:integration_matrix:" in res:
        # Matrix-room → kamer, zoals in de Nederlandse Element-interface
        warns = [w for w in warns if "room → ruimte" not in w]
        if re.search(r"\brooms?\b", src_all, re.I) and not re.search(r"kamer", prop_all, re.I):
            warns.append("room (Matrix) → kamer")
    if ":r:files_confidential:" in res:
        # label (Confidential files) is een classificatieregel; tag → label blijft
        if re.search(r"\blabels?\b", src_all, re.I) and not re.search(r"regel", prop_all, re.I):
            warns.append("label (Confidential files) → classificatieregel")
    ignore = EXCEPTIONS.get(src_key, {}).get("negeer", [])
    if ignore:
        errs = [e for e in errs if not any(i in e for i in ignore)]
        warns = [w for w in warns if not any(i in w for i in ignore)]
    if errs:
        return "ERROR: " + "; ".join(errs + warns)
    if warns:
        return "LET OP: " + "; ".join(warns)
    return "ok"


def main(path):
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)
    n_err = 0
    for i, row in enumerate(rows, 1):
        row["check"] = check_row(row)
        if row["check"] != "ok":
            print(f"{row.get('nr', i):3}. {row['check']}")
            n_err += row["check"].startswith("ERROR")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print(f"{len(rows)} rijen, {n_err} met ERROR")
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
