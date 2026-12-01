"""Data quality, schema, checksum, and provenance validation suite for `itadatasets/comuni`."""
from __future__ import annotations

import hashlib
import json
import re
import unittest
from datetime import date
from pathlib import Path

import pandas as pd

COMUNI_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = COMUNI_DIR / "data"

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
HTTPS_URL_RE = re.compile(r"^https://[a-z0-9.-]+\.[a-z]{2,}(?:/[^\s]*)?$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_valid_italian_11digit_code(value: str) -> bool:
    """Validate Italian 11-digit Tax Code / VAT number Mod-10 Luhn checksum."""
    if not re.fullmatch(r"\d{11}", value):
        return False
    total = 0
    for i in range(10):
        d = int(value[i])
        if i % 2 == 0:
            total += d
        else:
            d2 = d * 2
            total += d2 - 9 if d2 > 9 else d2
    return ((10 - (total % 10)) % 10) == int(value[10])


def is_valid_iso_date(value: str) -> bool:
    if not ISO_DATE_RE.fullmatch(value):
        return False
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def non_null_str(s: pd.Series) -> list[str]:
    return [str(v) for v in s.dropna().tolist()]


class TestComuniRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.df_act_off = pd.read_parquet(DATA_DIR / "comuni.parquet")
        cls.df_act_enr = pd.read_parquet(DATA_DIR / "comuni_enriched.parquet")
        cls.df_hist_off = pd.read_parquet(DATA_DIR / "comuni_history.parquet")
        cls.df_hist_enr = pd.read_parquet(DATA_DIR / "comuni_history_enriched.parquet")
        cls.meta = json.loads((COMUNI_DIR / "metadata.json").read_text(encoding="utf-8"))
        cls.dp = json.loads((COMUNI_DIR / "datapackage.json").read_text(encoding="utf-8"))

    def test_sha256_checksums(self) -> None:
        lines = (COMUNI_DIR / "SHA256SUMS.txt").read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(lines), 6)
        for line in lines:
            expected_hash, rel_path = line.split(None, 1)
            fpath = COMUNI_DIR / rel_path.strip()
            self.assertTrue(fpath.exists(), f"Missing file: {fpath}")
            actual_hash = hashlib.sha256(fpath.read_bytes()).hexdigest()
            self.assertEqual(actual_hash, expected_hash, f"Invalid SHA-256 checksum for {rel_path}")

    def test_csv_parquet_parity(self) -> None:
        csv_off = pd.read_csv(DATA_DIR / "comuni.csv", dtype=str, keep_default_na=False)
        csv_enr = pd.read_csv(DATA_DIR / "comuni_enriched.csv", dtype=str, keep_default_na=False)
        self.assertEqual(len(csv_off), len(self.df_act_off))
        self.assertEqual(list(csv_off.columns), list(self.df_act_off.columns))
        self.assertEqual(len(csv_enr), len(self.df_act_enr))
        self.assertEqual(list(csv_enr.columns), list(self.df_act_enr.columns))
        # Preserve leading zeros in CSV
        self.assertTrue(csv_off["municipality_id"].str.fullmatch(r"\d{6}").all())
        self.assertTrue(csv_off["postal_code"].replace("", pd.NA).dropna().str.fullmatch(r"\d{5}").all())

    def test_datapackage_and_metadata_match(self) -> None:
        self.assertEqual(self.dp["profile"], "tabular-data-package")
        self.assertEqual(len(self.dp["resources"]), 6)
        for res in self.dp["resources"]:
            self.assertTrue((COMUNI_DIR / res["path"]).exists())
            schema_cols = [f["name"] for f in res["schema"]["fields"]]
            target_df = self.df_act_enr if "enriched" in res["name"] else self.df_act_off
            self.assertEqual(schema_cols, list(target_df.columns))

        self.assertEqual(set(self.df_hist_enr.columns), set(self.meta["fields"].keys()))
        self.assertNotIn("has_unesco_site", self.df_act_enr.columns)
        self.assertEqual(len(self.df_act_off.columns), 80)
        self.assertEqual(len(self.df_act_enr.columns), 86)

        sums = {}
        for line in (COMUNI_DIR / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            digest, fname = line.split(None, 1)
            sums[fname.strip()] = digest.strip()
        for res in self.dp["resources"]:
            fpath = COMUNI_DIR / res["path"]
            self.assertEqual(res["bytes"], fpath.stat().st_size)
            self.assertEqual(res["hash"], f"sha256:{sums[res['path']]}")
        for dist in self.meta["distributions"]:
            self.assertEqual(dist["sha256"], sums[dist["path"]])

    def test_primary_keys_and_active_filters(self) -> None:
        self.assertTrue(self.df_act_off["is_active"].all())
        self.assertTrue(self.df_act_enr["is_active"].all())
        self.assertEqual(len(self.df_act_off), 7894)
        self.assertGreaterEqual(len(self.df_hist_enr), 9600)
        for df in (self.df_act_off, self.df_act_enr, self.df_hist_off, self.df_hist_enr):
            self.assertTrue(df["municipality_id"].is_unique)
            self.assertTrue(df["municipality_id"].astype(str).str.fullmatch(r"\d{6}").all())

    def test_codes_emails_websites_dates(self) -> None:
        df = self.df_hist_enr
        self.assertEqual([v for v in non_null_str(df["municipality_cadastral_code"]) if not re.fullmatch(r"[A-Z]\d{3}", v)], [])
        self.assertEqual([v for v in non_null_str(df["tax_code"]) if not is_valid_italian_11digit_code(v)], [])
        self.assertEqual([v for v in non_null_str(df["postal_code"]) if not re.fullmatch(r"\d{5}", v)], [])
        self.assertEqual([v for v in non_null_str(df["pec"]) if not EMAIL_RE.fullmatch(v)], [])
        self.assertEqual([v for v in non_null_str(df["website"]) if not HTTPS_URL_RE.fullmatch(v)], [])
        self.assertEqual([v for v in non_null_str(df["mayor_birth_date"]) if not is_valid_iso_date(v)], [])
        self.assertEqual([v for v in non_null_str(df["mayor_election_date"]) if not is_valid_iso_date(v)], [])

    def test_geography_canonical_ids_and_hygiene(self) -> None:
        df = self.df_hist_enr
        geo = df[df["longitude"].notna() & df["latitude"].notna()]
        self.assertTrue(((geo["longitude"] >= 6.5) & (geo["longitude"] <= 18.6)).all())
        self.assertTrue(((geo["latitude"] >= 35.4) & (geo["latitude"] <= 47.2)).all())
        bbox = df[df["bbox_min_lon"].notna()]
        self.assertTrue((bbox["longitude"] >= bbox["bbox_min_lon"] - 1e-5).all())
        self.assertTrue((bbox["longitude"] <= bbox["bbox_max_lon"] + 1e-5).all())
        self.assertTrue((bbox["latitude"] >= bbox["bbox_min_lat"] - 1e-5).all())
        self.assertTrue((bbox["latitude"] <= bbox["bbox_max_lat"] + 1e-5).all())

        for col in df.columns:
            if col == "website":
                continue
            if pd.api.types.is_string_dtype(df[col]):
                self.assertEqual([v for v in non_null_str(df[col]) if re.match(r"^https?://", v, re.I)], [])

        self.assertEqual([v for v in non_null_str(df["wikidata_id"]) if not re.fullmatch(r"Q\d+", v)], [])
        self.assertTrue((df["wikipedia_it_pageid"].dropna() > 0).all())
        self.assertTrue((df["coat_of_arms_pageid"].dropna() > 0).all())
        self.assertEqual([v for v in non_null_str(df["phone_prefix"]) if not re.fullmatch(r"(?:0\d{1,3}|004191)", v)], [])
        self.assertEqual([v for v in non_null_str(df["patron_saint"]) if re.match(r"^[a-zà-öø-ÿ]", v) or re.search(r"\d", v)], [])


if __name__ == "__main__":
    unittest.main()
