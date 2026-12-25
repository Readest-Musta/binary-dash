# Binary Dash

A native **Linux x86-64 ELF64** real-time 2D arcade game written **entirely in literal binary (`0`s and `1`s)** — no compiler, no assembler, no libc.

- **Current version:** **v6** (`8,192` bytes / `65,536` bits on disk + `4,096` bytes zero-filled `.bss` in RAM)
- **Source:** [`game.bits`](game.bits) (annotated raw binary bytes with `# @at 0xXXXX` offset assertions)
- **Packer:** [`pack.py`](pack.py) (enforces exact 8-bit tokens + read-only `# @at 0xXXXX` assertions, atomic write)
- **Releases:** [`v1`](https://github.com/Readest-Musta/binary-dash/releases/tag/v1) · [`v2`](https://github.com/Readest-Musta/binary-dash/releases/tag/v2) · [`v3`](https://github.com/Readest-Musta/binary-dash/releases/tag/v3) · [`v4`](https://github.com/Readest-Musta/binary-dash/releases/tag/v4) · [`v5`](https://github.com/Readest-Musta/binary-dash/releases/tag/v5) · [`v6`](https://github.com/Readest-Musta/binary-dash/releases/tag/v6)

## Quick Start

```bash
python3 pack.py     # packs game.bits -> ./game
./game              # play in a terminal!
```

### Controls & Mechanics (v6)
- **Title screen:** `1` / `2` / `3` to pick map (`PILLARS`, `CROSS`, `CORRIDORS`), **`Enter`** or **`Space`** to play, `Q` to quit
- **In game:**
  - `w` / `a` / `s` / `d` (upper or lowercase) or **Arrow keys** — instant movement
  - `p` / `P` — **Pause / Resume** (cleanly freezes enemies AND shifts invincibility/freeze/combo timers forward!)
  - `m` / `M` — cycle to next wall map
  - `t` / `T` — return to Title Screen
  - `r` / `R` — instant reset / retry after Game Over
  - `q` / `Q` / `Ctrl+C` / `Ctrl+D` — quit cleanly & restore your terminal
- **Lives (`HP:3`):** Hits cost 1 life with **1.5 s invincibility** (blinking yellow/cyan `@`); Game Over only at `HP:0`.
- **Fast-catch Combo (`x1`/`x2`/`x3`):** Grab another `*` within **4 seconds** to build up to **`x3` points**!
- **Power-Ups (spawn every 3 stars):**
  - **`$`** (green) — **+3 bonus points**
  - **`F`** (cyan) — **3-second Enemy Freeze** (enemies turn icy blue & harmless!)
- **Persistent High Score:** Automatically loaded from / saved to `bdash.hi` (`SYS_openat`/`SYS_close`).

## Memory Layout (v6)

Single `PT_LOAD` segment (`p_filesz=0x2000`, `p_memsz=0x3000`, `p_vaddr=0x400000`):
- Active code: **4,172 B** (`0x0078..0x1507`, with **760 B spare** in `0x1508..0x17FF`)
- Active `.rodata`: **1,724 B** (`0x1800..0x1EBB`, with **324 B spare** in `0x1EBC..0x1FFF`)
- Zero-filled `.bss`: **4,096 B** (`0x402000..0x402FFF`)

## Version History & Roadmap

| Version | Features | Active Code |
|---|---|---|
| **v1** *(tag `v1`)* | 1D 16-tile board, `a`/`d`/`q`, catch & respawn | 238 B (512 B file) |
| **v2** *(tag `v2`)* | 4 KB layout, Score/Level HUD, `rdtsc` + `xorshift32`, level-ups | 449 B (4 KB file) |
| **v3** *(tag `v3`)* | Instant `WASD`/Arrows, `16×8` colored 2D arena, alt screen | 1,021 B (4 KB file) |
| **v4** *(tag `v4`)* | Real-time enemies (`X`/`Z`), `#` wall bitmask, Game Over, `HI:XX`, `R` restart | 2,370 B (4 KB file) |
| **v5** *(tag `v5`)* | 8 KB layout, Title Screen, 3 wall maps (`1/2/3`/`M`), persistent `bdash.hi`, `IXON` fix | 3,209 B (8 KB file) |
| **v6** *(tag `v6`)* | 3 Lives (`HP:3`) + blink invuln, Pause (`P`), `$`/`F` power-ups, `x1–x3` combo | 4,172 B (8 KB file) |
| **v7** | W^X split ELF64 (`PT_LOAD RX` + `PT_LOAD RW` + `PT_GNU_STACK`), Difficulty (`Easy/Normal/Hard`), `test_game.py` | TBD (8 KB file) |
