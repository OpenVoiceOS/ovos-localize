# Local development

<!-- agent-hint
covers: install, tests, lint, local site, local data build, scanner use
source: pyproject.toml, .github/workflows/unit_tests.yml, .github/workflows/e2e.yml, launch.sh, ovos_localize/sync/github.py
generated: false
verify: python3 docs/check_examples.py
see: deployment.md, ../AGENTS.md
-->

Work from a clone of the repository. You need git, and Node.js for one of the tests.

## Install

```bash
git clone https://github.com/OpenVoiceOS/ovos-localize
cd ovos-localize
uv venv
. .venv/bin/activate
uv pip install --prerelease=allow -e ".[dev]"
```

## Test and lint

```bash
pytest test/
ruff check . --exclude _gh_automations
```

The `dev` extra does not include `ruff`. Install it with `uv pip install ruff`. The test that runs the JavaScript check of the editor is skipped without Node.js.

The browser tests need the `e2e` extra and a browser:

```bash
uv pip install --prerelease=allow -e ".[e2e]"
python -m playwright install chromium
pytest e2e/
```

## Build the data

```bash
python scripts/generate_data.py
python scripts/gen_locale_rules.py
python scripts/generate_datasets.py
```

The first script clones every repository in `skills.txt` into `./repos`. It rewrites files that git tracks in `data/`.

## Serve the site

```bash
python -m http.server 8000
```

Open <http://localhost:8000>. The script `launch.sh` installs, builds the data and serves the site.

## Read one repository from Python

```python
from ovos_localize.sync.github import RepoScanner

scan = RepoScanner("./repos").full_sync("OpenVoiceOS", "ovos-skill-laugh")
print(scan.languages)
for f in scan.locale_files:
    print(f.lang, f.file_type.value, f.relative_path)
```

---

[← Deployment](deployment.md) · [Home](index.md)
