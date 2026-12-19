---
status: Draft
owner: "Project owner"
reviewers: ["Project owner"]
updated_at: "2026-12-19"
feature_size: "M"
---

# Spec — lode-runner

**Glossary** [Domain context](CONTEXT.md)

**Sources** [Idea brief](../../idea-brief.md), [roadmap](../../roadmap.md), [architecture map](../../architecture-map.md), [README](../../../README.md), [accepted launch decision](../../adr/0001-python-curses.md), [accepted session decision](../../adr/0003-text-levels-in-memory-sessions.md)

## 1. Context

The project owner wants a simple platform game they can start in a terminal and play in short sessions. The first Player is the project owner. The motivation is the owner's memory of playing Lode Runner as a child and wanting a similar kind of game for occasional play.

The first release builds on a scaffold that can open and quit a terminal session. It adds an ordered sequence of three original levels. The first introduces traversal, the second introduces floor-hole tactics, and the third combines them. The Player crosses platforms, climbs ladders, collects chests, and burns temporary floor holes to delay guards until they climb out. A guard catch or a fall from a platform edge restarts the current level. Collecting all its chests and reaching its exit completes it.

The first level gives the Player room to practice platform movement and climbing. The second offers a chase where a floor hole can slow a guard. The third offers both traversal and floor-hole tactics. Alternate routes are valid, and the Player can complete any level without burning a hole.

The release targets interactive terminals on macOS and Linux. Players launch the game with one documented command from the project directory. Progress stays in the current session. The brief records the owner's product decisions and identifies playtesting as the way to verify controls and chase pacing.

## 2. Goals

- Enable the Player to launch and quit from the terminal using the README on both target platforms.
- Let the Player read the level, climb, collect chests, evade guards with floor holes, and retry after a mistake.
- Let the Player complete the original level sequence in one session and recognize when the sequence is finished.

## 3. Non-goals

- Standalone executable packaging is outside scope because the agreed launch uses an installed runtime.
- Windows support is outside the initial macOS and Linux release.
- Replicas of existing levels, art, or other game assets are outside scope because the release uses original content.
- Persistent saves are outside scope because the release is designed around one local session.

## 4. User stories

### US-01: Start and quit a session

**As a** Player\
**I want** to launch from the README and quit using the displayed control\
**So that** I can play when I have a few minutes and return to my terminal.

### US-02: Move through a level

**As a** Player\
**I want** to run across platforms, climb ladders, and see the objects on the map\
**So that** I can choose and follow a route through the level.

### US-03: Collect chests and escape

**As a** Player\
**I want** to collect chests and see when the exit is available\
**So that** I can finish the level once I have collected them all.

### US-04: Break a guard's pursuit

**As a** Player\
**I want** to outrun guards and burn a floor hole to either side\
**So that** I can delay a pursuing guard and reach a safe position.

### US-05: Retry the current level

**As a** Player\
**I want** a fresh attempt after a guard catches me or I fall from a platform edge\
**So that** I can try the same level again from its starting arrangement.

### US-06: Finish the level sequence

**As a** Player\
**I want** to advance through the three original levels and see a completion message\
**So that** I know when I have finished the game.

## 5. Acceptance criteria

### AC-01 (US-01) — happy path

**Given** the Player has an interactive terminal of at least 80 columns by 24 rows and the documented prerequisites on macOS or Linux\
**When** the Player runs the README launch command\
**Then** the first level opens ready to play, and the Player can see the controls and quit back to a usable terminal.

### AC-01a (US-01) — edge case

**Given** the Player is starting or playing a session in an interactive terminal\
**When** the terminal is smaller than 80 columns by 24 rows at launch or after a resize\
**Then** the game waits without advancing play or gameplay timers, shows the required size as space permits, and accepts `q` to quit. Once the terminal is large enough, the game starts or resumes the same attempt.

### AC-02 (US-01) — error

