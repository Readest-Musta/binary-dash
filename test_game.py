#!/usr/bin/env python3
"""Automated verification suite for Binary Dash v7 (pure-binary x86-64 ELF64)."""

import fcntl
import os
import pty
import re
import select
import struct
import subprocess
import tempfile
import termios
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GAME = ROOT / "game"
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def strip_ansi(s: str) -> str:
    return ANSI_RE.sub("", s)


def parse_arena(raw: str):
    plain = strip_ansi(raw).replace("\r", "")
    lines = plain.split("\n")
    hdr = next((l for l in lines if "BINARY DASH" in l), "")
    top_idx = next((i for i, l in enumerate(lines) if l.startswith("+----------------+") ), -1)
    if top_idx < 0 or top_idx + 9 >= len(lines):
        return None
    rows = [lines[top_idx + 1 + y] for y in range(8)]
    if any(len(r) != 18 or not r.startswith("|") or not r.endswith("|") for r in rows):
        return None
    grid = [r[1:-1] for r in rows]
    player, stars, enemies_x, enemies_z, walls, pwr = [], [], [], [], [], []
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == "@":
                player.append((x, y))
            elif ch == "*":
                stars.append((x, y))
            elif ch == "X":
                enemies_x.append((x, y))
            elif ch == "Z":
                enemies_z.append((x, y))
            elif ch == "#":
                walls.append((x, y))
            elif ch in ("$", "F"):
                pwr.append((ch, x, y))
    status = lines[top_idx + 10] if top_idx + 10 < len(lines) else ""
    return {
        "hdr": hdr,
        "player": player,
        "stars": stars,
        "enemies_x": enemies_x,
        "enemies_z": enemies_z,
        "walls": walls,
        "pwr": pwr,
        "status": status,
        "raw": raw,
    }


def parse_hud(hdr: str):
    m = re.search(r"SC:(\d+)\s+HI:(\d+)\s+LV:(\d+)\s+HP:(\d+)\s+x(\d+)", hdr)
    return tuple(map(int, m.groups())) if m else None


class PtySession:
    def __init__(self, cwd: str):
        self.master, self.slave = pty.openpty()
        self.orig_attrs = termios.tcgetattr(self.slave)
        self.proc = subprocess.Popen(
            [str(GAME)],
            stdin=self.slave,
            stdout=self.slave,
            stderr=self.slave,
            cwd=cwd,
            close_fds=True,
        )
        os.close(self.slave)
        fl = fcntl.fcntl(self.master, fcntl.F_GETFL)
        fcntl.fcntl(self.master, fcntl.F_SETFL, fl | os.O_NONBLOCK)
        self.buf = b""

    def read_some(self, wait: float = 0.15) -> bytes:
        end = time.time() + wait
        out = b""
        while time.time() < end:
            r, _, _ = select.select([self.master], [], [], max(0.01, end - time.time()))
            if not r:
                continue
            try:
                chunk = os.read(self.master, 65536)
                if not chunk:
                    break
                out += chunk
            except OSError:
                break
        self.buf += out
        return out

    def send(self, data: bytes, wait: float = 0.08) -> bytes:
        os.write(self.master, data)
        return self.read_some(wait)

    def attrs(self):
        return termios.tcgetattr(self.master)

    def close(self, quit_bytes: bytes = b"q"):
        try:
            if self.proc.poll() is None:
                os.write(self.master, quit_bytes)
                self.proc.wait(timeout=2.0)
        except Exception:
            self.proc.kill()
            self.proc.wait(timeout=2.0)
        finally:
            try:
                os.close(self.master)
            except OSError:
                pass
        return self.proc.returncode


def test_pack_and_elf():
    res = subprocess.run(["python3", str(ROOT / "pack.py")], capture_output=True, text=True, check=True)
    assert "65536 bits -> 8192 bytes (0x2000)" in res.stdout, res.stdout
    data = GAME.read_bytes()
    assert len(data) == 0x2000
    e_entry = struct.unpack_from("<Q", data, 0x18)[0]
    e_phnum = struct.unpack_from("<H", data, 0x38)[0]
    assert e_entry == 0x401510, hex(e_entry)
    assert e_phnum == 3, e_phnum
    ph = subprocess.run(["readelf", "-l", str(GAME)], capture_output=True, text=True, check=True).stdout
    assert "R E" in ph and "RW " in ph and "GNU_STACK" in ph, ph
    assert "RWE" not in ph, ph
    print("[PASS] 1. pack.py exact 65,536 bits -> 8,192 B + W^X split ELF64 (R E + RW + GNU_STACK)")


