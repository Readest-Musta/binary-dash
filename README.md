# Binary Dash

A native **Linux x86-64 ELF64** real-time 2D terminal game written **entirely in literal binary (`0`s and `1`s)** — no compiler, no assembler, no libc.

- **Current version:** **v3** (`4,096` bytes / `32,768` bits on disk + `4,096` bytes zero-filled `.bss` in RAM)
- **Source:** [`game.bits`](game.bits) (annotated raw binary bytes with `# @at 0xXXXX` offset assertions)
- **Packer:** [`pack.py`](pack.py) (enforces exact 8-bit tokens + read-only `# @at 0xXXXX` assertions, atomic write)
- **Releases:** [`v1`](https://github.com/Readest-Musta/binary-dash/releases/tag/v1) · [`v2`](https://github.com/Readest-Musta/binary-dash/releases/tag/v2) · [`v3`](https://github.com/Readest-Musta/binary-dash/releases/tag/v3)

## Quick Start

```bash
python3 pack.py     # packs game.bits -> ./game
./game              # play in a terminal (instant keypresses, no Enter!)
```

### Controls (v3)
- `w` / `a` / `s` / `d` (upper or lowercase) or **Arrow keys** — instant movement across the `16×8` colored arena
- `q` / `Q` / `Ctrl+C` / `Ctrl+D` — quit cleanly & restore your terminal
- Catch `*` (magenta) with `@` (yellow) to increase **Score** (`SC:00`–`SC:99`). Every 5 stars levels up (`LV:1`–`LV:9`); at level 9 it shows `* MAX LEVEL REACHED! *`.
- Piped stdin (`printf "ddssq" | ./game`) automatically skips raw mode & alt-screen escape codes.

### Inspect the Machine Code
```bash
readelf -h -l ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400078 --stop-address=0x4000CE ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400100 --stop-address=0x40027C ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400580 --stop-address=0x4006D0 ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x4007C0 --stop-address=0x40085C ./game
```

## Memory Layout (v3)

Single `PT_LOAD` segment (`p_filesz=0x1000`, `p_memsz=0x2000`, `p_vaddr=0x400000`):

| Offset / VAddr | Size | Active | Contents |
|---|---|---|---|
| `0x0000–0x003F` | 64 B | 64 B | ELF64 header (`e_entry = 0x400078`) |
| `0x0040–0x0077` | 56 B | 56 B | `PT_LOAD` program header |
| `0x0078–0x00FF` | 136 B | 86 B | `_start`: base regs, `rdtsc` seed, initial star, `term_raw`, jump to main |
| `0x0100–0x03FF` | 768 B | 380 B | Main loop: input parser (`WASD` + arrows + exit keys), capture, level-up |
| `0x0400–0x047F` | 128 B | 36 B | `rng_next` (`xorshift32` -> `0..15`) |
| `0x0480–0x04FF` | 128 B | 23 B | `fmt_u8_2d` (subtract-10 ASCII formatter `00`–`99`) |
| `0x0500–0x057F` | 128 B | 4 B | `append_str` (`cld; rep movsb; ret`) |
| `0x0580–0x07BF` | 576 B | 336 B | `render_frame`: single-write 1,612 B ANSI 2D framebuffer |
| `0x07C0–0x087F` | 192 B | 156 B | `term_raw` (`0x4007C0`) & `term_restore` (`0x40082D`) via `SYS_ioctl` |
| `0x0C00–0x0FFF` | 1,024 B | 456 B | `.rodata`: ANSI sequences, colored header/borders/cells, status lines |
| `0x401000–0x401FFF` | 4,096 B | `.bss` | State (`+0x00..+0x0F`), `termios` (`+0x40`/`+0x80`), `input_buf` (`+0x200`), `frame_buf` (`+0x440`) |

## Growth Roadmap

| Version | Features | New Mechanisms | Active Code |
|---|---|---|---|
| **v1** *(tag `v1`)* | 1D 16-tile board, `a`/`d`/`q`, catch & respawn | `SYS_read`, `SYS_write`, `SYS_exit`, 4-bit LCG | 238 B (512 B file) |
| **v2** *(tag `v2`)* | 4 KB layout, Score/Level HUD, `rdtsc` + `xorshift32`, level-ups | `rdtsc`, `xorshift32`, `fmt_u8_2d`, `# @at` assertions | 449 B (4 KB file) |
| **v3** *(tag `v3`)* | Instant `WASD`/Arrows, `16×8` colored 2D arena, alt screen, single-write framebuffer | `SYS_ioctl` (`TCGETS`/`TCSETS`), ANSI CSI parser | 1,021 B (4 KB file) |
| **v4** | Real-time moving `X` enemies, walls/obstacles, Game Over & `r` restart | `SYS_poll`, `SYS_clock_gettime` (`CLOCK_MONOTONIC`) | ~1.6 KB (4 KB file) |
| **v5** | Terminal bell `\a`, multiple level maps, title screen, persistent high score | `SYS_openat`, `SYS_close` | ~2.4 KB (4 KB file) |
