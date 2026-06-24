"""Backward-compatible entry point for the refactored package."""

from password_strength.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
