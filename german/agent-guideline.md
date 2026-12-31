# 🤖 Arbeitsanweisung für Übersetzungs-Agenten (EN ➡️ DE)

Diese Datei sagt einem KI-Agenten, **wie** er Nextcloud-Strings übersetzt oder bestehende Übersetzungen korrigiert und **Was** gilt.

## 📜 1. Die Regeln für Nextcloud KI-Übersetzungen

### 1.1. Der Nextcloud-Tonfall: de (informell) vs. de_DE (formell)
Nextcloud unterscheidet strikt zwischen dem lockeren "du" (`de`) und dem geschäftlichen "Sie" (`de_DE`). KIs mischen das gerne innerhalb eines Satzes, wenn man sie nicht zwingt.
* **KI-Instruktion:** Die Variante wird per System-Prompt fest vorgegeben: für `de` "Verwende ausschließlich 'du' und niemals 'Sie'", für `de_DE` "Verwende ausschließlich 'Sie' und niemals 'du'".
* **Regel:** Keine passiv-aggressiven oder zu roboterhaften Formulierungen.
* **Hinweis:** Die direkte Anrede ("du"/"Sie") wo sinnvoll möglich ganz vermieden
  * `Do you want to delete this file?` ➡️ `Soll diese Datei gelöscht werden?` statt `Willst du …`/`Wollen Sie …`
* **Ausnahme: Prompts an die KI.** Beispiel-Prompts, die der Benutzer an die KI schickt (Assistant), sprechen die KI an, nicht den Benutzer. Sie werden in `de` **und** `de_DE` ohne Anrede übersetzt, wo das nicht geht informell ("du"), nie mit "Sie":
  * `Can you create a share link for me?` ➡️ `Erstelle einen Freigabelink für mich`
  * `Which actions can you do for me?` ➡️ `Welche Aktionen kannst du für mich ausführen?`
  * `Can you give me a route from Munich to Berlin using public transport?` ➡️ `Ich hätte gerne eine Verbindung von München nach Berlin mit öffentlichen Verkehrsmitteln`
  * Texte, in denen die KI oder die App den Benutzer anspricht ("What can I help you with today?"), bleiben in `de_DE` formell.
* Der Platzhalter "Hier wird nur de_DE verwendet" wird nicht mehr verwendet. Wird eine informelle Übersetzung angefertigt, darf sie **keine** formelle Anrede enthalten – kein Copy & Paste aus `de_DE`.

### 1.2. Variablen, Platzhalter & Code sind heilig
Nextcloud nutzt in seinen `.json`-, `.po`- und `.js`/`.vue`-Dateien verschiedenste Platzhalter (z. B. `%s`, `%1$s`, `{user}`, `{0}`). KIs neigen dazu, diese "mitzuübersetzen" oder im Satzbau so zu verschieben, dass der Code bricht.
* **KI-Instruktion:** Alle Platzhalter, HTML-Tags und Formatierungen müssen exakt 1:1 in die Ziel-Zeichenkette übernommen werden. 
* **Falsch:** `The file %s was deleted` ➡️ `Die Datei % s wurde gelöscht` (Leerzeichen hinzugefügt -> Syntax-Fehler!)
* **Richtig:** `Die Datei %s wurde gelöscht.`

### 1.3. Eingaben

Ohne diese Angaben übersetzt der Agent nicht, sondern fragt nach:

| Eingabe | Beispiel | Wozu |
|---|---|---|
| Sprachvariante | `de` oder `de_DE` | Anrede (Abschnitt 2) |
| App bzw. Ressource | `spreed`, `files_sharing`, `user_manual` | Bedeutung und Fachbegriffe |
| Quelltext mit Kontext | `msgctxt`, Kommentare, Fundstelle | Mehrdeutige Wörter wie "Share" |
| Pluralformen | `msgid_plural` | `%n` steht oft nur in der Pluralform |
| Vorhandene Übersetzungen der Ressource | heruntergeladene `.po`-Datei | Begriffe einheitlich halten |

* Kleinschreibung von "du" in `de` ist **beschlossen**. Der Agent schreibt neue Texte klein (`du`), wie in rund 98 % der vorhandenen Übersetzungen, ändert aber bestehendes "Du" nicht eigenmächtig.

