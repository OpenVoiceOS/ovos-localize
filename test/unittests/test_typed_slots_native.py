"""Typed-slot surfaces come from numtag and chronologia.

A language with no writer has no surface, so its template is left out of the
corpus.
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
    "ta-IN": ["3", "மூன்று", "15", "பதினைந்து", "42", "நாற்பத்திரண்டு"],
}

# ISO 639-2 "no linguistic content": no library can have words for it
NO_LANGUAGE = "zxx"

DATES = {
    "en-US": ["Friday, March fifteenth twenty twenty-four",
              "Thursday, July fourth twenty twenty-four",
              "Friday, November twenty-second twenty twenty-four"],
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
    # the month after the day is a partitive in Finnish
    "fi-FI": ["perjantai viidestoista maaliskuuta kaksituhatta kaksikymmentäneljä",
              "torstai neljäs heinäkuuta kaksituhatta kaksikymmentäneljä",
              "perjantai kahdeskymmenestoinen marraskuuta kaksituhatta kaksikymmentäneljä"],
}

# 300, 3600 and 5400 seconds. The plural of "minut" after a
# number from 5 is the genitive in Czech; Unicode CLDR units has the forms.
DURATIONS = {
    "en-US": ["five minutes", "one hour", "one hour thirty minutes"],
    "de-DE": ["fünf Minuten", "eine Stunde", "eine Stunde dreißig Minuten"],
    "pt-PT": ["cinco minutos", "uma hora", "uma hora trinta minutos"],
    "cs-CZ": ["pět minut", "jedna hodina", "jedna hodina třicet minut"],
    "ro-RO": ["cinci minute", "o oră", "o oră treizeci de minute"],
    "nl-NL": ["vijf minuten", "één uur", "één uur dertig minuten"],
}


@pytest.mark.parametrize("lang", NUMBERS)
def test_numbers(lang):
    assert typed_slots._numbers(lang) == NUMBERS[lang]


@pytest.mark.parametrize("lang", DATES)
def test_dates(lang):
    assert typed_slots._dates(lang) == DATES[lang]


@pytest.mark.parametrize("lang", DURATIONS)
def test_durations(lang):
    assert typed_slots._durations(lang) == DURATIONS[lang]


def test_a_language_with_no_writer_has_no_date_and_no_duration():
    assert typed_slots.values_for("date", NO_LANGUAGE) == ()
    assert typed_slots.values_for("duration", NO_LANGUAGE) == ()


def test_a_language_without_a_lexicon_has_only_digits():
    assert typed_slots.values_for("number", NO_LANGUAGE) == ("3", "15", "42")


def test_a_fault_in_a_writer_is_not_an_empty_answer(monkeypatch):
    def broken(lang):
        raise TypeError("a changed signature")
    monkeypatch.setitem(typed_slots._GENERATORS, "duration", broken)
    with pytest.raises(TypeError):
        typed_slots.values_for("duration", "en-US")
