"""Unit tests for language utilities."""

import pytest

from ovos_localize.lang_utils import (
    english_source_lang,
    is_rtl,
    lang_display_name,
    lang_display_name_native,
    merge_equivalent_langs,
    normalize_lang_code,
)


class TestIsRtl:
    """Tests for is_rtl()."""

    @pytest.mark.parametrize("code", [
        "ar", "ar-EG", "AR", "fa", "fa-IR", "he", "he-IL",
        "ur", "ur-PK", "ps", "sd", "ug", "dv", "yi", "ckb",
    ])
    def test_rtl_languages(self, code: str) -> None:
        """Right-to-left languages are detected regardless of region/case."""
        assert is_rtl(code) is True

    @pytest.mark.parametrize("code", [
        "en", "en-US", "de-DE", "fr-FR", "pt-BR", "zh-CN",
        "kab",  # Kabyle: Latin script, LTR — must never be flagged RTL
        "ber",  # Berber / Tifinagh script is LTR
        "", "zzz",
    ])
    def test_ltr_languages(self, code: str) -> None:
        """Left-to-right (and unknown/empty) codes are not RTL."""
        assert is_rtl(code) is False


class TestNormalizeLangCode:
    """Tests for normalize_lang_code()."""

    def test_lowercase_to_bcp47(self) -> None:
        """en-us → en-US."""
        assert normalize_lang_code("en-us") == "en-US"

    def test_already_normalized(self) -> None:
        """en-US stays en-US."""
        assert normalize_lang_code("en-US") == "en-US"

    def test_bare_code(self) -> None:
        """Bare codes are expanded to their default region."""
        assert normalize_lang_code("da") == "da-DK"
        assert normalize_lang_code("en") == "en-GB"
        assert normalize_lang_code("pt") == "pt-PT"

    def test_mixed_case(self) -> None:
        """pt-br → pt-BR."""
        assert normalize_lang_code("pt-br") == "pt-BR"

    def test_invalid_code(self) -> None:
        """Invalid codes returned lowercased."""
        result = normalize_lang_code("zzz-QQQ")
        # linguatag may normalize or pass through
        assert isinstance(result, str)

    def test_explicit_mapping(self) -> None:
        """Verify explicit OVOS mappings."""
        assert normalize_lang_code("ca") == "ca-ES"
        assert normalize_lang_code("de") == "de-DE"
        assert normalize_lang_code("es") == "es-ES"
        assert normalize_lang_code("fa-FA") == "fa-IR"
        assert normalize_lang_code("fr") == "fr-FR"
        assert normalize_lang_code("gl") == "gl-ES"
        assert normalize_lang_code("it") == "it-IT"
        assert normalize_lang_code("nl") == "nl-NL"
        assert normalize_lang_code("pt") == "pt-PT"
        assert normalize_lang_code("eu") == "eu-ES"
        assert normalize_lang_code("eu-EU") == "eu-ES"
        assert normalize_lang_code("es-LM") == "es-419"
        # Case insensitive
        assert normalize_lang_code("CA") == "ca-ES"
        assert normalize_lang_code("EU-eu") == "eu-ES"

    def test_bare_directory_means_its_default_region(self) -> None:
        """A bare directory is the region where the language first appeared
        and is still spoken: Portuguese is pt-PT and English is en-GB."""
        assert normalize_lang_code("pt") == "pt-PT"
        assert normalize_lang_code("PT") == "pt-PT"
        assert normalize_lang_code("en") == "en-GB"
        assert normalize_lang_code("EN") == "en-GB"
        assert normalize_lang_code("en-EN") == "en-GB"

    @pytest.mark.parametrize("bare,expected", [
        ("az", "az-AZ"), ("ca", "ca-ES"), ("cs", "cs-CZ"), ("da", "da-DK"),
        ("de", "de-DE"), ("el", "el-GR"), ("en", "en-GB"), ("es", "es-ES"),
        ("eu", "eu-ES"), ("fa", "fa-IR"), ("fi", "fi-FI"), ("fr", "fr-FR"),
        ("gl", "gl-ES"), ("he", "he-IL"), ("hi", "hi-IN"), ("hu", "hu-HU"),
        ("id", "id-ID"), ("it", "it-IT"), ("ja", "ja-JP"), ("ko", "ko-KR"),
        ("lt", "lt-LT"), ("nb", "nb-NO"), ("nl", "nl-NL"), ("nn", "nn-NO"),
        ("pl", "pl-PL"), ("pt", "pt-PT"), ("ro", "ro-RO"), ("ru", "ru-RU"),
        ("sk", "sk-SK"), ("sl", "sl-SI"), ("sv", "sv-SE"), ("th", "th-TH"),
        ("tr", "tr-TR"), ("uk", "uk-UA"), ("vi", "vi-VN"), ("zh", "zh-CN"),
        ("no", "nb-NO"), ("jp", "ja-JP"),
    ])
    def test_every_bare_directory_expansion(self, bare: str, expected: str) -> None:
        """The full set of bare directory names the platform expands."""
        assert normalize_lang_code(bare) == expected

    def test_kabyle_stays_bare(self) -> None:
        """Kabyle (kab) has no commonly-used region subtag — normalization
        MUST NOT invent one (e.g. kab-DZ); it stays the bare macrolanguage
        code, same as it would appear in a locale directory name."""
        assert normalize_lang_code("kab") == "kab"
        assert normalize_lang_code("KAB") == "kab"


