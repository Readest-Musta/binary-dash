# Binary Dash

A native **Linux x86-64 ELF64** terminal game written **entirely in literal binary (`0`s and `1`s)** — no compiler, no assembler, no libc.

- **Current version:** **v2** (`4,096` bytes / `32,768` bits on disk + `4,096` bytes zero-filled `.bss` in RAM)
- **Source:** [`game.bits`](game.bits) (annotated raw binary bytes with `# @at 0xXXXX` offset assertions)
- **Packer:** [`pack.py`](pack.py) (enforces exact 8-bit tokens + read-only `# @at 0xXXXX` assertions, atomic write)
- **Previous releases:** [`v1`](https://github.com/Readest-Musta/binary-dash/releases/tag/v1) (original 512-byte / 4,096-bit build)

## Quick Start

```bash
python3 pack.py     # packs game.bits -> ./game
./game              # play in a terminal!
```

### Controls (v2)
- `a` + Enter — move left (`P`)
- `d` + Enter — move right (`P`)
- Multi-key lines work (e.g. `ddd` + Enter moves 3 spaces)
- `q` + Enter (or `Ctrl+D`) — quit cleanly
- Catch `*` to increase **Score** (`SC:00`–`SC:99`). Every 5 stars triggers ` ** LEVEL UP! **` and increases **Level** (`LV:1`–`LV:9`).

### Inspect the Machine Code
```bash
readelf -h -l ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400078 --stop-address=0x4000C9 ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400100 --stop-address=0x400233 ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400400 --stop-address=0x400426 ./game
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 --start-address=0x400480 --stop-address=0x400497 ./game
```

## Memory Layout (v2)

Single `PT_LOAD` segment (`p_filesz=0x1000`, `p_memsz=0x2000`, `p_vaddr=0x400000`):

| Offset / VAddr | Size | Contents |
|---|---|---|
| `0x0000–0x003F` | 64 B | ELF64 header (`e_entry = 0x400078`) |
| `0x0040–0x0077` | 56 B | `PT_LOAD` program header |
| `0x0078–0x00FF` | 136 B | `_start` (81 B active): `r14`/`r15` setup, `rdtsc` seed, initial star, banner |
| `0x0100–0x03FF` | 768 B | Main loop (307 B active): HUD copy, input loop, movement, catch, level-up, exit |
| `0x0400–0x047F` | 128 B | `rng_next` (38 B active): `xorshift32` PRNG -> `0..15` |
| `0x0480–0x04FF` | 128 B | `fmt_u8_2d` (23 B active): subtract-10 ASCII formatter (`00`–`99`) |
| `0x0C00–0x0EFF` | 768 B | `.rodata`: `banner`, `got_msg`, `level_msg`, `hud_tmpl` |
| `0x0F00–0x0FFF` | 256 B | Reserved template space |
| `0x401000–0x401FFF` | 4,096 B | Zero-filled `.bss`: RNG mirror (`+0x0C`), `input_buf` (`+0x200`), `frame_buf` (`+0x440`) |

## Growth Roadmap

| Version | Features | New Mechanisms | Active Size |
|---|---|---|---|
| **v1** *(done, tag `v1`)* | 1D 16-tile board, `a`/`d`/`q`, catch & respawn | `SYS_read`, `SYS_write`, `SYS_exit`, 4-bit LCG | 512 B (238 B code) |
| **v2** *(done, tag `v2`)* | 4 KB layout, Score/Level HUD, `rdtsc` + `xorshift32`, level-up every 5 stars | `rdtsc`, `xorshift32`, `fmt_u8_2d`, `# @at` assertions | 4,096 B file (449 B code) |
| **v3** | Instant keypresses (no Enter), ANSI colors, alt screen, single-write framebuffer | `SYS_ioctl` (`TCGETS`/`TCSETS`) + clean restore | ~900 B code |
| **v4** | 2D grid with `#` walls (`wasd`), timer-driven `X` enemies, Game Over & `r` restart | `SYS_poll`, `SYS_clock_gettime` (`CLOCK_MONOTONIC`) | ~1.5 KB code |
| **v5** | Terminal bell `\a`, multiple level maps, title screen, persistent high score | `SYS_openat`, `SYS_close` | ~2.5 KB code |
