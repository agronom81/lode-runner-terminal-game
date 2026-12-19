---
status: living
updated_at: "2026-12-19"
---

# Roadmap — Terminal Runner

> This roadmap orders the work by dependency. Dates are reserved for shipped milestones. Feature specifications hold the implementation details.

## Destination

A player on macOS or Linux can launch Terminal Runner with one documented command and complete a sequence of original levels in a single terminal session by collecting every chest, evading guards, and reaching each exit.

## Steps

| # | Step | Source | Size | Status |
|---|---|---|:---:|---|
| 1 | Terminal launch (`scaffold`). Open and quit a minimal terminal session using the documented command on macOS and Linux. | [architecture-map.md § Frontend / UI foundation](architecture-map.md#frontend--ui-foundation), [idea-brief.md § 5. Out of scope](idea-brief.md#5-out-of-scope) | S | idea |
| 2 | First playable level (`first-playable-level`). Run across platforms, climb ladders, collect every chest, and reach the exit in one original level. A fall from a platform edge restarts the level. | [idea-brief.md § 7. Recommendation](idea-brief.md#7-recommendation) | M | idea |
| 3 | Guard chase and traps (`guard-chase-and-traps`). Evade real-time guards that move slightly slower than the player and slow them down by burning holes in the floor to either side. A catch restarts the current level. | [idea-brief.md § 7. Recommendation](idea-brief.md#7-recommendation) | M | idea |
| 4 | Original level sequence (`original-level-sequence`). Advance through several original levels in one session. Verify that a player can follow the README and finish the sequence on macOS and Linux. | [idea-brief.md § 5. Out of scope](idea-brief.md#5-out-of-scope), [idea-brief.md § 6. Risks](idea-brief.md#6-risks), [idea-brief.md § 7. Recommendation](idea-brief.md#7-recommendation) | M | idea |
| 5 | First release specification ([`lode-runner`](features/lode-runner/)). Covers the playable release across steps 1–4. | [First release spec](features/lode-runner/spec.md) | M | building |

## Not yet specified

All current steps are defined well enough to size.

## Out of scope

- Standalone executables are outside the agreed launch model. The player runs the game with Python. [Idea brief](idea-brief.md#5-out-of-scope)
- Windows support is outside the initial macOS and Linux release. [Idea brief](idea-brief.md#5-out-of-scope)
- Reproductions of existing levels or visuals are outside the agreed scope for original content. [Idea brief](idea-brief.md#5-out-of-scope)

## Open decisions

| # | Question | Type | Owner | Blocks |
|---|---|:---:|:---:|:---:|
| D1 | What movement rates and floor-hole timing let a player reliably escape a guard? Verify through the chase and trap playtests in the release spec. | prototype | agent | 3 |
| D2 | Can Players finish the three-level sequence within the agreed time target? Record elapsed time and restarts in the release playtest. | task | agent | 4 |
| D3 | Does the full sequence run with Python 3.11 on both macOS and Linux? Verify the documented minimum with a complete playthrough on each platform. | task | agent | 4 |

## Decisions so far

- The first version has three consecutive levels with original maps and visuals. The sequence introduces traversal, adds floor-hole tactics, and then combines them. [First release spec](features/lode-runner/spec.md#1-context)
- Python 3.11+ and `curses` are the agreed runtime, with `python3 -m terminal_runner` as the launch command. [ADR 0001](adr/0001-python-curses.md)
- The game rules and terminal adapter live in separate modules. [ADR 0002](adr/0002-separate-game-and-terminal.md)
- Bundled text maps define the levels, and session state lives in memory. [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)

## Dependency graph

```mermaid
flowchart LR
  s1["1 · Terminal launch"] -->|"Provides the entry point and terminal session used to play a level"| s2["2 · First playable level"]
  s2 -->|"Provides player movement and a level reset that guard collisions can trigger"| s3["3 · Guard chase and traps"]
  s3 -->|"Provides the chase and trap rules needed to verify that the bundled layouts are playable"| s4["4 · Original level sequence"]
```

## Execution path

Each wave has one implementation lane. The zone lists show where the work lands.

| Wave | Steps | Zone per step (why parallel-safe) | Unlocks |
|:---:|---|---|---|
| 1 | 1 · Terminal launch | `terminal_runner/` (new), `tests/` (new), `.github/workflows/ci.yml` (new), `README.md` (new), `AGENTS.md` (new) | A session that starts and exits from the terminal |
| 2 | 2 · First playable level | `terminal_runner/__main__.py` (new), `terminal_runner/game.py` (new), `terminal_runner/terminal.py` (new), `terminal_runner/levels.py` (new), `terminal_runner/assets/levels/` (new), `tests/` (new) | One level the player can finish |
| 3 | 3 · Guard chase and traps | `terminal_runner/game.py` (new), `terminal_runner/terminal.py` (new), `terminal_runner/levels.py` (new), `terminal_runner/assets/levels/` (new), `tests/` (new) | A level that exercises the full gameplay loop |
| 4 | 4 · Original level sequence | `terminal_runner/__main__.py` (new), `terminal_runner/game.py` (new), `terminal_runner/terminal.py` (new), `terminal_runner/levels.py` (new), `terminal_runner/assets/levels/` (new), `tests/` (new), `README.md` (new) | Full playthrough on both platforms |

## Shipped

| Step | Shipped | Link |
|---|---|---|
