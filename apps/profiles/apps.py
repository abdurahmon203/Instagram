from django.apps import AppConfig


class ProfilesConfig(AppConfig):
    name = 'apps.profiles'

    def ready(self) -> None:
        # Register signals when app is ready.
        from . import signals  # noqa: F401
