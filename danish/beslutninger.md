# Beslutninger: Nextcloud på dansk

Grundprincipper og faste termer for den danske oversættelse af Nextcloud. De gælder også for Euro-Office; termer, der kun bruges dér, er mærket i kolonnen *Kontekst*. Filen er facit for terminologi og stil; agentens arbejdsgang står i [agent-guideline.md](agent-guideline.md). Alle beslutninger er truffet af den danske oversætter; optællinger og opslag er lavet med AI-hjælp. Datoer er for beslutningen.

## Grundprincipper

| Emne | Valg | Begrundelse | Kilde | Dato |
|---|---|---|---|---|
| Tiltale | *du*, aldrig *De* | Nextclouds danske tekster bruger du | Bestående oversættelser | 2026-10-03 |
| Knapper og kommandoer | Bydeform: *Gem*, *Del*, *Tilføj til favoritter* | Stilguiden siger det udtrykkeligt; tysk bruger navnemåde og er ikke forbillede | Microsoft-stilguide | 2026-10-03 |
| Tung bydeform | Brug et navneord, eller skriv om, hvis bydeformen bliver tung (*Forbedr, Ændr, Ordn, Forenkl*): »Improve text« ➡️ »Tekstforbedring« | Læsbarhed | Oversætterens beslutning | 2026-10-03 |
| »Please« | Udelades eller omformuleres; »venligst« minimeres: »Prøv igen«, »Vent et øjeblik« | Anglicisme; stilguidens egne eksempler udelader det | Microsoft-stilguide | 2026-10-03 |
| Store bogstaver | Første bogstav følger kilden, resten dansk retskrivning. Ingen Title Case: »Delte filer«. Sprognavne med lille inde i sætninger, med stort som listepunkt | Dansk retskrivning; tysk navneordsstorbogstav smitter forkert | Microsoft-stilguide 4.1.6 | 2026-09-06 |
| ID | Med versaler, når det er en forkortelse for identifikator, også når kilden har »id«: *Job-ID*, »ID for …« | På dansk læses ID som to bogstaver, ikke som et ord | Oversætterens beslutning | 2026-10-11 (2026-12-05) |
| CC og BCC | Altid med versaler: »BCC-modtagere« | Ensartethed | Oversætterens beslutning | 2026-10-31 |
| Fejlbeskeder | Hele sætninger med bestemt artikel: »Filen kunne ikke hentes« | Stilguiden kræver bestemt artikel og hele sætninger | Microsoft-stilguide 5.6.1 | 2026-09-16 |
| Relativt som/der | Udelades aldrig: »en mappe, som du kan dele« | Et underforstået som/der gør læsningen langsommere | Oversætterens beslutning | 2026-10-21 |
| Betingelser | »Hvis …, så …« frem for omvendt ordstilling; uden »så« ved ren konsekvens. »Når …«, hvor kilden har »When« | Lettere at læse | Oversætterens beslutning | 2026-10-11 |
| Accent | Kun hvor bydeformen kan læses som navneord eller nutid: *Aktivér, Acceptér, Kopiér, Sortér, Markér, Gruppér, Generér*; uden: *Rediger, Opdater, Installer, Administrer, Deaktiver, Annuller*. Android følger Google | Stilguiden (»Aktivér/deaktiver menulinje«) | Microsoft-stilguide | 2026-10-03 |
| Låneord først i sammensætning | Bindestreg: *Input-lyd, app-adgangskode, Kalender-widget, backup-koder, cloud-konti, team-mappe, mobil-app* | Lettere at læse ved sammensætning af låneord og danske ord | Oversætterens beslutning | 2026-10-03 (bekræftet 2026-10-24) |
| Dansk ord først i sammensætning | Ét ord: *adgangstoken, brugertoken, svartoken* | Dansk sammenskrivning | Retskrivningsordbogen | 2026-10-24 |
| login | Regnes for dansk og skrives sammen: *loginkode, loginoplysninger* | Indarbejdet ord | Oversætterens beslutning | 2026-10-09 |
| Forkortelse eller egennavn + fællesnavn | Bindestreg: *PDF-fil, API-token, Deck-kort, Collectives-appen, Nextcloud-server* | Stilguidens bindestregsafsnit (Names) | Microsoft-stilguide | 2026-09 |
| Navnet på ét tegn | *X-tegn* med bindestreg: *Plus-tegn, Euro-tegn, Grad-tegn, Copyright-tegn* | Ellers svære at læse; Retskrivningsordbogen har ét ord (*plustegn*), bindestreg er tilladt | Retskrivningsordbogen | 2026-09-22 |
| Almindelige ord på -tegn | Ét ord: *anførselstegn, specialtegn, skilletegn, jokertegn* | Navngiver ikke ét bestemt tegn | Retskrivningsordbogen | 2026-09-22 |
| Bindestregstegn | Almindelig bindestreg (U+002D), ikke den udelelige (U+2011) | U+2011 mangler i skrifttyper og findes ikke ved søgning | Oversætterens beslutning | 2026-10-03 |
| Ellipse | `…` med hårdt mellemrum (U+00A0) foran; kildens ellipse bevares | Nextclouds regel | Nextcloud-udviklermanualen | 2026-10-03 (2026-10-11) |
| Punktum | Lange tekster og hele sætninger får punktum, også når kilden mangler det; korte tekster følger kilden, også korte fejlbeskeder. Er der flere sætninger, slutter den sidste også med punktum. Kun korte, instruerende sætninger, knapper, etiketter og overskrifter kan stå uden. Aldrig punktum efter webadresse, domæne eller sti | God retskrivning; tysk gør det samme | Oversætterens beslutning | 2026-12-05 (2026-12-12) |
| Mellemrum i start og slut | Følger kilden | Et efterstillet mellemrum kan være funktionelt | Oversætterens beslutning | 2026-09-12 |
| f.eks. | Efterfølges af lille bogstav | Dansk retskrivning | Oversætterens beslutning | 2026-10-06 |
| Procenttegn | Uden mellemrum: »50%«, »{{percent}}%« | Følger kilden og holder tal og tegn samlet; Retskrivningsordbogens mellemrum er fravalgt | Oversætterens beslutning | 2026-12-05 |
| Flertal af status | *status*: »3 status« | »statusser« er en mærkelig bøjning | Oversætterens beslutning | 2026-10-06 |
| Tid frem i tiden | *in %s* = »om …« (»Møde (om 14 minutter)«); *for %s* (varighed) = »i …« | »i« læses som varighed | Oversætterens beslutning | 2026-11-20 |
| Hele dagen | »hele dagen«, ikke »for hele dagen«; fulde datoer har selv »den« | Tungt | Oversætterens beslutning | 2026-10-03 |
| Tastenavne | Som på et dansk tastatur: *Enter, Esc, Tab, Skift, Mellemrum, Ctrl, Alt, Delete* | »Slet« forveksles med handlingen | Oversætterens beslutning | 2026-10-11 |
| Menustier | Skilletegn » > «: »Personlige indstillinger > Sikkerhed« | Som Microsofts og Apples danske hjælpetekster | Microsoft, Apple | 2026-10-17 |
| Knapnavne i tekst | Med den danske knaptekst i anførselstegn, også browserens egne knapper | Brugeren ser knappen på dansk | Oversætterens beslutning | 2026-10-31 |
| Fagudtryk i parentes | Første gang, når administratorer skal genkende det: »WOPI-bevisnøgler (proof keys)« | Genkendelse fra anden dokumentation | Oversætterens beslutning | 2026-10-16 |
| Tilgængelighedstekster | Betydningen, ikke udseendet; aldrig »ikon«, »knap« eller »billede«: »Delete trash icon« ➡️ »Slet«. Alt-tekster til statusikoner kun tilstanden | Skærmlæseren siger selv elementtypen | Apples Human Interface Guidelines | 2026-10-04 |
| Appnavne | Egennavne bevares (*Deck, Talk, Collectives, Smart Picker, Context Chat*); »Nextcloud <App>« er produktnavne (*Nextcloud Forms*). Funktionsnavne oversættes (*Filer, Kalender, Noter, Opgaver, Bogmærker, Fotos, Nextcloud Assistent*). Indholdet oversættes altid | Brugerne kender egennavnene; funktionsnavne beskriver funktionen | Oversætterens beslutning | 2026-10-03 (2026-11-17) |
| Platformens ordlyd | Windows-tekster følger Microsoft, macOS/iOS følger Apple, Android følger Google | Brugeren genkender systemets egne ord | Microsoft, Apple, Android | 2026-10-03 |
| Lande-, sprog- og valutanavne | Følger Unicode CLDR for dansk | Fælles standard | CLDR | 2026-10-11 |
| Flertallet afgør ikke | Flertallet i en app eller i Transifex afgør ikke et termvalg; konkurrerer to ord, så spørges oversætteren | Flertallet kan være arvede fejl | Oversætterens beslutning | 2026-10-11 |

