"""Entry point for the Travel Assistant CLI."""
import config  # noqa: F401  (must import first — sets up env/logging before other libs load)
import cli

if __name__ == "__main__":
    cli.run()