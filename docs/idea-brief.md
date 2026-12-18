---
status: Draft
owner: "Unassigned"
updated_at: "2026-12-18"
depth: "medium"
---

# Idea brief — terminal-runner

## 1. Raw idea

> I want to make a Lode Runner clone that runs in the terminal. I played a game like that a long time ago as a kid. Sometimes I feel like playing something simple, and that was a fun game. It would also be fun to play in the terminal without a graphical interface. You just run a file and start playing.

## 2. Problem

The project owner occasionally wants to play a simple game that evokes a childhood favorite. The expected flow is to run a file in the terminal and start playing immediately. This comes from the owner's original description (owner-reported).

## 3. Users

The project owner is the first player. They want to launch the game for short sessions whenever they feel like playing (owner-reported).

## 4. Why now

The motivation is nostalgia and the desire to play a terminal game from time to time (owner-reported). The owner did not specify a deadline.

## 5. Out of scope

The first version runs in the terminal on macOS and Linux. One command launches it when Python is available. Standalone executable packaging and Windows support are outside the agreed scope (owner decision).

The brief calls for original levels and visuals. Lode Runner serves as inspiration for the general mechanics.

## 6. Risks

- **Assumption** — Keyboard input and real-time guard movement will feel equally predictable on macOS and Linux. To verify the first build, follow the README to launch the game and complete a level on both platforms.
- **Owner-reported** — The game rules, target platforms, and launch requirements come from the owner's interview answers.
- **Source-verified** — Git initially tracked only `.gitignore` (verified with `git ls-files` at commit `3b75d4f`). The feel of the controls and the pace of the chase still need playtesting.

## 7. Recommendation

The agreed scope covers several consecutive levels. The player runs across platforms, climbs ladders, collects chests, and burns holes in the floor to the left or right to slow down guards. Guards move in real time and are slightly slower than the player. If a guard catches the player or the player falls off a platform edge, the current level restarts. To complete each level, the player must collect every chest and reach the exit.

A single level would have been a faster way to test the mechanics. The owner chose several levels so players could complete a longer sequence in one session. The first version succeeds if a player can open the README, run the launch command, and complete the sequence on macOS and Linux. The README must specify the minimum supported Python version and the exact launch command.

Outcome: ready-for-specify. The next step is to describe the rules and acceptance criteria for the first version.

## 8. Open questions

- The exact number and difficulty of levels will determine the length of a session. Define these in the specification and verify them through playtesting. No owner has been assigned.
- The relative movement speeds and the behavior of holes will determine whether players can reliably escape guards. Define these in the specification and verify them in a level. No owner has been assigned.
- The minimum Python version determines the requirement in the README. Verify it by running the game with that version on both platforms. No owner has been assigned.