### 1.4. Harte Regeln (Fehler blockieren die Übernahme)

#### 1.4.1 Platzhalter
* Jeder Platzhalter der Quelle steht genau so in der Übersetzung: `%s`, `%1$s`, `%(name)s`, `%n`, `{user}`, `{{strength}}`, `%@ `, `%LD `, `%LLD `, `%4$LD`, `%1$@`, `%1`, `%2`, `%3`, `%4`, `%5`, `%6`, `%N`, `%L1`, `%USERID%`, `%EMAIL%`, `|...|`, `&...;`, `\n\n`. Keine Umbenennung (`{name}` ≠ `{Name}`), keine Übersetzung (`{benutzer}`), nichts weglassen.
* `%n` darf nur in der **Singularform** fehlen (`Eine Datei`). In der Pluralform bleibt es. Steht `%n` nicht in der Quelle, steht es auch nicht in der Übersetzung.
* Leerzeichen um Platzhalter wie in der Quelle: `{count} aktiven`, nicht `{count}aktiven`. Ein angeklebtes Wort wird zur Laufzeit zu `5aktiven`.
* Ausnahme: englischer Genitiv `{user}'s` ➡️ deutscher Genitiv `{user}s` ist richtig.

#### 1.4.2 Markup
* HTML-Tags, Markdown, reStructuredText-Rollen (`:ref:`, `:doc:`, `:kbd:`, `:guilabel:`, `:menuselection:`), Link-Ziele `<…>` und URLs bleiben unverändert.
* Text **in** Rollen und `` ``…`` `` wird übersetzt, wenn er sichtbarer UI-Text ist (dann mit dem tatsächlichen deutschen UI-String), und bleibt englisch, wenn er Code, ein Befehl, ein Pfad oder ein Konfigurationsschlüssel ist.
* Markdown-Einrückungen (Listen, Codeblöcke) und zwei Leerzeichen vor einem Zeilenumbruch sind Syntax, keine doppelten Leerzeichen.

#### 1.4.3 Typografie

* **Anführungszeichen** wie im Englischen:  `"…"` statt `„…“`, auch wenn die Quelle `“…”` verwendet.
* **Geschütztes Leerzeichen (nbsp, `U+00A0`)**
  * vor der Ellipse: `Lade …` ➡️ `Lade` + nbsp + `…`
  * zwischen Zahl und Einheit bzw. Zeichen – immer, egal ob `%`, `°` oder `€`: `50` + nbsp + `%`
  * in "z. B.": `z.` + nbsp + `B.` – weder `z.B.` noch `z. B.` mit normalem Leerzeichen.
* Keine doppelten Leerzeichen. Tipp: Leerzeichen im Editor anzeigen lassen.

#### 1.4.4 Beschlossene Regeln

