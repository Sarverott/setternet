"""seiaic-techlab: the Python control of the lab - inspect, create, adjust, destroy."""

__version__ = "0.1.5"


def main() -> None:
    from .cli import main as cli

    cli()
