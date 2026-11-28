"""
Build eKatastar public-view links for a cadastral parcel.

Uses the two identifiers available in the address register
(scripts/download_adresni_registar.py): `ko_maticni_broj` (cadastral
municipality ID) and `broj_parcele` (parcel number, e.g. "2518/2").
Public viewing of cadastre data in eKatastar is free (the fee is waived by the
Law on Republic Administrative Fees).

Two links are produced:
- ekatastar_url: eKatastar search for the parcel
  (https://ekatastar.rgz.gov.rs/ekatastar/search?cadmun=..&parcelNumber=..).
  The app reads these parameters by position, so their order is fixed. It may
  ask you to log in first and then opens the search.
- ekatastar_ko_url: legacy public view of the cadastral municipality
  (https://katastar.rgz.gov.rs/eKatastarPublic/FindParcela.aspx?KoID=..),
  where the parcel number is entered by hand.

Usage:
    python scripts/ekatastar_link.py 728489 2518/2
    python scripts/ekatastar_link.py --csv adresni_registar/kucni_br_csv/kucni_broj.csv \
        --out kucni_broj_links.csv
"""

import argparse
import csv
import re
import sys
import urllib.parse

EKATASTAR_SEARCH_URL = "https://ekatastar.rgz.gov.rs/ekatastar/search"
EKATASTAR_PUBLIC_KO_URL = (
    "https://katastar.rgz.gov.rs/eKatastarPublic/FindParcela.aspx?KoID={ko}"
)

_KO_RE = re.compile(r"^\d+$")
_PARCEL_RE = re.compile(r"^\d+(/\d+)?$")


def _clean_ko(ko_maticni_broj: str) -> str:
    ko = str(ko_maticni_broj).strip()
    if not _KO_RE.match(ko):
        raise ValueError(f"Invalid ko_maticni_broj: {ko_maticni_broj!r}")
    return ko


def ekatastar_parcel_url(ko_maticni_broj: str, broj_parcele: str) -> str:
    """Return the eKatastar search link for a parcel."""
    ko = _clean_ko(ko_maticni_broj)
    parcel = str(broj_parcele).strip()
    if not _PARCEL_RE.match(parcel):
        raise ValueError(f"Invalid broj_parcele: {broj_parcele!r}")
    # Built by hand (not urlencode) to guarantee the cadmun, parcelNumber
    # order; the slash in "2518/2" must be encoded as %2F.
    return (
        f"{EKATASTAR_SEARCH_URL}?cadmun={ko}"
        f"&parcelNumber={urllib.parse.quote(parcel, safe='')}"
    )


def ekatastar_ko_url(ko_maticni_broj: str) -> str:
    """Return the legacy public-view link for a cadastral municipality."""
    return EKATASTAR_PUBLIC_KO_URL.format(ko=_clean_ko(ko_maticni_broj))


def add_links_to_csv(src: str, dst: str) -> tuple[int, int]:
    """Copy a CSV, adding ekatastar_url and ekatastar_ko_url columns.

    Rows whose identifiers are not valid get empty link cells.
    Returns (rows written, rows without a parcel link).
    """
    csv.field_size_limit(sys.maxsize)
    rows = invalid = 0
    with (
        open(src, newline="", encoding="utf-8") as fin,
        open(dst, "w", newline="", encoding="utf-8") as fout,
    ):
        reader = csv.DictReader(fin)
        missing = {"ko_maticni_broj", "broj_parcele"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{src} is missing column(s): {sorted(missing)}")
        fieldnames = [*reader.fieldnames, "ekatastar_url", "ekatastar_ko_url"]
        writer = csv.DictWriter(fout, fieldnames=fieldnames)
        writer.writeheader()
        for row in reader:
            try:
                row["ekatastar_url"] = ekatastar_parcel_url(
                    row["ko_maticni_broj"], row["broj_parcele"]
                )
            except ValueError:
                row["ekatastar_url"] = ""
                invalid += 1
            try:
                row["ekatastar_ko_url"] = ekatastar_ko_url(row["ko_maticni_broj"])
            except ValueError:
                row["ekatastar_ko_url"] = ""
            writer.writerow(row)
            rows += 1
    return rows, invalid


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build eKatastar public-view links from ko_maticni_broj "
        "and broj_parcele."
    )
    parser.add_argument("ko_maticni_broj", nargs="?")
    parser.add_argument("broj_parcele", nargs="?")
    parser.add_argument("--csv", help="input CSV with ko_maticni_broj, broj_parcele")
    parser.add_argument("--out", help="output CSV (required with --csv)")
    args = parser.parse_args()

    if args.csv:
        if not args.out:
            parser.error("--out is required with --csv")
        rows, invalid = add_links_to_csv(args.csv, args.out)
        print(f"Wrote {rows} rows to {args.out} ({invalid} without a parcel link)")
        return 0

    if not (args.ko_maticni_broj and args.broj_parcele):
        parser.error("give ko_maticni_broj and broj_parcele, or use --csv")
    try:
        print(ekatastar_parcel_url(args.ko_maticni_broj, args.broj_parcele))
        print(ekatastar_ko_url(args.ko_maticni_broj))
    except ValueError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
