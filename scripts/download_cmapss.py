"""Download NASA C-MAPSS into data/raw/cmapss/ and check the expected files exist."""

import hashlib
import sys
import zipfile
from pathlib import Path

import httpx

URL = "https://data.nasa.gov/docs/legacy/CMAPSSData.zip"
ZIP_MD5 = "79a22f36e80606c69d0e9e4da5bb2b7a"
OUT_DIR = Path("data/raw/cmapss")
ZIP_PATH = OUT_DIR / "CMAPSSData.zip"

SUBSETS = ["FD001", "FD002", "FD003", "FD004"]
EXPECTED = [f"{kind}_{s}.txt" for s in SUBSETS for kind in ("train", "test", "RUL")]


def md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path) -> None:
    tmp = dest.with_suffix(".part")
    with httpx.stream(
        "GET", url, follow_redirects=True, timeout=httpx.Timeout(30, read=300)
    ) as r:
        r.raise_for_status()
        with tmp.open("wb") as f:
            for chunk in r.iter_bytes(1 << 20):
                f.write(chunk)
    tmp.rename(dest)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if ZIP_PATH.exists() and md5(ZIP_PATH) == ZIP_MD5:
        print(f"zip already present: {ZIP_PATH}")
    else:
        print(f"downloading {URL} ...")
        download(URL, ZIP_PATH)

    got = md5(ZIP_PATH)
    if got != ZIP_MD5:
        print(f"ERROR: md5 mismatch: expected {ZIP_MD5}, got {got}", file=sys.stderr)
        return 1

    with zipfile.ZipFile(ZIP_PATH) as z:
        for name in EXPECTED:
            z.extract(name, OUT_DIR)

    missing = [n for n in EXPECTED if not (OUT_DIR / n).is_file()]
    if missing:
        print(f"ERROR: missing files: {missing}", file=sys.stderr)
        return 1

    print(f"ok: {len(EXPECTED)} files in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
