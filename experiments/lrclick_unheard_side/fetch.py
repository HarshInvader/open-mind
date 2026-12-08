"""Round 25 #4: fetch the LRclick open data (Eklund, Gerdfeldter & Wiens 2021) from Stockholm University figshare.
Label-free: it parses no recording and no answer.

    nice -n 20 .venv/bin/python -I experiments/lrclick_unheard_side/fetch.py            # download + md5 check (1 process)
    nice -n 20 .venv/bin/python -I experiments/lrclick_unheard_side/fetch.py list       # list the zips' members (names, sizes)
    nice -n 20 .venv/bin/python -I experiments/lrclick_unheard_side/fetch.py unpack     # unpack the allowed members, print sha256

Record: https://api.figshare.com/v2/articles/13067018 (DOI 10.17045/sthlmuni.13067018.v1, CC BY 4.0, one version),
"Open data: The early but not the late neural correlate of auditory awareness reflects lateralized experiences",
read 2026-12-08. This is the 2021 Neuropsychologia study (two click sources over headphones, N = 28), not the 2024
loudspeaker retest (figshare 25610217).
Destination: datasets/local/r25_lrclick/ (new; gitignored). Every file is checked against the figshare md5 and size
before it is renamed from *.part. Nothing is executed or imported from that directory.

What is fetched:
  AAN_LRclick_bids_EEG.zip            the EEG (BrainVision, BIDS)
  AAN_LRclick_EEG_scripts.zip         the authors' MNE scripts: written out as TEXT only (*.py, *.txt, *.csv, *.tsv, *.json)
  AAN_LRclick_experiment_scripts.zip  the task code: TEXT only (trigger codes)
  AAN_LRclick_behavior_log.zip        the behaviour logs. Downloaded and hashed, NOT unpacked: they hold the answers.
  AAN_LRclick_README_figshare.txt
NOT fetched: AAN_LRclick_results.zip (averages by awareness) and AAN_LRclick_supplementary.pdf (tables by awareness,
including the side answer on unheard trials, which the spec says is not read).
Unpacking the EEG zip: only members under sub-*/ whose names end in .vhdr/.vmrk/.eeg/.tsv/.json, and the top-level
BIDS text files, are written; anything else is listed and skipped. Paths are checked against traversal; each member is
checked against the zip's size and CRC-32.
Generic User-Agent; no cookies, no identifying headers. An interrupted download resumes with a Range request.
"""
import hashlib, re, subprocess, sys, urllib.request, zipfile, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "datasets" / "local" / "r25_lrclick"
UA = "Mozilla/5.0 (compatible; research-client)"
FILES = [  # name, figshare file id, bytes, md5 (figshare supplied = computed)
    ("AAN_LRclick_README_figshare.txt", 28253490, 5509, "68ed6607b533b6bfc1b4ea57defd0404"),
    ("AAN_LRclick_EEG_scripts.zip", 28253481, 21420, "43e6036113cb7aa1cac3c6eb70967798"),
    ("AAN_LRclick_experiment_scripts.zip", 28253487, 98188, "0649627c35b60b79247ac12284573435"),
    ("AAN_LRclick_behavior_log.zip", 28253394, 125592, "039b65662fe8a1fb6ed68b2a9116462c"),
    ("AAN_LRclick_bids_EEG.zip", 28253484, 3803984168, "33cd4c2a95571aed3f21b0eaaa14f456"),
]
TEXT_ZIPS = {"AAN_LRclick_EEG_scripts.zip": "authors_scripts", "AAN_LRclick_experiment_scripts.zip": "task_scripts"}
TEXT_EXT = (".py", ".txt", ".csv", ".tsv", ".json", ".md")
EEG_EXT = (".vhdr", ".vmrk", ".eeg", ".tsv", ".json")
CHUNK = 1 << 22


def digests(p):
    m, s = hashlib.md5(), hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(CHUNK), b""):
            m.update(b); s.update(b)
    return m.hexdigest(), s.hexdigest()


