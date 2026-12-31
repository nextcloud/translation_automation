#!/usr/bin/env python3
"""Prüft deutsche Nextcloud-Übersetzungen gegen die Regeln aus readme.md.

Unterstützte Eingaben:
  * Gettext-Dateien (*.po), z. B. aus Transifex heruntergeladen
  * Nextcloud-l10n-Dateien (l10n/*.json)

Die Sprachvariante wird aus dem Dateinamen abgeleitet ("de" = informell/Du,
"de_DE" = formell/Sie) oder mit --variant vorgegeben.

Exit-Code: 0 = keine Fehler, 1 = Fehler gefunden (mit --strict zählen auch
Hinweise), 2 = Aufruffehler.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
from dataclasses import dataclass
from typing import Iterable, Iterator

NBSP = " "

ERROR = "error"
HINT = "hint"


@dataclass(frozen=True)
class Entry:
    source: str
    target: str
    line: int
    context: str = ""
    singular: bool = False  # Singularform eines Plural-Strings


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    severity: str
    code: str
    message: str
    target: str

    def format(self) -> str:
        shown = self.target.replace(NBSP, "⍽").replace("\n", "\\n")
        if len(shown) > 100:
            shown = shown[:97] + "..."
        return f"{self.path}:{self.line}: {self.severity} [{self.code}] {self.message}\n    {shown}"


# --------------------------------------------------------------------------
# Parser
# --------------------------------------------------------------------------

_PO_KEYWORD = re.compile(r'^(msgctxt|msgid|msgid_plural|msgstr(?:\[\d+\])?)\s+(".*")\s*$')
_PO_CONTINUATION = re.compile(r'^(".*")\s*$')


def _po_unquote(literal: str) -> str:
    # PO-Strings verwenden C-Escapes, die mit Python-Literalen kompatibel sind.
    return ast.literal_eval(literal)


def parse_po(text: str) -> list[Entry]:
    entries: list[Entry] = []
    fields: dict[str, str] = {}
    current: str | None = None
    start_line = 0

    def flush() -> None:
        nonlocal fields, current
        source = fields.get("msgid", "")
        if source:  # leerer msgid = Header
            plural_source = fields.get("msgid_plural", "")
            ctx = fields.get("msgctxt", "")
            for key, value in fields.items():
                if not key.startswith("msgstr") or not value:
                    continue
                src = plural_source if key not in ("msgstr", "msgstr[0]") and plural_source else source
                singular = bool(plural_source) and key == "msgstr[0]"
                entries.append(Entry(src, value, start_line, ctx, singular))
        fields = {}
        current = None

    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            if fields and current and current.startswith("msgstr"):
                flush()
            continue
        match = _PO_KEYWORD.match(line)
        if match:
            keyword, literal = match.groups()
            if keyword in ("msgctxt", "msgid") and current and current.startswith("msgstr"):
                flush()
            if not fields:
                start_line = lineno
            fields[keyword] = _po_unquote(literal)
            current = keyword
            continue
        match = _PO_CONTINUATION.match(line)
        if match and current:
            fields[current] += _po_unquote(match.group(1))
    if fields:
        flush()
    return entries


def parse_l10n_json(text: str) -> list[Entry]:
    data = json.loads(text)
    translations = data.get("translations", data)
    entries: list[Entry] = []
    lines = text.splitlines()

    def line_of(source: str) -> int:
        needle = json.dumps(source, ensure_ascii=False)
        for idx, line in enumerate(lines, start=1):
            if needle in line:
                return idx
        return 0

    for key, target in translations.items():
        line = line_of(key)
        # Pluralformen: Schlüssel "_%n file_::_%n files_", Wert ist eine Liste.
        plural = re.fullmatch(r"_(.*)_::_(.*)_", key, re.S)
        singular, plural_src = plural.groups() if plural else (key, key)
        targets = target if isinstance(target, list) else [target]
        for index, value in enumerate(targets):
            if isinstance(value, str) and value:
                is_singular = plural is not None and index == 0
                entries.append(Entry(singular if index == 0 else plural_src, value, line, singular=is_singular))
    return entries


def load_entries(path: str) -> list[Entry]:
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    if path.endswith(".json"):
        return parse_l10n_json(text)
    return parse_po(text)


def detect_variant(path: str) -> str | None:
    """'informal' für de, 'formal' für de_DE / de_DE_formal, sonst None."""
    name = os.path.basename(path)
    stem = name.rsplit(".", 1)[0]
    if re.search(r"(^|[^A-Za-z])de_DE(_formal)?$", stem) or stem.endswith("de_DE"):
        return "formal"
    if re.search(r"(^|[^A-Za-z])de$", stem):
        return "informal"
    parent = os.path.basename(os.path.dirname(os.path.abspath(path)))
    if parent in ("de_DE", "de_DE_formal"):
        return "formal"
    if parent == "de":
        return "informal"
    return None


# --------------------------------------------------------------------------
# Regeln
# --------------------------------------------------------------------------

# Platzhalter laut agent-guideline.md 1.4.1. Die Reihenfolge der Alternativen
# zählt: %1$s ist ein printf-Platzhalter, nicht Qt-%1 plus "$s".
_PH_PRINTF = r"%(?:\d+\$)?(?:(?:ll|l|LL|L)[dDuU]|[sdfun@])"  # %s %1$s %n %@ %1$@ %ld %LLD %4$LD
_PH_PYTHON = r"%\(\w+\)(?:\.\d+)?[sdif]"  # %(name)s %(count)d %(size).1f
_PH_QT = r"%L?[1-9](?![\d$])|%N"  # Qt: %1 … %9, %L1, %N
_PH_BRACES = r"\{\{[A-Za-z0-9_.-]+\}\}|\{[A-Za-z0-9_.-]+\}"  # {{strength}} {user}
_PLACEHOLDER = re.compile(
    r"%[A-Z][A-Z0-9_]*%"  # %USERID% %EMAIL%
    rf"|{_PH_PRINTF}|{_PH_PYTHON}|{_PH_QT}|{_PH_BRACES}"
    r"|\|[A-Za-z0-9_.-]+\|"  # |...|
    r"|&(?:[A-Za-z][A-Za-z0-9]*|#\d+|#[xX][0-9A-Fa-f]+);"  # &...; (HTML-Entitäten)
    r"|\n\n|\\n\\n"  # Absatz: echt (aus PO-Escapes) oder als Text "\n\n"
)


def _placeholders(text: str) -> list[str]:
    # URLs ausblenden, sonst wird z. B. %2F in einer URL als Qt-Platzhalter %2 gelesen.
    return sorted(_PLACEHOLDER.findall(_URL.sub(" ", text)))

# Begriffe, die laut Beschluss anders geschrieben werden (falsch -> richtig).
TERMS = {
    r"\bTeamordner": "Team-Ordner",
    r"\bLinkvorschau": "Link-Vorschau",
    r"\bGastnutzer": "Gastbenutzer",
    # Groß-/Kleinschreibung beachten: Bezeichner wie "TrayAccountPopup" oder
    # "error_popup" bleiben unberührt.
    r"\bPop(?:-up|up|Up| up)": "Pop-Up",
    # Nur example.com/.org/.net sind für Beispiele reserviert (RFC 2606).
    r"(?i)\bbeispiel\.(?:de|com|org|net)\b": "example.org",
    # "handle carefully" meint den sorgfältigen Umgang mit Daten. "Sei vorsichtig"
    # allein bleibt erlaubt.
    r"(?i)\bvorsichtig(?:\s+zu)?\s+(?:behandel|behandl|handhab|verwalt|verarbeit)": "sorgfältig behandeln\" oder \"vertraulich behandeln",
    # GitHub und GitLab übersetzen ihre Plattformbegriffe nicht.
    r"(?i)\bpull-?(?:anfrage|anforderung)|\bpull request|\bzusammenführungs-?(?:anfrage|anforderung)|\bmerge-?(?:anfrage|anforderung)|\bmerge request": "Pull-Request\" bzw. \"Merge-Request",
}


# Eigennamen, Protokolle und Abkürzungen in offizieller Schreibweise
# (agent-guideline.md 1.5.2). Gesucht wird ohne Groß-/Kleinschreibung, gemeldet
# wird jede abweichende Schreibweise.
PROPER_NOUNS = (
    "WebDAV", "CalDAV", "CardDAV", "Nextcloud", "ownCloud", "GitHub", "GitLab", "macOS", "iOS",
    "SharePoint", "PeerTube", "LibreSign", "Elasticsearch", "OpenProject", "ONLYOFFICE",
    "JavaScript", "PostgreSQL", "MySQL", "MariaDB", "YouTube", "LinkedIn", "WhatsApp",
    "HTTPS", "HTTP", "PHP", "LDAP", "ID", "URL",
)
# Schreibweisen, die sich nicht nur in Groß-/Kleinschreibung unterscheiden.
PROPER_NOUN_VARIANTS = {
    r"Elastic[ -]Search": "Elasticsearch",
    r"OpenProjekt": "OpenProject",
}
_PROPER_NOUN = re.compile(
    r"(?<![\w.+/@-])(" + "|".join(PROPER_NOUNS) + r")(?=s?(?![\w]))", re.IGNORECASE
)
_PROPER_NOUN_CANONICAL = {name.lower(): name for name in PROPER_NOUNS}
# Klein geschrieben oft Schema oder Paketname ("http", "php-imagick"): nur melden,
# wenn die Quelle sie anders schreibt.
_PROPER_NOUN_ACRONYMS = {"HTTPS", "HTTP", "PHP", "LDAP"}
# Abkürzungen in Zusammensetzungen: "Benutzer-Id" -> "Benutzer-ID", "Server-Url" -> "Server-URL".
_COMPOUND_CANONICAL = {"id": "ID", "url": "URL"}
_ID_COMPOUND = re.compile(r"\b[A-ZÄÖÜ]\w*-((?i:id|url))(?=s?\b)")
# Bereiche, in denen die Schreibweise der Quelle gilt: Code, URLs, Pfade,
# Dateinamen, App-IDs, Platzhalter, Befehle in Markdown-Codeblöcken.
_CODE_SPAN = re.compile(
    r"```.*?```|`[^`]*`"
    r"|\b[a-z][a-z0-9+.-]*://\S*"
    r"|\S*/\S*|\S+@\S+"
    r"|\b[\w.-]+:[\w:.-]+"  # occ-Befehle (libresign:install), Host:Port
    r"|\{[^}]*\}|<[^>]*>"
    r"|\b[\w-]+\.(?:ini|php|js|json|xml|ya?ml|conf|log|txt|md|sh|py|cfg|com|org|net|io|de)\b"
    r"|\b\w+_\w+\b|(?<!\w)--?[a-z][\w-]*",
    re.S,
)


def _proper_noun_findings(src: str, tgt: str) -> Iterator[tuple[str, str, str]]:
    text = _CODE_SPAN.sub(" ", tgt)
    found = [(m.group(1), _PROPER_NOUN_CANONICAL[m.group(1).lower()]) for m in _PROPER_NOUN.finditer(text)]
    found += [
        (m.group(0), m.group(0)[: -len(m.group(1))] + _COMPOUND_CANONICAL[m.group(1).lower()])
        for m in _ID_COMPOUND.finditer(text)
    ]
    for pattern, preferred in PROPER_NOUN_VARIANTS.items():
        found += [(m.group(0), preferred) for m in re.finditer(r"\b" + pattern + r"\b", text, re.IGNORECASE)]
    for wrong, preferred in dict.fromkeys(f for f in found if f[0] != f[1]):
        if re.search(r"(?<![\w.+/@-])" + re.escape(wrong) + r"(?![^\W\d_])", src):
            # Steht so in der Quelle: im Code richtig, im Text ein Fehler der Quelle.
            if preferred in _PROPER_NOUN_ACRONYMS:
                continue
            yield HINT, "proper-noun", f"\"{wrong}\" steht so in der Quelle: im Text \"{preferred}\" schreiben und den Fehler der Quelle melden, in Code und Bezeichnern unverändert lassen"
        else:
            yield ERROR, "proper-noun", f"Schreibweise des Eigennamens: \"{preferred}\" statt \"{wrong}\""


# Nur Platzhalter, die für Wörter oder Zahlen stehen. Entitäten wie &nbsp; und
# %USERID% stehen oft direkt am Wort.
_GLUED_PLACEHOLDER = re.compile(rf"({_PH_PRINTF}|{_PH_PYTHON}|{_PH_QT}|{_PH_BRACES})(?=[^\W\d_])")

_DOUBLED_WORD = re.compile(r"\b([^\W\d_]+)\s+\1\b")
_DOUBLED_WORD_ALLOWED = {"der", "die", "das", "den", "dem", "des", "sie", "Sie"}

_OLD_SPELLING = re.compile(
    r"\b(?:[Dd]aß|[Mm]uß(?:t|te|ten)?|[Ll]äßt|[Uu]mfaßt\w*|\w*[Ss]chluß\w*|[Bb]ißchen|[Ww]ußte\w*|[Gg]ewußt"
    r"|[Ww]eisst?|[Aa]usser(?:dem|halb)?|[Ff]uss\w*|[Ss]trasse\w*|[Gg]rüsse\w*|[Ss]chliesslich)\b"
)

_URL = re.compile(r"https?://\S+")

_TIMES = re.compile(r"(?<!zum )(?<!zum )(?:\d+|%(?:\d+\$)?[dun]|\{[A-Za-z0-9_.-]+\})[  ][Mm]al\b")

_FORMAL_WORD = re.compile(r"\b(Sie|Ihnen|Ihr|Ihre[mnrs]?)\b")
_YOU = re.compile(r"(?i)\b(?:you|your|yours|yourself)\b")

# Häufige du-Imperative. Ohne Wörter, die auch Nomen oder Fortschrittsmeldungen
# sind ("Teile", "Stelle", "Lade …", "Speichere …").
_INFORMAL_IMPERATIVE = re.compile(
    r"(?<![\w-])(?:[Zz]eige|[Kk]licke|[Ww]ähle|[Gg]ib|[Öö]ffne|[Üü]berprüfe|[Pp]rüfe|[Vv]ersuche|[Gg]ehe|[Tt]ippe"
    r"|[Ff]üge|[Ss]chaue?|[Aa]ktiviere|[Dd]eaktiviere|[Bb]estätige|[Ee]rstelle|[Rr]ichte|[Bb]eachte|[Kk]ontaktiere"
    r"|[Nn]utze|[Vv]erwende)(?=\s+(?!Sie\b)\w)"
)
# Fortschrittsmeldungen ("Checking storage …" ➡️ "Prüfe Speicher …") sind 1. Person, kein Imperativ.
_PROGRESSIVE = re.compile(r"(?:^|[.:!?]\s+)(?:Status:\s+)?[A-Za-z]+ing\b")

# "das Token" (agent-guideline.md 1.5.1): männliche Artikel und Adjektivendungen vor
# "Token" oder einer Zusammensetzung. "der"/"den" kann auch Plural sein, daher Hinweis.
_TOKEN_MASCULINE = re.compile(
    r"(?<![\w-])(?!(?:Immer|Aber|Oder|Über|Hier|Wieder|Weiter|Später|Vorher)\b)"
    r"(?:(?:[Dd]er|[Dd]en|[Ee]inen|[Kk]einen|[Dd]einen|[Ii]hren|[Dd]ieser|[Dd]iesen|[A-ZÄÖÜ][a-zäöü]+er)"
    r"\s+(?:[a-zäöü][\w()]*(?:er|en)\s+)?"
    r"|(?:[Ee]in|[Kk]ein|[Dd]ein|[Ii]hr|[Ss]ein)\s+[a-zäöü][\w()]*er\s+)"
    r"[\w()-]*[Tt]oken\b(?![-\w])"
)
# Beispiel-Prompts an die KI (Assistant), agent-guideline.md 1.1: in de und de_DE
# ohne Anrede oder informell. Die Prüfung "informal-in-formal" entfällt für sie.
_AI_PROMPTS = frozenset({
    "Can you create a share link for me?",
    "Which actions can you do for me?",
    "Can you give me a route from Munich to Berlin using public transport?",
    "Create a scheduled task to send me the weather every morning",
    "Transcribe a media file for me",
    "Schedule an event for a Design meeting whenever I'm free tomorrow",
    "Create a deck card in my Project board in the todo stack for creating the presentation",
    "Send a request to the Assistant, for example: write a first draft of a presentation, give me suggestions for a presentation, write a draft reply to my colleague.",
})

# Fremdsprachige Wendungen in Anführungszeichen, z. B. "TVA non applicable – article 293 B du CGI".
_QUOTED_FOREIGN_DU = re.compile(r'"[^"\n]*\bdu\s+[A-Z]{2,}\b[^"\n]*"')


def _formal_address(text: str) -> tuple[bool, bool]:
    """Großgeschriebenes Sie/Ihnen/Ihr/Ihre als (mitten im Satz, am Satzanfang).

    Am Satzanfang ist die Großschreibung mehrdeutig ("Sie" = "they", "Ihr" =
    "her"/"their") und wird deshalb getrennt gemeldet.
    """
    inside = initial = False
    for match in _FORMAL_WORD.finditer(text):
        before = text[: match.start()].rstrip(" \"'(" + NBSP)
        if before and before[-1] not in ".!?:\n>":
            inside = True
        else:
            initial = True
    return inside, initial


def check_entry(entry: Entry, variant: str | None) -> Iterator[tuple[str, str, str]]:
    src, tgt = entry.source, entry.target

    # Regel 1 (readme): Platzhalter 1:1 übernehmen.
    src_ph, tgt_ph = _placeholders(src), _placeholders(tgt)
    # %n darf nur in der Singularform fehlen ("eine Datei" für "%n file").
    if entry.singular and "%n" not in tgt_ph:
        src_ph = [p for p in src_ph if p != "%n"]
    if [p for p in src_ph if p != "%n"] != [p for p in tgt_ph if p != "%n"]:
        yield ERROR, "placeholder", f"Platzhalter weichen ab: Quelle {src_ph}, Übersetzung {tgt_ph}"
    elif "%n" in tgt_ph and "%n" not in src_ph:
        yield ERROR, "placeholder", "Platzhalter %n steht nicht in der Quelle"
    elif "%n" in src_ph and "%n" not in tgt_ph:
        yield ERROR, "placeholder", "Platzhalter %n fehlt, er darf nur in der Singularform fehlen"

    glued_src = set(_GLUED_PLACEHOLDER.findall(src))
    glued = [
        m.group(1)
        for m in _GLUED_PLACEHOLDER.finditer(tgt)
        if m.group(1) not in glued_src
        and not (re.match(r"s\b", tgt[m.end():]) and re.search(re.escape(m.group(1)) + r"['’]s\b", src))
    ]
    if glued:
        yield ERROR, "placeholder-spacing", f"Platzhalter ohne Leerzeichen an ein Wort geklebt: {glued}"

    for match in _DOUBLED_WORD.finditer(tgt):
        if match.group(0) in src:
            continue
        severity = HINT if match.group(1) in _DOUBLED_WORD_ALLOWED else ERROR
        yield severity, "doubled-word", f"Doppeltes Wort: \"{match.group(0)}\""

    for match in _OLD_SPELLING.finditer(tgt):
        yield ERROR, "old-spelling", f"Alte oder Schweizer Rechtschreibung: \"{match.group(0)}\""

    if "­" in tgt and "­" not in src:
        yield ERROR, "soft-hyphen", "Weiches Trennzeichen (U+00AD) steht nicht in der Quelle"

    if "  " in tgt and "  " not in src:
        yield ERROR, "double-space", "Doppeltes Leerzeichen"

    if re.search(r" …|(?:[^\W\d_]|\}|%\d+)…(?!\w)", tgt):
        yield ERROR, "nbsp-ellipsis", "Vor \"…\" gehört ein geschütztes Leerzeichen (nbsp)"

    if any(
        m.group(1) != "%" or not _PLACEHOLDER.match(tgt, m.start(1))
        for m in re.finditer(r"(?:\d|\}|%(?:\d+\$)?[sdf]) (%|°|€)", tgt)
    ):
        yield ERROR, "nbsp-unit", "Zwischen Zahl und %, ° oder € gehört ein geschütztes Leerzeichen (nbsp)"

    if re.search(r"\b[zZ]\.[ \u202f]?B\.", tgt):
        yield ERROR, "z-b", "\"z. B.\" mit geschütztem Leerzeichen schreiben: \"z.\\u00a0B.\""

    if re.search(r"[„“”‚‘]", tgt):
        yield ERROR, "quotes", "Anführungszeichen wie im Englischen verwenden: \"Hallo\" statt „Hallo“"

    if re.search(r"(?i)master|slave", _URL.sub("", tgt)):
        yield ERROR, "master-slave", "Keine Formulierungen mit Master/Slave (z. B. \"Hauptpasswort\")"

    for pattern, preferred in TERMS.items():
        if re.search(pattern, tgt):
            yield ERROR, "term", f"Schreibweise laut Beschluss: \"{preferred}\""
    yield from _proper_noun_findings(src, tgt)

    if (
        re.search(r"(?i)\bgroup\s?folders?\b", src)
        and not re.search(r"(?i)\bteam\s?folders?\b", src)
        and re.search(r"Team-Ordner", tgt)
    ):
        yield ERROR, "term", "\"Group folder\" ist \"Gruppenordner\", nicht \"Team-Ordner\""

    # Nur mit "canvas" in der Quelle: "Fläche" ist sonst ein normales Wort. Die Wortgrenze
    # schließt "Oberfläche" und "Schaltfläche" aus.
    if re.search(r"(?i)\bcanvas(?:es)?\b", src) and re.search(
        r"(?i)leinw[aä]nd|\b(?:zeichen)?fläche|\bcanvas(?:es)?\b", tgt
    ):
        yield ERROR, "term", "\"Canvas\" ist \"Zeichenbereich\", nicht \"Leinwand\", \"Fläche\" oder \"Zeichenfläche\""

    # "erweitern" wird nicht gemeldet: Bei "expand the menu" (ausbauen) ist es richtig.
    if re.search(r"(?i)\bcollaps(?:e|es|ed|ing)\b", src) and re.search(r"(?i)zu(?:ge)?klapp|zusammen(?:ge)?klapp", tgt):
        yield ERROR, "term", "\"Collapse\" ist \"einklappen\", nicht \"zuklappen\" oder \"zusammenklappen\""
    if re.search(r"(?i)\bexpand(?:s|ed|ing)?\b", src) and re.search(r"(?i)auf(?:ge)?klapp|\bauf- oder", tgt):
        yield ERROR, "term", "\"Expand\" ist \"ausklappen\", nicht \"aufklappen\""

    if re.search(r"(?i)\baccess[\s-]?tokens?\b", src) and re.search(r"(?i)zugriffsschlüssel", tgt):
        yield ERROR, "term", "\"Access token\" ist \"Zugriffstoken\", nicht \"Zugriffsschlüssel\""

    if _TOKEN_MASCULINE.search(tgt):
        yield HINT, "token-article", "Artikel \"das\": \"das Token\", \"Ungültiges Zugriffstoken\""

    if _TIMES.search(tgt):
        yield ERROR, "times", "Mit Ziffer oder Platzhalter \"-mal\" schreiben: \"%n-mal\", \"3-mal\""

    if re.search(r"(?i)\busers?\b", src) and re.search(r"\b[Nn]utzer", tgt):
        yield HINT, "wording", "\"Benutzer\" statt \"Nutzer\", wenn ein Nextcloud-Konto gemeint ist"
    if re.search(r"(?i)\badministrator", src) and re.search(r"\bAdministrator(?:in(?:nen)?|en|s)?\b", tgt):
        yield HINT, "wording", "\"Administration\" statt \"Administrator\"/\"Administratorin\", für ein Konto \"Administrationskonto\""

    if re.search(r"(?i)\bwirklich", tgt) and not re.search(r"(?i)\breally\b|\btruly\b|\breal\b", src):
        yield HINT, "filler", "\"wirklich\" nicht hinzufügen, wenn es nicht in der Quelle steht"
    if re.search(r"(?i)\berfolgreich", tgt) and not re.search(r"(?i)\bsuccess", src):
        yield HINT, "filler", "\"erfolgreich\" nicht hinzufügen, wenn es nicht in der Quelle steht"

    if (
        re.search(r"(?i)\bwarning\b", src)
        and not re.search(r"(?i)security warning", src)
        and re.search(r"\bWarnung\b", tgt)
    ):
        yield HINT, "warning", "\"Warning\" mit \"Achtung\" übersetzen (Ausnahme: \"Sicherheitswarnung\")"

    if (
        re.search(r"(?i)\bconfigurations?\b", src)
        and not re.search(r"(?i)\bset ?up\b", src)
        and re.search(r"(?i)\beinrichtung\b", tgt)
    ):
        yield HINT, "configuration", "Nomen: \"Konfiguration\" statt \"Einrichtung\""

    if variant == "informal":
        inside, initial = _formal_address(tgt)
        if inside:
            yield ERROR, "formal-in-informal", "Formelle Anrede in der informellen Variante (de)"
        elif initial and _YOU.search(src):
            yield HINT, "formal-in-informal", "Sie/Ihr/Ihre am Satzanfang, und die Quelle spricht den Benutzer an: in de \"du\"/\"dein\""
    if variant == "formal" and src.strip() not in _AI_PROMPTS:
        text = _QUOTED_FOREIGN_DU.sub(" ", tgt)
        if re.search(r"(?i)(?<![\w@.-])(du|dich|dein(e[mnrs]?)?)(?![\w@-])", text):
            yield ERROR, "informal-in-formal", "Informelle Anrede in der formellen Variante (de_DE)"
        elif _INFORMAL_IMPERATIVE.search(text) and not _PROGRESSIVE.search(src):
            yield HINT, "informal-in-formal", "du-Imperativ in der formellen Variante (de_DE): \"Zeigen Sie\" statt \"Zeige\""


def check_file(path: str, variant: str | None = None) -> list[Finding]:
    variant = variant or detect_variant(path)
    findings = []
    for entry in load_entries(path):
        for severity, code, message in check_entry(entry, variant):
            findings.append(Finding(path, entry.line, severity, code, message, entry.target))
    return findings


def iter_files(paths: Iterable[str]) -> Iterator[str]:
    for path in paths:
        if os.path.isdir(path):
            for root, _dirs, files in os.walk(path):
                for name in sorted(files):
                    if name.endswith((".po", ".json")):
                        yield os.path.join(root, name)
        else:
            yield path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+", help=".po-/.json-Dateien oder Verzeichnisse")
    parser.add_argument("--variant", choices=("informal", "formal"), help="Sprachvariante erzwingen")
    parser.add_argument("--strict", action="store_true", help="Hinweise wie Fehler behandeln")
    parser.add_argument("--no-hints", action="store_true", help="Hinweise nicht ausgeben")
    args = parser.parse_args(argv)

    errors = hints = 0
    for path in iter_files(args.paths):
        try:
            findings = check_file(path, args.variant)
        except (OSError, ValueError, SyntaxError) as exc:
            print(f"{path}: kann nicht gelesen werden: {exc}", file=sys.stderr)
            return 2
        for finding in findings:
            if finding.severity == HINT:
                hints += 1
                if args.no_hints:
                    continue
            else:
                errors += 1
            print(finding.format())

    print(f"\n{errors} Fehler, {hints} Hinweise", file=sys.stderr)
    failed = errors + (hints if args.strict else 0)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
