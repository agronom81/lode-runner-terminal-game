---
status: Accepted
owner: "Project owner"
reviewers: []
updated_at: "2026-12-18"
feature_size: ""
ticket: ""
---

# 0001 — Use Python 3.11+ and curses

- **Status:** Accepted
- **Date:** 2026-12-18
- **Deciders:** Project owner, Codex

## Context

The game must run in a terminal on macOS and Linux. The display updates in real time during play, and a single command starts a session when Python is available.

## Decision drivers

- Launch the game from the repository with one command. [Brief, §5](../idea-brief.md#5-out-of-scope)
- Support keyboard input and update the game state while waiting for input. [Brief, §§6–7](../idea-brief.md#6-risks)

## Considered options

1. **Standard library module `curses`.** Provides ways to read keystrokes, update the screen, and manage the terminal session.
2. **ANSI escape sequences and `termios`.** Also uses only the standard library, with custom handling for keystrokes and terminal modes.

## Decision outcome

**Chosen:** Python 3.11+ and `curses`. The command `python3 -m terminal_runner` launches the game from the repository root. The entry point parses arguments and reports startup errors through `stderr` and the exit code. The terminal session uses `curses.wrapper` to restore the terminal mode on exit.

## Consequences

**Positive**
- Players need only Python with `curses` available. There is no separate package to install.

**Negative**
- Launching the game requires an available `curses` module and a suitable interactive terminal. Testing an actual launch in CI requires a pseudoterminal.

**Neutral**
- The scaffold verifies startup and exit with the minimum supported Python version on macOS and Linux.

## Links

- [Game brief](../idea-brief.md)
- [Architecture map](../architecture-map.md#stack)
- [ADR 0002](0002-separate-game-and-terminal.md)