def get(item):
    name, fid, size, md5 = item
    final, part = DEST / name, DEST / (name + ".part")
    if final.exists():
        return name, "already there"
    for attempt in range(40):
        have = part.stat().st_size if part.exists() else 0
        if have >= size:
            break
        req = urllib.request.Request(f"https://ndownloader.figshare.com/files/{fid}", headers={"User-Agent": UA, "Range": f"bytes={have}-"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                if have and r.status != 206:
                    raise RuntimeError("server ignored the Range request")
                with open(part, "ab") as f:
                    for b in iter(lambda: r.read(CHUNK), b""):
                        f.write(b)
        except Exception as e:                                   # network drop: resume
            print(f"{name}: attempt {attempt + 1}: {type(e).__name__}: {e}", flush=True)
    if part.stat().st_size != size:
        raise RuntimeError(f"{name}: size {part.stat().st_size} != figshare {size}")
    got = digests(part)[0]
    if got != md5:
        raise RuntimeError(f"{name}: md5 {got} != figshare {md5}")
    part.rename(final)
    return name, "md5 matches figshare"


def download():
    DEST.mkdir(parents=True, exist_ok=True)
    known = {n for n, *_ in FILES} | {n + ".part" for n, *_ in FILES}
    extra = [p.name for p in DEST.iterdir() if p.name not in known]
    if extra:
        raise RuntimeError(f"{DEST} holds unexpected entries {extra[:5]}: refusing")
    for item in FILES:
        print(*get(item), flush=True)


def safe(name):
    p = Path(name)
    return not p.is_absolute() and ".." not in p.parts and "__MACOSX" not in p.parts and not p.name.startswith(".")


def listing():
    for name, _, size, md5 in FILES:
        if name.endswith(".zip"):
            with zipfile.ZipFile(DEST / name) as z:
                for m in z.infolist():
                    print(name, m.compress_type, m.file_size, repr(m.filename))


def write_member(zpath, z, m, target):
    """Inflate one member to `target` (zipfile, or the system unzip for Deflate64), then check size and CRC-32."""
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise RuntimeError(f"duplicate target {target}")
    if m.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
        with z.open(m) as src, open(target, "wb") as dst:
            for b in iter(lambda: src.read(CHUNK), b""):
                dst.write(b)
    elif m.compress_type == 9:
        with open(target, "wb") as dst:
            subprocess.run(["/usr/bin/unzip", "-p", str(zpath), m.filename], check=True, stdout=dst)
    else:
        raise RuntimeError(f"{m.filename}: compression method {m.compress_type}")
    h, crc, n = hashlib.sha256(), 0, 0
    with open(target, "rb") as f:
        for b in iter(lambda: f.read(CHUNK), b""):
            h.update(b); crc = zlib.crc32(b, crc); n += len(b)
    if n != m.file_size or crc != m.CRC:
        raise RuntimeError(f"{m.filename}: size or CRC-32 differs from the zip directory")
    target.chmod(0o644)
    return h.hexdigest()


def unpack():
    for name, _, size, md5 in FILES:
        p = DEST / name
        m5, s256 = digests(p)
        if m5 != md5 or p.stat().st_size != size:
            raise RuntimeError(f"{name}: differs from the figshare record")
        print(f"FILE {s256} {size} md5 {m5} {name}", flush=True)
        if name in TEXT_ZIPS:
            out = DEST / TEXT_ZIPS[name]
            with zipfile.ZipFile(p) as z:
                for m in z.infolist():
                    if m.is_dir():
                        continue
                    ok = safe(m.filename) and m.filename.lower().endswith(TEXT_EXT) and m.file_size < 2_000_000
                    if not ok:
                        print(f"NOT WRITTEN {m.file_size} {m.filename!r}")
                        continue
                    print(f"TEXT {write_member(p, z, m, out / m.filename)} {m.file_size} {m.filename}")
        elif name == "AAN_LRclick_bids_EEG.zip":
            out = DEST / "bids"
            with zipfile.ZipFile(p) as z:
                for m in z.infolist():
                    if m.is_dir():
                        continue
                    parts = Path(m.filename).parts
                    insub = any(re.fullmatch(r"sub-[A-Za-z0-9]+", q) for q in parts[:-1])
                    top = len(parts) <= 2 and m.filename.lower().endswith((".tsv", ".json", ".txt")) or Path(m.filename).name in ("README", "CHANGES")
                    ok = safe(m.filename) and m.file_size < 1_000_000_000 and ((insub and m.filename.lower().endswith(EEG_EXT)) or top)
                    if not ok:
                        print(f"NOT WRITTEN {m.file_size} {m.filename!r}", flush=True)
                        continue
                    print(f"BIDS {write_member(p, z, m, out / m.filename)} {m.file_size} {m.filename}", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == []:
        download()
    elif a == ["list"]:
        listing()
    elif a == ["unpack"]:
        unpack()
    else:
        raise SystemExit(__doc__)
