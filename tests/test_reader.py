from lograte.reader import LineCounter


def test_count_chunks_and_eof():
    c = LineCounter()
    assert c.feed(b"a\nb\npar") == 2
    assert c.feed(b"tial\nlast") == 1
    assert c.finish() == 1
    assert c.finish() == 0


def test_match_across_chunks_and_multiple_matches():
    c = LineCounter(b"trade")
    assert c.feed(b"no\ntr") == 0
    assert c.feed(b"ade trade\ntrade\ntr") == 2
    assert c.feed(b"\nade\n") == 0
    assert c.feed(b"trade") == 0
    assert c.finish() == 1


def test_bounded_suffix_for_long_line():
    c = LineCounter(b"needle")
    for _ in range(100):
        assert c.feed(b"x" * 65536) == 0
        assert len(c.suffix) <= 5
    assert c.feed(b"needle\n") == 1


def test_large_batch():
    c = LineCounter()
    assert sum(c.feed(b"record\n" * 1000) for _ in range(100)) == 100000
