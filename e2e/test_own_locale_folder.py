"""A repository's own folder wins over the merged tag of the dashboard.

ovos-color-parser keeps Mirandese in ``mwl-PT``, Aragonese in ``an-ES`` and
Asturian in ``ast-ES``. The dashboard merges them into the enabled ``mwl``,
``an`` and ``ast`` and links to those. The page must read the files that are
there, and it must place a new file beside them. Kabyle is in ``kab``, and
Danish is in a bare ``da`` that the scan files as ``da-DK``.
"""

import json

import pytest

from ovos_localize.lang_utils import merge_equivalent_langs

SKILL = "ovos-color-parser"
RES = "ovos_color_parser/res"
# The folder of each language, by the tag that the scan gives it.
FOLDERS = {"mwl-PT": "mwl-PT", "an-ES": "an-ES", "ast-ES": "ast-ES", "kab": "kab", "da-DK": "da"}
CASES = [("mwl", "mwl-PT"), ("an", "an-ES"), ("ast", "ast-ES"), ("kab", "kab"), ("da-DK", "da")]


def _file(folders, name):
    langs = {tag: {"entries": [{"line": 1, "text": f"{tag} text", "key": "#FF0000", "translatable": True}],
                   "line_count": 1, "slots": [], "validation": [], "file_path": f"{RES}/{folder}/{name}"}
             for tag, folder in folders.items()}
    return {"type": "resource_json", "intent_system": "none", "langs": langs, "context": {}, "edit_urls": {}}


MANIFEST = {
    "id": SKILL, "repo": "OpenVoiceOS/ovos-color-parser", "skill_class": "", "source_file": "",
    "languages": sorted(["en-US", *FOLDERS]), "bad_lang_codes": ["da"], "locale_dir": RES, "branch": "dev",
    "source_lang": "en-US", "commit": "0" * 40, "entry_points": [], "skill_id": None, "golden": [],
    "files": {
        "colors.resource_json": _file({"en-US": "en-US", **FOLDERS}, "colors.json"),
        "crayola.resource_json": _file({"en-US": "en-US"}, "crayola.json"),
    },
}
ENABLED = ["an", "ast", "kab", "mwl"]


def _serve(body):
    return lambda route: route.fulfill(content_type="application/json", body=json.dumps(body))


@pytest.fixture()
def color_page(page, base_url):
    coverage = {"merge_map": merge_equivalent_langs([*MANIFEST["languages"], *ENABLED], canonical_codes=ENABLED)}
    assert [coverage["merge_map"][tag] for tag in ("mwl-PT", "an-ES", "ast-ES")] == ["mwl", "an", "ast"]
    for name, body in ((f"skills/{SKILL}", MANIFEST), ("coverage", coverage)):
        page.route(f"**/data/{name}.json", _serve(body))
    return page


@pytest.mark.parametrize("lang, folder", CASES)
def test_skill_page_counts_the_files_of_the_folder(color_page, base_url, lang, folder):
    color_page.goto(f"{base_url}/#/skill/{SKILL}/{lang}")
    color_page.get_by_text("files translated").wait_for()
    stats = color_page.locator("main#app .grid.grid-cols-4 > div")
    assert stats.first.locator("div").first.inner_text().strip() == "1/2"


@pytest.mark.parametrize("lang, folder", CASES)
@pytest.mark.parametrize("name", ["colors", "crayola"])
def test_editor_writes_to_the_folder(color_page, base_url, lang, folder, name):
    """``colors.json`` is there in each language, and ``crayola.json`` is new."""
    color_page.goto(f"{base_url}/#/skill/{SKILL}/{name}.resource_json/{lang}")
    editor = color_page.locator("#translation-editor[data-file-path]")
    editor.wait_for(state="attached")
    assert editor.get_attribute("data-file-path") == f"{RES}/{folder}/{name}.json"
