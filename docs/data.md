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

`scripts/generate_data.py` reads `skills.txt`, one `owner/name` per line. For each repository it clones the `dev` branch, or `main`, or `master`. It reads one directory per repository. That is the first `locale` directory that has language folders. When no `locale` directory has language folders, it is the first such `res` directory. A directory under an examples, test or docs folder counts only when no other directory of the same name qualifies. The build skips a repository without resource files.

The build also reads the skill source code. It records the handler that uses each file and the dialogs that the handler speaks. It records the validation findings of each file.

The build changes some language tags. A bare tag in `REGIONED_BARE_CODES` gets a region, for example `pt` becomes `pt-PT`. `EXPLICIT_MAPPING` replaces some aliases, for example `jp` becomes `ja-JP`. Both sets are in `ovos_localize/lang_utils.py`. A bare tag in neither set, such as `kab`, gets no region in `data/skills/`.

`data/coverage.json` then merges equal tags. A tag in `config/enabled_languages.txt` wins, for example `kab` over `kab-DZ`. Otherwise the tag with a region wins, for example `bg-BG` over `bg`.

A repository that fails in one run keeps its files in `data/skills/` from the last good run. The other files that `generate_data.py` writes do not include it, so the Dashboard does not list it. The training datasets and the intent corpus come from `data/skills/`, so they can include it.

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

Each row records its provenance. A train row is `native`, `machine_translation` or `unknown`. A test row is `llm` or `unknown`.

The data workflow publishes the corpus to the `localize-daily` branch of [`OpenVoiceOS/ovos-intents`](https://huggingface.co/datasets/OpenVoiceOS/ovos-intents/tree/localize-daily). It only adds and replaces files. It does not write the `main` branch.

## Machine-translated intents

`scripts/fill_intents_translated.py` translates the `.intent` files that a target language does not have. A run saves its rows in the directory of `--state-dir`. A second run with `--export --out <dir>` writes them to `ovos_localize_intents_translated.csv` in `<dir>`. The export keeps only the rows of intents that the target language still does not have. The rows are machine translations for training, not official translations. No workflow runs this script.

The script needs `linguonnx`, which the package does not declare. `scripts/translate_linguonnx.py <en-US dir> <out dir> <lang>` translates one resource directory and keeps the `{slot}` names.

---

[← Command line tools](cli.md) · [Home](index.md) · [Next →](deployment.md)
