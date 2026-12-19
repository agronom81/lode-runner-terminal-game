---
status: Living
updated_at: "2026-12-19"
---

# Domain Context — lode-runner

## Glossary

- Chest — A collectible required to complete its level.
- Exit — A location where the Player can complete the current level once every chest has been collected.
- Floor hole — A temporary opening burned by the Player that the Player can cross and that holds a guard until it climbs out.
- Guard — An opponent that pursues the Player in real time and causes a level restart on contact.
- Ladder — A route the Player can climb to move between platform heights.
- Level — An original playable layout with a starting arrangement and an exit.
- Level restart — A fresh attempt at the current level from its starting arrangement.
- Level sequence — The three original levels played in order during one session.
- Platform — A surface that supports the Player during horizontal movement.
- Player — The person who starts and plays the game in an interactive terminal.
- Session — One run of the game, from launch until quit.

## Invariants

- Completing a level requires collecting every chest in that level and reaching its exit.
- A guard catch or a fall from a platform edge restarts the current level.
- Completed levels advance the session through the bundled sequence in order.
