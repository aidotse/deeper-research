"""Download Semantic Scholar's bulk datasets for one release, for the local snapshot (design/s2-snapshot.md).

Usage:
    uv run python -m deeper_research.s2_download releases
    uv run python -m deeper_research.s2_download download DEST [--release R] [--datasets a,b,...] [--workers N]
    uv run python -m deeper_research.s2_download status DEST [--release R]

`download` fetches every file of the chosen datasets of one release into `DEST/<release>/<dataset>/`, in the order the
datasets are given, several files at once. It is safe to stop and rerun: a file is written as `<name>.part`, resumed
from where it stopped with a ranged request, and renamed once its size matches the size S3 reports. Each dataset's
`manifest.json` records every file's expected size, and its `README.txt` the dataset's terms, as the Datasets API
gives them. A run that ends with files missing exits 1; run it again. Only one `download` runs per release at a time.

The file links are presigned S3 URLs that expire after about a week. When one is refused (HTTP 403) or about to
expire, the dataset's listing is fetched again from the Datasets API, which needs the Semantic Scholar key and goes
through deeper_research/net.py. The links carry credentials: they are never printed, logged or written to disk. Only
a file's name is.

Run a long download detached, so that it survives the end of the terminal session:
    setsid nohup uv run python -m deeper_research.s2_download download DEST > DEST/download.log 2>&1 < /dev/null &
"""

import argparse
import fcntl
import http.client
import json
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from deeper_research import net

API = "https://api.semanticscholar.org/datasets/v1"
# The datasets the snapshot needs, smallest and most needed first, the embeddings last (design/s2-snapshot.md).
DATASETS = ["papers", "paper-ids", "abstracts", "tldrs", "citations", "embeddings-specter_v2"]
WORKERS = 16
CHUNK = 1 << 20
# A link due to expire within this many seconds is refreshed before it is used.
EXPIRY_MARGIN = 3600
# A dataset's listing is fetched again at most this often, however many of its links fail at once.
REFRESH_GAP = 120
# Attempts per file in one run, and the pause between them, growing to PAUSE_CAP.
FILE_ATTEMPTS = 30
PAUSE_CAP = 600
# Attempts at a Datasets API call when net.py gives up, each after LISTING_PAUSE seconds.
LISTING_ATTEMPTS = 20
LISTING_PAUSE = 300
REPORT_EVERY = 300


def log(msg: str) -> None:
    """Print a timestamped line at once, for a log file read while the download runs."""
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}", flush=True)


def api_json(path: str) -> Any:  # noqa: ANN401
    """GET a Datasets API path, as JSON. net.py retries a 429, and past its deadline this waits and calls it again."""
    for attempt in range(LISTING_ATTEMPTS):
        try:
            return net.get_json(f"{API}/{path}")
        except net.GaveUpError as e:
            if attempt == LISTING_ATTEMPTS - 1:
                raise
            log(f"Datasets API: {e}; trying again in {LISTING_PAUSE}s")
            time.sleep(LISTING_PAUSE)
    raise AssertionError  # unreachable: the loop returns or raises


def file_name(url: str) -> str:
    """The file's name in a presigned URL: the last part of its path, without the query that carries credentials."""
    return urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1]


def expires(url: str) -> float:
    """When a presigned URL expires, in seconds since the epoch; infinity if it does not say."""
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
    try:
        return float(query["Expires"][0])
    except (KeyError, ValueError):
        return float("inf")


@dataclass
class Links:
    """One dataset's current file links, by file name, fetched again when they fail or near expiry."""

    release: str
    dataset: str
    urls: dict[str, str] = field(default_factory=dict)
    readme: str = ""
    fetched: float = 0.0
    lock: threading.Lock = field(default_factory=threading.Lock)

    def refresh(self, *, force: bool = False) -> None:
        """Fetch the listing again, unless another thread did within REFRESH_GAP seconds and `force` is not set."""
        with self.lock:
            if not force and time.monotonic() - self.fetched < REFRESH_GAP and self.urls:
                return
            info = api_json(f"release/{self.release}/dataset/{self.dataset}")
            self.urls = {file_name(u): u for u in info["files"]}
            self.readme = info.get("README", "")
            self.fetched = time.monotonic()

    def url(self, name: str) -> str:
        """The current link to the file `name`, refreshed first if it expires soon."""
        url = self.urls[name]
        if expires(url) - time.time() < EXPIRY_MARGIN:
            self.refresh()
            url = self.urls[name]
        return url


