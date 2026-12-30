import pytest

from qst.fetch.fetcher import Fetcher, FetchError, source_candidates


def mk(pages, calls, **kw):
    def opener(url, *a, **k):
        calls.append(url)
        if url in pages:
            return pages[url]
        raise OSError("404")
    return Fetcher(opener=opener, min_interval_s=0, sleep=lambda s: None, **kw)


def test_robots_disallow_blocks_fetch():
    calls = []
    f = mk({"https://x.test/robots.txt": b"User-agent: *\nDisallow: /private", "https://x.test/private/a": b"hi"}, calls)
    with pytest.raises(FetchError):
        f.get("https://x.test/private/a")
    assert "https://x.test/private/a" not in calls          # never requested


def test_cache_hit_makes_no_request_and_hash_is_stable(tmp_path):
    calls = []
    pages = {"https://x.test/robots.txt": b"", "https://x.test/a": b"hello"}
    f = mk(pages, calls, cache_dir=tmp_path)
    a = f.get("https://x.test/a")
    n = len(calls)
    b = f.get("https://x.test/a")
    assert len(calls) == n and a.sha256 == b.sha256 and b.text == "hello"


def test_failure_is_a_fetch_error_after_retries():
    with pytest.raises(FetchError):
        mk({"https://x.test/robots.txt": b""}, []).get("https://x.test/missing")


def test_source_candidates():
    assert source_candidates("https://github.com/o/r/blob/main/README.md") == ["https://raw.githubusercontent.com/o/r/main/README.md"]
