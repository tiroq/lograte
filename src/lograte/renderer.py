import json
from dataclasses import asdict

from pyfiglet import Figlet
from rich.console import Console, Group
from rich.panel import Panel
from rich.text import Text

from .metrics import Snapshot

COLORS = {"ACTIVE": "green", "IDLE": "yellow", "INACTIVE": "red", "STOPPED": "white"}


def sparkline(history: tuple[float, ...], width: int) -> str:
    values = history[-max(1, width):]
    peak = max(values, default=0)
    bars = "▁▂▃▄▅▆▇█"
    return "".join("·" if v == 0 else bars[min(7, int(v / peak * 7))] for v in values)


def dashboard(snapshot: Snapshot, title: str, unit: str, console: Console) -> Panel:
    color = COLORS[snapshot.state]
    width = max(10, console.width - 6)
    number = f"{snapshot.rate:,.0f}"
    large = Figlet(font="big", width=10000).renderText(number).rstrip()
    if max(map(len, large.splitlines()), default=0) > width or console.height < 19:
        large = number
    heading = Text(title, style="bold")
    status = Text(snapshot.state, style=f"bold {color}")
    details = Text(
        f"Total: {snapshot.total:,}   Peak: {snapshot.peak:,.1f}/s\n"
        f"Average: {snapshot.average:,.1f}/s   Idle: {snapshot.idle:.1f}s\n"
        f"Elapsed: {snapshot.elapsed:.1f}s   Window: {snapshot.count:,}"
    )
    graph = Text(sparkline(snapshot.history, width), style="cyan")
    return Panel(Group(
        heading,
        Text(f"{unit.upper()} / SECOND", style="dim"),
        Text(large, style=f"bold {color}"),
        status, details, Text("Recent samples (relative scale)", style="dim"), graph,
        Text("Ctrl+C to exit", style="dim"),
    ))


def plain(snapshot: Snapshot, unit: str, json_mode: bool) -> str:
    if json_mode:
        return json.dumps({**asdict(snapshot), "unit": unit})
    return (
        f"{snapshot.state} {snapshot.rate:,.1f} {unit}/s "
        f"total={snapshot.total:,} peak={snapshot.peak:,.1f}/s "
        f"avg={snapshot.average:,.1f}/s idle={snapshot.idle:.1f}s "
        f"elapsed={snapshot.elapsed:.1f}s window={snapshot.count:,}"
        + (f" reason={snapshot.reason}" if snapshot.reason else "")
    )