* `Achtung` statt `Warnung` als Dialogtitel, Hinweis ("Warning: …") und Callout-Stil; Stufen- und Typnamen wie Protokollstufe oder Status bleiben `Warnung`. `einrichten` statt `konfigurieren` (außer beim technischen Vorgang), keine Füllwörter wie `wirklich` oder `erfolgreich`, die nicht in der Quelle stehen.
* `Administration` statt `Administrator`/`Administratorin`, für ein einzelnes Konto `Administrationskonto`.
* `Benutzer` statt `Nutzer` und nicht `Benutzende`, aber nur für Nextcloud-Konten: `Privatnutzer`, `Mastodon-Konten`. Ausnahme: "guest user" in Talk ist immer `Gastbenutzer`, auch ohne Nextcloud-Konto.
* `Moderation` statt `Moderator`/`Moderatorin`,
* `Gruppenordner` für "group folder" und `Team-Ordner` für "Team folder": zwei verschiedene Dinge.
* `Thema` für "thread" in Talk, nicht `Thread`: `Themen`, `Thementitel`, `Themen-Benachrichtigungen`.
* `Zeichenbereich` für "canvas" in Whiteboard, nicht `Leinwand`, `Fläche` oder `Zeichenfläche`: `Zeichenbereiche`, `Organisations-Zeichenbereich`, `im Zeichenbereich`.
* `einklappen` / `ausklappen` für "collapse" / "expand", wenn ein Bereich, eine Liste oder Details ein- und ausgeblendet werden, nicht `zuklappen`, `zusammenklappen`, `aufklappen` oder `erweitern`: `Einklappen`, `eingeklappt`, `Klicken, um den Kommentar auszuklappen`.
* `Pop-Up` für "popup" und "pop-up", nicht `Popup` oder `Pop-up`: `Pop-Ups`, `Pop-Up-Fenster`.
* Beispieldomain `example.org`, auch wenn die Quelle `example.com` verwendet. Keine `beispiel.de` oder andere erfundene Domains: Sie sind nicht reserviert und können registriert werden.
* `ablösen` für "unpin" als Gegenstück zu `anheften` ("pin"), nicht `abheften`, `lösen` oder `Fixierung aufheben`: `Nachricht ablösen`, `abgelöst`.
* `sorgfältig behandeln` oder `vertraulich behandeln` für "handle carefully", nicht `vorsichtig behandeln`: Gemeint ist der sorgfältige Umgang mit Daten, nicht mit etwas Zerbrechlichem. Für Geheimnisse wie Tokens, Schlüssel und Passwörter `vertraulich behandeln`.
* Bei GitHub und GitLab bleiben die Plattformbegriffe englisch, weil die Dienste sie auch in ihrer deutschen Oberfläche nicht übersetzen: `Issue`, `Pull-Request`, `Merge-Request`, nicht `Thema`, `Problem`, `Pull-Anfrage` oder `Zusammenführungsanfrage`. Mit Bindestrich wie andere englische Zusammensetzungen: `GitHub-Issues`, `Offener Pull-Request`.
* `%n-mal`, `3-mal` statt `%n Mal`.
* Ein Bindestrich wird immer dann verwendet, wenn er das Wort schneller und besser erfassbar macht.

### 1.5. Rechtschreibung

| Fehlerart | Falsch | Richtig |
|---|---|---|
| Alte Rechtschreibung (ß nach kurzem Vokal) | `muß`, `mußt`, `umfaßte`, `Ausschlußmaske` | `muss`, `musst`, `umfasste`, `Ausschlussmaske` |
| Schweizer Schreibung (ss statt ß) | `weiss`, `Ausserdem`, `Fusszeile` | `weiß`, `Außerdem`, `Fußzeile` |
| Getrennt-/Zusammenschreibung | `Jedesmal`, `Wieviele`, `so lange` (Konjunktion), `zusammenmit` | `Jedes Mal`, `Wie viele`, `solange`, `zusammen mit` |
| Durchkopplung bei Namen | `Google Drive-Import` | `Google-Drive-Import` |
| Doppelte Wörter | `mit mit`, `an an`, `kann die die Verwaltung` | `mit`, `an`, `kann die Verwaltung` |
| Deklination | `die häufigsten geplante Zeiten`, `nicht unterstützen Syntax` | `die am häufigsten geplanten Zeiten`, `nicht unterstützten Syntax` |
| Fremdwörter | `Resourcen`, `lizensiert`, `Kontigent`, `Transskription`, `Websiten` | `Ressourcen`, `lizenziert`, `Kontingent`, `Transkription`, `Websites` |
| Client | `den Desktop-Clienten` | `den Desktop-Client` (Plural: `Clients`) |
| Fachbegriffe ohne gängige Übersetzung | `Entität-ID` | `Entity-ID` |
| Weiche Trennzeichen (U+00AD) | `syn­chro­ni­sie­rt` | keine einfügen, die nicht in der Quelle stehen |
| Kleinschreibung nach Klammer | `TOTP (Zeitbasiert)` | `TOTP (zeitbasiert)` |
| Nominalisierung | `Importierung` | `Import` |
| Interjektion | `Upps` | `Ups` |


