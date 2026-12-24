# Data and datasets

<!-- agent-hint
covers: data build, output files, ML datasets, intent corpus, machine-translated intents
source: scripts/generate_data.py, scripts/gen_locale_rules.py, scripts/generate_datasets.py, ovos_localize/datasets/, ovos_localize/corpus/export.py, scripts/fill_intents_translated.py, .github/scripts/publish_hf_dataset.py
generated: false
verify: python3 docs/check_examples.py
see: cli.md, deployment.md
-->

A data build reads the skill repositories and writes files that the site and the datasets use. No file in `data/` is written by hand.

## Data build

`scripts/generate_data.py` reads `skills.txt`, one `owner/name` per line. For each repository it clones the `dev` branch, or `main`, or `master`. It reads the `locale` and `res` directories that have language folders. Folders of examples, tests and documentation count only when the repository has no other. The build skips a repository without resource files.

The build also reads the skill source code. It records the handler that uses each file and the dialogs that the handler speaks. It records the validation findings of each file.

Bare language tags get a region, for example `pt` becomes `pt-PT`. Kabyle stays `kab`.

A repository that fails in one run keeps the files of its last good run.

## Output files

| File | Contents |
|---|---|
| `data/repos.json` | skill index |
| `data/coverage.json` | coverage of each language and skill |
| `data/stats.json` | totals per language and file type |
| `data/validation.json` | validation results |
| `data/issues.json` | repository and translation problems |
| `data/entities.json` | `{slot}` names and their `.entity` values |
| `data/dataset.tsv` | expanded `.intent`, `.dialog` and `.voc` lines |
| `data/locale_rules.json` | language tags and directory names |

Each skill also has a file in `data/skills/`. The files that would be very large are split into parts, named with a number suffix. `scripts/gen_locale_rules.py` writes `locale_rules.json`, and `--check` verifies it.

## Training datasets

`scripts/generate_datasets.py` reads `data/skills/` and writes one JSONL file per language to `data/datasets/`. `data/datasets/index.json` lists the files. A large file is split into parts.

| Directory | Fields | Content |
|---|---|---|
| `classification` | `lang`, `skill`, `file_type`, `intent`, `text` | expanded `.intent` and `.voc` lines |
| `translation` | `pair`, `base_lang`, `target_lang`, `skill`, `file_type`, `file_name`, `base_texts`, `target_texts` | English texts with the texts of another language |
| `slot_filling` | `lang`, `skill`, `intent`, `template`, `slots`, `entity_values` | intent templates with slots |
| `response_pairs` | `lang`, `skill`, `intent`, `handler`, `utterance`, `responses` | utterances with the dialogs that the handler speaks |
| `tts` | `lang`, `skill`, `dialog`, `text` | dialog sentences |
| `skill_metadata` | `lang`, `skill`, `name`, `description`, `examples`, `tags` | `skill.json` texts |

The translation files have the name of the pair, for example `en-US_pt-PT.jsonl`.

In `skill_metadata`, `examples` and `tags` hold only the last item of each list in `skill.json`.

The site serves the files. For example, one classification file is at `https://openvoiceos.github.io/ovos-localize/data/datasets/classification/en-US.jsonl`.

## Intent corpus

`ovos-localize-export-intents` writes two things from one read of `data/skills/`:

- `ovos_localize_intents.csv`, with the columns `lang`, `domain`, `intent`, `sentence`
- `ovos-intents/`, with `train.jsonl` and `test.jsonl` for each language, `manifest.json` and a card

The labels are `<skill_id>:<intent_name>`. The corpus holds only repositories that register a skill entry point. The train rows are the `.intent` lines, expanded and filled with values of the same language. The test rows are the golden utterances of the skills. A train row that matches a test utterance is removed.

Each train row records its source: `native`, `machine_translation`, `llm` or `unknown`.

The data workflow publishes the corpus to the `localize-daily` branch of [`OpenVoiceOS/ovos-intents`](https://huggingface.co/datasets/OpenVoiceOS/ovos-intents/tree/localize-daily). It only adds and replaces files. It does not write the `main` branch.

## Machine-translated intents

`scripts/fill_intents_translated.py` translates the `.intent` files that a target language does not have. It writes a CSV for the dataset [`OpenVoiceOS/ovos-localize-intents-translated`](https://huggingface.co/datasets/OpenVoiceOS/ovos-localize-intents-translated). The rows are machine translations for training, not official translations. No workflow runs this script.

The script needs `linguonnx`, which the package does not declare. `scripts/translate_linguonnx.py <en-US dir> <out dir> <lang>` translates one resource directory and keeps the `{slot}` names.

---

[← Command line tools](cli.md) · [Home](index.md) · [Next →](deployment.md)