**Given** the Player is trying to launch without an interactive terminal\
**When** the Player runs the documented command\
**Then** the launch fails and a plain-language message explains that an interactive terminal is required.

### AC-02a (US-01) — error

**Given** a bundled level is missing or contains an invalid map\
**When** the Player runs the documented launch command\
**Then** the game exits before play begins and reports a load failure that identifies the affected level.

A valid bundled map is a rectangular UTF-8 grid containing exactly one Player start, exactly one exit, and at least one chest. Each grid cell uses one of these symbols.

| Symbol | Map cell |
|---|---|
| `.` | Empty |
| `#` | Solid floor |
| `H` | Ladder |
| `C` | Chest |
| `E` | Exit |
| `P` | Player start |
| `G` | Guard start |

Verify that the maps can be completed during playtesting.

### AC-03 (US-02) — happy path

**Given** the Player is in an original level with connected platforms and a ladder\
**When** the Player moves left or right on a platform or climbs up or down on the ladder\
**Then** the Player moves in the requested direction along the available route and can distinguish platforms, ladders, chests, exits, guards, and open floor holes when present.

### AC-03a (US-02) — edge case

**Given** the Player is on or immediately above or below a ladder\
**When** the Player attempts to move vertically by one cell in the same column\
**Then** the move succeeds if either cell is a ladder and the destination is traversable and supported. This permits the Player to enter from a supported cell adjoining the ladder vertically and to leave onto a supported cell at either end.

### AC-03b (US-02, US-04) — domain invariant

**Given** the Player has a clear route\
**When** the terminal delivers a movement keypress\
**Then** the Player moves one cell per valid keypress, including repeats from a held key. Without another movement keypress, the Player stops moving and the guards continue to act.

### AC-04 (US-03) — happy path

**Given** a chest remains on the map\
**When** the Player reaches its location\
**Then** the chest disappears and the remaining chest count decreases once. A count of zero tells the Player that the exit is available.

### AC-05 (US-03) — domain invariant

**Given** at least one chest remains in the current level\
**When** the Player reaches the exit\
**Then** the current level stays active and the display shows that chests remain.

### AC-06 (US-04) — happy path

**Given** a guard is pursuing the Player across a clear platform\
**When** the Player runs away while the guard follows\
**Then** the Player can widen the gap on that stretch, and the guard keeps moving while the Player waits without pressing a key.

### AC-06a (US-04) — cross-context

**Given** a guard and the Player are on different platform heights connected by a traversable route\
**When** the Player waits on the other height\
**Then** the guard pursues the Player along the connected route, using ladders and moving across intermediate platforms as needed.

### AC-07 (US-04) — happy path

**Given** the cell one row below and one column to the chosen side of the Player is intact floor, and the cell directly above the target is empty\
**When** the Player burns it on the left or right\
**Then** a floor hole opens on that side, a guard that reaches the hole is held until it climbs out and can resume pursuit, and the floor then returns to its prior state. The Player can cross the open hole without falling into it.

### AC-07a (US-04) — edge case

**Given** an open floor hole has held no guard\
**When** the empty hole reaches its closing time\
**Then** the floor returns to its prior state automatically.

### AC-07b (US-04, US-05) — edge case

**Given** a guard is trapped in an open floor hole\
**When** the Player crosses the hole while the guard remains trapped\
**Then** the Player crosses without being caught by that guard. The guard can catch the Player again once it climbs out.

### AC-08 (US-04) — error

**Given** the target lies outside the map, the target is missing intact floor, or the cell above it is occupied by a ladder, a guard, or any other map feature\
**When** the Player attempts to burn a hole there\
**Then** the map remains unchanged and the Player can continue playing.

### AC-09 (US-05) — cross-context

**Given** the Player has collected a chest or opened a floor hole during the current attempt\
**When** a guard catches the Player or the Player falls from a platform edge\
**Then** the current level restarts with the Player, guards, chests, floor, and chest count restored to their starting arrangement. Earlier completed levels stay complete in the session.