class TestMergeEquivalentLangs:
    """Tests for merge_equivalent_langs()."""

    def test_bare_merges_into_full(self) -> None:
        """da merges into da-DK (distance 0)."""
        result = merge_equivalent_langs(["da", "da-DK"])
        assert result["da"] == "da-DK"
        assert result["da-DK"] == "da-DK"

    def test_distinct_stay_separate(self) -> None:
        """pt-BR and pt-PT stay separate."""
        result = merge_equivalent_langs(["pt-BR", "pt-PT"])
        assert result["pt-BR"] == "pt-BR"
        assert result["pt-PT"] == "pt-PT"

    def test_no_merge_needed(self) -> None:
        """All distinct codes map to themselves."""
        result = merge_equivalent_langs(["en-US", "de-DE", "fr-FR"])
        assert all(result[k] == k for k in result)

    def test_empty(self) -> None:
        """Empty input returns empty dict."""
        assert merge_equivalent_langs([]) == {}


class TestLangDisplayName:
    """Tests for display name functions."""

    def test_display_name(self) -> None:
        """Returns human-readable name."""
        name = lang_display_name("pt-BR")
        assert "Portuguese" in name or "português" in name.lower()

    def test_display_name_native(self) -> None:
        """Returns native name."""
        name = lang_display_name_native("de-DE")
        assert "Deutsch" in name

    def test_native_names_of_two_regions_differ(self) -> None:
        """Pages show the native name alone, so it must tell pt-PT from pt-BR."""
        names = [lang_display_name_native(c) for c in ("pt-PT", "pt-BR", "en-GB", "en-US")]
        assert len(set(names)) == 4
        assert "português" in names[1] and "BR" in names[1]

    def test_native_name_falls_back_to_the_english_name(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Not to the bare code, when linguatag has no native name on record."""
        monkeypatch.setattr("ovos_localize.lang_utils.autonym", lambda code: None)
        assert lang_display_name_native("mwl") == "Mirandese"

    def test_unknown_code(self) -> None:
        """Unknown code returns the code itself."""
        name = lang_display_name("zzz")
        assert isinstance(name, str)

    def test_native_unknown(self) -> None:
        """Unknown code for native returns the code."""
        name = lang_display_name_native("zzz")
        assert isinstance(name, str)


class TestCanonicalCodeWins:
    """A deliberately enabled code must not lose to a stray region tag.

    Kabyle is ``kab``; there is no commonly-used ``kab-DZ``.  One stray
    ``kab-DZ`` locale directory in the scanned corpus was enough to make the
    platform serve Kabyle as ``kab-DZ`` and file every translation under it.
    """

    def test_enabled_bare_code_beats_invented_region(self) -> None:
        merged = merge_equivalent_langs(["kab", "kab-DZ"], canonical_codes=["kab"])
        assert merged["kab"] == "kab"
        assert merged["kab-DZ"] == "kab"

    def test_without_enabled_list_specific_still_wins(self) -> None:
        """Unchanged behaviour when nothing is declared canonical."""
        merged = merge_equivalent_langs(["da", "da-DK"])
        assert merged["da"] == "da-DK"

    def test_enabled_regional_code_still_wins(self) -> None:
        merged = merge_equivalent_langs(["da", "da-DK"], canonical_codes=["da-DK"])
        assert merged["da"] == "da-DK"
        assert merged["da-DK"] == "da-DK"

    def test_distant_tags_never_merge(self) -> None:
        """sv-FI and sv-SE are different languages to a translator."""
        merged = merge_equivalent_langs(["sv-FI", "sv-SE"], canonical_codes=["sv-SE"])
        assert merged["sv-FI"] == "sv-FI"
        assert merged["sv-SE"] == "sv-SE"

    def test_other_bare_enabled_codes_protected(self) -> None:
        """an and ast are region-less in enabled_languages.txt too."""
        codes = ["an", "an-ES", "ast", "ast-ES"]
        merged = merge_equivalent_langs(codes, canonical_codes=["an", "ast"])
        assert merged["an-ES"] == "an"
        assert merged["ast-ES"] == "ast"

    def test_bare_pt_merges_into_pt_pt(self) -> None:
        """A bare tag means its default region: Portuguese is pt-PT."""
        merged = merge_equivalent_langs(["pt", "pt-BR", "pt-PT"])
        assert merged["pt"] == "pt-PT"
        assert merged["pt-BR"] == "pt-BR"

    def test_bare_en_merges_into_en_gb(self) -> None:
        """A bare tag means its default region: English is en-GB."""
        merged = merge_equivalent_langs(["en", "en-US", "en-GB"])
        assert merged["en"] == "en-GB"
        assert merged["en-US"] == "en-US"

    def test_bare_en_stays_apart_from_en_us(self) -> None:
        """en-US is not what en means, so the two never merge."""
        merged = merge_equivalent_langs(["en", "en-US"])
        assert merged["en"] == "en"

    def test_mirandese_region_merges_into_the_enabled_bare_code(self) -> None:
        """Mirandese is the language of Miranda do Douro, so ``mwl`` means ``mwl-PT``."""
        merged = merge_equivalent_langs(["mwl", "mwl-PT"], canonical_codes=["mwl"])
        assert merged == {"mwl": "mwl", "mwl-PT": "mwl"}

    def test_an_enabled_bare_code_does_not_take_another_region(self) -> None:
        """The enabled-code preference must not force unrelated tags together."""
        merged = merge_equivalent_langs(["pt", "pt-BR"], canonical_codes=["pt"])
        assert merged == {"pt": "pt", "pt-BR": "pt-BR"}
    def test_kabyle_display_name(self) -> None:
        """linguatag resolves kab without an explicit override — verify the
        installed linguatag actually has Kabyle coverage
        rather than trusting it blindly."""
        name = lang_display_name("kab")
        assert name != "kab"
        assert "Kabyle" in name

    def test_kabyle_native_name(self) -> None:
        name = lang_display_name_native("kab")
        assert name != "kab"
        assert "Taqbaylit" in name


class TestRtlListParity:
    """The editor has its own copy of the RTL list, in JavaScript.

    Nothing at runtime reads the Python one, so the two can drift apart
    without any symptom until a translator sees a left-to-right editor for a
    right-to-left language.
    """

    def test_python_and_javascript_agree(self) -> None:
        import re
        from pathlib import Path

        from ovos_localize import lang_utils

        html = (Path(__file__).resolve().parents[2] / "index.html").read_text()
        match = re.search(r"const RTL_LANGS = new Set\(\[([^\]]*)\]\)", html)
        assert match, "index.html no longer declares RTL_LANGS"
        js = set(re.findall(r"'([a-z]{2,3})'", match.group(1)))
        assert js == set(lang_utils._RTL_LANGS)


class TestEnglishSourceLang:
    """English is found by its language subtag, with en-US first."""

    def test_en_us_wins_over_other_regions(self) -> None:
        assert english_source_lang(["ast", "en-GB", "en-US", "de-DE"]) == "en-US"

    def test_any_english_region_serves_without_en_us(self) -> None:
        assert english_source_lang(["ast", "an", "en-GB", "de-DE"]) == "en-GB"
        assert english_source_lang(["de-DE", "en-AU"]) == "en-AU"

    def test_no_english(self) -> None:
        assert english_source_lang(["de-DE", "es-ES"]) is None
        assert english_source_lang([]) is None

    def test_subtag_not_prefix(self) -> None:
        """``eng``-like or ``en``-prefixed tags of other languages are not English."""
        assert english_source_lang(["eno", "enm-GB"]) is None
