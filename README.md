# 🤖 Translate Nextcloud into another language using AI (EN ➡️ any)

Guidelines, decisions and tools for **AI-assisted** translation of Nextcloud on
[Transifex](https://app.transifex.com/nextcloud/nextcloud/). An AI agent fetches strings, looks up context, drafts
translations and runs checks; a human translator of the language team reads, corrects and approves every string
before it goes to Transifex.

## Languages

Each language has its own folder. The readme of a folder is written in that language; agent guidelines are
preferably in English, so other teams can reuse them.

| Language | Folder | What is in it |
|---|---|---|
| Danish (`da`) | [danish/](danish) | Agent guideline, decision list ([beslutninger.md](danish/beslutninger.md)) |
| German (`de`, `de_DE`) | [german/](german) | Agent guideline (informal `de` and formal `de_DE`, user documentation, links to strings on Transifex), check script with tests |
| Dutch (`nl`) | [dutch/](dutch) | Agent guideline, decision list ([beslissingen.md](dutch/beslissingen.md)), tools for the whole round (fetch, check, review sheet, upload with read-back, comments), tests |

## What all languages have in common

* **A human is responsible for every string.** The agent drafts and checks; a translator of the language team
  reads and decides. How that is organised differs per team (see below).
* **Code is never translated.** Placeholders (`%s`, `{user}`), HTML and Markdown, URLs, file names, commands and
  keys stay exactly as in the source. A check catches differences before they reach Transifex.
* **Decisions before taste.** Each team writes down its fixed terms and rules. The agent follows them and asks
  about anything that is not settled, instead of deciding itself.
* **Existing translations are corrected, carefully.** Teams use the agent to correct existing translations
  against their rules, not only to fill empty strings. They fetch the current text right before changing it and
  leave a string alone when it changed in the meantime.

## Where the teams differ

| | Danish | German | Dutch |
|---|---|---|---|
| Spelling authority | Retskrivningsordbogen | Duden | Woordenlijst Nederlandse Taal |
| Style and terminology references | Microsoft, Apple, Google (Android) | Own rules in the guideline; Windows and Office wording as an argument in discussions | Microsoft, Apple, Google (Android) |
| Variants | `da` | `de` (informal *du*) and `de_DE` (formal *Sie*), translated separately | `nl` |
| How terms are decided | By the translator, recorded in [beslutninger.md](danish/beslutninger.md) | By the team in [issues](https://github.com/nextcloud/translation_automation/issues) of this repository and in team meetings, then added to the guideline | By the translator, recorded in [beslissingen.md](dutch/beslissingen.md) |
| Upload and review | Translator approves a review sheet; approved rows are uploaded, marked reviewed and get a comment with the reason | Agent changes are uploaded as unreviewed; a human reviews them on Transifex | Translator approves a review sheet; approved rows are uploaded, marked reviewed and get a comment with the reason |
| Checks | Rules in the guideline | `tools/check_translations.py` with tests | `tools/check.py` with tests, plus tools for the whole round |

Open questions that need the language team are best raised as an issue here, titled with the language
(e.g. "German: …"), with the source, the current translations, links to the code and to Transifex, and a proposal.

## Starting a new language

1. Create a folder named after the language in English (e.g. `french/`).
2. Add a `readme.md` in your language that lists what is in the folder.
3. Add an agent guideline. Start from one of the existing ones and adapt the language profile, sources and rules.
4. Keep a decision list (terms, rejected alternatives, reason, source, date) and let the agent propose new rows
   only after the translator decides.
5. Optional: tools and tests. The Dutch and German tools can be reused; check what they assume about your
   language (form of address, punctuation, plural forms).
6. Add yourself for your folder in [.github/CODEOWNERS](.github/CODEOWNERS).

## Contributing

* Open a pull request. Changes to a language folder are approved by its code owners; everything else by the
  maintainers.
* Sign off your commits (`git commit --signoff`); the DCO check requires it.
* Say in the pull request that AI was used, where it was.
