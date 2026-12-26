from django.apps import AppConfig


class RankingsConfig(AppConfig):
    name = "apps.rankings"

    def ready(self):
        from . import signals  # noqa: F401