class Manifest:
    """A dataset's expected file sizes, in `manifest.json`, written as each becomes known."""

    def __init__(self, folder: Path) -> None:
        """The manifest in `folder`, read if it exists."""
        self.path = folder / "manifest.json"
        self.sizes: dict[str, int] = json.loads(self.path.read_text()) if self.path.exists() else {}
        self.lock = threading.Lock()

    def set(self, name: str, size: int) -> None:
        """Record the size of the file `name`, and write the manifest."""
        with self.lock:
            if self.sizes.get(name) == size:
                return
            self.sizes[name] = size
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(dict(sorted(self.sizes.items())), indent=1))
            tmp.replace(self.path)


class Meter:
    """Bytes received by every thread, for the progress lines."""

    def __init__(self) -> None:
        """A meter at zero."""
        self.bytes = 0
        self.done = 0
        self.lock = threading.Lock()

    def add(self, n: int) -> None:
        """Count `n` bytes received."""
        with self.lock:
            self.bytes += n


def total_size(response: http.client.HTTPResponse, offset: int) -> int:
    """The file's full size, from a 206's Content-Range or a 200's Content-Length."""
    rng = response.headers.get("Content-Range")
    if rng and "/" in rng and not rng.endswith("/*"):
        return int(rng.rsplit("/", 1)[1])
    return int(response.headers["Content-Length"]) + (offset if response.status == 206 else 0)  # noqa: PLR2004


def fetch_once(url: str, part: Path, meter: Meter, sized: Callable[[int], None] = lambda _: None) -> int:
    """Append the rest of the file at `url` to `part`, from its current size, and return the file's full size.

    `sized` is called with the full size as soon as the answer gives it, before the body is read, so that the size is
    recorded while the file is still downloading.
    """
    offset = part.stat().st_size if part.exists() else 0
    # The URL is a presigned https link from the Datasets API.
    req = urllib.request.Request(url, headers={"Range": f"bytes={offset}-"})  # noqa: S310
    try:
        # Plain urllib, not net.OPENER: the link is on S3, so it must carry no key, and net.py's retries are per call.
        with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310
            size = total_size(r, offset)
            sized(size)
            if r.status == 200 and offset:  # noqa: PLR2004
                # The server ignored the range: start over.
                part.unlink()
            with part.open("ab") as f:
                while chunk := r.read(CHUNK):
                    f.write(chunk)
                    meter.add(len(chunk))
            return size
    except urllib.error.HTTPError as e:
        if e.code == 416 and offset:  # noqa: PLR2004
            # Nothing left past `offset`: the part is complete, or longer than the file. The caller compares sizes.
            rng = e.headers.get("Content-Range", "")
            return int(rng.rsplit("/", 1)[1]) if "/" in rng else offset
        raise


def download_file(  # noqa: PLR0913
    name: str,
    folder: Path,
    links: Links,
    manifest: Manifest,
    meter: Meter,
    sleep: Callable[[float], None] = time.sleep,
) -> bool:
    """Download the file `name` into `folder`, resuming, retrying and refreshing its link; whether it is complete."""
    final = folder / name
    part = folder / f"{name}.part"
    if final.exists() and final.stat().st_size == manifest.sizes.get(name):
        return True
    for attempt in range(FILE_ATTEMPTS):
        try:
            size = fetch_once(links.url(name), part, meter, lambda n: manifest.set(name, n))
            manifest.set(name, size)
            have = part.stat().st_size if part.exists() else 0
            if have == size:
                part.replace(final)
                with meter.lock:
                    meter.done += 1
                return True
            if have > size:
                log(f"{links.dataset}/{name}: {have} bytes on disk, more than its {size}; starting it over")
                part.unlink()
            reason = f"stopped at {have} of {size} bytes"
        except urllib.error.HTTPError as e:
            # Only the status: the error's URL carries credentials.
            reason = f"HTTP {e.code}"
            if e.code in {400, 403}:
                links.refresh()
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException, OSError) as e:
            reason = type(e).__name__
        pause = min(10 * 2**attempt, PAUSE_CAP)
        log(f"{links.dataset}/{name}: {reason}; attempt {attempt + 1} of {FILE_ATTEMPTS}, next in {pause}s")
        sleep(pause)
    log(f"{links.dataset}/{name}: giving up for this run")
    return False


