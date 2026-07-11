from importlib.metadata import version

from radlex_order_harmonizer import __version__


def test_package_version_matches_distribution_metadata() -> None:
    assert __version__ == version("radlex-order-harmonizer")
