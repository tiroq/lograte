# lograte

A live terminal dashboard for the rate of new log records. No log payload is printed or retained.

## Install

Python 3.10+ on Linux or macOS:

```sh
uv tool install git+https://github.com/tiroq/lograte.git
# or: pipx install git+https://github.com/tiroq/lograte.git
```

## Use

```sh
tail -n 0 -F application.log | lograte
tail -n 0 -F application.log | lograte --match "Trade processed" --title "Recovery" --unit trades
kubectl logs -f pod-name | lograte
```

The dashboard displays a large rate, status, total, peak, average, idle duration, elapsed time and recent activity. ACTIVE (green) indicates matching records in the latest sample; IDLE (yellow) indicates a quiet sample; INACTIVE (red) indicates the idle threshold was reached. STOPPED is the final report. Press Ctrl+C for a summary (exit 130). EOF exits normally. Non-terminal stdout produces plain periodic records; use --json for JSON Lines.

## Options

| Option | Default |
|---|---|
| --interval | 1 second |
| --idle-threshold | 10 seconds |
| --history | 60 seconds |
| --match | all records |
| --title | LOGRATE |
| --unit | lines |
| --no-color | off |
| --json | off |

## Semantics and limits

Counts newline-delimited records received by the monitor, not source timestamps or service health. A final nonempty unterminated record counts at EOF. Literal, case-sensitive UTF-8 substring filtering counts at most once per record, even across read boundaries. Ctrl+C does not count an unfinished record. Rate is normalized by actual monotonic sample duration; peak excludes the partial final sample (zero if no full sample completed). History uses a relative scale. No payloads are retained beyond a fixed-size read chunk and a bounded filter suffix. Upstream buffering, polling, rotation, and backpressure can affect observed rates; tail -F handles rotation externally. --unit changes display labels only. No Windows support in v0.1.

## Development

```sh
python -m pip install -e '.[dev]'
ruff check .
pytest
```

100,000 lines/s is a performance target, not a measured guarantee. The batch count unit test verifies count correctness, not sustained throughput.
