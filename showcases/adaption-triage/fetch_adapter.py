#!/usr/bin/env python3
"""Download an AutoScientist checkpoint, extract it, upload it to Modal, and clean local bulk."""

import argparse
import json
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

try:
    import zstandard
except ImportError:
    zstandard = None
from adaption import Adaption

ROOT = Path(__file__).parent
REPO = ROOT.parents[1]


def load_key() -> str:
    for line in (REPO / ".env").read_text().splitlines():
        if line.startswith("ADAPTION_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("ADAPTION_API_KEY not found in repo .env")


def extract_zst_tar(src: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    if zstandard is not None:
        dctx = zstandard.ZstdDecompressor()
        with src.open("rb") as compressed, tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = Path(tmp.name)
            dctx.copy_stream(compressed, tmp)
        try:
            with tarfile.open(tmp_path) as tar:
                tar.extractall(dest, filter="data")
        finally:
            tmp_path.unlink(missing_ok=True)
    else:
        proc = subprocess.run(["zstd", "-dc", str(src)], stdout=subprocess.PIPE, check=True)
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(proc.stdout)
            tmp_path = Path(tmp.name)
        try:
            with tarfile.open(tmp_path) as tar:
                tar.extractall(dest, filter="data")
        finally:
            tmp_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("name", help="remote adapter directory name")
    parser.add_argument("--profile", default="papaandthejimjams")
    parser.add_argument("--volume", default="orbura-adaption")
    parser.add_argument("--keep-local", action="store_true", help="keep the extracted adapter directory for artifact publication")
    args = parser.parse_args()

    work = Path(tempfile.mkdtemp(prefix=f"orbura-{args.name}-"))
    archive = work / "best.bin"
    extracted = work / "extracted"
    client = Adaption(api_key=load_key())
    print(f"downloading {args.run_id}")
    with client.autoscientist.with_streaming_response.download(args.run_id) as response:
        response.stream_to_file(str(archive))
    print(f"downloaded {archive.stat().st_size / 1e6:.1f} MB")
    extract_zst_tar(archive, extracted)
    archive.unlink()
    print(f"extracted {sum(p.stat().st_size for p in extracted.rglob('*') if p.is_file()) / 1e6:.1f} MB")
    subprocess.run(
        ["modal", "volume", "put", "--profile", args.profile, args.volume, str(extracted), args.name, "--force"],
        check=True,
    )
    metadata = {
        "run_id": args.run_id,
        "remote_name": args.name,
        "files": sorted(p.name for p in extracted.iterdir() if p.is_file()),
    }
    if args.keep_local:
        metadata["local_extracted_path"] = str(extracted)
    print(json.dumps(metadata, indent=2))
    if args.keep_local:
        print(f"kept {work}")
    else:
        shutil.rmtree(work)
        print(f"cleaned {work}")


if __name__ == "__main__":
    main()