#### 1.5.1 Wortwahl
| Englisch | Deutsch | Anmerkung |
|---|---|---|
| *(nicht in der Quelle)* | ~~wirklich~~, ~~erfolgreich~~ | Füllwörter nicht hinzufügen. `File saved` ➡️ `Datei gespeichert` |
| Warning | Achtung | nicht "Warnung" als Dialogtitel, Hinweis ("Warning: …", "WARNING!") und Callout-Stil ("Warning callout" ➡️ "Achtung-Textbox"). Stufen- und Typnamen neben "Info", "Error" usw. bleiben "Warnung": Protokollstufe (Debug / Info / Warning / Error), Status (Failing / Alert / Notice / Warning). Ausnahme: `Security warning` ➡️ `Sicherheitswarnung` |
| configure (Verb) | einrichten | "konfigurieren" nur beim technischen Vorgang, z. B. Konfigurationsdatei oder Datenbank |
| configuration (Nomen) | Konfiguration | nicht "Einrichtung" |
| Link preview | Link-Vorschau | (nicht Linkvorschau) |
| master / slave | – | keine Master/Slave-Formulierungen; `Master password` ➡️ `Hauptpasswort` |
| restrict | einschränken / beschränken | Entscheidung im Einzelfall, der Duden gibt keine klare Vorgabe |
| paused | angehalten / pausiert | kein fester Begriff; bei Musik "pausiert" |
| Smart Picker | Smart Picker | bleibt als Eigenname unübersetzt |
| user | Benutzer | nicht "Nutzer", nur für Nextcloud-Konten|
| guest user (Talk) | Gastbenutzer | nicht "Gastnutzer"; gilt auch für externe Gastbenutzer ohne Nextcloud-Konto. "guest" allein bleibt "Gast" |
| team folder | Team-Ordner | (nicht Teamordner) |
| group folder | Gruppenordner | eigenes Konzept neben "Team folder" ➡️ "Team-Ordner" (4.3), beide nicht vermischen |
| *n* times | `%n-mal`, `3-mal`, ausgeschrieben `dreimal` | nicht `%n Mal` oder `%n mal`; als Nomen aber `zum %n. Mal`, `zum ersten Mal` [Duden](https://www.duden.de/rechtschreibung/mal_zu_irgendeiner_Zeit) |
| popup, pop-up | Pop-Up | in `de` und `de_DE`, nicht "Popup" oder "Pop-up"; Plural "Pop-Ups", Zusammensetzungen "Pop-Up-Fenster", "Anmelde-Pop-Up". Bezeichner im Code (`TrayAccountPopup`) bleiben |
| thread (Talk) | Thema | nicht "Thread", in `de` und `de_DE`; Plural "Themen", Zusammensetzungen "Thementitel", "Themen-ID", "Themen-Benachrichtigungen" |
| canvas (Whiteboard) | Zeichenbereich | in `de` und `de_DE`, nicht "Leinwand", "Fläche" oder "Zeichenfläche" und nicht unübersetzt "Canvas"; Plural "Zeichenbereiche", Zusammensetzungen "Organisations-Zeichenbereich". Mit "im", nicht "auf dem": "Find text on canvas" ➡️ "Text im Zeichenbereich finden" |
| access token | Zugriffstoken | kein Schlüssel, also nicht "Zugriffsschlüssel"; Zusammensetzungen "OAuth-Zugriffstoken", "Standard-Zugriffstoken". "access key" bleibt "Zugriffsschlüssel" |
| token | das Token | Artikel "das" wie im [Duden](https://www.duden.de/rechtschreibung/Token), auch in allen Zusammensetzungen: "Ungültiges Zugriffstoken", "Persönliches Zugriffstoken", "das API-Token", "Das Token ist abgelaufen" |
| example.com, example.org | example.org | in `de` und `de_DE`, auch für "example.com"; nicht "beispiel.de", "beispiel.com" oder erfundene Domains wie "MeineNeueNextcloud.de", denn nur example.com/.org/.net sind für Beispiele reserviert ([RFC 2606](https://www.rfc-editor.org/rfc/rfc2606)). Subdomains und Adressen bleiben: `name@example.org`, `mail.example.org`, `https://example.org/pfad` |
| pin / unpin | anheften / ablösen | nicht "abheften", "lösen" oder "Fixierung aufheben"; "Unpin message" ➡️ "Nachricht ablösen", "Message unpinned" ➡️ "Nachricht abgelöst", "Until unpin" ➡️ "Bis zum Ablösen" |
| handle carefully | sorgfältig behandeln / sorgfältig verwalten; vertraulich behandeln | in `de` und `de_DE`, nicht "vorsichtig behandeln"; "vertraulich behandeln" für Geheimnisse wie Tokens, Schlüssel und Passwörter, "mit größter Sorgfalt verarbeiten" bei besonders kritischen Daten. "Be careful" allein bleibt "Vorsicht"/"vorsichtig sein" |
| issue, pull request, merge request (GitHub, GitLab) | Issue, Pull-Request, Merge-Request | in `de` und `de_DE`; nicht "Thema", "Problem", "Pull-Anfrage", "Pull-Anforderung" oder "Zusammenführungsanfrage". Plural "Issues", "Pull-Requests"; "Open issue" ➡️ "Offenes Issue", "Merged pull request" ➡️ "Zusammengeführter Pull-Request". "Issue" im Sinne von Problem bleibt "Problem" |
| blacklist, blocklist, deny list / whitelist, allowlist, allow list | Sperrliste / Zulassungsliste | in `de` und `de_DE`, nicht "Blacklist", "Blockierliste", "schwarze Liste", "Whitelist" oder "Erlaubnisliste"; Plural "Sperrlisten", "Zulassungslisten"; "Zulassungs- oder Sperrlisten". Bezeichner im Code (`_selectiveSyncBlackList`) bleiben |
| collapse / expand | einklappen / ausklappen | in `de` und `de_DE`, für alle Bereiche, Listen und Details, die ein- und ausgeblendet werden; nicht "zuklappen", "zusammenklappen", "aufklappen" oder "erweitern". Partizip "eingeklappt" / "ausgeklappt"; "Collapse" / "Expand" ➡️ "Einklappen" / "Ausklappen", "Click to expand comment" ➡️ "Klicken, um den Kommentar auszuklappen", "expanded or collapsed state" ➡️ "aus- oder eingeklappter Zustand". Bedeutet "expand" vergrößern oder ausbauen, bleibt es "erweitern": "expand the file options menu" ➡️ "das Menü der Dateioptionen erweitern" |

Produkt- und App-Namen werden wie im Original geschrieben (`Nextcloud`, `Zammad`, `Discourse`, `Recognize`).

#### 1.5.2 Eigennamen, Protokolle und Abkürzungen

Eigennamen werden in der offiziellen Schreibweise übernommen, mit genau dieser Groß- und Kleinschreibung. Sie werden nicht übersetzt oder eingedeutscht, auch nicht in Zusammensetzungen mit Bindestrich (`Nextcloud-Installation`, `PeerTube-Videos`).

| Falsch | Richtig |
|---|---|
| `WebDav`, `Webdav`, `webdav` | `WebDAV` |
| `CalDav`, `Caldav`, `caldav` | `CalDAV` |
| `CardDav`, `Carddav`, `carddav` | `CardDAV` |
| `NextCloud`, `nextcloud` | `Nextcloud` |
| `ownCLoud`, `Owncloud` | `ownCloud` |
| `Github`, `Gitlab` | `GitHub`, `GitLab` |
| `MacOS`, `IOS`, `Ios` | `macOS`, `iOS` |
| `Sharepoint` | `SharePoint` |
| `Peertube` | `PeerTube` |
| `Libresign` | `LibreSign` |
| `ElasticSearch`, `Elastic Search` | `Elasticsearch` |
| `OpenProjekt` | `OpenProject` (nicht eindeutschen) |
| `Onlyoffice`, `OnlyOffice` | `ONLYOFFICE` |
| `Javascript` | `JavaScript` |
| `Postgresql`, `PostgreSql`, `Mysql`, `MariaDb` | `PostgreSQL`, `MySQL`, `MariaDB` |
| `Youtube`, `Linkedin`, `Whatsapp` | `YouTube`, `LinkedIn`, `WhatsApp` |
| `http`, `https`, `php`, `ldap` im Fließtext | `HTTP`, `HTTPS`, `PHP`, `LDAP` |
| `Id`, `id`, `Ids`, `Benutzer-Id` | `ID`, `IDs`, `Benutzer-ID` (auch wenn die Quelle `id` oder `Id` schreibt) |
| `Url`, `url`, `Urls`, `Server-Url` | `URL`, `URLs`, `Server-URL` (nur diese Schreibweise, auch wenn die Quelle `url` oder `Url` schreibt) |

* **Prüfen:** Jeden Eigennamen der Übersetzung mit der Quelle vergleichen. Bei unbekannten Namen gilt die Schreibweise auf der Website des Herstellers oder Projekts.
* **Ausnahme Code und Technik:** In Befehlen, Pfaden, URLs, Dateinamen, App-IDs und Link-Protokollen bleibt die Schreibweise der Quelle, auch in Kleinbuchstaben: `php occ`, `/.well-known/caldav`, `zuliprc`, `web+nextcloudreddit`, `{id}`, `--id`, `user_id`, `{url}`, `overwrite.cli.url`. Solche Bezeichner werden nicht verändert, auch keine Leerzeichen einfügen (`"web+nextcloudreddit"-Links`, nicht `"web + nextcloudreddit" -Links`).
* **Fehler in der Quelle:** Ist der Name schon in der Quelle falsch geschrieben (z. B. `CalDav`, `Sharepoint`), verwendet die Übersetzung die richtige Schreibweise. Der Agent meldet den Fehler in der Quelle, damit er im Quellcode korrigiert wird.
* **Prüfskript:** `proper-noun` meldet die Namen aus der Tabelle (Abschnitt 2.1). Weitere Namen werden in `PROPER_NOUNS` in `tools/check_translations.py` ergänzt.

### 1.6. Bestehende Übersetzungen korrigieren

1. **Aktuelle Fassung laden.** Berichte und Listen veralten: Vor jeder Änderung die aktuelle Übersetzung von Transifex holen. Ist ein Fehler schon behoben oder der Text inzwischen anders, wird nichts geändert.
2. **Fremde Korrekturvorschläge prüfen, nicht übernehmen.** Ein Vorschlag ist ein Hinweis, keine Vorgabe. Im Bericht vom 13.11.2026 waren unter anderem diese Vorschläge falsch:
   * `%nkonfigurierten` ➡️ `konfigurierten` hätte einen Platzhalter gelöscht. Die Pluralquelle enthält `%n`, richtig ist `%n eingerichteten`.
   * `"name"` ➡️ `„{name}“` widerspricht Regel 4.2. Richtig ist `"{name}"`.
   * `Geplantzeiten` ➡️ `geplante Zeiten` und `Importierung` ➡️ `Import` ergeben im Satz ungrammatische Texte. Den **ganzen** String lesen, nicht nur das Wort ersetzen.
3. **Wortgrenzen beachten.** Ein Tippfehler kann Teil eines längeren Worts sein (`Kontigent` in `Speicherkontigents`), und ein Suchbegriff kann ein richtiges Wort treffen (`Singl` in `Single`).
4. **Umfang.** Geändert werden der gemeldete Fehler und Verstöße gegen beschlossene Regeln **im selben String** (Anführungszeichen, geschützte Leerzeichen, doppelte Leerzeichen, Anrede). Andere Strings werden nicht "nebenbei" überarbeitet.
5. **Pluralformen** immer gemeinsam ansehen und einheitlich halten.
6. **Übergabe:** Jede Änderung mit alter Fassung, neuer Fassung und Grund auflisten. Hochgeladene Agenten-Übersetzungen bleiben ungeprüft (unreviewed), bis ein Mensch sie freigibt.

### 1.7. Was der Agent nicht entscheidet

Diese Punkte sind offen oder nicht beschlossen. Der Agent übernimmt die vorhandene Schreibweise der Ressource und meldet den Fall, statt selbst zu entscheiden:

* "Remote", z. B. `Remote folder` – *Entfernter Ordner*, *Externer Ordner* oder *Remote-Ordner*?
* App-Namen wie *Collectives*
* "forbidden" (*unzulässig* oder *verboten*)
* "Federation" / "föderiert"
* Wiederholungen, die gewollt sein können, z. B. `Diese Regeln regeln den Zugriff`

## 1.8 Besonderheiten zur Benutzerdokumentation

URL auf Transifex: https://app.transifex.com/nextcloud/nextcloud-user-documentation/dashboard/

Diese basiert auf Sphinx, einem Dokumentationswerkzeug.
Projekt-URL: https://www.sphinx-doc.org/en/master/index.html inkl. Dokumentation

Die Benutzerdokumentation von Nextcloud gibt es nur in der formalen Variante `de_DE`.

Sphinx hat eine eigene Syntax. Die Syntax ink. Formatierung muss unbedingt beibehalten werden.

| Fehlerart | Falsch | Richtig |
|---|---|---|
| Falsche Formatierung in Übersetzung z. B. ``Text`` | "Text" | ``Text`` |
 
## 🔧 2. Automatische Prüfung
`tools/check_translations.py` prüft Übersetzungen auf die Regeln oben. Benötigt nur Python 3.9+ ohne weitere Pakete.

### 2.1 Prüfskript

Vor jeder Übernahme läuft `tools/check_translations.py` mit der richtigen Variante. Jeder **Fehler** wird behoben. Jeder **Hinweis** wird entweder behoben oder in der Übergabe begründet (z. B. "die die" in einem Relativsatz ist korrekt).

```bash
# Nextcloud-l10n-Dateien (Variante wird aus dem Dateinamen erkannt: de = informell, de_DE = formell)
python3 tools/check_translations.py path/to/server/apps/files/l10n/de.json path/to/server/apps/files/l10n/de_DE.json

# .po-Dateien aus Transifex oder ganze Verzeichnisse
python3 tools/check_translations.py --variant formal translations/

# Tests
python3 -m unittest discover -s tests
```

| Code | Stufe | Regel |
|---|---|---|
| `placeholder` | Fehler | Platzhalter (`%s`, `%1$s`, `%(name)s`, `%n`, `{user}`) wie in der Quelle (Regel 1); `%n` nur, wenn es in der Quelle steht, und es darf nur in der Singularform fehlen |
| `nbsp-ellipsis` | Fehler | nbsp vor "…", auch wenn das Leerzeichen ganz fehlt ("Lade…"); "…" ohne Wort davor ist ausgenommen (Menüsymbol "(…)", "@…") |
| `nbsp-unit` | Fehler | nbsp zwischen Zahl und `%`, `°`, `€`; Platzhalter wie `%1 %2` oder `%1$s %2$s` sind ausgenommen |
| `z-b` | Fehler | "z.&nbsp;B." mit nbsp |
| `quotes` | Fehler | keine deutschen Anführungszeichen |
| `double-space` | Fehler | keine doppelten Leerzeichen |
| `master-slave` | Fehler | keine Master/Slave-Formulierungen |
| `term` | Fehler | Team-Ordner, Link-Vorschau, Gastbenutzer (nicht "Gastnutzer"), Pop-Up (nicht "Popup"/"Pop-up"), example.org (nicht "beispiel.de"), sorgfältig/vertraulich behandeln (nicht "vorsichtig behandeln"), Pull-Request/Merge-Request (nicht "Pull-Anfrage"/"Zusammenführungsanfrage"); "group folder" nicht als "Team-Ordner"; "canvas" als "Zeichenbereich" (nicht "Leinwand", "Fläche", "Zeichenfläche" oder "Canvas"); "collapse" als "einklappen" (nicht "zuklappen"/"zusammenklappen"), "expand" nicht als "aufklappen" |
| `token-article` | Hinweis | "der Token", "einen Token", "Ungültiger Token" statt "das Token"; "der"/"den" kann auch Plural sein ("Anzahl der Token") |
| `times` | Fehler | `%n-mal` statt `%n Mal` oder `%n mal` |
| `wording` | Hinweis | "Benutzer" statt "Nutzer", wenn die Quelle "user" enthält; "Administration" bzw. "Administrationskonto" statt "Administrator(in)" |
| `formal-in-informal` | Fehler | "Sie/Ihnen/Ihr/Ihre" mitten im Satz in `de`; am Satzanfang nur Hinweis und nur, wenn die Quelle "you/your" enthält ("Sie" kann auch "they" sein) |
| `informal-in-formal` | Fehler | "du/dich/dein" in `de_DE` (nicht in zitierten fremdsprachigen Wendungen wie "… du CGI"); häufige du-Imperative ("Zeige", "Klicke", "Wähle") als Hinweis, außer bei Fortschrittsmeldungen ("Checking …" ➡️ "Prüfe …"). Bekannte Prompts an die KI aus 1.1 (Liste `_AI_PROMPTS`) sind ausgenommen |
| `filler` | Hinweis | "wirklich"/"erfolgreich" ohne Entsprechung in der Quelle |
| `warning` | Hinweis | "Warning" ➡️ "Achtung"; bei Stufen- und Typnamen (Protokollstufe, Status) ist "Warnung" richtig |
| `configuration` | Hinweis | "Konfiguration" statt "Einrichtung" |
| `placeholder-spacing` | Fehler | Platzhalter nicht an ein Wort kleben, wenn die Quelle ein Leerzeichen hat (Genitiv `{user}s` erlaubt) |
| `doubled-word` | Fehler | doppeltes Wort ("mit mit"); bei Artikeln und "sie" nur Hinweis, da Relativsätze ("die die") korrekt sein können |
| `old-spelling` | Fehler | alte oder Schweizer Schreibung ("muß", "weiss", "Fusszeile") |
| `soft-hyphen` | Fehler | weiches Trennzeichen (U+00AD), das nicht in der Quelle steht |
| `proper-noun` | Fehler | Eigennamen, Protokolle und Abkürzungen aus 1.5.2 in offizieller Schreibweise (`WebDAV`, `PeerTube`, `macOS`); Code, URLs, Pfade, Dateinamen und `occ`-Befehle sind ausgenommen. Steht die falsche Schreibweise schon in der Quelle, nur Hinweis |

Hinweise sind Kandidaten zur manuellen Prüfung. Mit `--strict` führen auch sie zu Exit-Code 1, mit `--no-hints` werden sie ausgeblendet.

## 🔗 3. Links zu einem String auf Transifex

Berichte, Issues und Übergaben verlinken jeden genannten String im Transifex-Editor, damit ein Mensch ihn mit einem Klick prüfen kann.

### 3.1 Aufbau

```
https://app.transifex.com/nextcloud/nextcloud/translate/#<sprache>/<ressource>/1?q=<filter>
```

| Teil | Inhalt | Beispiel |
|---|---|---|
| `<sprache>` | Sprachcode | `de` oder `de_DE` |
| `<ressource>` | Slug der Ressource, wie in der API | `agora`, `assistant`, `spreed` |
| `1` | **Pflicht.** Eine beliebige Zahl nach dem Slug | `1` |
| `<filter>` | Suchfilter, URL-kodiert (3.2) | `translation_text%3AFreigabe%20von%20Anfragen` |

* **Ohne die Zahl** (`…/#de/spreed/?q=…`) zeigt Transifex die Auswahl "Ressource auswählen" statt des Editors. Der Link ist dann nutzlos.
* Projekt-Slug für die Apps ist `nextcloud/nextcloud`. Die Benutzerdokumentation ist ein eigenes Projekt (`nextcloud/nextcloud-user-documentation`, siehe 1.8).

### 3.2 Filter

Ein Link öffnet eine **Suche**, keinen einzelnen String: Die API (v3) liefert nur String-Hashes, nicht die numerischen IDs des Editors. Der Filter muss deshalb genau einen String treffen.

* `translation_text:<text>` sucht in der Übersetzung. **Bevorzugt**, getestet.
* `text:<text>` sucht im englischen Quelltext. Nur für unübersetzte Strings verwenden; dieser Filter ist nicht getestet.
* **Suchtext wählen:** ein kurzes, eindeutiges Stück aus dem String, ohne Platzhalter, HTML, geschützte Leerzeichen, "…" oder Anführungszeichen. Vor dem Verlinken mit den von Transifex geladenen Strings prüfen, dass das Stück nur in **einem** String der Ressource und Sprache vorkommt.
* **Nach einer Änderung** mit dem **neuen** Text verlinken; der alte findet nichts mehr.
* **URL-Kodierung** des ganzen Filters, z. B. mit `urllib.parse.quote(filter, safe="")`: `:` ➡️ `%3A`, Leerzeichen ➡️ `%20`, `"` ➡️ `%22`, Umlaute als UTF-8 (`ä` ➡️ `%C3%A4`).

### 3.3 Beispiel

String aus `agora`, Übersetzung "Freigabe von Anfragen global aktivieren, standardmäßig haben …":

* `de`: `https://app.transifex.com/nextcloud/nextcloud/translate/#de/agora/1?q=translation_text%3AFreigabe%20von%20Anfragen%20global`
* `de_DE`: `https://app.transifex.com/nextcloud/nextcloud/translate/#de_DE/agora/1?q=translation_text%3AFreigabe%20von%20Anfragen%20global`