def reporter(meter: Meter, total: int, stop: threading.Event) -> None:
    """Log progress every REPORT_EVERY seconds until `stop` is set."""
    began, last_bytes, last = time.monotonic(), 0, time.monotonic()
    while not stop.wait(REPORT_EVERY):
        now = time.monotonic()
        with meter.lock:
            got, done = meter.bytes, meter.done
        rate = (got - last_bytes) / (now - last) / 1e6
        log(
            f"progress: {done}/{total} files done this run, {got / 1e9:.1f} GB in {(now - began) / 3600:.1f} h, "
            f"{rate:.0f} MB/s lately"
        )
        last_bytes, last = got, now


def download(dest: Path, release: str, datasets: list[str], workers: int) -> int:
    """Download the datasets of `release` into `dest`; 0 if every file is complete, else 1."""
    root = dest / release
    root.mkdir(parents=True, exist_ok=True)
    lock = (root / ".download.lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log(f"another download of {release} into {dest} is running; not starting a second")
        return 1
    jobs: list[tuple[str, Path, Links, Manifest]] = []
    for name in datasets:
        links = Links(release, name)
        links.refresh(force=True)
        folder = root / name
        folder.mkdir(exist_ok=True)
        (folder / "README.txt").write_text(links.readme)
        (folder / "files.txt").write_text("".join(f"{f}\n" for f in sorted(links.urls)))
        manifest = Manifest(folder)
        log(f"{name}: {len(links.urls)} files")
        jobs += [(f, folder, links, manifest) for f in sorted(links.urls)]
    meter = Meter()
    stop = threading.Event()
    threading.Thread(target=reporter, args=(meter, len(jobs), stop), daemon=True).start()
    with ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(lambda j: download_file(j[0], j[1], j[2], j[3], meter), jobs))
    stop.set()
    missing = results.count(False)
    log(f"finished: {len(jobs) - missing} of {len(jobs)} files complete, {meter.bytes / 1e9:.1f} GB this run")
    return 1 if missing else 0


def status(dest: Path, release: str) -> None:
    """Print each dataset's files and bytes on disk against its manifest."""
    for folder in sorted(p.parent for p in (dest / release).glob("*/files.txt")):
        sizes = Manifest(folder).sizes
        listed = folder / "files.txt"
        files = len(listed.read_text().split()) if listed.exists() else len(sizes)
        done = [n for n, s in sizes.items() if (folder / n).exists() and (folder / n).stat().st_size == s]
        partial = sum(p.stat().st_size for p in folder.glob("*.part"))
        have = sum(sizes[n] for n in done) + partial
        print(
            f"{folder.name}: {len(done)} of {files} files complete; "
            f"{have / 1e9:.1f} of {sum(sizes.values()) / 1e9:.1f} GB known so far"
        )


def main(argv: list[str] | None = None) -> int:
    """Run the command in `argv`."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("releases", help="list the releases")
    for cmd in ("download", "status"):
        p = sub.add_parser(cmd)
        p.add_argument("dest", type=Path)
        p.add_argument("--release", help="a release ID, by default the latest")
        if cmd == "download":
            p.add_argument("--datasets", default=",".join(DATASETS), help="comma-separated, in download order")
            p.add_argument("--workers", type=int, default=WORKERS)
    args = parser.parse_args(argv)
    if args.cmd == "releases":
        print("\n".join(api_json("release/")))
        return 0
    release = args.release or api_json("release/latest")["release_id"]
    if args.cmd == "status":
        status(args.dest, release)
        return 0
    log(f"release {release}")
    return download(args.dest, release, args.datasets.split(","), args.workers)


if __name__ == "__main__":
    sys.exit(main())
