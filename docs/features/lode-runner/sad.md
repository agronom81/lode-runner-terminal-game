---
status: Draft
owner: "Project owner"
reviewers: ["Project owner"]
updated_at: "2026-12-19"
feature_size: "M"
target_surfaces: [cli]
---

# Software Architecture Document — lode-runner

## 1. Introduction and goals

Terminal Runner gives the Player a short local game session. The Player navigates platforms and ladders, collects chests, evades guards, and finishes three original levels in order. Each level can be retried from its starting arrangement during the session.

| Quality goal | Outcome |
|---|---|
| Terminal fit | The map, status, and controls stay visible at the minimum supported terminal size. |
| Movement response | Valid movement keypresses appear promptly on screen on both target platforms. |
| Compatibility | The Player can use the same documented launch command on macOS and Linux at the minimum Python version. |

| Stakeholder | Interest |
|---|---|
| Player | Launch a session, understand the controls and map, retry levels, and recognize when the sequence is complete. |

The project owner is the first Player and approves this design.

## 2. Constraints

**Technical**

- Python 3.11 or later with the standard library's `curses` module on macOS and Linux. Launch from the repository root with `python3 -m terminal_runner`. [Project ADR 0001](../../adr/0001-python-curses.md)
- Wire the session in `__main__.py`, keep rules and state in `game.py`, and pass commands and elapsed time from `terminal.py`. Run the interactive session through `curses.wrapper`. [Project ADR 0002](../../adr/0002-separate-game-and-terminal.md)
- Bundle original UTF-8 level maps. The loader owns the sequence and uses filename stems as stable level IDs. Session progress lives in process memory. [Project ADR 0003](../../adr/0003-text-levels-in-memory-sessions.md)

**Organizational**

