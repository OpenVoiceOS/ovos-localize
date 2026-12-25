# Translate in the browser

<!-- agent-hint
covers: translator workflow in the site, submission checks, machine translation, new languages, new skills
source: index.html, .github/workflows/submit_translation.yml, .github/workflows/add_skill.yml, .github/workflows/enable_new_language.yml, .github/workflows/fix_lang_code.yml
generated: false
verify: python3 docs/check_examples.py
see: cli.md, deployment.md
-->

You translate one file at a time in the browser. You need a GitHub account to submit, and no other tool.

## Translate a file

1. Open <https://openvoiceos.github.io/ovos-localize/>.
2. Press **Set languages**. The browser keeps the choice.
3. Open a skill on the Dashboard, then open a file for your language.
4. Read the source text on the left. A selector changes the source language.
5. Write the translation on the right.
6. Press **Validate** to check the text.
7. Press **Submit** and confirm.
8. In the GitHub tab that opens, press **Submit new issue**.

The editor also has these buttons:

| Button | Shows |
|---|---|
| **Context** | what the file is for, and tips for its type |
| **Code** | the skill function that uses the file, when the data build finds it |
| **GitHub** | the file in the GitHub editor, when your language has the file |
| **README** | the README of the skill repository |

For `.intent`, `.voc` and `.dialog` files the editor shows the sentences that each line expands to. A JSON file opens as a form, with a preview of the JSON.

Keep every `{slot}` name as the source has it. An `.entity` or `.voc` file holds plain values, one per line, without slots.

The **Submit** button is disabled when the site cannot find a safe path for the file in your language.

## After you submit

The issue holds your text. The `submit_translation.yml` workflow then does these steps:

1. It checks that the file path matches the language of the submission.
2. It validates the text and stops on an error.
3. It opens a pull request on the skill repository.
4. It closes the issue with a link to the pull request.

When the target branch already holds the same text, the workflow closes the issue and opens no pull request.

When the path check fails, the workflow adds the label `invalid-file-path` to the issue. For other failures it writes a comment on the issue. The comment names the cause when the workflow knows it. Otherwise a maintainer must read the run log. Your text stays in the issue in both cases.

The workflow accepts `.intent`, `.voc`, `.dialog`, `.entity`, `.rx`, `.value` and `.json` files. It does not accept `.blacklist` files.

## Machine translation

The **Auto-translate** button writes a draft that you must review. It sends the source lines to a translation server. A line that the server fails to translate keeps the source text.

Select a server with the control next to the button, or type the URL of your own server.

| Server | URL |
|---|---|
| NLLB - Smart'Gic | `https://translator.smartgic.io/nllb` |
| NLLB - Ziggyai | `https://ovosnllb.ziggyai.online` |
| NLLB - TigreGotico | `https://nllb.tigregotico.pt` |
| Google Translate - TigreGotico | `https://google-translate.tigregotico.pt` |

The button is not available for JSON files. It is also not available for Kabyle (`kab`, any region), where people write the translations.

## Missing entity values

The **Entities** view lists each `{slot}` that the `.intent` files use. It marks the slots that have no `.entity` file, and you can create that file there.

## Add a language

Press **Request it** and give the name of the language and its tag. The site opens a filled-in GitHub issue form. Press **Submit new issue** there. A workflow then adds the tag to `config/enabled_languages.txt` through a pull request. The language appears in the site after that pull request merges and the data build runs.

## Add a skill

Use the **Submit Skill** view and give the repository as `owner/name`. The repository must meet these conditions:

- its organization is in [`config/app_orgs.txt`](../config/app_orgs.txt)
- it is public
- it has a `locale` or `res` directory

The site opens a filled-in GitHub issue form. Press **Submit new issue** there. A workflow then opens a pull request that adds the repository to `skills.txt`.

## Problems in the data

The **Issues** view lists language directories without a region, such as `locale/pt`. **Request auto-fix** opens a filled-in GitHub issue form. After you press **Submit new issue**, a workflow opens a pull request that renames them. The view also lists validation findings, and can open a report on the skill repository.

---

[Home](index.md) · [Next →](cli.md)
