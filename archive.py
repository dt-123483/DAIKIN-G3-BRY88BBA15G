"""Verify the G3 mirror or materialize a release with original filenames."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

root = Path(__file__).resolve().parent
catalog = json.loads((root / "firmware/index.json").read_text(encoding="utf-8"))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("tag", choices=["all", *catalog], nargs="?", default="all")
parser.add_argument("--download", action="store_true", help="assemble complete sets in downloads/ using upstream URLs for missing files")
args = parser.parse_args()
count = 0
for tag, release in catalog.items():
    if args.tag not in ("all", tag):
        continue
    folder = root / "firmware" / tag
    mirror = (folder / "MIRROR.sha256").read_text().splitlines()
    files = {x["name"]: x for x in release["assets"]}
    sums = [x["sha256"] + "  " + x["name"] for x in files.values()]
    if sums != (folder / "SHA256SUMS").read_text().splitlines() or not set(mirror) <= set(sums):
        raise SystemExit(f"Invalid manifest for {tag}")
    for name, entry in files.items():
        source = folder / name
        target = root / "downloads" / tag / name
        if source.is_file() or entry["sha256"] + "  " + name in mirror:
            data = source.read_bytes()
        elif not args.download:
            continue
        elif target.exists():
            data = target.read_bytes()
        else:
            print("Fetching", tag, name, flush=True)
            with urlopen(entry["url"], timeout=90) as response:
                data = response.read()
        if len(data) != entry["size"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise SystemExit(f"Size or SHA-256 mismatch: {tag}/{name}")
        if args.download:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        count += 1
    if args.download:
        (target.parent / "SHA256SUMS").write_bytes((folder / "SHA256SUMS").read_bytes())
print(f"Verified {count} files")
