from collections import deque
from dataclasses import dataclass

from .state import stream_state


@dataclass(frozen=True)
class Snapshot:
    state: str
    rate: float
    count: int
    total: int
    peak: float
    average: float
    idle: float
    elapsed: float
    history: tuple[float, ...]
    reason: str = ""


class Metrics:
    def __init__(self, start: float, threshold: float, history_size: int):
        self.start = self.last_tick = self.last_line = start
        self.threshold = threshold
        self.total = self.count = 0
        self.peak = 0.0
        self.history: deque[float] = deque(maxlen=history_size)

    def add(self, count: int, now: float) -> None:
        if count:
            self.count += count
            self.total += count
            self.last_line = now

    def sample(self, now: float, reason: str = "") -> Snapshot:
        duration = max(now - self.last_tick, 1e-9)
        elapsed = max(now - self.start, 0.0)
        idle = max(now - self.last_line, 0.0)
        rate = self.count / duration
        if not reason:
            self.peak = max(self.peak, rate)
            self.history.append(rate)
        snapshot = Snapshot(
            state=stream_state(idle, self.threshold, self.count, bool(reason)),
            rate=rate,
            count=self.count,
            total=self.total,
            peak=self.peak,
            average=self.total / elapsed if elapsed else 0.0,
            idle=idle,
            elapsed=elapsed,
            history=tuple(self.history),
            reason=reason,
        )
        self.count = 0
        self.last_tick = now
        return snapshot
