# Binary Dash

A native **Linux x86-64 ELF64** real-time 2D arcade game written **entirely in literal binary (`0`s and `1`s)** — no compiler, no assembler, no libc.

- **Current version:** **v7** (`8,192` bytes / `65,536` bits on disk + `4,096` bytes zero-filled `.bss` in RAM)
- **Security:** **TRUE W^X split ELF64** (`PT_LOAD R E` code/rodata + `PT_LOAD RW` `.bss` + `PT_GNU_STACK RW` non-executable stack!)
- **Source:** [`game.bits`](game.bits) (annotated raw binary bytes with `# @at 0xXXXX` offset assertions)
- **Packer:** [`pack.py`](pack.py) (enforces exact 8-bit tokens + read-only `# @at 0xXXXX` assertions, atomic write)
- **Tests:** [`test_game.py`](test_game.py) (pack, W^X `readelf`, `objdump`, PTY, piped, redirected-stdout, `hi_load` edge cases)
- **Releases:** [`v1`](https://github.com/Readest-Musta/binary-dash/releases/tag/v1) · [`v2`](https://github.com/Readest-Musta/binary-dash/releases/tag/v2) · [`v3`](https://github.com/Readest-Musta/binary-dash/releases/tag/v3) · [`v4`](https://github.com/Readest-Musta/binary-dash/releases/tag/v4) · [`v5`](https://github.com/Readest-Musta/binary-dash/releases/tag/v5) · [`v6`](https://github.com/Readest-Musta/binary-dash/releases/tag/v6) · [`v7`](https://github.com/Readest-Musta/binary-dash/releases/tag/v7)

## Quick Start

```bash
python3 pack.py       # packs game.bits -> ./game
./game                # play in a terminal!
python3 test_game.py  # run the full automated verification suite
```

### Controls & Mechanics (v7)
- **Title screen:**
  - `1` / `2` / `3` — pick wall map (`PILLARS`, `CROSS`, `CORRIDORS`)
  - `E` / `N` / `H` — pick difficulty:
    - **`EASY`** (`4 HP`, `520 ms` base tick, 1 enemy at `LV:1`)
    - **`NORMAL`** (`3 HP`, `420 ms` base tick, 1 enemy at `LV:1`)
    - **`HARD`** (`2 HP`, `320 ms` base tick, **2 enemies immediately at `LV:1`**, down to `80 ms`/tick at `LV:9`!)
  - **`Enter`** / **`Space`** — start game, `Q` — quit
- **In game:**
  - `w` / `a` / `s` / `d` (upper or lowercase) or **Arrow keys** — instant movement
  - `p` / `P` — **Pause / Resume** (freezes enemies & cleanly shifts active timers forward!)
  - `m` / `M` — cycle to next wall map
  - `t` / `T` — return to Title Screen
  - `r` / `R` — instant reset / retry after Game Over
  - `q` / `Q` / `Ctrl+C` / `Ctrl+D` — quit cleanly & restore your terminal
- **Lives & Invincibility:** Damage costs 1 HP with **1.5 s invincibility** (blinking yellow/cyan `@`); Game Over at `HP:0`.
- **Fast-catch Combo (`x1`/`x2`/`x3`):** Grab another `*` within **4 seconds** for up to **`x3` points**!
- **Power-Ups (spawn every 3 stars):**
  - **`$`** (green) — **+3 bonus points**
  - **`F`** (cyan) — **3-second Enemy Freeze** (enemies turn icy blue & harmless!)
- **Enemies:** `X` horizontal (`LV:1`), `X` vertical (`LV:2`, or `LV:1` on `HARD`), `X` diagonal bounce (`LV:4`), `Z` player-chaser (`LV:6`).
- **Persistent High Score:** Saved to `bdash.hi` (`SYS_openat`/`SYS_close`), clamped cleanly at `99` even on 3+ digit files.

## ELF64 W^X Memory Layout (v7)

| Header / Range | Flags | FileSiz | MemSiz | Purpose |
|---|---|---|---|---|
| `PT_LOAD` #1 (`0x400000`) | **`R E`** | `0x2000` | `0x2000` | ELF headers, all machine code (`0x0100..0x17B9`), read-only `.rodata` (`0x1800..0x1FFF`) |
| `PT_LOAD` #2 (`0x402000`) | **`RW `** | `0x0000` | `0x1000` | Zero-filled writable `.bss` (state, `termios`, `pollfd`, `enemies[4]`, `input_buf`, `frame_buf`) |
| `PT_GNU_STACK` | **`RW `** | `0x0000` | `0x0000` | Non-executable stack |

## Evolution (v1 → v7)

| Version | Highlights | Size / Layout |
|---|---|---|
| **v1** *(tag `v1`)* | 1D 16-tile board, `a`/`d`/`q`, catch & respawn (`SYS_read`/`write`/`exit`) | 512 B (`RWX`, 238 B code) |
| **v2** *(tag `v2`)* | 4 KB layout, Score/Level HUD, `rdtsc` + `xorshift32`, level-ups | 4 KB (`RWX`, 449 B code) |
| **v3** *(tag `v3`)* | Instant `WASD`/Arrows, `16×8` colored 2D arena, alt screen, `ioctl` raw mode | 4 KB (`RWX`, 1,021 B code) |
| **v4** *(tag `v4`)* | Real-time enemies (`X`/`Z`), `#` wall bitmask, `poll`/`clock_gettime`, Game Over, `HI`, `R` restart | 4 KB (`RWX`, 2,370 B code) |
| **v5** *(tag `v5`)* | 8 KB layout, Title Screen, 3 wall maps (`1/2/3`/`M`), persistent `bdash.hi`, `IXON` fix | 8 KB (`RWX`, 3,209 B code) |
| **v6** *(tag `v6`)* | 3 Lives (`HP:3`) + blink invuln, Pause (`P`), `$`/`F` power-ups, `x1–x3` combo | 8 KB (`RWX`, 4,172 B code) |
| **v7** *(tag `v7`)* | **TRUE W^X split ELF64** (`R E` + `RW` + `GNU_STACK`), Difficulty (`E/N/H`), `hi_load` clamp, `spawn_star` fix, `test_game.py` | 8 KB (**W^X**, `e_entry=0x401510`) |
