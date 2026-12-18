"""Launch Terminal Runner from the repository root."""

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Start Terminal Runner. Press q to quit."
    )
    parser.parse_args()

    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("Terminal Runner requires an interactive terminal.", file=sys.stderr)
        return 1

    try:
        from curses import error as CursesError

        from .terminal import run_session
    except ImportError as error:
        print(f"Terminal Runner requires curses: {error}", file=sys.stderr)
        return 1

    try:
        run_session()
    except CursesError:
        print("Terminal Runner could not run a curses session.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
