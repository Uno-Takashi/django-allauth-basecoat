"""Every style of Basecoat can be read."""

import pytest
from django.test import override_settings
from states import STATES

from allauth_basecoat.kit import STYLES

from .reading import faint_under_the_mouse, problems


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize(
    "name", [name for name in ("login-error", "email-message", "keys", "consent") if name in STATES]
)
@pytest.mark.parametrize("style", STYLES)
def test_style(style, name, scheme, show, new_page):
    page = new_page(viewport={"width": 360, "height": 740}, color_scheme=scheme, reduced_motion="reduce")
    with override_settings(ALLAUTH_BASECOAT={"STYLE": style}):
        show(page, name)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert problems(page, rules=["color-contrast"]) == []


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("style", STYLES)
def test_style_under_the_mouse(style, scheme, show, new_page):
    page = new_page(color_scheme=scheme)
    with override_settings(ALLAUTH_BASECOAT={"STYLE": style}):
        show(page, "email")
    assert faint_under_the_mouse(page) == []
