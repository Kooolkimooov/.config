#!/usr/bin/python3
"""Caelestia postHook: theme local terminals only.

Replaces caelestia's built-in enableTerm, which writes to every /dev/pts/*.
Skips incoming ssh sessions and tmux panes. Local tmux still looks themed,
because unset panes inherit the colours of the terminal they're shown in.

  term-theme.py          apply (needs SCHEME_COLOURS, set by caelestia)
  term-theme.py --reset  put skipped terminals back to their own colours
"""
import json
import os
import sys
from pathlib import Path

RESET = "".join(f"\x1b]{n}\x1b\\" for n in (104, 110, 111, 112, 117))


def stat(pid):
    """comm, ppid, session id, tty number"""
    raw = Path(f"/proc/{pid}/stat").read_text()
    comm = raw[raw.index("(") + 1 : raw.rindex(")")]
    f = raw[raw.rindex(")") + 2 :].split()
    return comm, int(f[1]), int(f[3]), int(f[4])


def skipped_ttys():
    """Device numbers of terminals belonging to ssh or tmux."""
    skip = set()
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            _, ppid, sid, tty = stat(d.name)
            if not tty or sid != int(d.name):
                continue  # only session leaders
            if stat(ppid)[0].startswith(("sshd", "tmux")):
                skip.add(tty)
            elif b"SSH_CONNECTION=" in (d / "environ").read_bytes():
                skip.add(tty)
        except (OSError, ValueError):
            pass
    return skip


def write(path, text):
    try:
        fd = os.open(path, os.O_WRONLY | os.O_NONBLOCK | os.O_NOCTTY)
        try:
            os.write(fd, text.encode())
        finally:
            os.close(fd)
    except OSError:
        pass


reset = "--reset" in sys.argv
if reset:
    text = RESET
else:
    from caelestia.utils.paths import c_state_dir
    from caelestia.utils.theme import gen_sequences

    text = gen_sequences(json.loads(os.environ["SCHEME_COLOURS"]))
    (c_state_dir / "sequences.txt").write_text(text)

skip = skipped_ttys()
for pt in Path("/dev/pts").iterdir():
    if pt.name.isdigit():
        try:
            remote = pt.stat().st_rdev in skip
        except OSError:
            continue
        if remote == reset:
            print("reset" if reset else "themed", pt)
            write(pt, text)
