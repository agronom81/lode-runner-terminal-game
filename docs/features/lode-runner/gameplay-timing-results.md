# Gameplay timing results

## Movement response

The release target is at least 38 of 40 valid keypresses reflected on screen within 100 ms per platform. Both platforms met it.

| Platform | Runtime | Within 100 ms | Median | Maximum |
|---|---|---:|---:|---:|
| macOS 27.3 | Python 3.11.18 | 40/40 | 2.467 ms | 3.852 ms |
| Debian GNU/Linux 13.8, OrbStack container | Python 3.11.18 | 40/40 | 2.982 ms | 5.817 ms |

Each run used an 80 × 24 xterm pseudoterminal and decoded its screen output with pyte 0.8.2. The harness used a monotonic clock from writing an individual key to decoding the player's expected new screen position. The 40 samples comprised 12 horizontal moves and 24 ladder moves in Terraces, followed by four horizontal moves while the guard was pursuing in Longwalk. These timings measure keyboard-input delivery to terminal output and exclude keyboard hardware and physical display latency.

### Test-plan workload rerun

The review reran the prescribed sample in Terraces. Each 20-second window delivered 20 horizontal and 20 ladder moves, with one key scheduled every 500 ms. The route used 12 right moves to reach the ladder, four left/right pairs, and ten up/down pairs. The harness counted each key without a visible move within 100 ms as a miss.

| Platform | Runtime | Within 100 ms | Median | Maximum |
|---|---|---:|---:|---:|
| macOS 27.3 | Python 3.11.18 | 40/40 | 2.605 ms | 8.531 ms |
| Debian GNU/Linux 13.8, OrbStack container | Python 3.11.18 | 40/40 | 3.403 ms | 11.159 ms |

## Chase and floor holes

The selected rules use a **400 ms guard interval**, a **3 s empty-hole lifetime**, a **2 s hold**, and **200 ms to close after escape**.

The wall-clock trials used a seven-cell platform and mirrored the same setup for left and right burns. The player stood three cells from the guard and waited. Each burn opened the diagonal floor cell between them before the first guard step. The empty-hole trial repeated the burn with the guard removed. Times are seconds, rounded to milliseconds, and include the terminal update. The first step, trap, and catch use the first visible frame as their baseline. The other columns report the observed durations of those events.

| Platform | Burn side | First guard step | Catch without burn | Trap entry | Guard held | Closure after escape | Catch with burn | Empty closure |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| macOS | Left | 0.407 | 1.209 | 0.817 | 1.989 | 0.200 | 3.209 | 3.020 |
| macOS | Right | 0.405 | 1.212 | 0.828 | 1.983 | 0.202 | 3.220 | 3.019 |
| Linux | Left | 0.424 | 1.205 | 0.826 | 1.998 | 0.202 | 3.227 | 3.020 |
| Linux | Right | 0.403 | 1.218 | 0.807 | 1.999 | 0.206 | 3.221 | 3.008 |

On both platforms, deterministic clocks confirmed the 1.2 s baseline catch, 0.8 s trap entry, 2.8 s escape, 3.0 s floor closure, and 3.2 s catch after burning. A burn extended the observed pursuit by about two seconds on either side.

The Switchback escape route was also replayed on both platforms using one valid move per 125 ms of active game time. The player crossed the lower platform, climbed the first ladder, turned left across the middle platform, climbed the second ladder, and reached the exit. The guard progressed from column 2 to column 27 on the lower platform during that route. The cross-height pursuit test separately verified that a guard uses the connecting ladder when the player waits above. Both platform playthroughs also completed Switchback in the terminal. See [release playthrough results](playtest-results.md).
