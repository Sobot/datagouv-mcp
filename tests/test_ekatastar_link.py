"""Tests for scripts/ekatastar_link.py."""

import csv
import importlib.util
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location(
    "ekatastar_link",
    Path(__file__).resolve().parent.parent / "scripts" / "ekatastar_link.py",
)
ekatastar_link = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(ekatastar_link)


@pytest.mark.parametrize(
    "ko,parcel,expected_query",
    [
        ("728489", "2518/2", "cadmun=728489&parcelNumber=2518%2F2"),
        ("728489", "171", "cadmun=728489&parcelNumber=171"),
        (" 728489 ", " 12/3 ", "cadmun=728489&parcelNumber=12%2F3"),
    ],
)
def test_parcel_url(ko, parcel, expected_query):
    url = ekatastar_link.ekatastar_parcel_url(ko, parcel)
    assert url == f"https://ekatastar.rgz.gov.rs/ekatastar/search?{expected_query}"


def test_ko_url():
    assert ekatastar_link.ekatastar_ko_url("728489") == (
        "https://katastar.rgz.gov.rs/eKatastarPublic/FindParcela.aspx?KoID=728489"
    )


@pytest.mark.parametrize(
    "ko,parcel", [("", "1"), ("72a", "1"), ("728489", ""), ("728489", "1/2/3")]
)
def test_invalid_identifiers(ko, parcel):
    with pytest.raises(ValueError):
        ekatastar_link.ekatastar_parcel_url(ko, parcel)


def test_add_links_to_csv(tmp_path):
    src = tmp_path / "in.csv"
    dst = tmp_path / "out.csv"
    src.write_text(
        "ko_maticni_broj,broj_parcele,ulica_ime\n"
        "728489,2518/2,КОСМАЈСКИ ПУТ\n"
        "728489,,X\n",
        encoding="utf-8",
    )
    rows, invalid = ekatastar_link.add_links_to_csv(str(src), str(dst))
    assert (rows, invalid) == (2, 1)
    out = list(csv.DictReader(dst.open(encoding="utf-8")))
    assert out[0]["ekatastar_url"].endswith("cadmun=728489&parcelNumber=2518%2F2")
    assert out[0]["ulica_ime"] == "КОСМАЈСКИ ПУТ"
    assert out[1]["ekatastar_url"] == ""
    assert out[1]["ekatastar_ko_url"].endswith("KoID=728489")
