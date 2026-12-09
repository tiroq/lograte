import argparse
import math
import os
import select
import sys
import time
from contextlib import nullcontext

from rich.console import Console
from rich.live import Live

from .metrics import Metrics
from .reader import LineCounter
from .renderer import dashboard, plain

CHUNK_SIZE = 65536


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Monitor the rate of records arriving on stdin.")
    p.add_argument("--interval", type=float, default=1.0, help="Refresh interval in seconds")
    p.add_argument("--idle-threshold", type=float, default=10.0)
    p.add_argument("--history", type=int, default=60, help="History window in seconds")
    p.add_argument("--match", help="Count lines containing this literal UTF-8 substring")
    p.add_argument("--title", default="LOGRATE")
    p.add_argument("--unit", default="lines")
    p.add_argument("--no-color", action="store_true")
    p.add_argument("--json", action="store_true", help="Emit JSON Lines rather than a dashboard")
    p.add_argument("--version", action="version", version="lograte 0.1.0")
    return p


def main(argv: list[str] | None = None) -> int:
    p = parser()
    args = p.parse_args(argv)
    if not math.isfinite(args.interval) or not 0.1 <= args.interval <= 3600:
        p.error("--interval must be between 0.1 and 3600 seconds")
    if not math.isfinite(args.idle_threshold) or args.idle_threshold <= 0:
        p.error("--idle-threshold must be finite and positive")
    if not 1 <= args.history <= 3600:
        p.error("--history must be between 1 and 3600 seconds")
    if args.match is not None and (not args.match or "\n" in args.match):
        p.error("--match must be nonempty and must not contain a newline")
    if sys.stdin.isatty():
        p.error("pipe a log stream to stdin, e.g. tail -n 0 -F app.log | lograte")

    counter = LineCounter(args.match.encode("utf-8") if args.match is not None else None)
    console = Console(no_color=args.no_color, highlight=False)
    interactive = console.is_terminal and not args.json
    live = Live(console=console, auto_refresh=False, transient=True) if interactive else None
    start = time.monotonic()
    metrics = Metrics(start, args.idle_threshold, math.ceil(args.history / args.interval))
    deadline = start + args.interval
    fd = sys.stdin.fileno()
    reason = "eof"
    code = 0

    with live if live is not None else nullcontext():
        try:
            if live is not None:
                live.update(dashboard(metrics.sample(start), args.title, args.unit, console),
                            refresh=True)
                metrics.history.clear()
            while True:
                now = time.monotonic()
                if now >= deadline:
                    snap = metrics.sample(now)
                    if live is not None:
                        live.update(dashboard(snap, args.title, args.unit, console), refresh=True)
                    else:
                        print(plain(snap, args.unit, args.json), flush=True)
                    deadline = now + args.interval
                ready, _, _ = select.select([fd], [], [], max(0.0, deadline - time.monotonic()))
                if not ready:
                    continue
                chunk = os.read(fd, CHUNK_SIZE)
                now = time.monotonic()
                if not chunk:
                    metrics.add(counter.finish(), now)
                    break
                metrics.add(counter.feed(chunk), now)
        except KeyboardInterrupt:
            reason, code = "interrupt", 130
        except OSError as exc:
            reason, code = "read_error", 1
            print(f"lograte: {exc}", file=sys.stderr)

    final = metrics.sample(time.monotonic(), reason)
    print(plain(final, args.unit, args.json), flush=True)
    return code
