"""The snapshot downloader `deeper_research/s2_download.py`: links, resuming, refreshing, credentials kept out."""

import email.message
import io
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import pytest

from deeper_research import s2_download as dl

DATA = bytes(range(256)) * 40
URL = "https://ai2-s2ag.s3.amazonaws.com/staging/r/papers/part-0.gz?AWSAccessKeyId=SECRET&Signature=SIG&Expires={}"


class FakeResponse(io.BytesIO):
    """A ranged S3 answer: a 206 with Content-Range."""

    def __init__(self, start: int, stop: int | None = None) -> None:
        """The bytes of DATA from `start`, up to `stop` if given, as if the connection then dropped."""
        super().__init__(DATA[start:stop])
        self.status = 206
        self.headers = email.message.Message()
        self.headers["Content-Range"] = f"bytes {start}-{len(DATA) - 1}/{len(DATA)}"


def links(expires: float = 4e9) -> dl.Links:
    """Links for one file, as if just listed."""
    out = dl.Links("r", "papers", urls={"part-0.gz": URL.format(int(expires))})
    out.fetched = 1e12
    return out


def test_file_name_and_expiry() -> None:
    """A presigned link's file name drops the query, which carries credentials; its expiry is read from the query."""
    assert dl.file_name(URL.format(123)) == "part-0.gz"
    assert dl.expires(URL.format(123)) == 123  # noqa: PLR2004
    assert dl.expires("https://example.com/a.gz") == float("inf")


def test_resume_after_drop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A dropped connection leaves a part, and the next attempt resumes it from its size, to a complete file."""
    starts: list[int] = []

    def fake_open(req: urllib.request.Request, timeout: float) -> FakeResponse:
        start = int(str(req.get_header("Range")).split("=")[1].rstrip("-"))
        starts.append(start)
        return FakeResponse(start, 1000 if not starts[:-1] else None)

    monkeypatch.setattr(urllib.request, "urlopen", fake_open)
    manifest, meter = dl.Manifest(tmp_path), dl.Meter()
    assert dl.download_file("part-0.gz", tmp_path, links(), manifest, meter, sleep=lambda _: None)
    assert starts == [0, 1000]
    assert (tmp_path / "part-0.gz").read_bytes() == DATA
    assert not (tmp_path / "part-0.gz.part").exists()
    assert dl.Manifest(tmp_path).sizes == {"part-0.gz": len(DATA)}
    # Complete already: nothing is fetched.
    assert dl.download_file("part-0.gz", tmp_path, links(), manifest, meter)
    assert len(starts) == 2  # noqa: PLR2004


def test_refused_link_is_refreshed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A 403 lists the dataset again for a new link; the log names the file and status, never the link."""
    seen: list[str] = []

    def fake_open(req: urllib.request.Request, timeout: float) -> FakeResponse:
        seen.append(req.full_url)
        if "OLD" in req.full_url:
            raise urllib.error.HTTPError(req.full_url, 403, "Forbidden", email.message.Message(), None)
        return FakeResponse(0)

    def fake_api(path: str) -> Any:  # noqa: ANN401
        assert path == "release/r/dataset/papers"
        return {"files": [URL.format(4000000000).replace("SIG", "NEW")], "README": "terms"}

    monkeypatch.setattr(urllib.request, "urlopen", fake_open)
    monkeypatch.setattr(dl, "api_json", fake_api)
    old = dl.Links("r", "papers", urls={"part-0.gz": URL.format(4000000000).replace("SIG", "OLD")})
    assert dl.download_file("part-0.gz", tmp_path, old, dl.Manifest(tmp_path), dl.Meter(), sleep=lambda _: None)
    assert ["OLD" in u for u in seen] == [True, False]
    out = capsys.readouterr().out
    assert "HTTP 403" in out
    assert "SECRET" not in out
    assert "Signature" not in out


def test_expiring_link_is_refreshed_before_use(monkeypatch: pytest.MonkeyPatch) -> None:
    """A link due to expire within the margin is replaced before it is used."""
    monkeypatch.setattr(dl, "api_json", lambda _: {"files": [URL.format(4000000000)]})
    soon = links(expires=0)
    soon.fetched = 0
    assert dl.expires(soon.url("part-0.gz")) == 4000000000  # noqa: PLR2004