## Faste termer

| Engelsk | Dansk | Kontekst | Afvist | Begrundelse | Kilde | Dato |
|---|---|---|---|---|---|---|
| password | adgangskode | Overalt | kodeord | Stilguiden bruger adgangskode i alle eksempler | Microsoft-stilguide | 2026-09-13 |
| master password / master key | master-adgangskode / hovednøgle | Mail, serverkryptering | | | Oversætterens beslutning | 2026-10-25 |
| credentials (login) | loginoplysninger | Konti og login | legitimationsoplysninger | Kortere og almindeligere | Oversætterens beslutning | 2026-10-15 |
| log in / log out | log ind / log ud | Overalt | log på / log af | Apple, Google og Nextclouds core siger log ind | Apple, Android | 2026-10-07 |
| two-factor authentication | to-faktor-godkendelse | Sikkerhed | | Fast sammensætning | Oversætterens beslutning | 2026-10-03 |
| provider | udbyder | To-faktor, AI | leverandør | »leverandør« kommer fra svensk | Oversætterens beslutning | 2026-10-07 |
| required / mandatory | obligatorisk; *kræves* (noget skal være opfyldt); *nødvendig* (benægtet); »Formatet skal være …« | Felter, statusbeskeder, formater | påkrævet | »påkrævet« er tungt og lyder juridisk | Oversætterens beslutning | 2026-10-31 |
| please | *udelades* | Overalt | venligst | Se grundprincipper | Microsoft-stilguide | 2026-10-03 |
| Cancel | Annuller | Knapper | Afbryd | *Afbryd* er Abort/Stop | Microsoft-stilguide | 2026-09-12 |
| Collapse / Expand | Fold sammen / Fold ud | Lister, grupper | Kollaps, Skjul | To kommandoer, ikke at skjule | Oversætterens beslutning | 2026-09 |
| context menu | genvejsmenu | | kontekstmenu | Som Microsoft og Apple | Microsoft, Apple | 2026-10-07 |
| toast | pop op-besked | | popup | Som »pop op-vindue« | Oversætterens beslutning | 2026-10-03 |
| sidebar | sidepanel / panel | | sidebjælke | Meningsbærende | Oversætterens beslutning | 2026-10-05 |
| deprecated | forældet | | | | Oversætterens beslutning | 2026-10-03 |
| legacy | *forældet* (afløst funktion) / *ældre* (gammelt format, der stadig virker) | Indstillinger, konti | | »ældre« om en udfaset API lyder som en stadig gyldig version | Oversætterens beslutning | 2026-11-21 |
| notifications | notifikationer | | meddelelser, beskeder | Tre ord var i brug; ét valgt | Oversætterens beslutning | 2026-10-03 |
| services | tjenester | | services | Dansk ord | Oversætterens beslutning | 2026-10-03 |
| remote (brugere, grupper) | ekstern | | fjern- | 52 mod 2 i Nextcloud | Bestående oversættelser | 2026-10-03 |
| permission (adgang) | rettighed; Android: *Tilladelser* | Deling, roller | tilladelse (som navneord) | »har ikke tilladelse til« som udsagnsord står | Android | 2026-10-03 |
| trusted | betroede (servere); Android: *pålidelig*; Apple: *godkendt* | Føderation, certifikater | pålidelige (web) | Nextclouds flertal; platformens ordlyd | Android, Apple | 2026-10-15 |
| monitoring | overvågning | Serverinfo | | | Oversætterens beslutning | 2026-10-25 |
| line manager / manager | nærmeste leder / leder | Profiler | administrator | Som svensk »närmaste chef« | Oversætterens beslutning | 2026-10-05 |
| Away | Ikke til stede | Status | tilstede | Retskrivningsordbogen; Teams/Outlook | Retskrivningsordbogen, Microsoft | 2026-10-24 |
| pronouns | pronominer | Profil | stedord | Mest brugt i sammenhængen | Oversætterens beslutning | 2026-10-04 |
| Danger zone | Risikable handlinger | Talk m.fl. | Farezone | »Farezone« lød oversat | Oversætterens beslutning | 2026-11-06 |
| resolve (team til personer) | opdele | Deling | opløse | »opløse« lyder som nedlæggelse | Oversætterens beslutning | 2026-10-04 |
| rendered (tekst) | den viste tekst | | gengivet | »gengivne« er et særligt ord | Oversætterens beslutning | 2026-10-03 |
| swipe | swipe | Mobil | stryg | | Oversætterens beslutning | 2026-11-09 |
| scan | scan | | skan | Begge i Retskrivningsordbogen; scan følger brugerfladen | Retskrivningsordbogen | 2026-10-07 |
| AI / LLM | AI / sprogmodel | | KI | | Oversætterens beslutning | 2026-10-04 |
| reasoning (AI) | tankerække: »Vis tankerække«, »Skjul tankerække«; status »Tænker …« | Assistent | Tankegang, ræsonnement | Lettere at læse | Oversætterens beslutning | 2026-12-17 |
| skills (AI-agenter) | skills | Kun i AI-sammenhæng | færdigheder | Nyt AI-begreb; ellers oversættes skills | Oversætterens beslutning | 2026-10-17 |
| mobile app | mobil-app | Overalt | mobilapp | Nemmere at læse | Oversætterens beslutning | 2026-12-01 |
| e-mail | e-mail; sammensætninger uden ekstra bindestreg: *e-mailadresse, e-mailprogram*. »Invalid email« om adressen = *e-mailadresse* | Overalt | email | *email* er ikke opslagsord | Den Danske Ordbog | 2026-09 (2026-12-22) |
| folder | mappe | Overalt | folder | Som Windows og macOS | Microsoft, Apple | 2026-10-11 |
| favorites / favorite | favoritter / favorit | Filer m.fl. | foretrukne | Det ord, handlingen allerede bruger; *preferred* = foretrukken | Oversætterens beslutning | 2026-10-16 |
| download (handling) | hent; »Skjul download« (navneordet: se *Uafklarede punkter*) | Overalt (Android: Download) | download som udsagnsord | | Oversætterens beslutning | 2026-10-03 (2026-10-11) |
| upload | overføre / overførsel (Android: upload; iOS: Overfør) | Overalt | uploade | | Oversætterens beslutning | 2026-10-03 |
| transfer ownership | overdrage ejerskab | Filer | overføre | Overføre bruges om upload | Oversætterens beslutning | 2026-10-17 |
| bulk upload | masseoverførsler | | | Microsofts masse- | Microsoft | 2026-10-17 |
| share (navneord) | deling | Deling | share | | Oversætterens beslutning | 2026-10-04 |
| unique password | fælles adgangskode | Deling | | Én til alle delinger | Oversætterens beslutning | 2026-10-03 |
| file drop | fil-aflevering | Delingslink, der kun kan modtage | filforespørgsel | To begreber, som andre sprog skelner | Oversætterens beslutning | 2026-10-11 |
| file request | fil-forespørgsel | Guiden, der opretter en fil-aflevering | | | Oversætterens beslutning | 2026-10-11 |
| federated / federation | fødereret / føderation | | sammenkoblet | Bedre begreb | Oversætterens beslutning | 2026-10-03 |
| mount (lager) | tilknytte / tilknytning | Eksternt lager | montere | Som Windows' »Tilknyt netværksdrev« | Microsoft | 2026-10-03 |
| server-side encryption | serverside-kryptering | | serversidekryptering, serverkryptering | Bindestreg for læsningens skyld | Oversætterens beslutning | 2026-10-05 |
| trash | papirkurv; *skraldespand*, når selve tingen smides ud | | | Papirkurven er gendannelig | Oversætterens beslutning | 2026-10-31 |
| unarchive | fjerne fra arkivet | Deck m.fl. | genskabe | *genskabe* er restore | Oversætterens beslutning | 2026-10-03 |
| retention | sletteregel / slettefrist | files_retention | opbevaring | Siger, at det handler om sletning | Oversætterens beslutning | 2026-10-04 |
| tag | mærke | System- og etiketmærker i hele Nextcloud | tag | *tag* bevares om opmærkning (HTML, BBCode), NFC- og Git-tags | Oversætterens beslutning | 2026-10-15 |
| label | *etiket* (feltnavn, skala) / *mærke* (til at ordne med: Deck, Mail, Forms) | Felter; sortering | | Følger appenes egne søstertekster | Oversætterens beslutning | 2026-10-30 (2026-12-18) |
| team | team; *team-mappe, team-navn* | Teams | hold | | Oversætterens beslutning | 2026-10-03 |
| Circles (app) | Teams | Brugerfladen siden NC 29 | Cirkler | | Oversætterens beslutning | 2026-10-05 |
| Group folders (app) | Gruppemapper | *team-mappe* er et teams mappe | | | Oversætterens beslutning | 2026-10-04 |
| activity stream | aktivitetslisten / dine aktiviteter | | aktivitetsstrøm, aktivitetsfeed | »aktivitetsstrøm« er et mærkeligt ord | Oversætterens beslutning | 2026-10-11 |
| stream | stream; *streame* | Lyd, video, data | strøm | »strøm« læses som elektricitet | Oversætterens beslutning | 2026-10-25 |
| slide / slideshow | slide / slideshow | Fotos, præsentationer | dias, diasshow | »dias« er et forældet begreb | Oversætterens beslutning | 2026-10-11 |
| message (Mail) | besked | Mail | meddelelse | | Oversætterens beslutning | 2026-10-03 |
| delegate / snooze / composer | stedfortræder / udsæt / skrivevindue | Mail | | | Oversætterens beslutning | 2026-10-03 |
| unsubscribe / wildcard | afmeld / jokertegn | Mail | | | Oversætterens beslutning | 2026-10-03 |
| tenant | tenant (tenant-id) | Mail, Entra | lejer | Teknisk betegnelse, som administratorer kender | Oversætterens beslutning | 2026-10-07 |
| merge contacts | flette kontakter | Kontakter | | Som Google Kontakter | Google | 2026-10-03 |
| encoded | kodet | | krypteret | | Oversætterens beslutning | 2026-10-03 |
| event / appointment | begivenhed / aftale | Kalender; *aftale* er bookingfunktionen | aftale (om event), arrangement | Apple og Android siger begivenhed | Apple, Android | 2026-10-10 |
| room (Kalender) | lokale | Kalender | værelse, rum | Talk-rum er noget andet | Oversætterens beslutning | 2026-10-11 |
| slot / seat | tidspunkt / plads | Kalender | | | Oversætterens beslutning | 2026-10-03 |
| board / card | tavle / kort; *Deck-kort* | Deck | opslag | Deck hedder Deck | Oversætterens beslutning | 2026-10-05 |
| done / completed | færdig / fuldført | Deck, Pantry | krydset af | | Oversætterens beslutning | 2026-10-07 |
| To Do / In Progress / Done | Skal gøres / I gang / Færdig; to-do item = opgavepunkt | Kanbanlister | to-do | »to-do« står ikke i Retskrivningsordbogen | Retskrivningsordbogen | 2026-10-24 |
| poll / option / vote | afstemning / valgmulighed / stemme | Polls | | | Oversætterens beslutning | 2026-10-04 |
| radio button | radioknap | Forms | alternativknap | | Oversætterens beslutning | 2026-10-04 |
| collective (indhold) | arbejdsområde; kort *område* | Collectives | kollektiv | »kollektiv« har en dansk bibetydning; appen hedder *Collectives* | Microsoft Loop (»arbejdsområder«) | 2026-10-18 |
| whiteboard canvas | tegnefladen / whiteboard-skabelon | Whiteboard | lærred | »lærred« bruges om malerier | Oversætterens beslutning | 2026-10-04 |
| sticker | mærkat | Talk | | | Oversætterens beslutning | 2026-10-04 |
| signature | underskrift (en person skriver under) / signatur (kryptografisk, forum) | LibreSign, forum | | | Oversætterens beslutning | 2026-10-06 |
| envelope | kuvert | LibreSign | konvolut, forsendelse | | Oversætterens beslutning | 2026-10-06 |
| ban / voice message / missed call | udelukke (*Udeluk*) / talebesked / ubesvaret opkald | Talk, Forum | | | Oversætterens beslutning | 2026-11-04 |
| Recording consent | Samtykke til optagelse | Talk | | | Oversætterens beslutning | 2026-10-11 |
| date range | datointerval | | datoområde, dato-interval | Ét ord | Oversætterens beslutning | 2026-10-25 |
| range | *interval* mellem to tal eller datoer; *område* om en markeret del af et regneark eller skærmen og om geografiske områder | Overalt | | Betydningen afgør ordet | Oversætterens beslutning | 2026-12-04 |
| Privacy policy | Privatlivspolitik | | Fortrolighedspolitik | | Oversætterens beslutning | 2026-10-25 |
| Legal notice / Imprint | Juridiske oplysninger | | notits, bemærkning, meddelelse | | Oversætterens beslutning | 2026-10-25 |
| tray / system tray | meddelelsesområdet | Skrivebordsklienter | systembakke | Windows' eget navn | Microsoft | 2026-10-17 |
| command-line options | parametre | Dokumentation | optioner | Microsofts ord | Microsoft | 2026-10-17 |
| keychain | nøglering | Klienter | | Apple | Apple | 2026-10-17 |
| network mask | Netmaske | Bruteforce-indstillinger | Maske, Mønster | | Oversætterens beslutning | 2026-11-27 |
| HTTP header | header, flertal *headere*; *Headernavn* | | overskrift | »overskrift« er noget andet | Oversætterens beslutning | 2026-11-27 |
| proof keys | WOPI-bevisnøgler (proof keys) | Office-integration | | Fagudtryk i parentes første gang | Oversætterens beslutning | 2026-10-16 |
| landenavne | Følger CLDR: *Belarus, Åland* | Talk, privacy | Hviderusland, Ålandsøerne | | CLDR | 2026-10-11 |
| mnemonic | huskesætning | End-to-end-kryptering | | Som Android-appens bestående tekster | Bestående oversættelser | 2026-11-27 |
| jump (mellem spørgsmål) | spring, flertal *spring* | Forms | | | Oversætterens beslutning | 2026-11-30 |
| respondents | dem, der svarer | Forms | | Som Forms' bestående tekster | Bestående oversættelser | 2026-11-30 |
| put away | lægge på plads | Pantry | | | Oversætterens beslutning | 2026-12-01 |
| item / label (Pantry) | punkt / mærkat | Pantry | vare, emne; etiket | Dækker alle slags tjeklister; *etiket* kun om teksten på en valgmulighed | Oversætterens beslutning | 2026-10-11 |
| deploy daemon | udrulningsdaemon | AppAPI | | Som AppAPI's bestående tekster; *ExApp* står | Bestående oversættelser | 2026-12-01 |
| web scraping | webscraping; forklarende tekst omskrives: »Hent hele artiklen fra websiden« | News | | | Oversætterens beslutning | 2026-12-02 |
| to-do app | opgaveapp | Pantry | | »to-do« står ikke i Retskrivningsordbogen; appen *Tasks* hedder *Opgaver* | Retskrivningsordbogen | 2026-12-02 |
| homeserver / room directory | hjemmeserver / rumoversigt | Talk (Matrix) | | Som Talks bestående Matrix-tekster | Bestående oversættelser | 2026-12-02 |
| Invite only | Kun for inviterede | Talk (Matrix) | | Tilstand ud for et rum | Oversætterens beslutning | 2026-12-02 |
| reviewer (af dokumenter) | omskrives: »Gennemgået af«, »Den, der gennemgik dokumentet« | LibreSign | | | Oversætterens beslutning | 2026-12-02 |
| audit | revision | LibreSign | | | Oversætterens beslutning | 2026-12-02 |
| fallback (værdi) | reserveværdi | Systemkontroller | | | Oversætterens beslutning | 2026-12-02 |
| profile private (indstilling) | profilernes synlighed | Indstillinger | | Indstillingen skjuler profiler for brugere, der ikke er logget ind | Oversætterens beslutning | 2026-11-05 |
| inventory / stock / on hand / restock | lager / beholdning / på lager / genopfylde | Pantry | | Valgt efter læsning af funktionens kode | Oversætterens beslutning | 2026-10-31 |
| node | knude; *rodknude, underknude* | Overalt, også træstrukturer | node | Datalogiens danske ord; bevidst afvigelse fra Microsoft | Oversætterens beslutning | 2026-12-05 |
| passkey / security key | adgangsnøgle / sikkerhedsnøgle | Login | | Som Apple og Microsoft | Apple, Microsoft | 2026-12-10 |
| authenticator app | godkendelsesapp | To-faktor-godkendelse | | | Oversætterens beslutning | 2026-12-10 |
| storage (gæster) | lagerplads | Talk | | | Oversætterens beslutning | 2026-12-10 |
| ticket | sag | Zammad | | | Oversætterens beslutning | 2026-12-10 |
| inference provider / temperature / thinking / thinking effort | inferensudbyder / temperatur / tænkning / tænkeniveau | AI | | Først brugt i OpenProject | Oversætterens beslutning | 2026-12-12 |
| team agent / run | teamagent / kørsel | Assistent | | AI-agenter med egen Nextcloud-konto | Oversætterens beslutning | 2026-12-16 |
| Feltnavne i Assistents handlinger | Som i den app, de hører til: Stack = *Liste*, Label = *Mærke* (Deck), Ticket = *Sag* (Zammad) | Assistent | | Brugeren genkender feltet | Oversætterens beslutning | 2026-12-16 |
| submit / summary | indsende / oversigt | Forms | | | Oversætterens beslutning | 2026-11-30 (2026-12-16) |
| regenerate (app-adgangskode) | Generer ny | Sikkerhed | | »Opret ny« er at oprette endnu en | Oversætterens beslutning | 2026-12-17 |
| billing profile / tax base | faktureringsprofil / afgiftsgrundlag | Gestion | | Ikke efterprøvet af en regnskabskyndig | Oversætterens beslutning | 2026-12-17 |
| co-moderator / hand over a thread | medmoderator / overdrage tråden (*Overdrag*) | Forum | | | Oversætterens beslutning | 2026-12-22 |
| signing service / connector / digital signature services | underskriftstjeneste / forbindelseskomponent / tjenester til digital signatur | LibreSign | | *forbindelseskomponent* er Microsofts term | Oversætterens beslutning | 2026-12-22 |
| After voting / Raised hands | Når du har stemt / Har rakt hånden op | Talk | | | Oversætterens beslutning | 2026-12-22 (2026-12-24) |
| header image | topbillede | Forms | | *sidehoved* hører til dokumenter, *header* til HTTP | Oversætterens beslutning | 2026-12-23 |
| Image for option / Image of option | Billede til mulighed {index} | Forms (skærmlæsertekst) | | Skærmlæseren siger selv, om det er en knap eller en gruppe | Oversætterens beslutning | 2026-12-23 |
| storage pool / allocated / quota override | lagerpulje / tildelt / tilsidesat kvote | Teams | | *lagerpulje* er Microsofts term | Microsoft | 2026-12-24 |
| sensitivity label | følsomhedsmærkat (*-et*) | Mail, mobil- og skrivebordsklienter | etiket | Ens i alle klienter | Oversætterens beslutning | 2026-12-24 |
| without the trash | uden om papirkurven | Forms | | | Oversætterens beslutning | 2026-12-24 |
| gradient (i billedbeskrivelser) | farveovergang | Forms | graduering | | Oversætterens beslutning | 2026-12-26 |
| graduation / graduation cap | dimission / eksamenshat | Forms, Tables | studenterhue | 🎓 hedder *eksamenshat* i CLDR; en studenterhue er en kasket med skygge | CLDR | 2026-12-26 |
| alt text | alternativ tekst | Forms | | | Oversætterens beslutning | 2026-12-26 |
| event registration / Holidays (emne) | tilmelding til begivenhed / Ferie | Forms | | Billederne til Holidays viser strand og palmer | Oversætterens beslutning | 2026-12-26 |
| Remove Download (Finder) | Fjern overførsel | Dokumentation til macOS | | Kun når macOS' egen menu citeres | Apple | 2026-11-30 |
| merge field / Preview results / Edit recipient list | flettefelt / Forhåndsvis resultater / Rediger modtagerlisten | Euro-Office, brevfletning | fletfelt, Vis resultater, Rediger modtagerliste | Mere naturligt dansk; bevidst afvigelse fra Microsoft | Oversætterens beslutning | 2026-12-22 |
| Draw (fane) | Tegning | Euro-Office | | Som i Microsoft Office | Microsoft | 2026-11-28 |
| Note (celletypografi) | Bemærk! | Euro-Office | | Som i dansk Excel, med udråbstegn | Microsoft | 2026-11-28 |
| Solver: GRG Nonlinear / Simplex LP / Evolutionary | GRG ikke-lineær / Simplex LP / Udvikling | Euro-Office | | Som i Problemløser i dansk Excel | Microsoft | 2026-11-30 |
| Docx (filformat) | DOCX | Euro-Office | Docx | Skrives som PDF | Oversætterens beslutning | 2026-12-22 |

