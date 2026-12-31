import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

import check_translations as ct  # noqa: E402

NBSP = " "


def codes(source, target, variant=None):
    return {code for _sev, code, _msg in ct.check_entry(ct.Entry(source, target, 1), variant)}


def severities(source, target, variant=None):
    return {(sev, code) for sev, code, _msg in ct.check_entry(ct.Entry(source, target, 1), variant)}


class RuleTests(unittest.TestCase):
    def test_clean_string_has_no_findings(self):
        self.assertEqual(codes("Loading …", f"Lade{NBSP}…"), set())

    def test_placeholder_mismatch(self):
        self.assertIn("placeholder", codes("The file %s was deleted", "Die Datei % s wurde gelöscht"))
        self.assertIn("placeholder", codes("Hello {user}", "Hallo {benutzer}"))
        self.assertNotIn("placeholder", codes("{a} and {b}", "{b} und {a}"))

    def test_placeholder_ios(self):
        self.assertIn("placeholder", codes("You are using %@ of %@", "Du verwendest %@ von"))
        self.assertIn("placeholder", codes("%1$@ to %2$@", "%1$@ bis %2$s"))
        self.assertNotIn("placeholder", codes("%1$@ to %2$@", "%2$@ bis %1$@"))
        self.assertIn("placeholder", codes("%ld files", "%d Dateien"))
        self.assertIn("placeholder", codes("%LLD items", "%LD Elemente"))
        self.assertNotIn("placeholder", codes("%LLD items", "%LLD Elemente"))
        self.assertIn("placeholder", codes("%4$LD left", "%4$D übrig"))
        self.assertNotIn("placeholder", codes("%3$@ has %4$LD files", "%4$LD Dateien bei %3$@"))

    def test_placeholder_qt(self):
        self.assertIn("placeholder", codes("%1 of %2", "%1 von %3"))
        self.assertNotIn("placeholder", codes("%1 of %2", "%2 von %1"))
        self.assertIn("placeholder", codes("Syncing %1 files (%2 left)", "Synchronisiere %1 Dateien"))
        self.assertNotIn("placeholder", codes("%4, %5 and %6", "%4, %5 und %6"))
        self.assertIn("placeholder", codes("%L1 MB", "%1 MB"))
        self.assertIn("placeholder", codes("%N files", "%n Dateien"))
        self.assertNotIn("placeholder", codes("%N files", "%N Dateien"))
        # %1$s ist ein printf-Platzhalter, kein Qt-%1
        self.assertIn("placeholder", codes("%1$s of %2$s", "%1 von %2"))
        # URL-kodierte Zeichen sind keine Platzhalter
        self.assertNotIn("placeholder", codes("See https://example.com/a%2Fb", "Siehe https://example.com/a%2Fb"))
        self.assertNotIn("placeholder", codes("Open https://example.com/?q=a%20b", "Öffne die Seite"))

    def test_placeholder_tokens(self):
        self.assertIn("placeholder", codes("Hello %USERID%", "Hallo %BENUTZER%"))
        self.assertNotIn("placeholder", codes("Hello %USERID%", "Hallo %USERID%"))
        self.assertIn("placeholder", codes("Sent to %EMAIL%", "An %EMAIL gesendet"))
        self.assertNotIn("placeholder", codes("%USERID% (%EMAIL%)", "%EMAIL% (%USERID%)"))
        self.assertIn("placeholder", codes("Click |link| to continue", "Klicke auf |Link|, um fortzufahren"))
        self.assertNotIn("placeholder", codes("Click |link| to continue", "Klicke auf |link|, um fortzufahren"))
        self.assertIn("placeholder", codes("Terms&nbsp;of&nbsp;use", "Nutzungsbedingungen"))
        self.assertIn("placeholder", codes("A &amp; B", "A & B"))
        self.assertNotIn("placeholder", codes("A &amp; B", "A &amp; B"))
        self.assertNotIn("placeholder", codes("&#169; Nextcloud", "&#169; Nextcloud"))

    def test_placeholder_python(self):
        self.assertIn("placeholder", codes("Signed off as %(name)s", "Abgezeichnet als"))
        self.assertIn("placeholder", codes("Signed off as %(name)s", "Abgezeichnet als %(Name)s"))
        self.assertIn("placeholder", codes("Signed off as %(name)s", "Abgezeichnet als %(name)"))
        self.assertIn("placeholder", codes("%(count)d apps", "%(count)s Apps"))
        self.assertNotIn("placeholder", codes("%(app)s by %(name)s", "%(name)s: %(app)s"))
        self.assertIn("placeholder-spacing", codes("%(count)s apps", "%(count)sApps"))
        self.assertNotIn("placeholder-spacing", codes("%(name)s's apps", "%(name)ss Apps"))
        self.assertNotIn("nbsp-unit", codes("Nextcloud 34 %(name)s", "Nextcloud 34 %(name)s"))

    def test_placeholder_n_missing(self):
        # Nur die Singularform darf %n weglassen
        self.assertIn("placeholder", codes("%n files", "Dateien"))
        singular = ct.Entry("%n file", "Eine Datei", 1, singular=True)
        self.assertEqual(list(ct.check_entry(singular, None)), [])
        other_missing = ct.Entry("%n file in {folder}", "Eine Datei", 1, singular=True)
        self.assertIn("placeholder", {code for _sev, code, _msg in ct.check_entry(other_missing, None)})

    def test_placeholder_paragraph_break(self):
        self.assertIn("placeholder", codes("First.\n\nSecond.", "Erstens. Zweitens."))
        self.assertIn("placeholder", codes("First.\n\nSecond.", "Erstens.\nZweitens."))
        self.assertNotIn("placeholder", codes("First.\n\nSecond.", "Erstens.\n\nZweitens."))
        self.assertIn("placeholder", codes("First.\\n\\nSecond.", "Erstens. Zweitens."))
        self.assertNotIn("placeholder", codes("First.\\n\\nSecond.", "Erstens.\\n\\nZweitens."))

    def test_placeholder_spacing_new_placeholders(self):
        self.assertIn("placeholder-spacing", codes("%@ files", "%@Dateien"))
        self.assertIn("placeholder-spacing", codes("%1 files", "%1Dateien"))
        self.assertIn("placeholder-spacing", codes("%ld files", "%ldDateien"))
        self.assertNotIn("placeholder-spacing", codes("%1 files", "%1 Dateien"))
        self.assertNotIn("placeholder-spacing", codes("Terms&nbsp;of&nbsp;use", "Nutzungs&nbsp;bedingungen&nbsp;x"))
        self.assertNotIn("placeholder-spacing", codes("Hello %USERID%", "Hallo %USERID%"))

    def test_nbsp_before_ellipsis(self):
        self.assertIn("nbsp-ellipsis", codes("Loading …", "Lade …"))
        self.assertNotIn("nbsp-ellipsis", codes("Loading …", f"Lade{NBSP}…"))

    def test_missing_space_before_ellipsis(self):
        for text in ("Lade…", "Lade {name}…", "Lade %1…", "Lade %s…"):
            self.assertIn("nbsp-ellipsis", codes(text, text), text)

    def test_ellipsis_without_preceding_word(self):
        for text in ("Im Menü ``…``", "Aktionsmenü (**…**)", "X-Handle @…", 'Nachricht "… Termin"', "1…5", "a…z"):
            self.assertNotIn("nbsp-ellipsis", codes(text, text), text)

    def test_nbsp_before_units(self):
        for unit in ("%", "°", "€"):
            self.assertIn("nbsp-unit", codes("x", f"50 {unit}"))
            self.assertNotIn("nbsp-unit", codes("x", f"50{NBSP}{unit}"))
        self.assertIn("nbsp-unit", codes("{percent}%", "{percent} %"))
        self.assertIn("nbsp-unit", codes("%1 %", "%1 %"))

    def test_nbsp_unit_ignores_placeholders(self):
        self.assertNotIn("nbsp-unit", codes("%1 %2 …", f"%1 %2{NBSP}…"))
        self.assertNotIn("nbsp-unit", codes('Expected 204, but received "%1 %2".', '204 erwartet, aber "%1 %2" erhalten.'))
        self.assertNotIn("nbsp-unit", codes("Today is: %1$s %2$s %3$s", "Heute ist: %1$s %2$s %3$s"))
        self.assertNotIn("nbsp-unit", codes("%s %s", "%s %s"))

    def test_z_b(self):
        self.assertIn("z-b", codes("e.g. Foo", "z.B. Foo"))
        self.assertIn("z-b", codes("e.g. Foo", "z. B. Foo"))
        self.assertNotIn("z-b", codes("e.g. Foo", f"z.{NBSP}B. Foo"))

    def test_quotes(self):
        self.assertIn("quotes", codes('"Hello"', "„Hallo“"))
        self.assertNotIn("quotes", codes('"Hello"', '"Hallo"'))

    def test_master_slave(self):
        self.assertIn("master-slave", codes("Master password", "Masterpasswort"))
        self.assertNotIn("master-slave", codes("Master password", "Hauptpasswort"))

    def test_terms(self):
        self.assertIn("term", codes("Team folder", "Teamordner"))
        self.assertIn("term", codes("Link preview", "Linkvorschau"))
        self.assertNotIn("term", codes("Team folder", "Team-Ordner"))

    def test_example_domain_term(self):
        self.assertIn("term", codes("name@example.org", "name@beispiel.de"))
        self.assertIn("term", codes("https://matrix.example.com", "https://matrix.beispiel.com"))
        self.assertIn("term", codes("e.g. https://example.org", "z.\u00a0B. https://Beispiel.org"))
        self.assertNotIn("term", codes("name@example.com", "name@example.org"))
        self.assertNotIn("term", codes("For example", "Zum Beispiel"))
        self.assertNotIn("term", codes("Example: test", "Beispiel. Test"))

    def test_handle_carefully_term(self):
        self.assertIn("term", codes("This token must be handled carefully.", "Dieses Token muss vorsichtig behandelt werden."))
        self.assertIn("term", codes("Handle the key carefully", "Den Schlüssel vorsichtig verwalten"))
        self.assertNotIn("term", codes("This token must be handled carefully.", "Dieses Token muss vertraulich behandelt werden."))
        self.assertNotIn("term", codes("Be careful when deleting.", "Sei vorsichtig beim Löschen."))

    def test_pull_request_term(self):
        self.assertIn("term", codes("Open pull request", "Offene Pull-Anfrage"))
        self.assertIn("term", codes("GitLab merge requests", "GitLab-Zusammenführungsanfragen"))
        self.assertIn("term", codes("GitHub pull requests", "GitHub Pull Requests"))
        self.assertNotIn("term", codes("Open pull request", "Offener Pull-Request"))
        self.assertNotIn("term", codes("GitLab merge requests", "GitLab-Merge-Requests"))

    def test_pop_up_term(self):
        self.assertIn("term", codes("Use a popup to authenticate", "Popup zur Authentifizierung verwenden"))
        self.assertIn("term", codes("Use a pop-up to authenticate", "Pop-up zur Authentifizierung verwenden"))
        self.assertIn("term", codes("Please allow pop-up windows.", "Bitte Pop-up-Fenster erlauben."))
        self.assertIn("term", codes("please allow popups", "bitte Pop-ups erlauben"))
        self.assertIn("term", codes("Authorization pop-up closed", "Anmelde-Pop-up wurde geschlossen"))
        self.assertIn("term", codes("Show popup", "PopUp anzeigen"))
        self.assertNotIn("term", codes("Use a popup to authenticate", "Pop-Up zur Authentifizierung verwenden"))
        self.assertNotIn("term", codes("please allow popups", "bitte Pop-Ups erlauben"))
        self.assertNotIn("term", codes("Authorization pop-up closed", "Anmelde-Pop-Up wurde geschlossen"))
        self.assertNotIn("term", codes("TrayAccountPopup", "TrayAccountPopup"))
        self.assertNotIn("term", codes("error_popup", "error_popup"))

    def test_canvas_term(self):
        self.assertIn("term", codes("Upload canvas", "Leinwand hochladen"))
        self.assertIn("term", codes("Canvases", "Leinwände"))
        self.assertIn("term", codes("Organization canvas deleted.", "Organisations-Leinwand gelöscht."))
        self.assertIn("term", codes("Find text on canvas", "Text auf Fläche finden"))
        self.assertIn("term", codes("Canvases", "Zeichenflächen"))
        self.assertIn("term", codes("Select an item on canvas", "Ein Element auf Canvas auswählen"))
        self.assertNotIn("term", codes("Upload canvas", "Zeichenbereich hochladen"))
        self.assertNotIn("term", codes("Canvases", "Zeichenbereiche"))
        self.assertNotIn("term", codes("Organization canvas deleted.", "Organisations-Zeichenbereich gelöscht."))
        self.assertNotIn("term", codes("Canvas button", "Schaltfläche für den Zeichenbereich"))
        # Ohne "canvas" in der Quelle bleiben die Wörter erlaubt.
        self.assertNotIn("term", codes("Area", "Fläche"))
        self.assertNotIn("term", codes("Projection screen", "Leinwand"))

    def test_collapse_expand_term(self):
        self.assertIn("term", codes("Collapse", "Zuklappen"))
        self.assertIn("term", codes("Collapse details", "Details zusammenklappen"))
        self.assertIn("term", codes("Expand row", "Zeile aufklappen"))
        self.assertIn("term", codes("Could not save the expanded or collapsed state", "Der auf- oder zugeklappte Zustand konnte nicht gespeichert werden"))
        self.assertNotIn("term", codes("Collapse", "Einklappen"))
        self.assertNotIn("term", codes("Expand row", "Zeile ausklappen"))
        self.assertNotIn("term", codes("Show unread conversations under collapsed tags", "Ungelesene Unterhaltungen unter eingeklappten Schlagworten anzeigen"))
        self.assertNotIn("term", codes("Could not save the expanded or collapsed state", "Der aus- oder eingeklappte Zustand konnte nicht gespeichert werden"))
        # "erweitern" bleibt erlaubt, wenn "expand" ausbauen bedeutet.
        self.assertNotIn("term", codes("Scripting tool which allows administrators to expand the file options menu.", "Skripting-Tool, mit dem die Administration das Menü der Dateioptionen erweitern kann."))
        # Ohne "collapse"/"expand" in der Quelle bleiben die Wörter erlaubt.
        self.assertNotIn("term", codes("Fold the laptop", "Den Laptop zuklappen"))

    def test_guest_user_term(self):
        self.assertIn("term", codes("external guest users", "externe Gastnutzer"))
        self.assertIn("term", codes("for guest users", "für Gastnutzern"))
        self.assertIn("term", codes("Talk guest user", "Talk-Gastnutzer"))
        self.assertNotIn("term", codes("external guest users", "externe Gastbenutzer"))
        self.assertNotIn("term", codes("Guests", "Gäste"))
        self.assertNotIn("term", codes("Reddit user", "Reddit-Nutzer"))

    def test_proper_nouns(self):
        cases = [
            ("Sync via WebDAV", "Über WebDav synchronisieren", "WebDAV"),
            ("CalDAV and CardDAV", "Caldav und carddav", "CalDAV"),
            ("Your Nextcloud setup", "Deine NextCloud-Installation", "Nextcloud"),
            ("macOS is not supported", "MacOS wird nicht unterstützt", "macOS"),
            ("Enable searching for PeerTube videos", "Suche nach Peertube-Videos aktivieren", "PeerTube"),
            ("GitHub version:", "Github-Version:", "GitHub"),
            ("SharePoint Backend", "Sharepoint-Backend", "SharePoint"),
            ("Adding credentials over HTTP is insecure", "Zugangsdaten über http sind unsicher", "HTTP"),
            ("no valid OpenProject instance", "keine gültige OpenProjekt-Instanz", "OpenProject"),
            ("Elasticsearch", "Elastic Search", "Elasticsearch"),
        ]
        for source, target, preferred in cases:
            with self.subTest(target=target):
                self.assertIn(("error", "proper-noun"), severities(source, target))
                findings = [m for _s, c, m in ct.check_entry(ct.Entry(source, target, 1), None) if c == "proper-noun"]
                self.assertIn(f'"{preferred}"', findings[0])
        for source, target in [
            ("Sync via WebDAV", "Über WebDAV synchronisieren"),
            ("PeerTube videos", "PeerTube-Videos"),
            ("Your Nextcloud's apps", "Die Apps deiner Nextclouds"),
            ("CalDAV and CardDAV", "CalDAV und CardDAV"),
        ]:
            self.assertNotIn("proper-noun", codes(source, target))

    def test_proper_nouns_in_code_and_identifiers(self):
        for source, target in [
            ("Default path (/.well-known/caldav)", "Standardpfad (/.well-known/caldav)"),
            ("See https://github.com/nextcloud", "Siehe https://github.com/nextcloud"),
            ('Open "web+nextcloudreddit" links', '"web+nextcloudreddit"-Links öffnen'),
            ("Run `php occ maintenance:repair`", "`php occ maintenance:repair` ausführen"),
            ("Run occ libresign:install --java", "occ libresign:install --java ausführen"),
            ("Copy the values from the zuliprc file", "Die Werte aus der zuliprc-Datei kopieren"),
            ("Mail: {email}", "E-Mail: {email}"),
            ("e.g. nextcloud-appapi-dsp:2375", "z. B. nextcloud-appapi-dsp:2375"),
            ("Enable https", "https aktivieren"),
            ('Scheme must be "http" or "https"', 'Schema muss "http" oder "https" sein'),
        ]:
            with self.subTest(target=target):
                self.assertNotIn("proper-noun", codes(source, target))

    def test_proper_noun_id(self):
        self.assertIn(("error", "proper-noun"), severities("Enter the ID", "Die Id eingeben"))
        self.assertIn(("error", "proper-noun"), severities("Invalid IDs", "Ungültige ids"))
        self.assertIn(("error", "proper-noun"), severities("App id", "App-Id"))
        self.assertIn(("error", "proper-noun"), severities("Account ID", "Konto-id"))
        findings = [m for _s, c, m in ct.check_entry(ct.Entry("App id", "App-Id", 1), None) if c == "proper-noun"]
        self.assertIn('"App-ID"', findings[0])
        # Quelle schreibt "id"/"Id": nur Hinweis
        self.assertIn(("hint", "proper-noun"), severities("Enter the id", "Die id eingeben"))
        self.assertIn(("hint", "proper-noun"), severities("Cloud Login-Id", "Cloud Login-Id"))
        for source, target in [
            ("Enter the id", "Die ID eingeben"),
            ("Account ID", "Konto-ID"),
            ("Invalid IDs", "Ungültige IDs"),
            ("Object {id} not found", "Objekt {id} nicht gefunden"),
            ("Run occ user:info --id", "occ user:info --id ausführen"),
            ("Missing user_id", "user_id fehlt"),
            ("Ideas", "Ideen"),
        ]:
            with self.subTest(target=target):
                self.assertNotIn("proper-noun", codes(source, target))

    def test_proper_noun_url(self):
        for source, target, preferred in [
            ("Enter a URL", "Eine Url eingeben", "URL"),
            ("Enter a URL", "Eine url eingeben", "URL"),
            ("Invalid URLs", "Ungültige Urls", "URL"),
            ("Server URL", "Server-Url", "Server-URL"),
            ("Server URL", "Server-url", "Server-URL"),
        ]:
            with self.subTest(target=target):
                self.assertIn(("error", "proper-noun"), severities(source, target))
                findings = [m for _s, c, m in ct.check_entry(ct.Entry(source, target, 1), None) if c == "proper-noun"]
                self.assertIn(f'"{preferred}"', findings[0])
        self.assertIn(("hint", "proper-noun"), severities("Enter the url", "Die url eingeben"))
        for source, target in [
            ("Enter a URL", "Eine URL eingeben"),
            ("Invalid URLs", "Ungültige URLs"),
            ("Server URL", "Server-URL"),
            ("Enter the url", "Die URL eingeben"),
            ("Open {url}", "{url} öffnen"),
            ("Set overwrite.cli.url", "overwrite.cli.url setzen"),
            ("Missing base_url", "base_url fehlt"),
            ("See https://example.com/url", "Siehe https://example.com/url"),
        ]:
            with self.subTest(target=target):
                self.assertNotIn("proper-noun", codes(source, target))

    def test_proper_nouns_misspelled_in_source(self):
        # Fehler der Quelle: nur Hinweis, die richtige Schreibweise ist kein Fund.
        self.assertIn(("hint", "proper-noun"), severities("Synchronized using CalDav", "Mit CalDav synchronisiert"))
        self.assertNotIn(("error", "proper-noun"), severities("Synchronized using CalDav", "Mit CalDav synchronisiert"))
        self.assertNotIn("proper-noun", codes("Synchronized using CalDav", "Mit CalDAV synchronisiert"))
        self.assertNotIn("proper-noun", codes("Index using ElasticSearch", "Indizieren mit Elasticsearch"))

    def test_filler_words(self):
        self.assertIn("filler", codes("Delete file?", "Datei wirklich löschen?"))
        self.assertNotIn("filler", codes("Really delete file?", "Datei wirklich löschen?"))
        self.assertIn("filler", codes("File saved", "Datei erfolgreich gespeichert"))
        self.assertNotIn("filler", codes("File saved successfully", "Datei erfolgreich gespeichert"))

    def test_warning(self):
        self.assertIn("warning", codes("Warning", "Warnung"))
        self.assertNotIn("warning", codes("Warning", "Achtung"))
        self.assertNotIn("warning", codes("Security warning", "Sicherheitswarnung"))

    def test_configuration_noun(self):
        self.assertIn("configuration", codes("Configuration", "Einrichtung"))
        self.assertNotIn("configuration", codes("Not configured. Continue setup.", "Nicht konfiguriert. Einrichtung fortsetzen."))

    def test_double_space(self):
        self.assertIn("double-space", codes("a b", "a  b"))

    def test_formal_in_informal(self):
        self.assertIn("formal-in-informal", codes("x", "Bitte geben Sie Ihr Passwort ein", "informal"))
        self.assertIn("formal-in-informal", codes("x", "Wir senden Ihnen eine E-Mail", "informal"))
        # Satzanfang ist mehrdeutig ("Sie" = "they")
        self.assertNotIn("formal-in-informal", codes("x", "Sie haben die Datei geteilt.", "informal"))
        self.assertNotIn("formal-in-informal", codes("x", "Gib dein Passwort ein", "informal"))

    def test_formal_in_informal_ihr(self):
        self.assertIn(("error", "formal-in-informal"), severities("An administrator accessed your account", "Die Administration hat auf Ihr Konto zugegriffen", "informal"))
        self.assertNotIn("formal-in-informal", codes("An administrator accessed your account", "Die Administration hat auf dein Konto zugegriffen", "informal"))

    def test_formal_in_informal_sentence_start(self):
        self.assertEqual({("hint", "formal-in-informal")}, severities("You are about to delete {count} item", "Sie sind dabei, {count} Element zu löschen", "informal"))
        self.assertIn(("hint", "formal-in-informal"), severities("Your default vault password was updated.", "Ihr Standard-Tresor-Passwort wurde aktualisiert.", "informal"))
        self.assertIn(("hint", "formal-in-informal"), severities("Error: Your password is wrong", "Fehler: Ihr Passwort ist falsch", "informal"))
        # "Sie"/"Ihr" = "they"/"its", die Quelle spricht niemanden an
        self.assertNotIn("formal-in-informal", codes("Could not read local file. It will be checked again.", "Lokale Datei konnte nicht gelesen werden. Sie wird erneut geprüft.", "informal"))
        self.assertNotIn("formal-in-informal", codes("The file was removed. Its creation time was: {time}.", "Die Datei wurde entfernt. Ihr Erstellungszeitpunkt war: {time}.", "informal"))

    def test_placeholder_not_in_source(self):
        self.assertIn("placeholder", codes("on the configured connection (%s)", "auf der %n Verbindung (%s)"))

    def test_placeholder_spacing(self):
        self.assertIn("placeholder-spacing", codes("all of the %n configured", "allen %nkonfigurierten"))
        self.assertIn("placeholder-spacing", codes("Hello {user}!", "Hallo {user}chen!"))
        self.assertNotIn("placeholder-spacing", codes("all of the %n configured", "allen %n konfigurierten"))
        self.assertNotIn("placeholder-spacing", codes("{count}x", "{count}x"))
        self.assertNotIn("placeholder-spacing", codes("Wipe {userid}'s devices", "{userid}s Geräte löschen"))
        self.assertIn("placeholder-spacing", codes("%s modified %s", "%shat %s geändert"))

    def test_doubled_word(self):
        self.assertIn("doubled-word", codes("synced with all devices", "mit mit allen Geräten"))
        self.assertIn(("error", "doubled-word"), severities("x", "Bist du sicher sicher?"))
        self.assertIn(("hint", "doubled-word"), severities("x", "Dateien, die die Administration teilt"))
        self.assertNotIn("doubled-word", codes("x", "Diese Regeln regeln den Zugriff"))

    def test_old_spelling(self):
        for word in ("Muß", "mußt", "umfaßte", "Ausschlußmaske", "weiss", "Ausserdem", "Fusszeile"):
            self.assertIn("old-spelling", codes("x", f"{word} hier"))
        for word in ("Muss", "weiß", "Außerdem", "Fußzeile", "Maßnahme", "Weissenburg"):
            self.assertNotIn("old-spelling", codes("x", f"{word} hier"))

    def test_soft_hyphen(self):
        self.assertIn("soft-hyphen", codes("synced", "syn­chro­ni­siert"))
        self.assertNotIn("soft-hyphen", codes("syn­ced", "syn­chro­ni­siert"))

    def test_master_slave_ignores_urls(self):
        self.assertNotIn("master-slave", codes("x", "![x](https://github.com/nextcloud/app/master/shot.png)"))

    def test_group_folder(self):
        self.assertIn("term", codes("Group folders encryption", "Verschlüsselung von Team-Ordnern"))
        self.assertNotIn("term", codes("Group folders encryption", "Verschlüsselung von Gruppenordnern"))
        self.assertNotIn("term", codes("No group folders or team folders yet", "Keine Gruppenordner oder Team-Ordner"))
        self.assertNotIn("term", codes("The Group folders app … assign that team to a Team\nfolder.", "Die App Gruppenordner … einem Team-Ordner zuzuweisen."))
        self.assertIn("term", codes("Group\nfolders encryption", "Verschlüsselung von Team-Ordnern"))

    def test_access_token(self):
        self.assertIn("term", codes("Personal access token", "Persönlicher Zugriffsschlüssel"))
        self.assertNotIn("term", codes("Personal access token", "Persönlicher Zugriffstoken"))
        self.assertNotIn("term", codes("Secret access key", "Geheimer Zugriffsschlüssel"))

    def test_token_article(self):
        for wrong in ("Ungültiger Zugriffstoken", "Der Token ist ungültig", "Gib deinen Matrix-Zugriffstoken ein",
                      "Ein neuer Token kann erstellt werden", "ohne den eigentlichen Token", "Falls dein zählerbasierter (HOTP-)Token"):
            self.assertIn(("hint", "token-article"), severities("x", wrong), wrong)
        for right in ("Ungültiges Zugriffstoken", "Das Token ist ungültig", "Mindestens einen Client auswählen, bevor der Token-Austausch aktiviert wird",
                      "Immer Aktualisierungstoken bereitstellen", "Sollen Anfragen mit einem ID-Token oder Zugriffstoken zugelassen werden?"):
            self.assertNotIn("token-article", codes("x", right), right)

    def test_times(self):
        self.assertIn("times", codes("Clicked {count} times", "{count} Mal angeklickt"))
        self.assertIn("times", codes("Occurred %n times", "Trat %n Mal auf"))
        self.assertIn("times", codes("3 times", "3 Mal"))
        self.assertIn("times", codes("Downloaded %n times", "%n mal heruntergeladen"))
        self.assertIn("times", codes("{count} times", "{count} mal"))
        self.assertNotIn("times", codes("Try again", "Versuche es noch mal"))
        self.assertNotIn("times", codes("Occurred %n times", "Trat %n-mal auf"))
        self.assertNotIn("times", codes("for the %n time", "zum %n. Mal"))
        self.assertNotIn("times", codes("for the first time", "zum ersten Mal"))
        self.assertNotIn("placeholder-spacing", codes("Occurred %n times", "Trat %n-mal auf"))

    def test_wording(self):
        self.assertIn("wording", codes("Users", "Nutzer"))
        self.assertNotIn("wording", codes("Users", "Benutzer"))
        self.assertIn("wording", codes("Contact your administrator", "Wende dich an deinen Administrator"))
        self.assertIn("wording", codes("Contact your administrator", "Wende dich an deine Administratorin"))
        self.assertNotIn("wording", codes("Contact your administrator", "Wende dich an deine Administration"))
        self.assertNotIn("wording", codes("Error adding new administrator.", "Fehler beim Hinzufügen eines neuen Administrationskontos."))
        self.assertNotIn("wording", codes("Mastodon people", "Mastodon-Nutzer"))
        self.assertNotIn("wording", codes("for private users", "für Privatnutzer"))

    def test_informal_in_formal(self):
        self.assertIn("informal-in-formal", codes("x", "Gib dein Passwort ein", "formal"))
        self.assertNotIn("informal-in-formal", codes("x", "App deinstallieren", "formal"))
        self.assertNotIn("informal-in-formal", codes("x", "benutzer@deine-nextcloud.org", "formal"))

    def test_informal_imperative_in_formal(self):
        self.assertIn(("hint", "informal-in-formal"), severities("When notifications are not set up correctly, show a regular warning", "Wenn Benachrichtigungen nicht korrekt eingerichtet sind, zeige regelmäßig eine Warnung", "formal"))
        self.assertIn("informal-in-formal", codes("Click the button", "Klicke auf die Schaltfläche", "formal"))
        self.assertNotIn("informal-in-formal", codes("Click the button", "Klicken Sie auf die Schaltfläche", "formal"))
        self.assertNotIn("informal-in-formal", codes("Loading …", f"Lade{NBSP}…", "formal"))
        self.assertNotIn("informal-in-formal", codes("Parts of the file", "Teile der Datei", "formal"))
        self.assertNotIn("informal-in-formal", codes("Checking storage …", f"Prüfe Speicher{NBSP}…", "formal"))
        self.assertNotIn("informal-in-formal", codes("Creating folder …", f"Erstelle Ordner{NBSP}…", "formal"))
        self.assertIn("informal-in-formal", codes("Open with %@", "Öffne mit %@", "formal"))
        self.assertNotIn("informal-in-formal", codes("Show all", "Alle anzeigen", "formal"))

    def test_ai_prompts_may_be_informal(self):
        self.assertNotIn("informal-in-formal", codes("Which actions can you do for me?", "Welche Aktionen kannst du für mich ausführen?", "formal"))
        self.assertNotIn("informal-in-formal", codes("Can you create a share link for me?", "Erstelle einen Freigabelink für mich", "formal"))
        self.assertNotIn("informal-in-formal", codes("Create a scheduled task to send me the weather every morning ", "Erstelle eine geplante Aufgabe, die mir jeden Morgen die Wettervorhersage schickt ", "formal"))
        self.assertIn("informal-in-formal", codes("Which actions can you do?", "Welche Aktionen kannst du ausführen?", "formal"))

    def test_informal_ignores_quoted_foreign_du(self):
        self.assertNotIn("informal-in-formal", codes('use "TVA non applicable – article 293 B du CGI".', '"TVA non applicable – article 293 B du CGI" verwenden.', "formal"))
        self.assertIn("informal-in-formal", codes("Use your device", '"Nutze dein Gerät" auswählen, wenn du willst', "formal"))


