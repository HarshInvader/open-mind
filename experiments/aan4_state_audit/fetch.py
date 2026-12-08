"""Round 25 #3: fetch the AAN4 raw EEG (five zips of BioSemi .bdf files, 16.7 GB) from Stockholm University figshare.
Label-free: it parses no recording and no answer.

    nice -n 20 .venv/bin/python -I experiments/aan4_state_audit/fetch.py            # download (3 at a time) + md5 check
    nice -n 20 .venv/bin/python -I experiments/aan4_state_audit/fetch.py unpack     # unpack the .bdf members, print sha256
    nice -n 20 .venv/bin/python -I experiments/aan4_state_audit/fetch.py scripts    # the authors' task and MNE scripts, as text

Record: https://api.figshare.com/v2/articles/8281406 (DOI 10.17045/sthlmuni.8281406.v1, CC BY 4.0), read 2026-12-08.
Destination: datasets/local/r25_aan4_eeg/ (new; gitignored). Every zip is checked against the figshare md5 and size
before it is renamed from *.part. Unpacking: only members named exactly AAN4_fpNN.bdf are written (anything else is
listed and skipped), by the system unzip (the zips are Deflate64), each checked against the zip's size and CRC-32.
Nothing is executed or imported from that directory.
`scripts` fetches AAN4_Python.zip (task code) and AAN4_MNE.zip (the authors' processing scripts plus their processed
data) into authors_scripts/ and writes ONLY the *.py and *.txt members (read as text: trigger codes, pipeline settings, the authors' lists of bad channels and
of trials they rejected blind to trial type) and fif/icas/*-ica.fif (the authors' blink ICA solutions; label-free,
read with mne.preprocessing.read_ica only). The averages by awareness (fif/evokeds_1hz), the covariances and the
forward solution in AAN4_MNE.zip are never written out or opened.
Generic User-Agent; no cookies, no identifying headers. An interrupted download resumes with a Range request.
"""
import hashlib, re, subprocess, sys, urllib.request, zipfile, zlib
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "datasets" / "local" / "r25_aan4_eeg"
UA = "Mozilla/5.0 (compatible; research-client)"
FILES = [  # name, figshare file id, bytes, md5 (figshare supplied = computed)
    ("rawdata_2019_AAN4_01_to_10_bdf.zip", 15499742, 3221750850, "2f3147decc2a99b55b1b5ab4ac060316"),
    ("rawdata_2019_AAN4_11_to_20_bdf.zip", 15503639, 3110272576, "fcaf6ba2628187652db96a67db2613d3"),
    ("rawdata_2019_AAN4_21_to_30_bdf.zip", 15503681, 3201511306, "82a84375618f3507b2bb16d559ff0c95"),
    ("rawdata_2019_AAN4_31_to_40_bdf.zip", 15504233, 3153101108, "e26205b9c0171a048bfeff09217404d2"),
    ("rawdata_2019_AAN4_41_to_53_bdf.zip", 15544403, 3992376692, "8d9d4bdd37dd7e296b27a412124aceb1"),
]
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
    for attempt in range(30):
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
    with Pool(3) as pool:                                        # at most 3 worker processes
        for name, msg in pool.imap_unordered(get, FILES):
            print(name, msg, flush=True)


def unpack():
    """The zips use Deflate64 (method 9), which Python's zipfile cannot inflate. Member names, sizes and CRCs are read
    with zipfile; each member whose name is exactly AAN4_fpNN.bdf is inflated by the system /usr/bin/unzip (-j: paths
    dropped) and then checked against the size and CRC-32 in the zip directory."""
    out = DEST / "bdf"
    out.mkdir(exist_ok=True)
    for name, _, size, md5 in FILES:
        m5, s256 = digests(DEST / name)
        if m5 != md5 or (DEST / name).stat().st_size != size:
            raise RuntimeError(f"{name}: differs from the figshare record")
        print(f"ZIP {s256} {size} md5 {m5} {name}", flush=True)
        with zipfile.ZipFile(DEST / name) as z:
            members = z.infolist()
        for m in members:
            if m.is_dir():
                continue
            if not re.fullmatch(r"AAN4_fp\d\d\.bdf", m.filename) or m.file_size > 2_000_000_000:
                print(f"SKIP {m.filename!r} ({m.file_size} bytes)", flush=True)
                continue
            p = out / m.filename
            if p.exists():
                raise RuntimeError(f"duplicate member name {m.filename}")
            subprocess.run(["/usr/bin/unzip", "-j", "-n", "-q", str(DEST / name), m.filename, "-d", str(out)], check=True)
            h, crc, n = hashlib.sha256(), 0, 0
            with open(p, "rb") as f:
                for b in iter(lambda: f.read(CHUNK), b""):
                    h.update(b); crc = zlib.crc32(b, crc); n += len(b)
            if n != m.file_size or crc != m.CRC:
                raise RuntimeError(f"{m.filename}: size or CRC-32 differs from the zip directory")
            p.chmod(0o644)
            print(f"BDF {h.hexdigest()} {m.file_size} {m.filename}  (from {name}; CRC-32 ok)", flush=True)


SCRIPTS = [("AAN4_Python.zip", 17566940, 11146, "7ecdd3069090afaebc013820f579df89"),
           ("AAN4_MNE.zip", 17581457, 140664882, "056edfc344f1758aa53c406c4afab0bb")]


def scripts():
    out = DEST / "authors_scripts"
    out.mkdir(parents=True, exist_ok=False)
    for name, fid, size, md5 in SCRIPTS:
        req = urllib.request.Request(f"https://ndownloader.figshare.com/files/{fid}", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=300) as r:
            blob = r.read(size + 1)
        if len(blob) != size or hashlib.md5(blob).hexdigest() != md5:
            raise RuntimeError(f"{name}: differs from the figshare record")
        (out / name).write_bytes(blob)
        print(f"ZIP {hashlib.sha256(blob).hexdigest()} {size} md5 {md5} {name}")
        with zipfile.ZipFile(out / name) as z:
            for m in z.infolist():
                if m.is_dir():
                    continue
                base = Path(m.filename).name
                text = base.lower().endswith((".py", ".txt")) and m.file_size < 2_000_000 and "__MACOSX" not in m.filename
                ica = m.filename.startswith("fif/icas/") and base.endswith("-ica.fif") and m.file_size < 2_000_000
                print(("TEXT " if text else "ICA " if ica else "NOT WRITTEN ") + f"{m.file_size} {m.filename}")
                if text or ica:
                    q = out / name[:-4] / ("icas" if ica else "bad_trials" if "bad_trials" in m.filename else "") / base
                    q.parent.mkdir(parents=True, exist_ok=True)
                    q = q.resolve()
                    q.parent.mkdir(exist_ok=True)
                    if q.exists():
                        raise RuntimeError(f"duplicate member name {base}")
                    q.write_bytes(z.read(m)); q.chmod(0o644)
                    print("     sha256", hashlib.sha256(q.read_bytes()).hexdigest())


if __name__ == "__main__":
    {"unpack": unpack, "scripts": scripts}.get(sys.argv[1] if len(sys.argv) > 1 else "", download)()
