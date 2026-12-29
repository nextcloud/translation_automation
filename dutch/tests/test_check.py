"""Tests voor check.py. Draai: python tools/test_check.py  (moet eindigen met 'alle tests geslaagd')."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from check import check_row  # noqa: E402

NB = " "
CASES = [
    # (bron, voorstel, verwacht begin van de uitkomst)
    ("Hello {name}", "Hallo {naam}", "ERROR"),                                   # vertaalde variabelenaam
    ("Hello {name}", "Hallo {name}", "ok"),
    ("E.g. {pronounsExample}", "Bijvoorbeeld ${pronounsExample}", "ERROR"),      # extra $ maakt placeholder kapot
    ("%1$s shared %2$s", "%1$s heeft gedeeld", "ERROR"),                          # placeholder kwijt
    ("You used 10% of the quota", "Je hebt 10% van het quotum gebruikt", "ok"),    # 50% of = percentage, geen % o
    ("({percent}% used)", "({percent}% gebruikt)", "ok"),           # {placeholder}% = percentage, geen % u
    ("Max %d files", "Maximaal % d bestanden", "ERROR"),                           # spatievlag zonder cijfer ervoor telt nog
    ("%1$s shared %2$s", "%2$s gedeeld door %1$s", "ok"),                         # volgorde mag wisselen
    ("{{ user }} joined", "{{ gebruiker }} is toegevoegd", "ERROR"),
    ("Line one<br>Line two", "Regel een Regel twee", "ERROR"),                    # <br> kwijt
    ("Line one<br>Line two", "Regel een<br>Regel twee", "ok"),
    ('Read <a href="https://x.org">docs</a>', 'Lees <a href="https://y.org">documentatie</a>', "ERROR"),
    ('Read <a href="https://x.org">docs</a>', 'Lees de <a href="https://x.org">documentatie</a>', "ok"),
    ('<span title="Hello">Hi</span>', '<span title="Hallo">Hoi</span>', "ok"),  # title mag vertaald
    ("This is **important**", "Dit is belangrijk", "ERROR"),                      # vet kwijt
    ("This is **important**", "Dit is **belangrijk**", "ok"),
    ("See [the docs](https://x.org/a)", "Zie [de documentatie](https://x.org/a)", "ok"),
    ("See [the docs](https://x.org/a)", "Zie [de documentatie](https://x.org/b)", "ERROR"),
    ("First line\n\nSecond line", "Eerste regel\nTweede regel", "ERROR"),        # lege regel kwijt
    ("First line\n\nSecond line", "Eerste regel\n\nTweede regel", "ok"),
    ("- item one\n- item two", "item een\n- item twee", "ERROR"),                 # lijstteken kwijt
    ("Run `occ files:scan`", "Voer `occ bestanden:scan` uit", "ERROR"),           # commando vertaald
    ("Run `occ files:scan`", "Voer `occ files:scan` uit", "ok"),
    # reStructuredText (gebruikershandleiding, 14 dec 2026)
    ("See :doc:`Calls <call>` for details.", "Zie :doc:`Gesprekken <call>` voor details.", "ok"),
    ("See :doc:`Calls <call>` for details.", "Zie :doc:`Gesprekken <gesprek>` voor details.", "ERROR"),
    ("See :doc:`conversations`.", "Zie :doc:`gesprekken`.", "ERROR"),
    ("Press :kbd:`Enter` to send.", "Druk op :kbd:`Enter` om te verzenden.", "ok"),
    ("Click :guilabel:`Edit locally`.", "Klik op :guilabel:`Lokaal bewerken`.", "ok"),
    ("Install `Deck <https://apps.nextcloud.com/apps/deck>`_ first.", "Installeer eerst `Deck <https://apps.nextcloud.com/apps/deck>`_.", "ok"),
    ("Read the `admin docs <https://docs.nextcloud.com/a.html>`_.", "Lees de `beheerdocumentatie <https://docs.nextcloud.com/b.html>`_.", "ERROR"),
    ("Read the `admin docs <https://x.org/a>`_.", "Lees de beheerdocumentatie <https://x.org/a>.", "ERROR"),
    ("Run ``occ files:scan``.", "Voer ``occ files:scan`` uit.", "ok"),
    ("Run ``occ files:scan``.", "Voer occ files:scan uit.", "ERROR"),
    ("Type ``My first page``.", "Typ ``Mijn eerste pagina``.", "LET OP"),
    ("`Admin manual`_", "`Beheerdershandleiding`_", "ok"),
    ("**Push** notifications via ``x``", "**Push**meldingen via ``x``", "ERROR"),
    ("**Push** notifications via ``x``", "Meldingen via **Push** en ``x``", "ok"),
    ("Use ``occ`` here", "Gebruik ``occ``-opdrachten", "ok"),
    (":kbd:`Left arrow` to go back", ":kbd:`Pijl-links` om terug te gaan", "ok"),
    ("With a link https://example.com/s/abc, ``abc`` is the token.", "Bij de link https://example.com/s/abc is ``abc`` het token.", "ok"),
    ("Open https://example.com/s/abc.", "Open https://example.com/s/abd.", "ERROR"),
    (":kbd:`Space` to talk", ":kbd:`Spatiebalk` om te praten", "ok"),
    (":kbd:`Ctrl+F` to search", ":kbd:`Ctrl+F` om te zoeken", "ok"),
    (":kbd:`Ctrl+F` to search", ":kbd:`Ctrl+Z` om te zoeken", "ERROR"),
    ("See :ref:`Scheduled <mail-scheduled>`.", "Zie :ref: `Gepland <mail-scheduled>`.", "ERROR"),
    ("Version |version| is out.", "Versie |version| is uit.", "ok"),
    ("Version |version| is out.", "Versie |versie| is uit.", "ERROR"),
    ("Loading" + NB + "…", "Laden…", "ERROR"),                                    # harde spatie kwijt
    ("Loading" + NB + "…", "Laden" + NB + "…", "ok"),
    ("Loading …", "Laden …", "ERROR"),                                            # gewone spatie
    ("Loading...", "Laden...", "ERROR"),                                          # drie puntjes
    ("Do you want to save?", "Wilt u opslaan?", "ERROR"),                          # u
    ("Save file", "Bestand opslaan", "ok"),
    ("Save file", "bestand opslaan", "LET OP"),                                   # hoofdletter
    ("Add tag", "Tag toevoegen", "LET OP"),                                       # tag → label
    ("Not found.", "Niet gevonden", "LET OP"),                                    # eindteken
    (" padded ", "opgevuld", "ERROR"),                                            # witruimte
    ("50%% done", "50% klaar", "ERROR"),
    ("Value: %s", "Waarde: %s", "ok"),
    ("Use trusted_domains", "Gebruik trusted_domains", "ok"),                     # underscore in woord
    ("Click on “{newnote}”.", "Klik op \"{newnote}\".", "ERROR"),                # aanhalingstekens anders dan bron
    ("Click on “{newnote}”.", "Klik op “{newnote}”.", "ok"),
    ("Wiping »%s«", "Leegmaken \"%s\"", "ERROR"),
    ("Upload PDFs", "Pdf's uploaden", "ok"),                                      # apostrof telt niet mee
    ("* item\n  more", "* punt\n  meer", "ok"),                                    # inspringing is geen dubbele spatie
    ("Connect to Nextcloud", "Met Nextcloud te verbinden", "ok"),                  # geen samenstelling
    ("Nextcloud configuration", "Nextcloud configuratie", "LET OP"),              # wel samenstelling
    ("Token expired. Reload.", "Token verlopen.  Herlaad.", "ERROR"),             # dubbele spatie tussen woorden
    ("$START_HTML_TAG$Click$END_HTML_TAG$ here", "$START_HTML_TAG$Klik$END_HTML_TAG$ hier", "ok"),  # $NAAM$-placeholders (WebExtension)
    ("*  **Note :** text", "*  **Let op:** tekst", "ok"),                       # dubbele spatie zoals in de bron (Markdown-lijst)
    ("Create breakout rooms", "Aparte vergaderruimtes maken", "LET OP"),          # breakout room → aparte ruimte
    ("Voice room", "Spraak room", "LET OP"),                                      # voice room → spraakruimte
    ("Voice room", "Spraakruimte", "ok"),
    ("Starred", "Ster gegeven", "LET OP"),                                        # starred → met ster
    ("Starred", "Met ster", "ok"),
    ("One file", "Één bestand", "ERROR"),                                          # Eén met hoofdletter
    ("One file", "Eén bestand", "ok"),
    ("See {linkstart}docs{linkend}", "Zie {{linkstart}docs{linkend}", "ERROR"),     # dubbele accolade
    ("Hello {{ user }}", "Hallo {{ user }}", "ok"),
    ("Syntax highlighting", "Syntaxisaccentuering", "LET OP"),                    # syntax highlighting → syntaxismarkering
    ("Syntax highlighting", "Syntaxismarkering", "ok"),
    ("Back button opens drawer", "Terugknop opent lade", "LET OP"),               # drawer → navigatiemenu
    ("Back button opens drawer", "Terugknop opent navigatiemenu", "ok"),
    ("Set permissions", "Machtigingen instellen", "LET OP"),                     # permission → rechten
    ("Location permission denied", "Locatietoestemming geweigerd", "LET OP"),
    ("Please grant \"Camera\" permission.", "Verleen het recht \"Camera\".", "ok"),
    ("Recording consent", "Toestemming voor opname", "ok"),                       # consent blijft toestemming
    ("Feed updates enabled — click to disable", "Feedupdates ingeschakeld — klik om uit te schakelen", "LET OP"),  # gedachtestreepje
    ("Feed updates enabled — click to disable", "Feedupdates ingeschakeld (klik om uit te schakelen)", "ok"),
    ("Quick toggles", "Snelle schakelaars", "LET OP"),                            # quick toggles → snelle instellingen
    ("Quick toggles", "Snelle instellingen", "ok"),
    ("New spreadsheet", "Nieuw werkblad", "LET OP"),                              # spreadsheet → spreadsheet
    ("New spreadsheet", "Nieuwe spreadsheet", "ok"),
    ("Collabora WOPI proof keys", "WOPI-proofsleutels van Collabora", "LET OP"),  # proof key → verificatiesleutel
    ("Collabora WOPI proof keys", "WOPI-verificatiesleutels van Collabora", "ok"),
    ("Clear Username-LDAP User Mapping", "Gebruikersnaam-LDAP-gebruikersmapping wissen", "LET OP"),  # mapping → koppeling
    ("Clear Username-LDAP User Mapping", "Koppeling gebruikersnaam-LDAP-gebruiker wissen", "ok"),
    ("Quotas", "Quota's", "LET OP"),                                              # quota → quotum, mv. quota
    ("Quotas", "Quota", "ok"),
    ("Keyboard shortcuts", "Toetsenbordsnelkoppelingen", "LET OP"),             # shortcut key → sneltoets
    ("Keyboard shortcuts", "Sneltoetsen", "ok"),
    ("User Home Folder Naming Rule", "Naamgevingsregel voor thuismap", "LET OP"),  # home folder → basismap
    ("User Home Folder Naming Rule", "Naamgevingsregel voor basismap van gebruiker", "ok"),
    ("Latitude", "Latitude", "LET OP"),                                           # latitude → breedtegraad
    ("Latitude", "Breedtegraad", "ok"),
    ("New mount", "Nieuwe aankoppeling", "LET OP"),                              # mount → koppelpunt
    ("New mount", "Nieuw koppelpunt", "ok"),
    ("Unordered list", "Ongesorteerde lijst", "LET OP"),                          # unordered list → ongeordende lijst
    ("Unordered list", "Ongeordende lijst", "ok"),
    ("You cannot share the root folder", "Je kunt de root map niet delen", "LET OP"),  # root folder → hoofdmap
    ("You cannot share the root folder", "Je kunt de hoofdmap niet delen", "ok"),
    ("No backlinks available", "Geen backlinks beschikbaar", "LET OP"),          # backlink → terugverwijzing
    ("No backlinks available", "Geen terugverwijzingen beschikbaar", "ok"),
    ("Make the selection bold", "Selectie dikgedrukt maken", "LET OP"),        # bold → vet
    ("Make the selection bold", "Selectie vet maken", "ok"),
    ("Italic", "Schuingedrukt", "LET OP"),                                     # italic → cursief
    ("Italic", "Cursief", "ok"),
    ("RSS feed", "RSS-kanaal", "LET OP"),                                      # feed → feed
    ("RSS feed", "RSS-feed", "ok"),
    ("Activity feed", "Activiteitenkanaal", "LET OP"),
    ("Update channel", "Updatekanaal", "ok"),                                  # echt kanaal blijft
    ("Allows external applications", "Geeft externe toepassingen toegang", "LET OP"),  # application → applicatie
    ("Allows external applications", "Geeft externe applicaties toegang", "ok"),
    ("Applies to", "Van toepassing op", "ok"),                                 # van toepassing blijft
    ("Excel add-in", "Excel-invoegtoepassing", "ok"),                          # add-in blijft
    ("Enable Live Photo", "Live Foto inschakelen", "LET OP"),                  # Live Photo → bewegende foto / iOS Live Photo
    ("Enable Live Photo", "Live Photo inschakelen", "ok"),
    ("Governance", "Governance", "LET OP"),                                    # governance → gegevensbeheer
    ("Governance", "Gegevensbeheer", "ok"),
    ("You demoted {user} from moderator", "Je hebt {user} gedegradeerd als moderator", "LET OP"),  # demote → moderatorrol afnemen
    ("You demoted {user} from moderator", "Je hebt {user} de moderatorrol afgenomen", "ok"),
    ("Impersonate user", "Gebruiker nabootsen", "LET OP"),  # impersonate → zich voordoen als
    ("This user cannot be impersonated", "Deze gebruiker kan niet worden nagebootst", "LET OP"),
    ("Impersonate user", "Je voordoen als gebruiker", "ok"),
    ("Add passkey or security key", "Wachtwoordsleutel of beveiligingssleutel toevoegen", "LET OP"),  # passkey → toegangssleutel
    ("Add passkey or security key", "Toegangssleutel of beveiligingssleutel toevoegen", "ok"),
    ("Test deploy", "Implementatie testen", "LET OP"),  # deploy → uitrol
    ("Deploy daemon", "Deploy-daemon", "LET OP"),
    ("Test deploy", "Uitroltest", "ok"),
    ("Deploy and enable", "Uitrollen en inschakelen", "ok"),
    ("Delete data load", "Data load verwijderen", "LET OP"),  # data load → gegevensimport
    ("Scheduled data load", "Geplande datalading", "LET OP"),
    ("Delete data load", "Gegevensimport verwijderen", "ok"),
    ("Stored in the system keychain.", "Opgeslagen in de sleutelhanger van het systeem.", "LET OP"),  # keychain blijft
    ("Reading from keychain failed", "Lezen uit de sleutelketen mislukt", "LET OP"),
    ("Stored in the system keychain.", "Opgeslagen in de keychain van het systeem.", "ok"),
    ("Set up in the macOS keychain.", "Ingesteld in de keychain van macOS.", "LET OP"),  # Apple: sleutelhanger
    ("Set up in the macOS keychain.", "Ingesteld in de sleutelhanger van macOS.", "ok"),
    ("Could not load contacts", "Kon contactpersonen niet laden", "LET OP"),  # lijn Kan … niet
    ("Failed to rename the project", "Hernoemen van project is mislukt", "LET OP"),
    ("Failed to rename the project", "Kan het project niet hernoemen", "ok"),
    ("Unable to detect the language", "De taal kan niet worden herkend", "ok"),
    ("An error occurred.", "Er trad een fout op.", "LET OP"),  # lijn fout opgetreden
    ("An internal error occurred.", "Er is een interne fout opgetreden.", "ok"),
    ("Submit", "Indienen", "LET OP"),
    ("Submit", "Verzenden", "ok"),
    ("Submit", "Bestand maken", "ok"),
    ("Submit", "Hernoemen", "ok"),
    ("Edit team agent", "Teamagent bewerken", "ok"),
    ("You have deleted the board {board}", "Je hebt het bord {board} verwijderd", "ok"),
    ("You have deleted the board {board}", "Je verwijderde het bord {board}", "LET OP"),
    ("{count} selected", "{count} geselecteerd", "ok"),                       # geen activiteitszin
    ("{actor} joined the call", "{actor} neemt deel aan de oproep", "ok"),    # toestand: tegenwoordige tijd mag
    ("{actor} invited you to {call}", "{actor} nodigde je uit voor {call}", "LET OP"),
    ("You demoted {user} from moderator", "Je ontnam {user} de moderatorrol", "LET OP"),
    ("{user} has shared {file} with you", "{user} heeft {file} met je gedeeld", "ok"),
    ("You created {file}", "Je maakte {file}", "LET OP"),                     # 18-12-2026: voltooide tijd
    ("You created {file}", "Je hebt {file} gemaakt", "ok"),
    ("You need perl only if it fails", "Je hebt perl alleen nodig als het mislukt", "ok"),
    ("{actor} invited you to {call}", "{actor} heeft je uitgenodigd voor {call}", "ok"),
    ("{user} shared {file} with you", "{user} deelde {file} met je", "LET OP"),
    ("You have used your space quota", "Je hebt je opslagquotum opgebruikt", "ok"),
    ("Edit team agent", "Team-agent bewerken", "LET OP"),
    ("Show hidden files", "Verborgen bestanden weergeven", "ok"),
    ("Show hidden files", "Verborgen bestanden tonen", "LET OP"),
    ("Images are shown in this folder view", "Afbeeldingen worden in deze mapweergave getoond", "LET OP"),
    ("Images are shown in this folder view", "Afbeeldingen worden in deze mapweergave weergegeven", "ok"),
    ("Change the tone of the text", "De toon van de tekst wijzigen", "ok"),
    ("Send email", "E-mail verzenden", "ok"),
    ("Send email", "E-mail versturen", "LET OP"),
    ("Please send the details below to the administrator.", "Stuur de details hieronder naar de beheerder.", "ok"),
    ("Your password was reset by an administrator", "Je wachtwoord is opnieuw ingesteld door een beheerder", "ok"),
    ("Reset password", "Wachtwoord resetten", "LET OP"),
    ("Zoom can be changed with the mouse wheel. Reset by {resetKey}", "De zoom kan worden gewijzigd met het muiswiel. Opnieuw instellen met {resetKey}", "ok"),
    ("Enable users to configure notifications.", "Stel gebruikers in staat meldingen te configureren.", "ok"),
    ("Restore the backup", "De back-up herstellen", "ok"),
    ("Refresh the page and try again.", "Vernieuw de pagina en probeer het opnieuw.", "ok"),
    ("Reload content", "Inhoud opnieuw laden", "ok"),
    ("Reload content", "Inhoud herladen", "LET OP"),
    ("Reload content", "Inhoud vernieuwen", "LET OP"),
    ("Select file or folder", "Bestand of map selecteren", "ok"),
    ("Select file or folder", "Bestand of map kiezen", "LET OP"),
    ("Choose a color", "Een kleur kiezen", "ok"),
    ("Choose a color", "Een kleur selecteren", "LET OP"),
    ("Configure the server", "De server configureren", "ok"),
    ("Configure the server", "De server instellen", "LET OP"),
    ("Configure settings", "Instellingen configureren", "ok"),
    ("The server is not configured", "De server is niet ingesteld", "LET OP"),
    ("Setup configuration", "Configuratie instellen", "ok"),
    ("You have not set your email server configuration yet.", "Je hebt je e-mailserverconfiguratie nog niet ingesteld.", "ok"),
    ("Set up two-factor authentication", "Tweestapsverificatie instellen", "ok"),
    ("Set up two-factor authentication", "Tweestapsverificatie configureren", "LET OP"),
    ("View files", "Bestanden bekijken", "ok"),
    ("View files", "Bestanden weergeven", "LET OP"),
    ("Reset zoom", "Zoom opnieuw instellen", "LET OP"),
    ("Reset zoom", "Zoom terugzetten", "ok"),
    ("Reset to default", "Standaard opnieuw instellen", "LET OP"),
    ("Reset your votes", "Je stemmen opnieuw instellen", "LET OP"),
    ("Reset your votes", "Je stemmen wissen", "ok"),
    ("Reset end-to-end encryption", "End-to-end-versleuteling opnieuw instellen", "ok"),
    ("Primary email for password reset and notifications", "Primair e-mailadres voor wachtwoordherstel en meldingen", "LET OP"),
    ("Your votes are reset", "Je stemmen zijn gereset", "LET OP"),
    ("Landscape", "Landschap", "LET OP"),
    ("Landscape", "Liggend", "ok"),
    ("Portrait", "Staand", "ok"),
    ("Rotate to landscape mode", "Draaien naar liggende stand", "ok"),
    ("Brute-force settings", "Brute-force-instellingen", "LET OP"),
    ("This address bypasses brute-force protection.", "Dit adres omzeilt de bruteforce-beveiliging.", "LET OP"),
    ("This address bypasses brute-force protection.", "Dit adres omzeilt de bescherming tegen bruteforce-aanvallen.", "ok"),
    ("Philippines", "Filippijnen", "LET OP"),
    ("Philippines", "Filipijnen", "ok"),
    ("Guinea", "Guinea", "LET OP"),
    ("Equatorial Guinea", "Equatoriaal-Guinea", "ok"),
    ("Tunisia", "Tunesië", "ok"),
    ("Disable office suites", "Office-suites uitschakelen", "LET OP"),
    ("Select your preferred office suite.", "Selecteer het kantoorpakket dat jouw voorkeur heeft.", "LET OP"),
    ("Disable office suites", "Officepakketten uitschakelen", "ok"),
    ("Add delegate", "Gemachtigde toevoegen", "LET OP"),                       # delegate → gedelegeerde
    ("Delegated by {name}", "Overgedragen door {name}", "LET OP"),
    ("Add delegate", "Gedelegeerde toevoegen", "ok"),
    ("Delegated by {name}", "Gedelegeerd door {name}", "ok"),
    ("Changelog", "Wijzigingslog", "LET OP"),                                  # changelog → wijzigingsoverzicht
    ("View changelog", "Wijzigingslogboek bekijken", "LET OP"),
    ("Changelog", "Wijzigingsoverzicht", "ok"),
    ("[Changelog](https://example.org/CHANGELOG.md)", "[Wijzigingsoverzicht](https://example.org/CHANGELOG.md)", "ok"),
    ("What's new?", "Wat is nieuw?", "LET OP"),
    ("What's new?", "Wat is er nieuw?", "ok"),
    ("What's new in {app} {version}", "Wat is er nieuw in {app} {version}", "ok"),
    ("Discard changes", "Wijzigingen negeren", "ok"),
    ("Discard changes", "Wijzigingen weggooien", "LET OP"),
    ("Discard", "Negeren", "ok"),
    ("Discard reminders", "Herinneringen negeren", "LET OP"),
    ("Discard reminders", "Herinneringen verwijderen", "ok"),
    ("Are you sure you want to discard this thread?", "Weet je zeker dat je dit onderwerp wilt negeren?", "LET OP"),
    ("Are you sure you want to discard this thread?", "Weet je zeker dat je dit onderwerp wilt verwijderen?", "ok"),
    ("Do you want to discard them? Your changes have not been saved.", "Wil je ze negeren? Je wijzigingen zijn niet opgeslagen.", "ok"),
    ("they/them", "zij/hun", "LET OP"),
    ("they/them", "hen/hun", "ok"),
    ("Failed to generate a unique token", "Kan geen uniek token genereren", "ok"),
    ("Failed to generate a unique token", "Het genereren van een uniek token is mislukt", "LET OP"),
    ("Delete permanently", "Permanent verwijderen", "LET OP"),
    ("Delete permanently", "Definitief verwijderen", "ok"),
    ("You permanently deleted %1$s", "Je verwijderde %1$s definitief", "ok"),
    ("Your SIM has been permanently disabled", "Je simkaart is permanent uitgeschakeld", "ok"),
    ("Unified search", "Geünificeerd zoeken", "LET OP"),
    ("Enable unified search for tickets", "Centraal zoeken naar tickets inschakelen", "ok"),
    ("Add track", "GPS-spoor toevoegen", "LET OP"),  # track → track
    ("Download track", "Spoor downloaden", "LET OP"),
    ("Add track", "Track toevoegen", "ok"),
    ("Help us find and fix problems", "Help ons problemen op te sporen", "ok"),
    ("Routing is currently disabled.", "Routing is momenteel uitgeschakeld.", "LET OP"),  # routing → routeplanning
    ("Set the API key to use Mapbox routing service.", "Stel een API-sleutel in om de Mapbox routeringsservice te gebruiken.", "LET OP"),
    ("Add a routing service", "Voeg een route service toe", "LET OP"),
    ("Routing is currently disabled.", "Routeplanning is momenteel uitgeschakeld.", "ok"),
    ("Set up a routing engine", "Een routeplanner instellen", "ok"),
    ("Error creating new poll group.", "Fout bij het maken van een nieuwe peilinggroep.", "LET OP"),  # tussen-s peilings-
    ("Browse poll drafts", "Door peilingconcepten bladeren", "LET OP"),
    ("Error creating new poll group.", "Fout bij het maken van een nieuwe peilingsgroep.", "ok"),
    ("All polls", "Alle peilingen", "ok"),
    ("Delete poll", "Peiling verwijderen", "ok"),
    ("Shuffle playlist", "Afspeellijst shuffelen", "LET OP"),  # shuffle → shufflen
    ("Shuffle playlist", "Afspeellijst in willekeurige volgorde afspelen", "LET OP"),
    ("Shuffle playlist", "Afspeellijst shufflen", "ok"),
    ("Random order", "Willekeurige volgorde", "ok"),
    ("You need to sign this document", "Je moet dit document signeren", "LET OP"),  # sign → ondertekenen
    ("Sign the document.", "Teken het document", "LET OP"),
    ("Sign the document.", "Onderteken het document.", "ok"),
    ("Draw your signature", "Teken je handtekening", "ok"),
    ("No signers.", "Geen signeerders.", "LET OP"),  # signer → ondertekenaar
    ("No signers.", "Geen ondertekenaars.", "ok"),
    ("Signer", "Ondertekenaar", "ok"),
    ("Envelope not found", "Map niet gevonden", "LET OP"),  # envelope → envelop
    ("Envelope not found", "Envelop niet gevonden", "ok"),
    ("Not allowed to manage this group policy", "Je mag deze groepsregel niet beheren", "LET OP"),  # policy → beleid
    ("Not allowed to manage this group policy", "Je mag dit groepsbeleid niet beheren", "ok"),
    ("Footer template", "Sjabloon voor de onderkant", "LET OP"),  # footer → voettekst
    ("Footer template", "Voettekstsjabloon", "ok"),
    ("No initials, click here to create a new one", "Geen initialen, klik hier om er een te maken", "LET OP"),  # initials (ondertekenen) → paraaf
    ("No initials, click here to create a new one", "Geen paraaf, klik hier om er een te maken", "ok"),
    ("Show initials in avatar", "Initialen in avatar weergeven", "ok"),  # buiten ondertekenen blijft initialen
    ("Document timestamps", "Document-timestamps", "LET OP"),  # timestamp → tijdstempel
    ("Document timestamps", "Documenttijdstempels", "ok"),
    ("Login is available only to members of the following Discord guilds: %s", "Inloggen is alleen beschikbaar voor leden van de volgende Discord-gilden: %s", "LET OP"),  # guild → server
    ("Login is available only to members of the following Discord guilds: %s", "Inloggen is alleen beschikbaar voor leden van de volgende Discord-servers: %s", "ok"),
    ("Connect a service to expose its models as providers.", "Koppel een dienst om de modellen ervan als providers aan te bieden.", "LET OP"),  # expose → beschikbaar maken
    ("Connect a service to expose its models as providers.", "Koppel een dienst om de modellen ervan als providers beschikbaar te maken.", "ok"),
    ("Metadata may be exposed to these providers.", "Metagegevens kunnen zichtbaar zijn voor deze providers.", "ok"),  # expose = zichtbaar, geen modellen
    ("Learn more about AI providers", "Meer informatie over AI-aanbieders", "LET OP"),   # provider → provider
    ("Learn more about AI providers", "Meer informatie over AI-providers", "ok"),
    ("Leave house", "Huis verlaten", "LET OP"),                                     # Pantry: house → huishouden
    ("Leave house", "Huishouden verlaten", "ok"),
    ("All inventories", "Alle voorraden", "LET OP"),                                 # Pantry: inventory → voorraadlijst
    ("All inventories", "Alle voorraadlijsten", "ok"),
    ("Finish trip", "Tocht afronden", "LET OP"),                                     # Pantry: trip → (boodschappen)ronde
    ("Finish trip", "Ronde afronden", "ok"),
    ("Staple", "Vast item", "LET OP"),                                               # Pantry: staple → basisproduct
    ("Staple", "Basisproduct", "ok"),
    ("Move thread", "Verplaats draadje", "LET OP"),                                # thread → onderwerp (Forum)
    ("Move thread", "Onderwerp verplaatsen", "ok"),
    ("React to posts", "Reageren op posts", "LET OP"),                              # post (Forum) → bericht
    ("React to posts", "Reageren op berichten", "ok"),
    ("Write your reply …", "Schrijf je reactie\u00a0…", "LET OP"),                  # reply → antwoord
    ("Write your reply …", "Schrijf je antwoord\u00a0…", "ok"),
    ("Edit category header", "Categorieheader bewerken", "LET OP"),                 # header (Forum) → kop
    ("Edit category header", "Categoriekop bewerken", "ok"),
    ("Slug", "Slug", "LET OP"),                                                      # slug → URL-naam
    ("Slug", "URL-naam", "ok"),
    ("Access Token Type", "Type access token", "LET OP"),                         # OIDC: toegangstoken
    ("Access Token Type", "Type toegangstoken", "ok"),
    ("All transactions of this account will be deleted!", "Alle transacties van dit account worden verwijderd!", "LET OP"),  # Money: rekening
    ("All transactions of this account will be deleted!", "Alle transacties van deze rekening worden verwijderd!", "ok"),
    ("Closed merge request", "Gesloten samenvoegverzoek", "LET OP"),  # merge request blijft Engels
    ("Closed merge request", "Gesloten merge request", "ok"),
    ("GitHub repositories", "GitHub-repositories", "LET OP"),  # meervoud repository's
    ("GitHub repositories", "GitHub-repository's", "ok"),
    ("Scan NFC tag", "NFC-tag scannen", "ok"),                                        # NFC-tag blijft tag
    ("Hold your phone near the check-in tag", "Houd je telefoon bij de incheck-tag", "ok"),
    ("Add tag", "Tag toevoegen", "LET OP"),                                          # gewone tag → label
    ("Obtain a token for the given audience", "Een token voor het opgegeven publiek verkrijgen", "LET OP"),  # audience → doelgroep
    ("Obtain a token for the given audience", "Een token voor de opgegeven doelgroep verkrijgen", "ok"),
    ("Finalize this document?", "Dit document finaliseren?", "LET OP"),  # Gestion: definitief maken
    ("Finalize this document?", "Dit document definitief maken?", "ok"),
    ("GST and QST", "Goederen- en dienstenbelasting en QST", "LET OP"),  # GST/QST blijven
    ("GST and QST", "GST en QST", "ok"),
    ("Add Redirection URI", "Omleiding URI toevoegen", "ok"),
    ("Redirection URI", "Doorverwijzings-URI", "LET OP"),                            # OIDC: omleidings-URI
    ("Enable Token Exchange according to RFC 8693", "Tokenuitwisseling volgens RFC 8693 inschakelen", "LET OP"),
    ("Enable Token Exchange according to RFC 8693", "Token Exchange volgens RFC 8693 inschakelen", "ok"),
    ('URL-friendly identifier (e.g., "{slug}")', 'URL-vriendelijke naam (bijv. "{slug}")', "ok"),
    ("Sign up with any of the screenshot API providers.", "Meld je aan bij een van de aanbieders van API's voor schermafbeeldingen.", "ok"),  # bedrijven: aanbieder
    ("Import file into Tables", "Bestand importeren in Tables", "LET OP"),  # Tables → Tabellen
    ("Import file into Tables", "Bestand importeren in Tabellen", "ok"),
    ("Create an application", "Een toepassing maken", "LET OP"),  # application (Tables) → app
    ("Create an application", "Een app maken", "ok"),
    ("Authenticated only", "Alleen na aanmelden", "LET OP"),  # sign in → inloggen
    ("Authenticated only", "Alleen ingelogd", "ok"),
    ("Single sign-on", "Eenmalige aanmelding", "ok"),
    ("Background workers", "Achtergrondwerkers", "LET OP"),  # worker → achtergrondproces
    ("Background workers", "Achtergrondprocessen", "ok"),
    ("Device-reported location", "Locatie van het apparaat", "LET OP"),  # device-reported location
    ("Device-reported location", "Door het apparaat doorgegeven locatie", "ok"),
    ("Identification factors", "Identificatiefactoren", "LET OP"),  # identification factor → identificatiestap
    ("Identification factors", "Identificatiestappen", "ok"),
    ("Signers can still draw while drawing", "Ondertekenaars kunnen tijdens het tekenen nog steeds tekenen", "LET OP"),
    ("Applies to the drawing pad. Signers can still use it while drawing.", "Geldt voor het tekenvlak. Ondertekenaars kunnen het tijdens het tekenen nog steeds gebruiken.", "ok"),
    ("Compromised!", "Uitgelekt!", "LET OP"),  # compromised → gecompromitteerd
    ("Federated users", "Federatieve gebruikers", "LET OP"),  # federated → gefedereerd
    ("Federated users", "Gefedereerde gebruikers", "ok"),
    ("Federated Cloud ID", "Gefedereerde cloud-ID", "ok"),                    # cloud-ID (21 dec 2026)
    ("Shortcuts can interfere with tools", "Sneltoetsen kunnen interfereren met tools", "LET OP"),  # interfere → botsen met
    ("Shortcuts can interfere with tools", "Sneltoetsen kunnen botsen met hulpmiddelen", "ok"),
    ("Mark as Compromised", "Markeren als gecompromitteerd", "ok"),
    ("Check password against the list of breached passwords", "Wachtwoord controleren met de lijst van gelekte wachtwoorden", "ok"),
    ("Error adding Docker registry", "Fout bij het toevoegen van Docker-registry", "LET OP"),  # registry → register
    ("Please enter a registry domain", "Vul een registrydomein in", "LET OP"),
    ("Error adding Docker registry", "Fout bij het toevoegen van Docker-register", "ok"),
    ("Daemon registration form", "Registratieformulier voor daemon", "ok"),
    ("Schedule automatic data loads in the background", "Automatisch gegevens laden op de achtergrond plannen", "ok"),
    ("New inquiry", "Nieuwe aanvraag", "LET OP"),  # inquiry → onderwerp (Agora)
    ("Inquiry types", "Onderwerptypen", "ok"),
    ("Show the element creators on hover", "De makers van elementen weergeven bij zweven", "LET OP"),  # hover → aanwijzen met de muis
    ("Show the element creators on hover", "De makers van elementen weergeven bij aanwijzen met de muis", "ok"),
    ("A placeholder must not be part of a web address.", "Een tijdelijke aanduiding mag geen deel van een webadres zijn.", "LET OP"),  # placeholder blijft Engels
    ("A placeholder must not be part of a web address.", "Een placeholder mag geen deel van een webadres zijn.", "ok"),
    ("Monitor folders for file upload inactivity and receive notifications.", "Bewaak mappen op uitblijvende uploads en krijg meldingen.", "LET OP"),  # upload inactivity → omschrijven
    ("Monitor folders for file upload inactivity and receive notifications.", "Bewaak mappen en krijg een melding als er een tijd geen nieuwe bestanden worden geüpload.", "ok"),
    ("Log out after inactivity", "Afmelden na inactiviteit", "ok"),           # sessies: inactiviteit blijft
    ("Respondents go to the next question.", "Respondenten gaan naar de volgende vraag.", "LET OP"),  # respondent → invuller
    ("Respondents go to the next question.", "Invullers gaan naar de volgende vraag.", "ok"),
    ("Set reminder", "Melding instellen", "LET OP"),                           # reminder → herinnering
    ("Set reminder", "Herinnering instellen", "ok"),
    ("Always notify", "Altijd waarschuwen", "LET OP"),                        # notify → melden
    ("Always notify", "Altijd melden", "ok"),
    ("Set message expiration", "Vervaltijd van berichten instellen", "LET OP"),  # message expiration → berichtverval
    ("Set message expiration", "Berichtverval instellen", "ok"),
    ("Name, email, or Federated Cloud ID", "Naam, e-mail of Federated Cloud ID", "LET OP"),  # gefedereerde cloud-ID
    ("Name, email, or Federated Cloud ID", "Naam, e-mail of gefedereerde cloud-ID", "ok"),
    ("Cloud ID copied", "Cloud-ID gekopieerd", "ok"),
    ("{user0} and {user1} joined the call", "{user0} en {user1} namen deel aan de oproep", "LET OP"),  # joined → nemen deel
    ("{user0} and {user1} joined the call", "{user0} en {user1} nemen deel aan de oproep", "ok"),
    ("Collapse members", "Leden inklappen", "LET OP"),                          # collapse → samenvouwen
    ("Collapse members", "Leden samenvouwen", "ok"),
    ("Expand options", "Opties uitklappen", "LET OP"),                         # expand → uitvouwen
    ("Too many requests", "Te veel aanvragen", "LET OP"),                      # request (zn.) → verzoek
    ("Too many requests", "Te veel verzoeken", "ok"),
    ("Accept membership request", "Lidmaatschapsaanvraag accepteren", "LET OP"),
    ("Request password", "Wachtwoord aanvragen", "ok"),                         # werkwoord
    ("Create file request", "Bestandsaanvraag maken", "ok"),                    # uitzondering
    ("Not a certificate signing request.", "Geen certificaatondertekeningsaanvraag.", "ok"),
    ("PDF document", "PDF-document", "LET OP"),                                # PDF → pdf
    ("PDF document", "Pdf-document", "ok"),
    ("Invalid PDFs", "Ongeldige pdf's", "ok"),
    ("Appearance and accessibility", "Weergave en toegankelijkheid", "LET OP"),  # appearance → uiterlijk
    ("Appearance and accessibility", "Uiterlijk en toegankelijkheid", "ok"),
    ("Grid view", "Rasterweergave", "ok"),
    ("PDF Downloader", "PDF Downloader", "ok"),                                 # naam
    ("Run this command", "Voer dit commando uit", "LET OP"),                    # command → opdracht
    ("Run this command", "Voer deze opdracht uit", "ok"),
    ("Talk can now have commands", "Talk heeft nu ook commando's", "ok"),       # chatcommando's
    ("Storage pool", "Opslaggroep", "LET OP"),                                 # storage pool → opslagpool
    ("Storage pool", "Opslagpool", "ok"),
    ("Calendar and clock on a pink to blue gradient", "Kalender en klok op een kleurverloop van roze naar blauw", "ok"),  # afgebeelde kalender
    ("Open calendar", "Kalender openen", "LET OP"),                            # calendar → agenda
    ("Uncategorized", "Zonder categorie", "LET OP"),                           # uncategorized → niet gecategoriseerd
    ("Uncategorized", "Niet gecategoriseerd", "ok"),
    ("Uncategorized recipes", "Niet-gecategoriseerde recepten", "ok"),
    ("Mark as read", "Als gelezen markeren", "LET OP"),                         # mark as: volgorde
    ("Mark as read", "Markeren als gelezen", "ok"),
    ("Mark message as", "Bericht markeren als", "ok"),
    ("Mark all as read", "Alles markeren als gelezen", "LET OP"),
    ("Mark all as read", "Alles als gelezen markeren", "ok"),
    ("Poll drafts", "Concepten van peilingen", "LET OP"),                      # poll draft → peilingsconcept
    ("Poll drafts", "Peilingsconcepten", "ok"),
    ("Pin to top", "Bovenaan vastprikken", "LET OP"),                          # pin → vastmaken
    ("Pin table of contents", "Inhoudsopgave vastzetten", "LET OP"),
    ("Pin message", "Bericht vastmaken", "ok"),
    ("Pin to home screen", "Vastzetten op startscherm", "ok"),                 # telefoon: vastzetten blijft
    ("Enable screensharing", "Scherm delen inschakelen", "LET OP"),            # zn. → schermdelen
    ("Enable screensharing", "Schermdelen inschakelen", "ok"),
    ("Share screen", "Scherm delen", "ok"),                                    # ww. blijft los
    ("Disable live translation", "Live-vertaling uitschakelen", "LET OP"),     # samenstelling aaneen
    ("Disable live translation", "Livevertaling uitschakelen", "ok"),
    ("Show regular notification warning", "Regelmatige meldingswaarschuwing weergeven", "ok"),  # warning blijft
    ("Your comment", "Jouw commentaar", "LET OP"),                             # comment: reactie/opmerking, geen commentaar
    ("New comment", "Nieuwe reactie", "ok"),
    ("Add a comment…", "Opmerking toevoegen…", "ok"),                          # aantekening in een document (Tekst)
    ("OPcache is configured to remove code comments.", "OPcache verwijdert commentaar in de code.", "ok"),
    ("Login and username must differ", "Inlognaam en gebruikersnaam moeten verschillen", "ok"),  # uitzondering Login-rij
    ("Login name", "Inlognaam", "LET OP"),                                      # zonder Username blijft het gebruikersnaam
    ("Contact permission is required.", "Het recht Contacten is vereist.", "ok"),  # Android-recht heet Contacten
    ("Local contacts", "Lokale contacten", "LET OP"),                          # contact → contactpersoon
    ("See https://x.org/a\\n\\nNew", "Zie https://x.org/a\\n\\nNieuw", "ok"),    # \n stopt de URL (Android)
    ("See https://x.org/a\\n\\nNew", "Zie https://x.org/b\\n\\nNieuw", "ERROR"),
    ("Move thread", "Conversatie verplaatsen", "LET OP"),                         # thread → thread
    ("Notify about calls", "Melding over telefoongesprekken", "LET OP"),          # call → oproep
    ("@-mentions only", "Alleen @-benoemingen", "LET OP"),                        # mention → vermelding
    ("Show all locations", "Toon alle locaties", "LET OP"),                       # knop in gebiedende wijs
    ("Show all locations", "Alle locaties weergeven", "ok"),
    ("Upload started", "Upload gestart", "ok"),                                   # Upload = zelfstandig naamwoord
    ("Upload finished", "Upload afgerond", "ok"),
    ("Upload has been cancelled", "Upload is geannuleerd", "ok"),
    ("Upload of \"{name}\" finished", "Upload van \"{name}\" afgerond", "ok"),
    ("Upload files", "Upload bestanden", "LET OP"),                               # wel een opdracht
    ("Help & privacy", "Help & privacy", "LET OP"),                              # & → en
    ("Help & privacy", "Help en privacy", "ok"),
    ("Encryption", "Encryptie", "LET OP"),                                        # encryption → versleuteling
    ("Encrypted files", "Versleutelde bestanden", "ok"),
    ("App password", "App-wachtwoord", "LET OP"),                                # app-samenstelling aaneen
    ("App password", "Appwachtwoord", "ok"),
    ("AI tasks", "AI taken", "LET OP"),                                            # AI-… met koppelteken
    ("AI tasks", "AI-taken", "ok"),
    ("Server-side encryption", "Server-side versleuteling", "LET OP"),            # aan serverzijde
    ("Server-side encryption", "Versleuteling aan serverzijde", "ok"),
    ("Account provisioning", "Account provisie", "LET OP"),                      # provisioning → inrichten
    ("Account provisioning", "Accounts inrichten", "ok"),
    ("{temperature} {unit} rain", "{temperature}{unit} regen", "ERROR"),             # spatie tussen placeholders
    ("{temperature} {unit} rain", "{temperature} {unit} regen", "ok"),
    ("Log in with QR code", "Inloggen met QR code", "LET OP"),                      # QR-code
    ("Log in with QR code", "Inloggen met QR-code", "ok"),
    ("Deploy daemon", "Uitrol-daemon", "LET OP"),                                 # uitroldaemon
    ("Deploy daemon", "Uitroldaemon", "ok"),
    ("Enforce two-factor authentication", "Tweestapsverificatie afdwingen", "LET OP"),  # verplichten
    ("Enforce two-factor authentication", "Tweestapsverificatie verplichten", "ok"),
    ("Install and force enable", "Installeren en geforceerd inschakelen", "ok"),     # force enable ≠ enforce
    ("Or configure one from the templates", "Of configureer er een vanuit de sjablonen", "LET OP"),  # er één
    ("Or configure one from the templates", "Of configureer er één vanuit de sjablonen", "ok"),
    ("There is a file", "Er is een bestand", "ok"),
    ("No permissions to promote sub-admins", "Geen rechten om sub-admins aan te stellen", "LET OP"),
    ("Set log level", "Logniveau instellen", "LET OP"),
    ("Set log level", "Logboekniveau instellen", "ok"),
    ("Polling (live view)", "Pollen (live weergave)", "LET OP"),
    ("Your headline", "Jouw hoofdlijn", "LET OP"),                                   # kopregel
    ("Your headline", "Je kopregel", "ok"),
    ("Open Team folder", "Open Team map", "LET OP"),                              # teammap
    ("Open Team folder", "Teammap openen", "ok"),
    ("Pagination of group folders", "Paginering van groepsmappen", "LET OP"),
    ("Set up the root helper", "Root helper instellen", "LET OP"),
    ("Set up the root helper", "Hulpscript instellen", "LET OP"),
    ("Set up the root helper", "Root-hulpscript instellen", "ok"),
    ("Meet Nextcloud Hub 26 Summer!", "Maak kennis met Nextcloud Hub 26 Summer!", "LET OP"),  # seizoen vertalen
    ("Meet Nextcloud Hub 26 Summer!", "Maak kennis met Nextcloud Hub 26 Zomer!", "ok"),
    ("Two-factor authentication", "Tweefactor authenticatie", "LET OP"),        # tweestapsverificatie
    ("Two-Factor WebAuthn", "Twee-factor WebAuthn", "LET OP"),
    ("Choose a second factor for authentication:", "Kies een tweede factor voor authenticatie:", "ok"),
]
PLURAL = [
    ({"one": "%n file", "other": "%n files"}, {"one": "%n bestand", "other": "%n bestanden"}, "ok"),
    ({"one": "%n file", "other": "%n files"}, {"other": "%n bestanden"}, "ERROR"),
    ({"one": "%n file", "other": "%n files"}, {"one": "1 bestand", "other": "%n bestanden"}, "ERROR"),
]

LENGTH = [  # (bron, voorstel, character_limit, verwacht)
    ("Save", "Opslaan", 10, "ok"),
    ("Save", "Wijzigingen opslaan", 10, "ERROR"),          # harde grens
    ("Open", "De geselecteerde map openen", None, "LET OP"),  # kort label veel langer
    ("Could not create account", "Het account kan niet worden gemaakt", None, "ok"),
]

RESOURCE = [  # (resource, bron, voorstel, verwacht); besluit vertaler 14 dec 2026
    ("integration_matrix", "Room", "Kamer", "ok"),
    ("integration_matrix", "Room", "Ruimte", "LET OP"),
    ("calendar", "Room", "Kamer", "LET OP"),
    ("forms", "Submit", "Insturen", "ok"),
    ("files", "Submit", "Insturen", "LET OP"),
    ("files_confidential", "Classification label", "Classificatieregel", "ok"),
    ("files_sharing", "The request will be password protected.", "De aanvraag wordt beveiligd met een wachtwoord.", "ok"),  # bestandsaanvraag
    ("core", "Bad request", "Ongeldige aanvraag", "LET OP"),
    ("files_confidential", "Classification label", "Classificatielabel", "LET OP"),
]

fail = 0
for res, src, prop, want in RESOURCE:
    got = check_row({"source": src, "proposed": prop, "id": f"o:nextcloud:p:nextcloud:r:{res}:s:x:l:nl"})
    if not got.startswith(want):
        fail += 1
        print(f"FOUT (resource): {res} {src!r} → {prop!r}\n   verwacht {want}, kreeg {got}")
for src, prop, limit, want in LENGTH:
    got = check_row({"source": src, "proposed": prop, "character_limit": limit})
    if not got.startswith(want):
        fail += 1
        print(f"FOUT (lengte): {src!r} → {prop!r}\n   verwacht {want}, kreeg {got}")
for src, prop, want in CASES + PLURAL:
    got = check_row({"source": src, "proposed": prop})
    if not got.startswith(want):
        fail += 1
        print(f"FOUT: {src!r} → {prop!r}\n   verwacht {want}, kreeg {got}")
DOCS = [  # handleiding: `tekst` is de standaardrol van rst, geen code (14 dec 2026)
    ("Using `Add or Remove Programs`.", "Via `Programma's toevoegen of verwijderen`.", "LET OP"),
    ("Using `Add or Remove Programs`.", "Via Programma's toevoegen of verwijderen.", "ERROR"),
    ("See `Admin manual`_ here", "Zie `Beheerdershandleiding`_ hier", "ok"),
    ("For example::", "Bijvoorbeeld:", "ERROR"),
    ("For example::", "Bijvoorbeeld::", "ok"),
    ("Edit ``/etc/fstab``.", "Bewerk ``/etc/fstab```.", "ERROR"),
]
for src, prop, want in DOCS:
    got = check_row({"source": src, "proposed": prop, "id": "o:nextcloud:p:nextcloud-user-documentation:r:x:s:x:l:nl"})
    if not got.startswith(want):
        fail += 1
        print(f"FOUT (docs): {src!r} → {prop!r}\n   verwacht {want}, kreeg {got}")
# buiten de handleiding blijft `x` code
got = check_row({"source": "Run `occ` now", "proposed": "Voer `opdracht` nu uit"})
if not got.startswith("ERROR"):
    fail += 1
    print(f"FOUT: `code` buiten de handleiding moet ERROR geven, kreeg {got}")
print("alle tests geslaagd" if not fail else f"{fail} tests mislukt")
sys.exit(1 if fail else 0)
