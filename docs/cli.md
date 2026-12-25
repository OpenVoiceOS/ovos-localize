# Command line tools

<!-- agent-hint
covers: console scripts, flags, exit codes, validation rules, CI step
source: pyproject.toml, ovos_localize/cli/, ovos_localize/corpus/export.py, ovos_localize/validators/rules.py
generated: false
verify: python3 docs/check_examples.py
see: translating.md, data.md
-->

The package installs a validator for skill repositories and the tools that the workflows use. The [README](../README.md#install) gives the install command.

## Commands

| Command | Work |
|---|---|
| `ovos-localize-cli` | validate the resource files of a repository |
| `ovos-localize-validate-submission` | check one submitted file |
| `ovos-localize-check-path-lang` | check that a file path matches a language |
| `ovos-localize-resolve-target-path` | find the target file in a checkout |
| `ovos-localize-render-json` | build a JSON file from a submission |
| `ovos-localize-export-intents` | write the intent corpus and CSV |
| `ovos-localize-sweep-branches` | delete finished submission branches |

## Validate a repository

```bash
ovos-localize-cli --repo /path/to/skill --report-format github
```

| Flag | Default | Meaning |
|---|---|---|
| `--repo` | `.` | path of the repository |
| `--report-format` | `text` | `text`, `github` (workflow annotations) or `json` |

The command validates the first directory with the name `locale` that it finds below the repository. It does not read `res` directories. The paths in the report start at the parent of that `locale` directory, not at the repository root.

The source of each file is the English file with the same name, `en-US` first. The exit code is 1 when there is an error. Warnings do not change the exit code. A repository without a `locale` directory gives exit code 0.

### In a GitHub workflow

```yaml
steps:
  - uses: actions/checkout@v7
  - uses: actions/setup-python@v7
    with:
      python-version: '3.x'
  - run: pip install uv
  - run: uv pip install --system --prerelease=allow ovos-localize
  - run: ovos-localize-cli --report-format github
```

## Validation rules

`skill.json`, `settingsmeta` and other JSON files have no rules. A `.blacklist` file uses the `.voc` rules.

| Rule | Severity | Reports |
|---|---|---|
| `intent.min_lines` | warning | an intent that expands to fewer than 10 sentences |
| `intent.missing_slots` | error | a source slot that the translation does not have |
| `intent.extra_slots` | warning | a slot that the source does not have |
| `intent.unbalanced_parens` | error | unbalanced parentheses |
| `intent.pipe_outside_group` | error | a pipe outside parentheses or brackets |
| `intent.no_pipe_in_alt` | warning | a parenthesized group without a pipe |
| `intent.low_diversity` | warning | a lexical diversity below 0.25 |
| `vocab.empty` | error | a file without keywords |
| `vocab.long_keyword` | warning | a line with more than 5 words |
| `vocab.pipe_outside_group` | error | a pipe outside parentheses or brackets |
| `dialog.few_variants` | warning | a dialog with fewer than 2 lines |
| `dialog.missing_variables` | error | a source variable that the translation does not have |
| `dialog.extra_variables` | error | a variable that the source does not have |
| `dialog.pipe_outside_group` | error | a pipe outside parentheses or brackets |
| `entity.few_examples` | warning | an entity file with fewer than 5 lines |
| `entity.pipe_outside_group` | error | a pipe outside parentheses or brackets |
| `context_bleed` | error | a `{slot}` in an `.entity` or `.voc` file |
| `slot_only_line` | error | an `.entity` line with slots and no words |
| `regex.compile_error` | error | a regular expression that does not compile |
| `regex.missing_named_groups` | error | a source named group that the translation does not have |
| `value.parse_error` | error | a `.value` line that does not parse |
| `value.missing_system_values` | error | a source system value that the translation does not have |

## Submission tools

`submit_translation.yml` runs these commands. You can run them by hand.

```bash
ovos-localize-validate-submission locale/pt-PT/hello.intent --content-file text.txt
ovos-localize-check-path-lang locale/pt-PT/hello.intent --lang pt-PT --rules-file data/locale_rules.json
ovos-localize-resolve-target-path locale/pt-PT/hello.intent --repo-root /path/to/checkout
ovos-localize-render-json --content-file text.txt --existing-file locale/pt-PT/skill.json --out out.json
```

| Command | Behaviour |
|---|---|
| `validate-submission` | reports errors only, without a source file. Exit 1 on an error. |
| `check-path-lang` | exit 0 when the path fits, 1 when it does not, 3 when the rules table cannot be read |
| `resolve-target-path` | prints the path to write: the submitted path when any language has the file, or the spelling that the checkout uses when only the letter case differs. `--file-key` gives the file key. Exit 1 when no single file matches, or when the key and a path other than `.json` have different file types. |
| `render-json` | keeps a JSON object, or puts one value per line on the existing keys. Exit 1 when it cannot. |

`data/locale_rules.json` is a file in this repository, not part of the package.

## Export the intent corpus

```bash
ovos-localize-export-intents --skills data/skills --out /path/to/out
```

`--skills` defaults to `data/skills`. `--out` is required. The exit code is 1 when a corpus check fails. The typed slots (numbers, dates, durations, colors, languages) need the `corpus` extra. [Data and datasets](data.md#intent-corpus) describes the output.

## Sweep submission branches

```bash
ovos-localize-sweep-branches --owner OpenVoiceOS ovos-skill-alerts
```

The command calls the GitHub API through `gh`. It only reports, unless you add `--apply`. It deletes `translate/` branches whose pull request is merged or closed.

| Flag | Meaning |
|---|---|
| `--owner` | organization of the repositories, required |
| `--base` | branch to compare content with, default the default branch |
| `--apply` | delete the branches |
| `--no-compare-content` | do not read the files of each branch on the base branch |

---

[← Translate in the browser](translating.md) · [Home](index.md) · [Next →](data.md)
