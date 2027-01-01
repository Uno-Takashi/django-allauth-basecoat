"""Every style of Basecoat can be read."""

import pytest
from django.test import override_settings
from states import STATES

from allauth_basecoat.kit import STYLES


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize(
    "name", [name for name in ("login-error", "email-message", "keys", "consent") if name in STATES]
)
@pytest.mark.parametrize("style", STYLES)
def test_style(style, name, scheme, show, new_page):
    axe = pytest.importorskip("axe_playwright_python.sync_playwright").Axe()
    page = new_page(viewport={"width": 360, "height": 740}, color_scheme=scheme, reduced_motion="reduce")
    with override_settings(ALLAUTH_BASECOAT={"STYLE": style}):
        show(page, name)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    results = axe.run(page, options={"runOnly": ["color-contrast"]})
    assert results.violations_count == 0, results.generate_report()


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("style", STYLES)
def test_style_under_the_mouse(style, scheme, show, new_page, faint_under_the_mouse):
    page = new_page(color_scheme=scheme)
    with override_settings(ALLAUTH_BASECOAT={"STYLE": style}):
        show(page, "email")
    assert faint_under_the_mouse(page) == []