### Står på engelsk

Tekniske termer, som fagfolk kender i den engelske form; en oversættelse gør dem sværere at genkende.

| Engelsk | Afvist | Dato |
|---|---|---|
| Smart Picker | Smart Vælger | 2026-10-25 |
| Context Chat | Kontekstchat | 2026-10-25 |
| Nextcloud Forms, Nextcloud Tables, Nextcloud Cookbook, Nextcloud Collectives | Nextcloud Formularer, Nextcloud Tabeller | 2026-11-17 |
| Basic Auth | grundlæggende godkendelse, Basic-godkendelse | 2026-10-07 |
| CSS stylesheet | CSS-typografiark | 2026-10-11 |
| WebDAV-interfacet | WebDAV-brugerflade, WebDAV-grænseflade | 2026-10-11 |
| repository (repositories) | lager | 2026-10-31 |
| bitrate | bithastighed, bitfrekvens | 2026-10-30 |
| raw | | 2026-10-25 |
| user agent | | 2026-10-04 |
| reverse proxy | | 2026-10-03 |
| High-performance backend | højtydende backend | 2026-11-04 |
| Streamable HTTP | | 2026-11-27 |
| single sign-on | | 2026-12-02 |
| Completions / Chat completions (API-navne) | | 2026-10-30 |
| plugin | tilføjelser | 2026-09 |

## Uafklarede punkter

Disse punkter er brugt i praksis, men er **ikke endeligt besluttet**. Agenten følger den foreløbige praksis, nævner usikkerheden i noten og spørger oversætteren, når valget betyder noget.

| Emne | Foreløbig praksis | Hvorfor usikkert | Alternativ |
|---|---|---|---|
| Anførselstegn | Danske `»…«` i løbende tekst; kildens egne anførselstegn bevares, hvor koden afhænger af dem | Knapnavne i tekst er hidtil citeret med `"…"` (»Hvis du vælger "Annuller" …«), så praksis er ikke ensartet | `"…"` overalt, som mange bestående oversættelser bruger |
| *download* som navneord | *downloads* (»Download-statistik«) | Udsagnsordet er *hent*, men navneordet er ikke afgjort for alle sammenhænge; macOS-tekster følger Apples *overførsel* | *hentning*, *overførsel* |