class ParserTests(unittest.TestCase):
    PO = (
        'msgid ""\n'
        'msgstr ""\n'
        '"Language: de_DE\\n"\n'
        "\n"
        "#: lib/foo.php:1\n"
        'msgid "Loading …"\n'
        'msgstr "Lade …"\n'
        "\n"
        'msgid "%n file"\n'
        'msgid_plural "%n files"\n'
        'msgstr[0] "%n Datei"\n'
        'msgstr[1] ""\n'
        '"%n Dateien"\n'
        "\n"
        'msgid "Untranslated"\n'
        'msgstr ""\n'
    )

    def test_parse_po(self):
        entries = ct.parse_po(self.PO)
        self.assertEqual(
            [(e.source, e.target, e.line) for e in entries],
            [("Loading …", "Lade …", 6), ("%n file", "%n Datei", 9), ("%n files", "%n Dateien", 9)],
        )

    def test_parse_po_paragraph_break(self):
        po = (
            'msgid "First.\\n\\nSecond."\n'
            'msgstr "Erstens. Zweitens."\n'
            "\n"
            'msgid "Third.\\n\\nFourth."\n'
            'msgstr ""\n'
            '"Drittens.\\n"\n'
            '"\\n"\n'
            '"Viertens."\n'
        )
        entries = ct.parse_po(po)
        self.assertEqual([e.source for e in entries], ["First.\n\nSecond.", "Third.\n\nFourth."])
        self.assertEqual([sorted(codes(e.source, e.target)) for e in entries], [["placeholder"], []])

    def test_parse_json(self):
        text = json.dumps(
            {"translations": {"Loading …": "Lade …", "_%n file_::_%n files_": ["Eine Datei", "%n Dateien"], "x": ""}},
            ensure_ascii=False,
            indent=4,
        )
        entries = ct.parse_l10n_json(text)
        self.assertEqual(
            [(e.source, e.target) for e in entries],
            [("Loading …", "Lade …"), ("%n file", "Eine Datei"), ("%n files", "%n Dateien")],
        )
        self.assertEqual([code for e in entries for _sev, code, _msg in ct.check_entry(e, None)], ["nbsp-ellipsis"])
        self.assertEqual(entries[0].line, 3)

    def test_plural_form_keeps_n(self):
        def found(entries):
            return [(e.target, code) for e in entries for _sev, code, _msg in ct.check_entry(e, None)]

        po = (
            'msgid "%n file"\nmsgid_plural "%n files"\n'
            'msgstr[0] "Eine Datei"\nmsgstr[1] "Dateien"\n\n'
            'msgid "%n folder"\nmsgid_plural "%n folders"\n'
            'msgstr[0] "Ein Ordner"\nmsgstr[1] "%n Ordner"\n'
        )
        self.assertEqual(found(ct.parse_po(po)), [("Dateien", "placeholder")])
        l10n = json.dumps({"translations": {
            "_%n file_::_%n files_": ["Eine Datei", "Dateien"],
            "_%n folder_::_%n folders_": ["Ein Ordner", "%n Ordner"],
        }})
        self.assertEqual(found(ct.parse_l10n_json(l10n)), [("Dateien", "placeholder")])

    def test_detect_variant(self):
        self.assertEqual(ct.detect_variant("l10n/de.json"), "informal")
        self.assertEqual(ct.detect_variant("l10n/de_DE.json"), "formal")
        self.assertEqual(ct.detect_variant("translationfiles/de_DE/files.po"), "formal")
        self.assertEqual(ct.detect_variant("translationfiles/de/files.po"), "informal")
        self.assertIsNone(ct.detect_variant("l10n/fr.json"))

    def test_main_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "de.po")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(self.PO)
            self.assertEqual(ct.main([path]), 1)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(self.PO.replace("Lade …", f"Lade{NBSP}…"))
            self.assertEqual(ct.main([path]), 0)


if __name__ == "__main__":
    unittest.main()
