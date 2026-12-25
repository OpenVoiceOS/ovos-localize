# OVOS Localize

<!-- agent-hint
covers: purpose, CLI install, quick start, documentation links, credits
source: pyproject.toml, index.html, ovos_localize/cli/validate.py
generated: false
verify: grep -q '^ovos-localize-cli --repo' README.md && grep -q '^ovos-localize-cli = ' pyproject.toml
see: docs/index.md, AGENTS.md
-->

OVOS Localize is a translation site for the resource files of [OpenVoiceOS](https://openvoiceos.org) skills. A translator edits a file in the browser. A GitHub Actions workflow turns the submission into a pull request on the skill repository.

The site is at <https://openvoiceos.github.io/ovos-localize/>.

<img width="1075" height="947" alt="The OVOS Localize site" src="https://github.com/user-attachments/assets/fcc2b947-0d07-4775-b905-038b9d8236f9" />

The repository holds:

- the site, `index.html`, a static page that GitHub Pages serves
- the data build in `scripts/`, which writes the JSON files in `data/`
- the workflows that build the data and open the pull requests
- the `ovos_localize` Python package and its command line tools

## Install

```bash
uv pip install --prerelease=allow ovos-localize
```

PyPI holds only prereleases of this package and of its dependencies `linguatag` and `ovos-spec-tools`. The flag `--prerelease=allow` lets `uv` select them.

## Quick start

Validate the resource files of a skill repository:

```bash
ovos-localize-cli --repo /path/to/skill
```

The command exits with code 1 when a file has an error.

## Documentation

| Page | Content |
|---|---|
| [Documentation index](docs/index.md) | How the parts connect, and all pages |
| [Translate in the browser](docs/translating.md) | Editor, submission, languages, machine translation |
| [Command line tools](docs/cli.md) | Commands, exit codes, validation rules, CI step |
| [Data and datasets](docs/data.md) | Data build, output files, training datasets |
| [Deployment](docs/deployment.md) | GitHub Pages, GitHub App, workflows |
| [Local development](docs/local-development.md) | Tests, lint, local site |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ovos-localize-tutorial/) | Guide for translators |

## Credits

Developed by [TigreGótico](https://tigregotico.pt) for
[OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

Apache 2.0. See [LICENSE](LICENSE).
