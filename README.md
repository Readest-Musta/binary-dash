# Binary Dash

A native **Linux x86-64 ELF64** real-time 2D arcade game written **entirely in literal binary (`0`s and `1`s)** — no compiler, no assembler, no libc.

- **Current version:** **v5** (`8,192` bytes / `65,536` bits on disk + `4,096` bytes zero-filled `.bss` in RAM)
- **Source:** [`game.bits`](game.bits) (annotated raw binary bytes with `# @at 0xXXXX` offset assertions)
- **Packer:** [`pack.py`](pack.py) (enforces exact 8-bit tokens + read-only `# @at 0xXXXX` assertions, atomic write)
- **Releases:** [`v1`](https://github.com/Readest-Musta/binary-dash/releases/tag/v1) · [`v2`](https://github.com/Readest-Musta/binary-dash/releases/tag/v2) · [`v3`](https://github.com/Readest-Musta/binary-dash/releases/tag/v3) · [`v4`](https://github.com/Readest-Musta/binary-dash/releases/tag/v4) · [`v5`](https://github.com/Readest-Musta/binary-dash/releases/tag/v5)

## Quick Start

```bash
python3 pack.py     # packs game.bits -> ./game
./game              # play in a terminal!
```

### Controls (v5)
- **Title screen:** `1` / `2` / `3` to pick map (`PILLARS`, `CROSS`, `CORRIDORS`), **`Enter`** or **`Space`** to play, `Q` to quit
- **In game:**
  - `w` / `a` / `s` / `d` (upper or lowercase) or **Arrow keys** — instant movement
  - `m` / `M` — cycle to next wall map
  - `t` / `T` — return to Title Screen
  - `r` / `R` — instant reset / retry after Game Over
  - `q` / `Q` / `Ctrl+C` / `Ctrl+D` — quit cleanly & restore your terminal
- **High Score persistence:** Saved automatically to `bdash.hi` whenever you beat your best score (`SYS_openat`/`SYS_close`).
- **`IXON` cleared:** Pressing `Ctrl+S` won't freeze your terminal while playing.
- Non-TTY stdin or redirected stdout starts directly in play mode with no alt-screen ANSI spam.

## Memory Layout (v5)

Single `PT_LOAD` segment (`p_filesz=0x2000`, `p_memsz=0x3000`, `p_vaddr=0x400000`):

| Offset / VAddr | Slot | Active | Contents |
|---|---|---|---|
| `0x0000–0x0077` | 120 B | 120 B | ELF64 header (`e_entry = 0x400078`) + `PT_LOAD` header |
| `0x0078–0x00FF` | 136 B | 68 B | `_start`: base regs, `rdtsc`, `hi_load`, `term_raw`, `reset_game`, title mode |
| `0x0100–0x05FF` | 1,280 B | 976 B | `main_loop`: `poll`+`clock_gettime`, title/play/gameover input, unlocks before `spawn_star` |
| `0x0600–0x067F` | 128 B | 36 B | `rng_next` (`xorshift32`) |
| `0x0680–0x06FF` | 128 B | 23 B | `fmt_u8_2d` (subtract-10 ASCII formatter `00`–`99`) |
| `0x0700–0x073F` | 64 B | 4 B | `append_str` (`cld; rep movsb; ret`) |
| `0x0740–0x07BF` | 128 B | 49 B | `is_wall` (multi-map `wall_maps + map_id*16 + y*2`) |
| `0x07C0–0x0AFF` | 832 B | 723 B | `render_frame`: `render_title` + `render_arena`, shared single `SYS_write` |
| `0x0B00–0x0D7F` | 640 B | 519 B | `update_enemies` & `check_enemy_hit` (`hi_save` + `\a` bell) |
| `0x0D80–0x0EFF` | 384 B | 262 B | `spawn_star`, `star_pos_ok`, `reset_game` |
| `0x0F00–0x103F` | 320 B | 191 B | `term_raw` (clears `IXON` + `ISIG\|ICANON\|ECHO`) & `term_restore` |
| `0x1040–0x113F` | 256 B | 238 B | `hi_load` & `hi_save` (`bdash.hi` via `SYS_openat`/`SYS_close`) |
| `0x1140–0x17FF` | 1,728 B | 0 B | Spare code space for v6/v7 |
| `0x1800–0x1FFF` | 2,048 B | 1,177 B | `.rodata`: title UI, arena strings, 3 `wall_maps`, `bdash.hi\0`, `bell` |
| `0x402000–0x402FFF` | 4,096 B | `.bss` | State, `termios`, `pollfd`, `enemies[4]`, `hi_io_buf`, `input_buf`, `frame_buf` |

## Version History & Roadmap

| Version | Features | Active Code |
|---|---|---|
| **v1** *(tag `v1`)* | 1D 16-tile board, `a`/`d`/`q`, catch & respawn | 238 B (512 B file) |
| **v2** *(tag `v2`)* | 4 KB layout, Score/Level HUD, `rdtsc` + `xorshift32`, level-ups | 449 B (4 KB file) |
| **v3** *(tag `v3`)* | Instant `WASD`/Arrows, `16×8` colored 2D arena, alt screen | 1,021 B (4 KB file) |
| **v4** *(tag `v4`)* | Real-time enemies (`X`/`Z`), `#` wall bitmask, Game Over, `HI:XX`, `R` restart | 2,370 B (4 KB file) |
| **v5** *(tag `v5`)* | 8 KB layout, Title Screen, 3 wall maps (`1/2/3`/`M`), persistent `bdash.hi`, `IXON` fix | 3,209 B (8 KB file) |
| **v6** | 3 Lives (`HP:3`) + invincibility blink, Pause (`P`), Power-Ups (`$` +3, `F` freeze), combo `x2/x3` | TBD (8 KB file) |
| **v7** | W^X split ELF64 (`RX` + `RW` + `PT_GNU_STACK`), Difficulty selector, `test_game.py` suite | TBD (8 KB file) |
