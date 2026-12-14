"""Typed-slot surfaces come from numtag and chronologia.

Expected values are the output of ovos-number-parser 24.7.0a1 and
ovos-date-parser 22.0.1a9 for the same anchors, computed before the switch.
"""
import pytest

from ovos_localize.corpus import typed_slots

NUMBERS = {
    "en-US": ["3", "three", "15", "fifteen", "42", "forty-two"],
    "pt-PT": ["3", "três", "15", "quinze", "42", "quarenta e dois"],
    "de-DE": ["3", "drei", "15", "fünfzehn", "42", "zweiundvierzig"],
    "fr-FR": ["3", "trois", "15", "quinze", "42", "quarante-deux"],
    "es-ES": ["3", "tres", "15", "quince", "42", "cuarenta y dos"],
    "ja-JP": ["3", "三", "15", "十五", "42", "四十二"],
}

DATES = {
    "pt-PT": ["sexta-feira, quinze de março de dois mil e vinte e quatro",
              "quinta-feira, quatro de julho de dois mil e vinte e quatro",
              "sexta-feira, vinte e dois de novembro de dois mil e vinte e quatro"],
    "de-DE": ["Freitag, fünfzehnter März zweitausendvierundzwanzig",
              "Donnerstag, vierter Juli zweitausendvierundzwanzig",
              "Freitag, zweiundzwanzigster November zweitausendvierundzwanzig"],
    "fr-FR": ["vendredi quinze mars deux mille vingt-quatre",
              "jeudi quatre juillet deux mille vingt-quatre",
              "vendredi vingt-deux novembre deux mille vingt-quatre"],
    "es-ES": ["viernes, quince de marzo de dos mil veinticuatro",
              "jueves, cuatro de julio de dos mil veinticuatro",
              "viernes, veintidós de noviembre de dos mil veinticuatro"],
    "it-IT": ["venerdì, quindici marzo duemilaventiquattro",
              "giovedì, quattro luglio duemilaventiquattro",
              "venerdì, ventidue novembre duemilaventiquattro"],
    # chronologia does not write fi: the date parser answers
    "fi-FI": ["perjantai viidestoista maaliskuu 2024",
              "torstai neljäs heinäkuu 2024",
              "perjantai kahdeskymmenestoinen marraskuu 2024"],
}


@pytest.mark.parametrize("lang", NUMBERS)
def test_numbers(lang):
    assert typed_slots._numbers(lang) == NUMBERS[lang]


@pytest.mark.parametrize("lang", DATES)
def test_dates(lang):
    assert typed_slots._dates(lang) == DATES[lang]
