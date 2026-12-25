# OVOS Localize

A static translation site for skill resource files, a data build, and GitHub Actions that turn submissions into pull requests. The package is `ovos-localize` (import `ovos_localize`). Details are in [docs/](docs/index.md).

## Map

| Path | Contents |
|---|---|
| `index.html` | the whole site |
| `scripts/` | data build, dataset build, locale rules table, machine translation |
| `ovos_localize/parsers/`, `validators/` | resource file parsers and validation rules |
| `ovos_localize/analyzers/` | skill source analysis |
| `ovos_localize/sync/` | repository scan, submission parsing, branch sweep |
| `ovos_localize/corpus/`, `datasets/` | intent corpus and ML datasets |
| `ovos_localize/cli/` | console scripts |
| `data/` | generated files, never edited by hand |
| `skills.txt`, `config/` | tracked repositories, organizations, languages |
| `.github/workflows/` | data refresh, submissions, tests, releases |
| `test/`, `e2e/` | unit tests and browser tests |

## Test and lint

From `.github/workflows/unit_tests.yml`, which runs Python tests and `ruff`:

```bash
uv pip install --prerelease=allow -e ".[dev]"
pytest test/
ruff check . --exclude _gh_automations
```

The lint job reports `ruff` findings and does not fail on them. It fails on an `actionlint` finding in a workflow file. The tests that run JavaScript from `index.html` are skipped without Node.js.

From `.github/workflows/e2e.yml`, for changes to `index.html`:

```bash
uv pip install --prerelease=allow -e ".[e2e]"
python -m playwright install chromium
pytest e2e/ -q
```

After a docs change, run `python3 docs/check_examples.py`.

## Rules that tests and workflows enforce

- A workflow or script under `.github` that a unit test reads is in the `paths` of `unit_tests.yml`.
- `data/locale_rules.json` equals what `scripts/gen_locale_rules.py` builds.
- Tests read functions and constants out of `index.html`. A rename there breaks them.
- The data workflow commits `data/` only after the data build succeeds.
- The intent export fails when the corpus and the CSV differ, or when train and test rows overlap.
- A submission whose path names another language never becomes a pull request.
- `add_skill.yml` accepts only organizations in `config/app_orgs.txt`.
- The release workflow writes `ovos_localize/version.py`. Do not edit it.

## Conventions

- Use `uv`, not `pip`.
- Branch from `dev`. There is no `master` branch.
- Each resource language lives in `locale/<tag>/`. A tag has a region, except languages such as `kab`.
