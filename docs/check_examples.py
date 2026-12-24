#!/usr/bin/env python3
"""Compare the tables of the docs with the code they describe.

Reads source files as text or AST and imports nothing from the package.
Exits 1 when a table and the code differ.
"""

import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def table(page, heading):
    """Rows of the first table after *heading*, without header and rule rows."""
    lines = read(page).split(f"\n{heading}\n", 1)[1].splitlines()
    rows = []
    for line in lines:
        if line.startswith("|"):
            rows.append([c.strip() for c in line.strip("|").split("|")])
        elif rows:
            break
        elif line.startswith("## "):
            sys.exit(f"{page}: no table under {heading}")
    return rows[2:]


def code(cell):
    return re.findall(r"`([^`]+)`", cell)


def compare(what, documented, actual):
    print(f"{what}: {len(documented)} documented, {len(actual)} in code")
    for item in sorted(set(documented) - set(actual), key=str):
        failures.append(f"{what}: documented but not in code: {item}")
    for item in sorted(set(actual) - set(documented), key=str):
        failures.append(f"{what}: in code but not documented: {item}")


def flags(module):
    """Long options that a CLI module declares."""
    tree = ast.parse(read(f"ovos_localize/cli/{module}.py"))
    return [a.value for n in ast.walk(tree)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument"
            for a in n.args if a.value.startswith("--")]


def rules():
    """(rule name, severity) of every issue the validators can report."""
    tree = ast.parse(read("ovos_localize/validators/rules.py"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
    prefixes = [c.args[1].value for c in calls if c.func.id == "check_pipe_outside_group_lines"]
    found = set()
    for call in calls:
        if call.func.id != "ValidationIssue":
            continue
        kw = {k.arg: k.value for k in call.keywords}
        name, severity = kw["rule_name"], kw["severity"].value
        if isinstance(name, ast.Constant):
            found.add((name.value, severity))
        else:
            suffix = name.values[-1].value
            found.update((prefix + suffix, severity) for prefix in prefixes)
    return found


def yielded_fields(module):
    tree = ast.parse(read(f"ovos_localize/datasets/{module}.py"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Yield) and isinstance(node.value, ast.Dict):
            return ", ".join(k.value for k in node.value.keys)
    return ""


scripts = tomllib.loads(read("pyproject.toml"))["project"]["scripts"]
compare("commands", [code(r[0])[0] for r in table("docs/cli.md", "## Commands")], scripts)

for heading, module in (("## Validate a repository", "validate"),
                        ("## Sweep submission branches", "sweep_submission_branches")):
    compare(f"flags of {module}", [code(r[0])[0] for r in table("docs/cli.md", heading)], flags(module))

compare("validation rules",
        [(code(r[0])[0], r[1]) for r in table("docs/cli.md", "## Validation rules")],
        rules())

servers = re.findall(r'\{ name: "([^"]+)", url: "([^"]+)" \}', read("index.html"))
compare("translation servers",
        [(r[0], code(r[1])[0]) for r in table("docs/translating.md", "## Machine translation")],
        servers)

suffix = re.search(r"const SUFFIX = /\\\.\(([^)]+)\)\$/;", read(".github/workflows/submit_translation.yml"))
accepted = next(line for line in read("docs/translating.md").splitlines()
                if line.startswith("The workflow accepts"))
compare("accepted file types", code(accepted.split(" It does not")[0]),
        ["." + s for s in suffix.group(1).split("|")])

generator = read("scripts/generate_data.py") + read("scripts/gen_locale_rules.py")
outputs = set(re.findall(r'DATA_DIR / "([\w.]+\.(?:json|tsv))"', generator))
outputs.update(re.findall(r'"data" / "([\w.]+\.json)"', generator))
outputs.update(re.findall(r'"data/([\w.]+\.json)"', generator))
compare("data files",
        [code(r[0])[0].removeprefix("data/") for r in table("docs/data.md", "## Output files")],
        outputs)

modules = {"classification": "classification", "translation": "translation",
           "slot_filling": "slot_filling", "response_pairs": "response_pairs",
           "tts": "tts_corpus", "skill_metadata": "skill_metadata"}
directories = re.findall(r'DATASETS_DIR / "(\w+)"', read("scripts/generate_datasets.py"))
compare("dataset fields",
        [(code(r[0])[0], ", ".join(code(r[1]))) for r in table("docs/data.md", "## Training datasets")],
        [(d, yielded_fields(modules[d])) for d in directories])
index = json.loads(read("data/datasets/index.json"))
compare("dataset directories", directories, index)

rows = table("docs/deployment.md", "## Workflows")
files = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / ".github/workflows").glob("*.yml")}
compare("workflows", [code(r[0])[0] for r in rows], files)
compare("cron schedules",
        [(code(r[0])[0], c) for r in rows for c in code(r[1]) if " " in c],
        [(name, c) for name, text in files.items() for c in re.findall(r'cron:\s*"([^"]+)"', text)])

for failure in failures:
    print(failure)
sys.exit(1 if failures else 0)
