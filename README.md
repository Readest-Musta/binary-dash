# Binary Thief *(Binary Dash v8)*

A **real windowed 640×384 native Wayland 2D pixel-art stealth thief game** written **entirely in literal binary (`0`s and `1`s)** — **zero compiler, zero assembler, zero libc, zero external libraries, zero dynamic linker!**

It speaks the **raw Wayland binary wire protocol** (`wl_compositor`, `wl_shm`, `xdg_wm_base`, `wl_seat`, `wl_keyboard`) directly over Linux x86-64 syscalls (`socket`, `connect`, `memfd_create`, `ftruncate`, `mmap`, `sendmsg`/`recvmsg` with `SCM_RIGHTS`, `poll`, `clock_gettime`, `openat`, `close`).

- **Current version:** **v8** (`32,768` bytes / `262,144` bits on disk + `24,576` bytes zero-filled `.bss` in RAM)
- **Security:** **TRUE W^X split ELF64** (`PT_LOAD R E` code/rodata + `PT_LOAD RW` `.bss` + `PT_GNU_STACK RW` non-executable stack!)
- **Source:** [`game.bits`](game.bits) (annotated 8-bit binary tokens with `# @at 0xXXXX` offset assertions)
- **Packer:** [`pack.py`](pack.py) (enforces exact 8-bit tokens + read-only `# @at 0xXXXX` assertions, atomic write)
- **Launcher:** [`run.sh`](run.sh) & [`binary-thief.desktop`](binary-thief.desktop) (double-clickable Wayland desktop shortcut!)
- **Releases:** [`v1`](https://github.com/Readest-Musta/binary-dash/releases/tag/v1) · [`v2`](https://github.com/Readest-Musta/binary-dash/releases/tag/v2) · [`v3`](https://github.com/Readest-Musta/binary-dash/releases/tag/v3) · [`v4`](https://github.com/Readest-Musta/binary-dash/releases/tag/v4) · [`v5`](https://github.com/Readest-Musta/binary-dash/releases/tag/v5) · [`v6`](https://github.com/Readest-Musta/binary-dash/releases/tag/v6) · [`v7`](https://github.com/Readest-Musta/binary-dash/releases/tag/v7) · [`v8`](https://github.com/Readest-Musta/binary-dash/releases/tag/v8) · [`v8.1`](https://github.com/Readest-Musta/binary-dash/releases/tag/v8.1)

## Quick Start (Wayland)

```bash
python3 pack.py   # packs game.bits -> ./game (32,768 bytes)
./run.sh          # or ./game (or double-click binary-thief.desktop!)
```

### Controls
- **Title Screen:**
  - `1` / `2` / `3` — pick heist floor (**`GALLERY`**, **`VAULT`**, **`MANSION`**)
  - `E` / `N` / `H` — pick difficulty (**`EASY`**: 4 HP / 3 SMK / 560 ms · **`NORMAL`**: 3 HP / 2 SMK / 420 ms · **`HARD`**: 2 HP / 1 SMK / 300 ms)
  - **`Enter`** / **`Space`** — infiltrate! · `Q` / `Esc` — quit
- **In Game:**
  - `WASD` / **Arrow Keys** — sneak
  - **`Space`** — throw a **3×3 Smoke Bomb** (blocks vision cones & blinds nearby guards into cyan `?`!)
  - `P` — **Pause / Resume**
  - `M` — cycle Floor (`1 → 2 → 3`)
  - `T` — return to Title Screen
  - `R` — Retry / Reset
  - `Q` / `Esc` (or close window) — quit cleanly

### Heist Mechanics (v8)
- **3 hand-crafted `20×10` pixel-art floors** with beveled 3D brick walls, checkerboard stone floors, recessed shadow alcoves, and BFS-verified reachability.
- **Guards with translucent wall- & smoke-blocked vision cones:** warm **amber** while patrolling, vivid **crimson** + floating **`!`** when alerted and chasing, icy **cyan** + **`?`** when smoke-blinded!
- **Stealth shadows:** duck into dark alcoves to become a dim cyan silhouette — calm guards won't spot you from `dist > 1`!
- **Steal & Escape:** grab all 3 magenta **gems (`+$100`)** and the golden **vault crown (`+$300`)** to unlock the red vault door into a glowing **emerald exit portal (`+$500` Heist Clear bonus!)**.
- **Persistent 4-digit high score:** saved automatically to `bdash.hi` (`0000`–`9999`).
- **Custom 5×7 bitmap pixel font** (HUD + 3× gold title + status bar) and double-buffered `640×384` `XRGB8888` rendering.

## ELF64 W^X Memory Layout (v8)

| Header / Range | Flags | FileSiz | MemSiz | Purpose |
|---|---|---|---|---|
| `PT_LOAD` #1 (`0x400000`) | **`R E`** | `0x8000` | `0x8000` | ELF headers, 12,901 B code (`0x0100..0x3365`), 4,648 B `.rodata` (`0x6000..0x7228`) |
| `PT_LOAD` #2 (`0x408000`) | **`RW `** | `0x0000` | `0x6000` | 24 KB zero-filled `.bss` (Wayland buffers, game state, smoke/vision grids, guards) |
| `PT_GNU_STACK` | **`RW `** | `0x0000` | `0x0000` | Non-executable stack |

## Evolution (v1 → v8)

| Version | Highlights | Size / Display |
|---|---|---|
| **v1** *(tag `v1`)* | 1D 16-tile board, `a`/`d`/`q`, catch & respawn | 512 B terminal (`RWX`) |
| **v2** *(tag `v2`)* | 4 KB layout, Score/Level HUD, `rdtsc` + `xorshift32`, level-ups | 4 KB terminal (`RWX`) |
| **v3** *(tag `v3`)* | Instant `WASD`/Arrows (`ioctl` raw mode), `16×8` colored 2D arena | 4 KB terminal (`RWX`) |
| **v4** *(tag `v4`)* | Real-time enemies (`X`/`Z`), `#` wall bitmask, `poll`/`clock_gettime`, Game Over, `HI`, `R` restart | 4 KB terminal (`RWX`) |
| **v5** *(tag `v5`)* | 8 KB layout, Title Screen, 3 wall maps, persistent `bdash.hi`, `IXON` fix | 8 KB terminal (`RWX`) |
| **v6** *(tag `v6`)* | 3 Lives (`HP:3`) + blink invuln, Pause (`P`), `$`/`F` power-ups, `x1–x3` combo | 8 KB terminal (`RWX`) |
| **v7** *(tag `v7`)* | TRUE W^X split ELF64, Difficulty (`E/N/H`), `hi_load` clamp, `test_game.py` | 8 KB terminal (**W^X**) |
| **v8** *(tag `v8`)* | **Native Wayland 2D pixel-art `BINARY THIEF`!** Zero libs, `wl_shm` double-buffer, translucent guard cones, shadows, smoke bombs, loot & exit, 5×7 pixel font, desktop launcher | **32 KB Wayland** (**W^X**) |
| **v9** *(planned)* | **3D First-Person Stealth Raycaster** (`320×192` → 2×2 `640×384`, pure integer DDA, procedural brick/stone textures, billboarded guards/gems, distance fog, corner minimap, `V` 2D↔3D toggle!) | ~38 KB Wayland (**W^X**) |

*(Note: `test_game.py` targets the terminal v7 release; for v8, run `./run.sh` on Wayland.)*
