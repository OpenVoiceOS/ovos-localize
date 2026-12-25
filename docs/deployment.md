# Deployment

<!-- agent-hint
covers: GitHub Pages, GitHub App, secrets, workflows, branch sweep
source: .github/workflows/, .github/scripts/, config/app_orgs.txt, ovos_localize/cli/sweep_submission_branches.py
generated: false
verify: python3 docs/check_examples.py
see: data.md, cli.md
-->

The site and the automation run on GitHub Pages and GitHub Actions. There is no server and no database.

## GitHub Pages

In the repository settings, open **Pages** and deploy from the `dev` branch, root `/`. Pages serves `index.html` and `data/`.

## GitHub App

A GitHub App opens the pull requests on the skill repositories. To create it:

1. Open the organization settings, then **Developer settings** and **GitHub Apps**.
2. Create an App with no webhook.
3. Give it read and write access to **Contents** and **Pull requests**.
4. Generate a private key.
5. Install the App on every organization in [`config/app_orgs.txt`](../config/app_orgs.txt).

A repository outside those organizations cannot receive translations.

## Secrets and variables

Set these in the settings of the `ovos-localize` repository.

| Name | Type | Purpose |
|---|---|---|
| `LOCALIZE_APP_ID` | variable | App ID |
| `LOCALIZE_APP_PRIVATE_KEY` | secret | private key of the App |
| `HF_TOKEN` | secret | write access to `OpenVoiceOS/ovos-intents` |

The release workflow also uses `PYPI_TOKEN` and `MATRIX_TOKEN`.

## Workflows

| Workflow | Runs | Work |
|---|---|---|
| `update_data.yml` | `0 2 * * *`, by hand, and on a push to `dev` that changes `skills.txt`, `scripts/` or `ovos_localize/` | builds `data/` and publishes the corpus |
| `poll_merged_fixes.yml` | `*/30 * * * *` and by hand | starts a data build after a translation or rename pull request merges in OpenVoiceOS |
| `submit_translation.yml` | on a translation issue, and by hand | opens the pull request for a submission |
| `add_skill.yml` | on an add-skill issue | adds a repository to `skills.txt` |
| `enable_new_language.yml` | on a new-language issue and on its merge | adds a language and starts a data build |
| `fix_lang_code.yml` | on a fix-lang-code issue | renames language directories without a region |
| `sweep_submission_branches.yml` | `17 4 * * *` and by hand | deletes finished `translate/` branches |
| `unit_tests.yml` | pushes and pull requests to `dev` that change `ovos_localize/`, `scripts/`, `test/`, `config/`, `data/`, `pyproject.toml`, `.github/scripts/` or a workflow in its `paths`, and by hand | tests and lint |
| `e2e.yml` | pull requests to `dev` that change `index.html`, `e2e/`, `pyproject.toml` or `e2e.yml`, and by hand | browser tests |
| `release_workflow.yml` | merged pull requests to `dev`, and by hand | publishes a prerelease to PyPI |
| `release-preview.yml` | pull requests to `dev`, and by hand | predicts the next version, and posts it in a comment on a pull request |
| `publish_stable.yml` | pushes to `master` and by hand | publishes a stable release |

The cron times are in UTC. The release workflow does not propose stable releases.

## Submissions

To process a translation issue again, run the workflow with its number:

```bash
gh workflow run submit_translation.yml -f issues=123
```

The value `ALL` processes every open translation issue. The workflow commits as `ovos-localize[bot]` and opens the pull request against the branch of the submission, or against the default branch when that branch does not exist. The App token is scoped to the target repository.

## Branch sweep

`submit_translation.yml` pushes a `translate/` branch and ends before the pull request merges. The sweep deletes the branch after the pull request merges or closes. It keeps a branch with an open pull request. It also keeps a branch without a pull request, because that branch can hold the only copy of a translation.

A run that you start by hand only reports, unless you set `apply`:

```bash
gh workflow run sweep_submission_branches.yml
```

The scheduled run deletes. To report on one repository from the command line, run the command below. Add `--apply` to delete the branches.

```bash
ovos-localize-sweep-branches --owner OpenVoiceOS ovos-skill-alerts
```

---

[← Data and datasets](data.md) · [Home](index.md) · [Next →](local-development.md)
