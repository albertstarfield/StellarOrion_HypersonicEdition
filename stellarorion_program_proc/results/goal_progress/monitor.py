#!/usr/bin/env python3
"""Durable 900-second progress monitor for the TODO completion run.

PURPOSE
    Runs detached from the agent session (setsid/nohup) and records, every
    900 seconds, the state of TODO.md and of any detached simulation jobs.
    OpenCode restarts every 3600 seconds; this process is deliberately not
    bound to that lifecycle so long jobs are not restarted by it.

AXIOMS
    A1  Session state is not durable; files are.
    A2  A long job must be observable from its own heartbeat and PID file.
    A3  Every monitor tick must be recorded even when a check fails.

THEORIES
    T1  A bounded loop with an explicit iteration cap cannot softlock.
    T2  Writing status.json atomically prevents partial reads after a crash.

APPLICATIONS
    Writes status.json and appends status.log under this directory.

RETURNS
    0 after the bounded number of ticks, 2 on an unrecoverable setup error.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TODO = ROOT / "TODO.md"
INTERVAL_S = 900
MAX_TICKS = 116  # ~29 h, comfortably covers an overnight run; bounded by design


def read_todo() -> dict:
    """Return checked/open counts and the open item texts.

    Returns a dict with keys checked, open, items, error. Never raises.
    """
    try:
        lines = TODO.read_text(errors="replace").splitlines()
    except OSError as exc:
        return {"checked": 0, "open": -1, "items": [], "error": str(exc)}
    checked = [l for l in lines if l.startswith("- [x]")]
    opened = [l for l in lines if l.startswith("- [ ]")]
    return {
        "checked": len(checked),
        "open": len(opened),
        "items": [l[:400] for l in opened],
        "error": "",
    }


def read_processes() -> list[str]:
    """Return matching long-running processes; empty list when none.

    Uses pgrep with a bounded, fixed pattern set; a failed pgrep is recorded
    as a diagnostic line rather than terminating the monitor.
    """
    lines: list[str] = []
    for pattern in ("sparta", "goal_", "augment_surf", "make_derived"):
        try:
            out = subprocess.run(
                ["pgrep", "-fl", pattern],
                capture_output=True, text=True, timeout=10, check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            lines.append(f"pgrep {pattern}: {exc}")
            continue
        for line in out.stdout.splitlines()[:12]:
            lines.append(line[:240])
    return lines


def read_heartbeats() -> dict:
    """Return any heartbeat/state files found under the progress directory."""
    out: dict[str, str] = {}
    for path in sorted(HERE.glob("*.json")):
        if path.name == "status.json":
            continue
        try:
            out[path.name] = path.read_text(errors="replace")[:600]
        except OSError as exc:
            out[path.name] = f"read failed: {exc}"
    return out


def write_status(status: dict) -> None:
    """Atomically write status.json and append a line to status.log."""
    tmp = HERE / "status.json.tmp"
    tmp.write_text(json.dumps(status, indent=2))
    os.replace(tmp, HERE / "status.json")
    with (HERE / "status.log").open("a") as handle:
        handle.write(json.dumps({
            "at": status["at"], "checked": status["todo"]["checked"],
            "open": status["todo"]["open"], "jobs": len(status["processes"]),
        }) + "\n")


def main() -> int:
    """Run the bounded monitor loop. Returns 0 on normal completion."""
    HERE.mkdir(parents=True, exist_ok=True)
    for tick in range(MAX_TICKS):
        status = {
            "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "tick": tick + 1,
            "interval_s": INTERVAL_S,
            "pid": os.getpid(),
            "todo": read_todo(),
            "processes": read_processes(),
            "heartbeats": read_heartbeats(),
            "error": "",
        }
        try:
            write_status(status)
        except OSError as exc:
            print(f"write_status failed: {exc}", file=sys.stderr, flush=True)
        if tick + 1 >= MAX_TICKS:
            break
        time.sleep(INTERVAL_S)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # final safety net: never die silently
        print(f"monitor fatal: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
        raise