### AC-09a (US-05, US-06) — cross-context

**Given** the Player has collected every chest in the current level\
**When** a guard catches the Player at the same instant the Player reaches the exit\
**Then** the current level restarts. Level completion requires reaching the exit without being caught.

### AC-09b (US-02, US-05) — edge case

**Given** the Player is at a platform edge\
**When** the Player steps off the edge into unsupported space\
**Then** the current level restarts immediately, even if a lower platform lies beneath the Player. Entering a reachable ladder and crossing an open floor hole are supported moves that do not trigger a fall.

### AC-10 (US-06) — authorization

**Given** the Player previously reached a later level and quit that session\
**When** the Player starts a new session\
**Then** only the first level is available to play, and access to later levels requires completing the earlier levels in the new session.

### AC-11 (US-06) — cross-context

**Given** the Player has collected every chest in a level other than the third\
**When** the Player reaches its exit\
**Then** completion immediately advances the session to the next bundled level in order with that level's own starting arrangement.

### AC-12 (US-06) — happy path

**Given** the Player has collected every chest in the third level\
**When** the Player reaches its exit\
**Then** the terminal shows that the sequence is complete, and the message stays visible until the Player presses `q` to return to a usable terminal.

## 6. Non-functional requirements

| Aspect | Target | Measurement |
|---|---|---|
| Terminal fit | Every bundled level is playable at 80 columns by 24 rows, with the map, status, and controls visible | Complete the sequence at that terminal size on both target platforms. |
| Movement response | At least 95% of sampled valid movement keypresses are reflected on screen within 100 ms on each target platform | On each platform, time 40 discrete movement keypresses on a clear route, covering horizontal movement and climbing. Measure from keypress to the visible move. |
| Compatibility | One documented launch command works on macOS and Linux with Python 3.11, the minimum supported version | Play the full sequence from the README on macOS and Linux using Python 3.11. |

## 6.1 Security / privacy

- **Data classification** — Public. The release contains original bundled levels and player-facing documentation.
- **Personal data touched** — None. Gameplay stays in the local session.
- **Access and identity** — The session requires no account. Level availability follows the Player's progress within that session.
- **Abuse cases**
  - A Player attempts to carry completed levels into a fresh session. The new session starts with only the first level available.
  - A Player attempts to launch without an interactive terminal. The launch fails with an explanation.
  - A bundled level is missing or invalid at launch. The game reports the load failure and exits with a failure indication.
- **Security review** — Required for a size M feature. Review local input and level-loading boundaries during design.

## 7. Metrics / KPIs

- **README launch success** — Baseline: the scaffold has a launch and quit smoke test. Target: one documented launch succeeds on each of macOS and Linux at the minimum supported runtime before release. Record the result by platform.
- **Complete platform playthroughs** — Baseline: zero bundled playable levels. Target: a recorded playthrough completes all three original levels on each of macOS and Linux before release. For each platform, include a restart on a later level and verify that its starting arrangement returns.
- **Time to complete the sequence** — Baseline: unavailable until the sequence is playable. Target: a median of 10 minutes or less across the first three successful full playthroughs before release, with at least one on each target platform. Time each run from launch to the completion message, including level restarts during the session. Record incomplete runs and the number of restarts separately.

## 8. Open questions

- [ ] What guard movement rate keeps the guard slower than the moving Player while preserving a chase on both platforms? Default now: the Player can widen the gap on a clear route, and a pursuing guard closes the gap when the Player waits. Compare the same escape route on each platform, including a turn and a ladder. — owner: implementation lead, due: before finalizing guard behavior for the guard-and-trap milestone.
- [ ] How long should an empty floor hole stay open, how long should it hold a guard, and how soon should the floor close after the guard climbs out? Default now: an empty hole closes on a timer, and an occupied hole stays open until its guard climbs out. Compare the same pursuit with a hole and without one, on both sides of the Player. — owner: implementation lead, due: before finalizing floor-hole timing and tuning the bundled levels.
