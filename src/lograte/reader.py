"""Count complete records without retaining log contents."""


class LineCounter:
    def __init__(self, match: bytes | None = None):
        if match == b"":
            raise ValueError("match must not be empty")
        if match is not None and b"\n" in match:
            raise ValueError("match must not contain a newline")
        self.match = match
        self.pending = False
        self.found = False
        self.suffix = b""

    def feed(self, chunk: bytes) -> int:
        if not chunk:
            return 0
        if self.match is None:
            self.pending = not chunk.endswith(b"\n")
            return chunk.count(b"\n")

        count = 0
        parts = chunk.split(b"\n")
        for i, part in enumerate(parts):
            if part:
                self.pending = True
                if not self.found:
                    data = self.suffix + part
                    self.found = self.match in data
                    keep = len(self.match) - 1
                    self.suffix = data[-keep:] if keep and not self.found else b""
            if i < len(parts) - 1:
                count += int(self.found)
                self.pending = self.found = False
                self.suffix = b""
        return count

    def finish(self) -> int:
        """At EOF, count a final nonempty unterminated record once."""
        count = int(self.pending and (self.match is None or self.found))
        self.pending = self.found = False
        self.suffix = b""
        return count
