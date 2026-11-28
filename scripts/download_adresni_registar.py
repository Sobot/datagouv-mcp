"""
Download the Serbian address register (Адресни регистар, RGZ) from data.gov.rs.

The resource list is read from the data.gov.rs API, so new or changed files are
picked up automatically. Every resource is served by download.geosrbija.rs as
a ZIP archive, which is extracted after download.

Usage:
    python scripts/download_adresni_registar.py                 # CSV only
    python scripts/download_adresni_registar.py --format all    # CSV + GPKG
    python scripts/download_adresni_registar.py -o /tmp/ar --no-extract

Options:
    -o, --output DIR   target directory (default: ./adresni_registar)
    --format FMT       csv (default), gpkg or all
    --no-extract       keep the ZIP files without extracting them
    --force            download again even if the ZIP already exists
"""

import argparse
import json
import shutil
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

DATASET_ID = "5fcf5ca67de272573b9c2722"
API_URL = f"https://data.gov.rs/api/1/datasets/{DATASET_ID}/"
USER_AGENT = "datagouv-mcp-address-downloader"
CHUNK_SIZE = 1024 * 1024


def _open(url: str, timeout: int):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    return urllib.request.urlopen(request, timeout=timeout)


def list_resources(fmt: str) -> list[dict]:
    with _open(API_URL, timeout=60) as response:
        dataset = json.load(response)
    resources = dataset.get("resources", [])
    if fmt != "all":
        resources = [r for r in resources if (r.get("format") or "").lower() == fmt]
    print(f"{dataset['title']} (last update: {dataset.get('last_update', '?')})")
    return resources


def zip_name(resource: dict) -> str:
    """Use the fileName query param of the export URL, e.g. kucni_br_csv.zip."""
    query = urllib.parse.parse_qs(urllib.parse.urlparse(resource["url"]).query)
    name = query.get("fileName", [resource["id"]])[0]
    return f"{Path(name).name}.zip"


def download(url: str, target: Path) -> None:
    partial = target.with_suffix(target.suffix + ".part")
    downloaded = 0
    with _open(url, timeout=600) as response, partial.open("wb") as out:
        while chunk := response.read(CHUNK_SIZE):
            out.write(chunk)
            downloaded += len(chunk)
            print(f"\r  {downloaded / 1024 / 1024:8.1f} MB", end="", flush=True)
    print()
    partial.replace(target)


def extract(archive: Path, target_dir: Path) -> None:
    with zipfile.ZipFile(archive) as zf:
        for member in zf.infolist():
            # Guard against path traversal in archive member names.
            dest = (target_dir / member.filename).resolve()
            if not dest.is_relative_to(target_dir.resolve()):
                raise ValueError(f"Unsafe path in archive: {member.filename}")
        zf.extractall(target_dir)
        for name in zf.namelist():
            print(f"  -> {target_dir / name}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[1])
    parser.add_argument("-o", "--output", default="adresni_registar", type=Path)
    parser.add_argument("--format", default="csv", choices=["csv", "gpkg", "all"])
    parser.add_argument("--no-extract", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    resources = list_resources(args.format)
    if not resources:
        print(f"No resources found for format {args.format!r}", file=sys.stderr)
        return 1

    args.output.mkdir(parents=True, exist_ok=True)
    for resource in resources:
        archive = args.output / zip_name(resource)
        print(f"\n{resource['title']}")
        if archive.exists() and not args.force:
            print(f"  already downloaded: {archive} (use --force to refresh)")
        else:
            print(f"  downloading to {archive}")
            download(resource["url"], archive)
        if not args.no_extract:
            extract_dir = args.output / archive.stem
            if extract_dir.exists() and args.force:
                shutil.rmtree(extract_dir)
            extract_dir.mkdir(exist_ok=True)
            extract(archive, extract_dir)

    print(f"\nDone. Files are in {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