- The release covers the three-level sequence and its playtesting on both target platforms. The specification defines verification before release and timing questions tied to implementation milestones. [Specification §§7–8](spec.md#7-metrics--kpis)

**Conventions**

- Follow the module responsibilities in [AGENTS.md](../../../AGENTS.md). Report startup failures to standard error with a nonzero exit code. Use the compile and `unittest` commands in the [README](../../../README.md#verify).

**External requirements**

- The Player needs a local interactive terminal. The release handles public bundled content and processes gameplay in a local session without accounts or personal data. [Specification §§5–6.1](spec.md#5-acceptance-criteria)

## 3. Context and scope

The Player launches Terminal Runner on a local macOS or Linux machine. The game displays controls and level state in the terminal, reads keystrokes, and restores the terminal when the session ends. Bundled levels belong to the application and session progress stays in its process.

<!-- brownfield: The Python scaffold implements terminal launch and quit. The rules and level-loader modules exist as stubs. -->

| Actor or system | Role at the boundary |
|---|---|
| Player | Launches the game, reads the screen, and sends gameplay and quit commands. |
| Host terminal | Provides keyboard input, dimensions, and screen output through the local terminal interface. |

The trust boundary includes keystrokes and terminal capabilities supplied at runtime, and bundled files read at startup. The application validates its level data before play. Gameplay has no external service dependencies.

```mermaid
C4Context
    title Terminal Runner system context

    Person(player, "Player", "Starts and plays a local session")
    System(game, "Terminal Runner", "Runs an original three-level terminal game")
    System_Ext(host, "Host terminal", "Provides keyboard input, dimensions, and screen output")

    Rel(player, game, "Launches and plays", "Terminal session")
    Rel(game, host, "Reads keys and dimensions and draws the screen", "Local terminal interface")
```

## 4. Solution strategy

**Target surface — local terminal application (`cli`).** The Player launches the game with `python3 -m terminal_runner` and plays through a local interactive terminal. This is the release interface described by the accepted launch decision. [Project ADR 0001](../../adr/0001-python-curses.md)

**Advance gameplay by elapsed active time.** The terminal adapter uses a monotonic clock and bounded input waits. It forwards elapsed active time and individual commands to the rules module. The rules module owns gameplay deadlines and advances them in order. A terminal that is too small pauses advancement, and resuming discards time spent paused. [ADR 0001](adr/0001-advance-gameplay-by-elapsed-active-time.md)

**Plan guard movement against the current board.** When a guard is due to move, search the legal moves from its current cell toward the Player. Reuse the rules for platform and ladder geometry, and apply actor-specific rules for holes. Use a stable neighbor order so the same board and inputs produce the same next step. [ADR 0002](adr/0002-search-current-traversal-for-guards.md)

**Separate level definitions from attempts.** The loader prepares the complete ordered level sequence before the first attempt. The rules initialize a fresh attempt from an immutable level definition and keep the current level index and completion state in the session. [ADR 0003](adr/0003-keep-level-definitions-immutable.md), [ADR 0004](adr/0004-retain-preflighted-level-definitions.md)

**Render through a read-only game view.** The rules expose the map layers, actors, chest count, exit availability, and session state that the adapter needs to render. The adapter owns the glyphs, layout, notices, and controls. [ADR 0005](adr/0005-render-from-a-read-only-game-view.md)

## 5. Building block view

The application is a single Python process. The entry point assembles the loader, rules, and terminal adapter through direct calls. Game rules receive commands and elapsed active time, which lets unit tests run them independently of a terminal.

| Unit | Responsibility |
|---|---|
| `terminal_runner/__main__.py` | Handle launch and help, check terminal prerequisites, prepare the ordered level sequence before entering curses, and map startup errors to standard error and a nonzero exit code. |
| `terminal_runner/levels.py` | Read and validate bundled files according to the explicit play order. Return ordered immutable level definitions with stable filename-stem IDs, or a failure naming the affected level. |
| `terminal_runner/game.py` | Own Session progression and the current attempt. Apply movement, support, catch, chest, exit, guard pursuit, and floor-hole rules. Produce a read-only game view. |
| `terminal_runner/terminal.py` | Use `curses.wrapper`, map keystrokes to individual commands, measure elapsed active time, handle resize and quit, and render the game view. |
| `terminal_runner/assets/levels/` | Bundle the three original maps as read-only UTF-8 text. |

The container diagram shows one runnable application and its bundled file store. The table above describes modules inside the application.

```mermaid
C4Container
    title Terminal Runner containers

    Person(player, "Player", "Plays a local session")
    System_Ext(host, "Host terminal", "Provides keyboard input, dimensions, and screen output")

    System_Boundary(game, "Terminal Runner") {
        Container(app, "Terminal Runner CLI", "Python and curses", "Loads levels and runs one local session")
        ContainerDb(maps, "Bundled level maps", "UTF-8 text files", "Three original level layouts shipped with the application")
    }

    Rel(player, app, "Launches and plays", "Terminal session")
    Rel(app, host, "Reads keys and dimensions and draws the screen", "Local terminal interface")
    Rel(app, maps, "Reads all maps before gameplay", "Local filesystem")
```

## 6. Runtime view

### Start, play, and quit

```mermaid
sequenceDiagram
    actor Player
    participant CLI as Terminal Runner CLI
    participant Host as Host terminal
    participant Maps as Bundled level maps

    Player->>CLI: Launch a new session
    CLI->>Host: Check interactive terminal
    alt Terminal unavailable
        CLI-->>Player: Report the prerequisite and exit with failure
    else Interactive terminal available
        CLI->>Maps: Read bundled maps in play order
        Maps-->>CLI: Return file contents or read failure
        alt Any bundled level is missing or invalid
            CLI-->>Player: Identify the affected level and exit with failure
        else Level sequence validated
            CLI->>Host: Enter curses and read dimensions
            loop While terminal is too small and quit has not been requested
                CLI->>Host: Show the size requirement as space permits
                Host-->>CLI: Deliver resize or quit
            end
            opt Terminal is usable and quit was not requested
                CLI->>Host: Draw the initial game view
                loop Until quit
                    Host-->>CLI: Deliver a key, resize, or input timeout
                    alt Sequence is complete
                        CLI->>Host: Keep the completion message visible as space permits
                    else Terminal is too small
                        CLI->>Host: Show the size requirement and pause gameplay
                    else Terminal is usable
                        CLI->>CLI: Update from active time and eligible commands
                        CLI->>Host: Draw the game view or completion message
                    end
                end
            end
            CLI->>Host: Restore terminal settings
            CLI-->>Player: Return to the terminal
        end
    end
```

`q` exits from gameplay, the size notice, and the completion display. At launch with an undersized terminal, the first attempt waits to begin. During an attempt the adapter checks dimensions before applying gameplay input or elapsed time. It ignores gameplay input while paused, resets its clock baseline when the terminal becomes usable, and redraws the same attempt. Completion takes priority over the size notice. Shorten the completion text as space permits and restore the full message when space returns, keeping the completion state until `q`.

### Move through a level

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Service

    Note over C,S: A level attempt is active and the terminal is large enough to play
    C->>S: Pass elapsed active time and at most one movement command
    S->>S: Resolve elapsed events and the command in timestamp order
    alt Valid horizontal move on a supported route
        S->>S: Move one cell, including onto a reachable ladder or across an open hole
    else Valid vertical move with a ladder at either endpoint
        S->>S: Move one cell to the traversable, supported destination
    else Horizontal step off a platform into unsupported space
        S->>S: Restart the current attempt immediately
    else Blocked move or no movement command
        S->>S: Keep the Player in place and process due guard activity
    end
    S-->>C: Return the read-only view of the resulting attempt
    C->>C: Draw distinct glyphs for floor, ladders, chests, exit, guards, and open holes
    Note over C,S: Each delivered movement keypress, including a repeat, can move the Player only once
```

The client is the terminal adapter and the service is the game rules module. The catch and restart rules in **Resolve the current attempt and advance the sequence** apply throughout. The attempt is updated in memory.

### Collect chests and unlock the exit

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Service

    Note over C,S: The Player has an active attempt
    C->>S: Pass a movement command and elapsed active time
    S->>S: Resolve the move within the current timestamp
    opt The Player reaches a remaining chest
        S->>S: Remove the chest and decrement the count once
    end
    alt Chests remain
        S-->>C: Return the current attempt with the exit unavailable
        C->>C: Show the remaining count even if the Player reached the exit
    else No chests remain and the Player is away from the exit
        S-->>C: Return the current attempt with the exit available
        C->>C: Show zero chests and the available exit
    else No chests remain and the Player reaches the exit
        S->>S: Resolve catches before accepting level completion
        S-->>C: Return the resulting attempt or sequence completion
        C->>C: Draw the resulting view
    end
    Note over C,S: Collection and exit availability belong to the current attempt
```

The branches describe the surviving attempt or its transition at the end of the timestamp. A catch restarts the attempt and restores its chests. Sequence transitions follow **Resolve the current attempt and advance the sequence**. The chest count and exit availability are updated in memory.

### Pursue the Player and resolve floor holes

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Service

    Note over C,S: A level with a pursuing guard is active and gameplay time is advancing
    C->>S: Pass elapsed active time and an optional command
    loop For each due timestamp until the attempt ends
        opt An unoccupied hole reaches its closing deadline
            S->>S: Restore the floor cell
        end
        opt A trapped guard reaches its escape deadline
            alt Another guard occupies the cell above
                S->>S: Keep the hole open and retry at the next guard movement interval
            else The Player occupies the cell above
                S->>S: Resolve the catch and restart the attempt
            else The cell above is clear
                S->>S: Climb out, count the escape as this move, and schedule floor closure
            end
        end
        opt The attempt remains active and a Player command is due
            alt Burn command with intact diagonal floor and an empty cell above it
                S->>S: Open the hole on the selected side and schedule closure
            else Burn target outside the map, missing intact floor, or blocked above
                S->>S: Ignore the burn command
            else Movement command crosses an open hole
                S->>S: Move across it safely, including while a guard is trapped below
            else Other valid movement command
                S->>S: Move the Player one cell
            end
        end
        opt The attempt remains active and an active guard is due to move
            S->>S: Search current platforms and ladders for a route that avoids holes
            alt A route avoiding holes exists
                S->>S: Pursue the Player one cell along that route
            else A route exists through an eligible hole
                S->>S: Follow the route one cell and trap the guard if it enters the hole
            else No route exists
                S->>S: Wait until the next guard movement interval
            end
        end
    end
    S-->>C: Return the read-only view with the resulting guards and floor
    C->>C: Draw the resulting view
    Note over C,S: An escaped guard can chase and catch the Player again
```

The Player can widen the gap on a clear platform with repeated valid moves. During input timeouts, guard and hole deadlines continue to advance while the Player stays in place. A trapped guard cannot catch the Player, and the floor closes on its deadline if the hole remains empty or after a guard escapes. Catches and falls use **Resolve the current attempt and advance the sequence**. Trap and pursuit updates live in the current attempt in memory.

### Resolve the current attempt and advance the sequence

```mermaid
sequenceDiagram
    actor Player
    participant Host as Host terminal
    participant CLI as Terminal Runner CLI

    Player->>Host: Move toward the exit or wait
    Host-->>CLI: Deliver a key or input timeout
    CLI->>CLI: Apply due actor and hole updates and the command
    alt Guard catch or fall from a platform edge
        CLI->>CLI: Rebuild the current attempt from its starting arrangement
        CLI->>Host: Draw the restarted level
    else Safe exit reached with every chest collected
        alt Another level remains
            CLI->>CLI: Advance the sequence and build the next attempt
            CLI->>Host: Draw the next level
        else Final level completed
            CLI->>Host: Display completion until quit
        end
    else Attempt continues
        CLI->>Host: Draw the current level and chest status
    end
    Host-->>Player: Show the result
```

- Process elapsed events from oldest to newest. At a shared timestamp, close due unoccupied holes, resolve due guard escapes, apply the Player command if one is due, and then move due active guards. Use starting-map row order, left to right within each row, when ordering guards with equal deadlines. Check for catches after every actor move and confirm exit completion only after the timestamp is resolved. A fall or catch restarts immediately. Cancel remaining work associated with a replaced attempt.
- Move the Player one cell for each valid movement keypress. Horizontal movement into unsupported empty space triggers an immediate restart. A reachable ladder and the space above a floor hole provide exceptions for safe movement. A vertical move requires a ladder at either endpoint and a traversable, supported destination.
- A burn command targets the diagonal floor cell below the chosen side and requires intact floor with an empty cell above it. A guard entering an eligible hole falls into it and cannot catch the Player while trapped. An empty hole has a closing deadline. At the escape deadline, the guard climbs into the cell immediately above the hole. If another guard occupies that cell, retry at the next guard movement interval and keep the hole open. If the Player occupies that cell, the escaping guard causes a catch. A successful climb counts as the guard's movement at that timestamp and starts the post-escape closure timer. Timing values follow §11.
- Update the chest count when the Player reaches a remaining chest. Keep the exit unavailable until the count is zero. Restart restores the attempt's initial positions, chests, floor, and timers. A fresh process starts again at the first level.

### Specification coverage

| User story | Runtime flow | Acceptance criteria and how the flow covers them |
|---|---|---|
| US-01 | [Start, play, and quit](#start-play-and-quit) | **AC-01** covers launch at 80×24 or larger, the initial view with controls, and terminal restoration. **AC-01a** covers waiting at startup, pausing an active attempt, resuming after resize, and quitting during the size notice. **AC-02** covers the interactive terminal prerequisite. **AC-02a** covers preflight of every bundled map and the failure branch that identifies the affected level. |
| US-02 | [Move through a level](#move-through-a-level) | **AC-03** covers platform movement, ladder movement, and distinct map glyphs. **AC-03a** covers the ladder and destination checks. **AC-03b** covers one move per keypress or repeat and continued guard activity during input timeouts. **AC-09b** covers the unsupported edge step, the immediate restart, and the safe ladder and open-hole exceptions. |
| US-03 | [Collect chests and unlock the exit](#collect-chests-and-unlock-the-exit) | **AC-04** covers removing the chest once, updating the count, and showing the available exit at zero. **AC-05** covers keeping the same level active and showing the remaining count when the Player reaches the unavailable exit. |
| US-04 | [Pursue the Player and resolve floor holes](#pursue-the-player-and-resolve-floor-holes) | **AC-03b** and **AC-06** cover keypress-driven Player moves, widening the gap on a clear platform, and guard movement during idle time. **AC-06a** covers pursuit across connected heights. **AC-07** covers valid burns, trapping, release, restoration, and safe crossing. **AC-07a** covers closure of an empty hole. **AC-07b** covers safe crossing over a trapped guard and renewed catch risk after escape. **AC-08** covers ignoring an invalid burn. |
| US-05 | [Resolve the current attempt and advance the sequence](#resolve-the-current-attempt-and-advance-the-sequence) | **AC-09** covers rebuilding the current attempt while keeping the sequence position. **AC-09a** covers prioritizing a catch over exit completion at the same timestamp. **AC-09b** covers immediate restart after an unsupported edge step and the safe exceptions in the movement flow. **AC-07b** is covered by the trapped and escaped branches of the pursuit flow. |
| US-06 | [Start, play, and quit](#start-play-and-quit) and [Resolve the current attempt and advance the sequence](#resolve-the-current-attempt-and-advance-the-sequence) | **AC-09a** covers restarting after a catch at the exit. **AC-10** covers starting a fresh process at the first level and unlocking later levels in order. **AC-11** covers the next-level branch and its starting arrangement. **AC-12** covers final completion, keeping the message visible until quit, and restoring the terminal. |

The map-reachability check in AC-02a is verified through pre-release playtesting. Startup preflight validates UTF-8, rectangular dimensions, the supported cell symbols, exactly one Player start and exit per map, and at least one chest. Runtime updates affect process memory. The bundled maps are read at startup, and these flows introduce no schema changes.

## 7. Deployment view

Run the application from the repository root in an interactive macOS or Linux terminal with Python 3.11 or later and `curses` available. Each launch creates one local process and loads the maps from the application assets. GitHub Actions runs compile and unit checks on both operating systems. Release verification adds the interactive checks in §10.

Startup diagnostics go to standard error. Release evidence comes from per-platform playthrough and input response measurements. There are no runtime services to deploy or scale.

## 8. Crosscutting concepts

| Boundary or concern | Design |
|---|---|
| Local input | Accept mapped gameplay commands while playing and ignore unsupported keys. Handle resize and quit in the adapter. Preserve help in non-interactive contexts. |
| Bundled files | Open the fixed sequence under the bundled assets directory. Decode UTF-8, require rectangular nonempty grids and allowed symbols, and enforce the Player start, exit, and chest counts in AC-02a. Include the affected level ID in read, decoding, and validation errors. Verify solvability through playtesting. |
| Startup failure and cleanup | Reject non-interactive launches and invalid bundles with a plain-language error and nonzero status. Run screen manipulation inside `curses.wrapper`. |
| Progress and privacy | Derive level availability from the in-memory session and advance only on successful completion. Start at the first level on a new launch. Keep play local. |
| Identifiers and rendering | Use filename stems as level IDs. Render known game cell types with adapter-owned glyphs. Keep the map, status, and controls in the minimum viewport. |
| Security and privacy review | Verify that the entry point checks terminal requirements, the loader reads only the fixed bundle and reports malformed content, and the rules reset progress on a fresh session. These checks cover the local boundaries and abuse cases in [Specification §6.1](spec.md#61-security--privacy). |

## 9. Architecture decisions

| # | Title | Status | Section |
|---|---|---|---|
| 0001 | [Advance gameplay by elapsed active time](adr/0001-advance-gameplay-by-elapsed-active-time.md) | Accepted | §4 |
| 0002 | [Search current traversal for guards](adr/0002-search-current-traversal-for-guards.md) | Accepted | §4 |
| 0003 | [Keep level definitions immutable](adr/0003-keep-level-definitions-immutable.md) | Accepted | §4 |
| 0004 | [Retain preflighted level definitions](adr/0004-retain-preflighted-level-definitions.md) | Accepted | §4 |
| 0005 | [Render from a read-only game view](adr/0005-render-from-a-read-only-game-view.md) | Accepted | §4 |

The inherited project decisions on the runtime, module boundaries, and level storage are linked in §2.

## 10. Quality requirements

The following scenarios use the targets and measurements in [Specification §6](spec.md#6-non-functional-requirements).

| Scenario | When | Then | How to verify |
|---|---|---|---|
| Terminal fit | The Player runs the game in a terminal sized to the minimum supported dimensions. | Every bundled level is playable at 80 columns by 24 rows, with the map, status, and controls visible | Complete the sequence at that terminal size on both target platforms. |
| Movement response | The Player enters movement commands along a clear route. | At least 95% of sampled valid movement keypresses are reflected on screen within 100 ms on each target platform | On each platform, time 40 discrete movement keypresses on a clear route, covering horizontal movement and climbing. Measure from keypress to the visible move. |
| Compatibility | The Player starts a new session from the documented prerequisites and command. | One documented launch command works on macOS and Linux with Python 3.11, the minimum supported version | Play the full sequence from the README on macOS and Linux using Python 3.11. |

Run the README compile and unit checks on both platforms. Exercise resize, quit, non-interactive launch, level load failures, and attempt transitions in addition to the playthroughs. Record the separate release KPIs and playthrough evidence specified in [Specification §7](spec.md#7-metrics--kpis).

## 11. Risks and technical debt

| Risk or debt | Severity | Mitigation and due | Owner |
|---|---|---|---|
| The scaffold proves launch and quit. Its current blocking input loop and size clipping do not provide a gameplay clock or resize pause. | High | Replace the blocking loop and verify idle advancement, undersize pause, resume, quit, and movement response on both target platforms before release. | Implementation lead |
| Legal map syntax can still produce an unfinishable level. | High | Play each bundled map on both target platforms and verify completion routes, including a route without burning a hole. | Implementation lead |
| Guard movement rate | Open question | Resolve before finalizing guard behavior for the guard-and-trap milestone. Compare the same escape route on both platforms, including a turn and a ladder. | Implementation lead |
| Empty-hole lifetime, guard trap duration, and closure after escape | Open question | Resolve before finalizing floor-hole timing and tuning the bundled levels. Compare the same pursuit with a hole and without one, on both sides of the Player. | Implementation lead |

The timing questions retain the owners and due milestones in [Specification §8](spec.md#8-open-questions).

## 12. Glossary

[Domain Context](CONTEXT.md#glossary) is the canonical glossary. This document uses the following terms from it.

| Term | Meaning |
|---|---|
| Chest | A collectible required to complete its level. |
| Exit | A location where the Player can complete the current level once every chest has been collected. |
| Floor hole | A temporary opening burned by the Player that the Player can cross and that holds a guard until it climbs out. |
| Guard | An opponent that pursues the Player in real time and causes a level restart on contact. |
| Ladder | A route the Player can climb to move between platform heights. |
| Level | An original playable layout with a starting arrangement and an exit. |
| Level restart | A fresh attempt at the current level from its starting arrangement. |
| Level sequence | The three original levels played in order during one session. |
| Platform | A surface that supports the Player during horizontal movement. |
| Player | The person who starts and plays the game in an interactive terminal. |
| Session | One run of the game, from launch until quit. |