def test_disasm():
    slots = [
        (0x400100, 0x400500),
        (0x400600, 0x400780),
        (0x4007C0, 0x400AD0),
        (0x400B00, 0x400D75),
        (0x400D80, 0x400E9C),
        (0x400F00, 0x400FC0),
        (0x401040, 0x401135),
        (0x401140, 0x401560),
    ]
    for s, e in slots:
        out = subprocess.run(
            ["objdump", "-D", "-b", "binary", "-m", "i386:x86-64",
             "--adjust-vma=0x400000", f"--start-address={hex(s)}", f"--stop-address={hex(e)}", str(GAME)],
            capture_output=True, text=True, check=True,
        ).stdout
        for bad in ("(bad)", "ud2", "int3"):
            assert bad not in out, f"Found {bad!r} in {hex(s)}..{hex(e)}"
    print("[PASS] 2. objdump clean across all active code slots (zero bad/ud2/int3)")


def test_piped_and_redirected():
    p = subprocess.run([str(GAME)], input=b"ddwq\n", capture_output=True, timeout=3)
    assert p.returncode == 0
    assert b"\x1b[?1049h" not in p.stdout and b"\x1b[H" not in p.stdout
    out = strip_ansi(p.stdout.decode(errors="replace"))
    assert "BINARY DASH v7" in out and "HP:3 x1" in out, out

    master, slave = pty.openpty()
    try:
        with tempfile.TemporaryFile() as tmp_out:
            proc = subprocess.Popen([str(GAME)], stdin=slave, stdout=tmp_out, stderr=tmp_out)
            os.write(master, b"q\n")
            rc = proc.wait(timeout=3)
            tmp_out.seek(0)
            data = tmp_out.read()
            assert rc == 0
            assert b"\x1b[?1049h" not in data
    finally:
        os.close(master)
        os.close(slave)
    print("[PASS] 3. Piped stdin & TTY-in/redirected-stdout clean exit 0, zero alt-screen spam")


def test_title_maps_difficulty_and_termios():
    with tempfile.TemporaryDirectory() as td:
        s = PtySession(td)
        try:
            init = s.read_some(0.25).decode(errors="replace")
            plain = strip_ansi(init)
            assert "BINARY DASH v7" in plain, plain
            assert "PILLARS" in plain and "CROSS" in plain and "CORRIDORS" in plain
            assert "EASY" in plain and "NORMAL" in plain and "HARD" in plain

            during = s.attrs()
            assert (during[0] & termios.IXON) == 0, "IXON not cleared!"
            assert (during[3] & (termios.ISIG | termios.ICANON | termios.ECHO)) == 0

            # Switch to EASY + enter
            s.send(b"e", 0.1)
            out = s.send(b"\r", 0.15).decode(errors="replace")
            st = parse_arena(out)
            assert st and parse_hud(st["hdr"])[3] == 4, st
            assert len(st["enemies_x"]) == 1

            # Return to title, switch to HARD + map 2 (CROSS) + enter
            s.send(b"t", 0.1)
            s.send(b"2h", 0.1)
            out = s.send(b" ", 0.15).decode(errors="replace")
            st = parse_arena(out)
            assert st and parse_hud(st["hdr"])[3] == 2, st
            assert len(st["enemies_x"]) == 2, st["enemies_x"]
            assert (7, 1) in st["walls"] and (8, 6) in st["walls"], st["walls"]

            # Pause blocks movement
            paused_frame = s.send(b"p", 0.1).decode(errors="replace")
            assert "PAUSED" in strip_ansi(paused_frame), paused_frame
            p_out = s.send(b"ddd", 0.15)
            assert p_out == b"", f"Expected no redraw while paused, got {p_out!r}"
            rc = s.close(b"q")
            assert rc == 0
        finally:
            if s.proc.poll() is None:
                s.close(b"\x03")
    print("[PASS] 4. Title screen v7, IXON/raw cleared, maps 1/2/3, EASY(4 HP/1 X), HARD(2 HP/2 X), Pause")


def test_hi_load_cases():
    cases = [
        ("02\n", 2),
        ("42\n", 42),
        ("7\n", 7),
        ("9", 9),
        ("99\n", 99),
        ("123\n", 99),
        ("999\n", 99),
        ("xx\n", 0),
        ("", 0),
    ]
    for content, expected in cases:
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "bdash.hi").write_text(content, encoding="utf-8")
            p = subprocess.run([str(GAME)], input=b"q\n", cwd=td, capture_output=True, timeout=3)
            assert p.returncode == 0
            hud = parse_hud(strip_ansi(p.stdout.decode(errors="replace")))
            assert hud and hud[1] == expected, f"content={content!r} expected={expected} got={hud}"
    print("[PASS] 5. hi_load edge cases including 3-digit clamp ('123'->99, '999'->99)")


if __name__ == "__main__":
    test_pack_and_elf()
    test_disasm()
    test_piped_and_redirected()
    test_title_maps_difficulty_and_termios()
    test_hi_load_cases()
    print("ALL BINARY DASH v7 TESTS PASSED!")
