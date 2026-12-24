---
id: "T12"
title: "Add the Expedition campaign and expand gameplay rules"
layer: "app"
deps: ["T9"]
acs: []
files_hint:
  - "terminal_runner/assets/levels/"
  - "terminal_runner/levels.py"
  - "terminal_runner/game.py"
  - "terminal_runner/terminal.py"
  - "README.md"
file: "docs/features/lode-runner/tasks/expedition-campaign-and-gameplay.md"
owner: "Implementation lead"
status: "done"
step: "COMMIT"
completed_at: "2026-12-24"
---

# T12 — Add the Expedition campaign and expand gameplay rules

## Delivered

- Added 150 original Expedition maps after Terraces, Longwalk, and Switchback. The loader preflights all 153 maps in play order. Expedition introduces rope crossings and branching routes, then increases the guard count to three. [Level order](../../../../terminal_runner/levels.py)
- Added rope traversal and dropping, indestructible concrete, false bricks, and hidden exit ladders. Gravity moves players and guards through unsupported cells. The remaining gold count includes any gold that guards are carrying, so hidden ladders stay concealed until the player collects it. [Map symbols](../../../../README.md#level-files)
- Guards prioritize a clear horizontal path when they share the player's row. Otherwise they scan down, up, left, then right for ladder exits and landings. They prefer the player's height, then the nearest floor above it, then the nearest floor below it. When several paths reach the player's height, they use the shortest path to that height. [Game rules](../../../../terminal_runner/game.py)
- The player can move up to six times per second. Guards can pursue up to three times per second, with staggered updates. They carry gold for a random 5–15 steps before dropping it on a clear brick or concrete floor when possible. A guard entering a hole drops its gold above the hole. [Game rules](../../../../terminal_runner/game.py)
- A dug hole closes 4.5 seconds after digging and shows a warning during its final 1.25 seconds. A trapped guard waits 2.75 seconds, then warns for 0.65 seconds before trying to climb out. Standing on its head delays the escape. If the hole closes first, the guard respawns in a free cell near the top and can fall to a platform. [Play instructions](../../../../README.md#play)
- Adjusted guard starts on some Expedition maps and moved gold on `expedition-101` to account for the new pursuit and gold-carrying rules. [Bundled maps](../../../../terminal_runner/assets/levels/)

## Verification

- One continuous automated rules-engine session completed all **153 levels** with the random seed set to `411` and 11,836 inputs at the player step interval. The bundle check also verified that every map fits the 80 × 24 terminal target.
- All **43 unittest cases** passed, including pseudoterminal startup, resize, and quit checks. The [three-level release playthrough](../playtest-results.md) and [release timing report](../gameplay-timing-results.md) record the earlier terminal measurements.

```sh
python3 -m compileall -q terminal_runner tests
python3 -m unittest discover -s tests
```
