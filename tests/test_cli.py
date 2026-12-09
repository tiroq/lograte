import json
import select
import subprocess
import sys

COMMAND = [sys.executable, "-m", "lograte", "--json"]


def test_pipeline_eof():
    result = subprocess.run(COMMAND, input=b"a\nb\nlast", capture_output=True, check=True)
    final = json.loads(result.stdout.splitlines()[-1])
    assert final["state"] == "STOPPED"
    assert final["total"] == 3
    assert final["reason"] == "eof"


def test_idle_then_recovery():
    with subprocess.Popen(
        COMMAND + ["--interval", "0.2", "--idle-threshold", "0.3"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0,
    ) as proc:
        try:
            def read_until(state):
                for _ in range(20):
                    assert select.select([proc.stdout], [], [], 3)[0]
                    line = proc.stdout.readline()
                    assert line
                    snapshot = json.loads(line)
                    if snapshot["state"] == state:
                        return snapshot
                raise AssertionError(f"missing state {state}")

            read_until("INACTIVE")
            proc.stdin.write(b"trade\n")
            proc.stdin.flush()
            assert read_until("ACTIVE")["total"] == 1
            proc.stdin.close()
            assert read_until("STOPPED")["total"] == 1
            assert proc.wait(timeout=3) == 0
        finally:
            if proc.poll() is None:
                proc.kill()


def test_invalid_arguments():
    result = subprocess.run(COMMAND + ["--interval", "nan"], input=b"", capture_output=True, check=False)
    assert result.returncode == 2
