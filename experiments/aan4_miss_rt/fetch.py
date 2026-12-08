"""Round 25 #1: fetch the AAN4 behaviour logs (and nothing else) from figshare. Label-free: it parses no file.

    .venv/bin/python -I experiments/aan4_miss_rt/fetch.py

Downloads one file, AAN4_beh_data_and_R_scripts.zip (0.5 MB, CC BY 4.0), into the new, empty directory
datasets/local/r25_aan4_logs/ (gitignored), checks its md5 against the figshare record, and unpacks it there with
zipfile only (member paths checked; nothing is executed or imported from that directory). Prints sha256 of every file.
Generic User-Agent; no cookies, no identifying headers. No EEG file is requested.
"""
import hashlib, sys, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "datasets" / "local" / "r25_aan4_logs"
NAME = "AAN4_beh_data_and_R_scripts.zip"
URL = "https://ndownloader.figshare.com/files/17566931"
MD5 = "f332bcb80e2fe6c7b367fb779d42382d"          # figshare API, articles/8281406, read 2026-12-08
SIZE = 503944
UA = "Mozilla/5.0 (compatible; research-client)"


def main():
    if DEST.exists() and any(DEST.iterdir()):
        raise RuntimeError(f"{DEST} is not empty: refusing to fetch twice")
    DEST.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": UA}), timeout=120) as r:
        blob = r.read(SIZE + 1)
    if len(blob) != SIZE or hashlib.md5(blob).hexdigest() != MD5:
        raise RuntimeError("download differs from the figshare record (size or md5)")
    (DEST / NAME).write_bytes(blob)
    with zipfile.ZipFile(DEST / NAME) as z:
        for m in z.infolist():
            p = (DEST / m.filename).resolve()
            if not p.is_relative_to(DEST.resolve()) or m.filename.startswith(("/", "\\")):
                raise RuntimeError(f"unsafe member path: {m.filename!r}")
            if m.file_size > 20_000_000:
                raise RuntimeError(f"member too large: {m.filename!r}")
            if (m.external_attr >> 16) & 0o170000 == 0o120000:
                raise RuntimeError(f"symlink member: {m.filename!r}")
            if m.is_dir():
                p.mkdir(parents=True, exist_ok=True)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(z.read(m))
                p.chmod(0o644)
    for f in sorted(q for q in DEST.rglob("*") if q.is_file()):
        print(hashlib.sha256(f.read_bytes()).hexdigest(), f.stat().st_size, f.relative_to(DEST).as_posix())


if __name__ == "__main__":
    main()
