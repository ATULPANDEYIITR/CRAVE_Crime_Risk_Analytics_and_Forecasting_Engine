"""Compatibility entry point for an installed CRAVE package."""

from crave.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
