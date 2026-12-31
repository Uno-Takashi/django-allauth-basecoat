"""What is particular to Basecoat."""

from collections.abc import Callable
from typing import Any

STYLES = ("vega", "nova", "maia", "lyra", "mira", "luma", "sera", "rhea")

# Option: its default and the values that it can have
OPTIONS: dict[str, tuple[Any, tuple[str, ...]]] = {"STYLE": ("vega", STYLES)}

# The class of a form field, by `kind` in the template tags
WIDGETS = {
    "text": "input",
    "file": "input",
    "checkbox": "input",
    "select": "select",
    "textarea": "textarea",
}


def stylesheet(option: Callable[[str], Any]) -> str:
    return f"allauth_basecoat/css/{option('STYLE')}.css"
