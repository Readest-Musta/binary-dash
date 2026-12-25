# Binary Dash

A native **Linux x86-64 ELF64** terminal game written **entirely in literal binary (`0`s and `1`s)** — no compiler, no assembler, no libc.

- **Version:** v1 (`512` bytes / `4,096` bits total)
- **Source:** [`game.bits`](game.bits) (annotated raw binary bytes)
- **Packer:** [`pack.py`](pack.py) (validates 8-bit tokens + optional `# @at 0xXXXX` offset assertions, writes bytes verbatim)

## Quick Start

```bash
python3 pack.py     # packs game.bits -> ./game
./game              # play!
```

### Controls (v1)
- `a` + Enter — move left (`P`)
- `d` + Enter — move right (`P`)
- Multi-key lines work (e.g. `ddd` + Enter moves 3 spaces)
- `q` + Enter (or `Ctrl+D`) — quit cleanly
- Catch the star `*` to trigger ` * GOT IT! *` and respawn it!

### Inspect the Machine Code
```bash
objdump -D -b binary -m i386:x86-64 --adjust-vma=0x400000 \
  --start-address=0x400078 --stop-address=0x400166 ./game
readelf -h -l ./game
```
