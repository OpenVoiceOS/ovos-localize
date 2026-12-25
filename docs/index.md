# OVOS Localize documentation

<!-- agent-hint
covers: flow of data and translations, page list
source: scripts/generate_data.py, index.html, .github/workflows/submit_translation.yml, .github/workflows/update_data.yml
generated: false
verify: grep -q '^2\. Press \*\*Set languages\*\*' docs/index.md && grep -q 'Set languages' index.html
see: translating.md, data.md, deployment.md
-->

OVOS Localize translates the resource files of voice assistant skills through GitHub.

```mermaid
flowchart LR
    R[Skill repositories in skills.txt] --> B[Data build]
    B --> D[data/]
    D --> S[Site]
    D --> T[Training datasets]
    S -->|translation issue| W[submit_translation.yml]
    W -->|pull request| R
```

To translate a first file:

1. Open <https://openvoiceos.github.io/ovos-localize/>.
2. Press **Set languages** and select your language.
3. Open a skill, then a file.
4. Write the translation and press **Submit**.
5. In the GitHub tab that opens, press **Submit new issue**.

| Page | Read it to |
|---|---|
| [Translate in the browser](translating.md) | translate files, add a language or a skill |
| [Command line tools](cli.md) | validate resource files and run the workflow steps by hand |
| [Data and datasets](data.md) | use the generated files and datasets |
| [Deployment](deployment.md) | run the site and the workflows |
| [Local development](local-development.md) | change the code and test it |
