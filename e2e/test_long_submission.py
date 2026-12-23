"""A translation that does not fit in a GitHub link is pasted instead.

GitHub answers "Your request URL is too long" to a pre-filled issue link over
about 8 000 characters, which a 46-line .intent file already reaches.
"""

import base64
import re

SUBMIT = """(content) => {
  window.opened = [];
  window.open = (url) => { window.opened.push(url); };
  window.result = submitTranslation(
    'emkay-voice', 'ovos-skill-when', 'locale/kab/rule.intent',
    content, 'kab', 'rule.intent', 'main');
  window.result.then((r) => { window.settled = r; }, (e) => { window.failed = e.message; });
}"""

LONG = "".join(f"ticki {{thing}} ɣef {n} n tmeddit azekka\n" for n in range(200))


def _load(page, base_url):
    page.goto(base_url + "/")
    page.wait_for_selector("h1")


def _content(body):
    """Read the submission the way submit_translation.yml does."""
    assert re.search(r"<!--\s*TRANSLATION_META\s+([\s\S]*?)-->", body)
    match = re.search(r"<content>([\s\S]*?)</content>", body)
    return base64.b64decode(match.group(1)).decode()


def test_short_submission_is_still_one_link(page, base_url):
    _load(page, base_url)
    page.evaluate(SUBMIT, "azul\n")
    page.wait_for_function("window.settled === true")
    (url,) = page.evaluate("window.opened")
    assert "&body=" in url
    assert page.locator("#paste-body").count() == 0


def test_long_submission_is_copied_and_opened_without_a_body(page, base_url):
    _load(page, base_url)
    page.evaluate(SUBMIT, LONG)
    page.locator("#paste-open").click()
    page.wait_for_function("window.settled === true")

    (url,) = page.evaluate("window.opened")
    assert "body=" not in url
    assert "title=" in url
    assert len(url) < 6000

    page.evaluate(
        "() => { const t = document.createElement('textarea'); t.id = 'pasted';"
        " document.body.prepend(t); t.focus(); }"
    )
    page.keyboard.press("ControlOrMeta+V")
    assert _content(page.locator("#pasted").input_value()) == LONG


def test_cancel_opens_nothing(page, base_url):
    _load(page, base_url)
    page.evaluate(SUBMIT, LONG)
    page.locator("#paste-cancel").click()
    page.wait_for_function("window.settled === false")
    assert page.evaluate("window.opened") == []


def test_failed_copy_keeps_the_text_on_screen(page, base_url):
    _load(page, base_url)
    page.evaluate("document.execCommand = () => false")
    page.evaluate(SUBMIT, LONG)
    page.locator("#paste-open").click()
    assert page.locator("#paste-error").is_visible()
    assert page.evaluate("window.opened") == []
    assert _content(page.locator("#paste-body").input_value()) == LONG
    page.locator("#paste-open").click()
    page.wait_for_function("window.settled === true")
    assert len(page.evaluate("window.opened")) == 1


def test_submission_over_the_issue_limit_is_refused(page, base_url):
    _load(page, base_url)
    page.evaluate(SUBMIT, LONG * 10)
    page.wait_for_function("window.failed")
    assert "too large" in page.evaluate("window.failed")
    assert page.evaluate("window.opened") == []
