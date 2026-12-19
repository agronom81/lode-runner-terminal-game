# Release playthrough results

The three successful runs completed the original sequence without a burn and with one later-level restart each. The median was **19.751 seconds**, within the 10-minute target.

| Platform | Runtime | Terminal | Launch to completion | Restarts | Quit |
|---|---|---|---:|---:|---|
| macOS 27.3 | Python 3.11.18 | 80 × 24, xterm pseudoterminal | 19.698 s | 1 | Exit 0 |
| Debian GNU/Linux 13.8, OrbStack container | Python 3.11.18 | 80 × 24, xterm pseudoterminal | 19.751 s | 1 | Exit 0 |
| macOS 27.3 | Python 3.11.18 | 80 × 24, xterm pseudoterminal | 19.764 s | 1 | Exit 0 |

Compilation and all 27 tests passed on both platforms. The launch tests also checked the small-terminal notice, resize, invalid later-map rejection, and restoration of terminal settings.

The harness launched the README command, sent individual WASD keys at 75 ms intervals, and decoded the terminal output to confirm the player's position and the completion message. Timing started immediately before launching the process and ended at the first complete frame. These are scripted runs along a known route and do not measure how long a new player takes to learn the levels.

| Level | Route |
|---|---|
| Terraces | Right 12, up 3, left 7, right 15. |
| Longwalk | Right 9 to collect the first chest, then wait for a catch. Verify the player returns to the original starting cell with two chests remaining, then go right 33 from that starting cell. |
| Switchback | Right 19, up 4, left 21, up 3, right 34. |

After Switchback, the sequence completion screen stayed visible until the harness sent `q`. Three preliminary trials stopped because the initial terminal-output decoder could not resolve a frame or a partial map redraw. Those harness failures occurred before a full sequence finished and are excluded from the median. The successful runs used pyte 0.8.2 to decode terminal output.
