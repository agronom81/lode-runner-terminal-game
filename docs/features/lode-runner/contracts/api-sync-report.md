# CLI contract sync report

## Sources and scope

- Size `M`, route `standard`. The [SAD](../sad.md) is present, declares `target_surfaces: [cli]`, and supplies five runtime sequences in §6. The [specification](../spec.md) is present and supplies six stories and 21 acceptance criteria in §§4–5.
- The no-schema-change skip applies. There is no `data-model.md`, no staged or live migration, and no new persistent entity. The [architecture map](../../../architecture-map.md) and the [session storage decision](../../../adr/0003-text-levels-in-memory-sessions.md) describe bundled maps and in-process session state. CLI fields and constraints trace to those existing conventions, the feature specification and sequences, or the scaffold entry point.
- Timers and input timeouts run inside the terminal session. The sequences have no external asynchronous message interface.

## Field origins

High confidence indicates a directly specified value or existing CLI behavior. Medium indicates a derived value or behavior with implementation details left open.

| Contract field | Origin | Confidence |
|---|---|---|
| Invocation · module, working directory, operating systems, Python and curses prerequisites | SAD §§2, 4 and 7, README §Run | High |
| Help · `-h` / `--help`, stdout, status `0` | Existing `ArgumentParser` in `terminal_runner/__main__.py`, README §Run, scaffold smoke test for `--help`, SAD §8 | High |
| Arguments · no positional arguments, unknown argument, stderr, status `2` | Existing argument parser, verified with an unknown option | High |
| Launch · interactive stdin and stdout, stderr diagnostic, status `1` | AC-02, SAD §6 startup branch, existing entry point | High |
| Curses failure · stderr diagnostic, status `1` | Existing entry point's import and session error handling | High |
| Bundle failure · affected Level ID, stderr, nonzero status | AC-02a, SAD §§5–8, architecture map error handling | High |
| Bundle · grid format, allowed cells, required counts | AC-02a, SAD §§6 and 8 | High |
| Bundle · first Level, three-Level order, Level ID taken from filename stem | AC-01, AC-10–12, SAD §§2 and 5, project storage ADR | High |
| Terminal · minimum columns and rows, pause, resume, completion across resize | AC-01a, AC-12, SAD §6 startup and play | High |
| Quit · `q`, terminal restoration, status `0` | AC-01, AC-01a, AC-12, SAD §6 startup and play, entry point and smoke test | High |
| Movement · direction, one-cell bound, support rules, idle and repeats | AC-03, AC-03a, AC-03b, AC-09b, SAD §6 movement and resolution | High |
| Burn · side, diagonal target, validation and invalid action | AC-07, AC-08, SAD §6 pursuit | High |
| Controls and map · visible bindings and distinct glyphs | AC-01, AC-03, SAD §§4 and 6. The design leaves literal movement and burn keys and glyph choices to the terminal adapter. | Medium |
| Pursuit · idle advancement, route choice, escape, closure and catch outcomes | AC-06, AC-06a, AC-07, AC-07a, AC-07b, SAD §6 pursuit | High |
| Status · remaining Chest count, Exit availability | AC-04, AC-05, SAD §6 collection, ADR 0005 | High |
| Progress · attempt restart, first and next Level, completion until quit | AC-09, AC-09a, AC-09b, AC-10, AC-11, AC-12, SAD §6 resolution | High |
| Release targets · minimum viewport fit and movement response | Specification §6, SAD §10 | High |

## Drift findings

| Check | Result | Evidence |
|---|---|---|
| CLI operations ↔ input and Session model (core) | Pass | Launch, input, and output trace to the applicable CLI sources above. The persistent-schema field check is inapplicable. |
| Exit status and errors ↔ existing implementation and design (core) | Pass | The entry point supplies the argument, terminal, and curses status conventions. The Level load error is a planned outcome with stderr, an affected Level ID, and a nonzero status. The level loader is currently a stub. |
| Validation ↔ source constraints (core) | Pass | The terminal thresholds, grid constraints, action limits, and transition conditions match the specification and SAD. |
| CLI outcomes ↔ runtime sequences (supporting) | Pass for feature flows | All feature branches map to observable CLI outcomes in the coverage table. The existing argument and curses failure paths have a sequence gap tracked below. |

### Back-feed coverage

| Contract operation or outcome | Story and acceptance criteria | SAD §6 branch coverage |
|---|---|---|
| Launch, wait for size, resume, and quit | US-01 · AC-01, AC-01a, AC-02, AC-02a. US-06 · AC-10, AC-12. | Terminal unavailable, bundle invalid, startup wait, usable terminal, pause during play, completion display, and terminal restoration. |
| Move or wait | US-02 · AC-03, AC-03a, AC-03b, AC-09b. US-04 · AC-03b. US-05 · AC-09b. | Supported horizontal step, valid vertical step, unsupported edge, blocked move, and input timeout. |
| Collect a Chest or reach the Exit | US-03 · AC-04, AC-05. US-05 and US-06 · AC-09a. | Chests remain, zero Chests away from the Exit, and reaching the available Exit with catch precedence. |
| Burn, cross, and wait through pursuit | US-04 · AC-06, AC-06a, AC-07, AC-07a, AC-07b, AC-08. US-05 · AC-07b. | Valid and invalid burns, safe crossing and other moves, empty-hole closure, the three escape outcomes, and pursuit via a safe route, via a hole, or waiting. |
| Restart, advance, or finish | US-05 · AC-09, AC-09a, AC-09b. US-06 · AC-09a, AC-10, AC-11, AC-12. | Catch or fall, next Level, final completion, continuing attempt, and fresh launch at the first Level. |

Both directions cover all six feature stories and all 21 acceptance criteria. Help and parser or curses failures preserve the existing scaffold behavior. SAD §8 specifies non-interactive help separately from the startup sequence.

### Open question

| Sequence gap | Owner | Due |
|---|---|---|
| Should the startup sequence show the existing early exits for argument rejection and curses initialization or execution failure? Their exit statuses and output streams come from the entry point. | `sequences` | Before the contract is finalized. |

The structural check passes the core points. The supporting sequence gap is recorded for upstream review. Gameplay outcomes are release requirements and are still pending implementation and playtesting.
