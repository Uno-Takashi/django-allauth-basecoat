import pytest
from django.test import override_settings

BACKGROUND = "getComputedStyle(document.body).backgroundColor"


@pytest.mark.parametrize("system", ["light", "dark"])
def test_a_fixed_scheme_wins_over_the_system(system, show, new_page):
    colours = {}
    for scheme in ("auto", "light", "dark"):
        page = new_page(color_scheme=system)
        with override_settings(ALLAUTH_BASECOAT={"COLOR_SCHEME": scheme}):
            show(page, "login")
        colours[scheme] = page.evaluate(BACKGROUND)
    assert colours["auto"] == colours[system]
    assert colours["light"] != colours["dark"]


def test_the_focus_can_be_seen(show, new_page):
    """Every stop of the Tab key looks different with the focus."""
    page = new_page(reduced_motion="reduce")
    show(page, "login")
    look = """element => {
        const style = getComputedStyle(element), around = getComputedStyle(element.parentElement);
        const names = ["outline", "boxShadow", "borderColor", "backgroundColor", "backgroundImage"];
        return JSON.stringify([...names.map((name) => style[name]), ...names.map((name) => around[name])]);
    }"""
    stops = page.locator("a[href], button, input:not([type=hidden])")
    # The first ones by keyboard, so that `:focus-visible` counts.
    for index in range(stops.count()):
        stop = stops.nth(index)
        page.evaluate("document.activeElement.blur()")
        before = stop.evaluate(look)
        page.keyboard.press("Shift")
        stop.focus()
        page.wait_for_timeout(50)
        assert stop.evaluate(look) != before, stop.evaluate("element => element.outerHTML")


def test_right_to_left(show, new_page, settings):
    settings.LANGUAGE_CODE = "ar"
    page = new_page(viewport={"width": 1280, "height": 800})
    show(page, "email")
    menu, content = page.locator(".aa-nav").bounding_box(), page.locator(".aa-content").bounding_box()
    assert menu["x"] > content["x"]


def test_forced_colours(show, new_page):
    page = new_page(forced_colors="active")
    show(page, "login")
    borders = page.locator("form button").first.evaluate("element => getComputedStyle(element).borderStyle")
    assert borders != "none"
