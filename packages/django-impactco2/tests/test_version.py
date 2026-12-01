from importlib.metadata import version

from impactco2 import __version__


def test_version() -> None:
    assert __version__ == version("django-impactco2")
