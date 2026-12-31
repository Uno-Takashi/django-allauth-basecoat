from django.apps import AppConfig


class AllauthBasecoatConfig(AppConfig):
    name = "allauth_basecoat"
    verbose_name = "allauth in Basecoat"

    def ready(self) -> None:
        from . import checks  # noqa: F401
