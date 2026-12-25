# Binary Dash

A native **Linux x86-64 ELF64** real-time 2D arcade game written **entirely in literal binary (`0`s and `1`s)** — no compiler, no assembler, no libc.

- **Current version:** **v4** (`4,096` bytes / `32,768` bits on disk + `4,096` bytes zero-filled `.bss` in RAM)
- **Source:** [`game.bits`](game.bits) (annotated raw binary bytes with `# @at 0xXXXX` offset assertions)
- **Packer:** [`pack.py`](pack.py) (enforces exact 8-bit tokens + read-only `# @at 0xXXXX` assertions, atomic write)
- **Releases:** [`v1`](https://github.com/Readest-Musta/binary-dash/releases/tag/v1) · [`v2`](https://github.com/Readest-Musta/binary-dash/releases/tag/v2) · [`v3`](https://github.com/Readest-Musta/binary-dash/releases/tag/v3) · [`v4`](https://github.com/Readest-Musta/binary-dash/releases/tag/v4)

## Quick Start

```bash
python3 pack.py     # packs game.bits -> ./game
./game              # play in a terminal!
```

### Controls (v4)
- `w` / `a` / `s` / `d` (upper or lowercase) or **Arrow keys** — instant movement across the `16×8` colored arena
- `r` / `R` — instant reset / retry after Game Over (preserves session **`HI:XX`** high score!)
- `q` / `Q` / `Ctrl+C` / `Ctrl+D` — quit cleanly & restore your terminal
- Dodge red enemies while collecting `*` (magenta) with `@` (yellow) around `#` walls (blue):
  - **`LV:1`** — horizontal patrol **`X`** (`420 ms`/tick)
  - **`LV:2`** — vertical patrol **`X`** unlocked
  - **`LV:4`** — diagonal bouncing **`X`** unlocked
  - **`LV:6`** — player-chasing **`Z`** unlocked (moves every 2nd tick)
  - Speed ramps smoothly down to **`140 ms`/tick** at **`LV:9`**!
- Non-TTY stdin or redirected stdout automatically skips raw mode and alt-screen escape codes.

### Inspect the Machine Code
```bash
readelf -h -l ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400078 --stop-address=0x4000AB ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400100 --stop-address=0x40040C ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400740 --stop-address=0x40093D ./game
```

## Memory Layout (v4)

Single `PT_LOAD` segment (`p_filesz=0x1000`, `p_memsz=0x2000`, `p_vaddr=0x400000`):

| Offset / VAddr | Slot | Active | Contents |
|---|---|---|---|
| `0x0000–0x003F` | 64 B | 64 B | ELF64 header (`e_entry = 0x400078`) |
| `0x0040–0x0077` | 56 B | 56 B | `PT_LOAD` program header |
| `0x0078–0x00FF` | 136 B | 51 B | `_start`: base regs, `rdtsc`, `term_raw`, `reset_game`, jump to main |
| `0x0100–0x043F` | 832 B | 780 B | `main_loop`: `poll` + `clock_gettime` tick engine, input, capture, unlocks |
| `0x0440–0x047F` | 64 B | 36 B | `rng_next` (`xorshift32`) |
| `0x0480–0x04BF` | 64 B | 23 B | `fmt_u8_2d` (subtract-10 ASCII formatter `00`–`99`) |
| `0x04C0–0x04DF` | 32 B | 4 B | `append_str` (`cld; rep movsb; ret`) |
| `0x04E0–0x051F` | 64 B | 38 B | `is_wall` (`16×8` bitmask test at `r15+0x1F0`) |
| `0x0520–0x073F` | 544 B | 482 B | `render_frame`: `SC`/`HI`/`LV` header, walls, enemies, player, star, status `0..4` |
| `0x0740–0x097F` | 576 B | 509 B | `update_enemies` (patrol/diagonal/chaser) & `check_enemy_hit` (`\a` bell) |
| `0x0980–0x0ACF` | 336 B | 262 B | `spawn_star` (64 random tries + scan fallback) & `reset_game` |
| `0x0AD0–0x0BFF` | 304 B | 185 B | `term_raw` (dual `fd=1` & `fd=0` check) & `term_restore` |
| `0x0C00–0x0FFF` | 1,024 B | 561 B | `.rodata`: ANSI sequences, header/borders/cells, `status0..4`, 16 B `wall_map`, bell |
| `0x401000–0x401FFF` | 4,096 B | `.bss` | State, `last_tick_ns`, `timespec`, `termios`, `pollfd`, `enemies[4]`, `input_buf`, `frame_buf` |

## Growth Roadmap

| Version | Features | New Mechanisms | Active Code |
|---|---|---|---|
| **v1** *(tag `v1`)* | 1D 16-tile board, `a`/`d`/`q`, catch & respawn | `SYS_read`, `SYS_write`, `SYS_exit`, 4-bit LCG | 238 B (512 B file) |
| **v2** *(tag `v2`)* | 4 KB layout, Score/Level HUD, `rdtsc` + `xorshift32`, level-ups | `rdtsc`, `xorshift32`, `fmt_u8_2d`, `# @at` assertions | 449 B (4 KB file) |
| **v3** *(tag `v3`)* | Instant `WASD`/Arrows, `16×8` colored 2D arena, alt screen | `SYS_ioctl` (`TCGETS`/`TCSETS`), ANSI CSI parser | 1,021 B (4 KB file) |
| **v4** *(tag `v4`)* | Real-time enemies (`X`/`Z`), `#` wall bitmask, Game Over, `HI:XX`, `R` restart | `SYS_poll`, `SYS_clock_gettime` (`CLOCK_MONOTONIC`) | 2,370 B (4 KB file) |
| **v5** | Title screen, multiple selectable wall maps, persistent high score file | `SYS_openat`, `SYS_close` (expand past 4 KB if needed) | TBD |
