"""Seed us_states + us_cities from US Census Bureau Gazetteer Places.

Source (official, public domain):
  https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html
  2023 Gazetteer — Places national file (~31k incorporated places + CDPs)

Usage (from backend/):
  PYTHONPATH=. python -m seed.seed_us_locations

Prerequisite:
  Run supabase/migrations/003_us_locations.sql in Supabase SQL Editor first.
"""

from __future__ import annotations

import io
import re
import sys
import zipfile
from urllib.request import urlopen

from dotenv import load_dotenv

from app.db.supabase_client import get_supabase
from app.utils.normalize import normalize_city_name

load_dotenv()

CENSUS_PLACES_ZIP_URL = (
    "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/"
    "2023_Gazetteer/2023_Gaz_place_national.zip"
)
BATCH_SIZE = 400

US_STATES = [
    ("AL", "Alabama"),
    ("AK", "Alaska"),
    ("AZ", "Arizona"),
    ("AR", "Arkansas"),
    ("CA", "California"),
    ("CO", "Colorado"),
    ("CT", "Connecticut"),
    ("DE", "Delaware"),
    ("FL", "Florida"),
    ("GA", "Georgia"),
    ("HI", "Hawaii"),
    ("ID", "Idaho"),
    ("IL", "Illinois"),
    ("IN", "Indiana"),
    ("IA", "Iowa"),
    ("KS", "Kansas"),
    ("KY", "Kentucky"),
    ("LA", "Louisiana"),
    ("ME", "Maine"),
    ("MD", "Maryland"),
    ("MA", "Massachusetts"),
    ("MI", "Michigan"),
    ("MN", "Minnesota"),
    ("MS", "Mississippi"),
    ("MO", "Missouri"),
    ("MT", "Montana"),
    ("NE", "Nebraska"),
    ("NV", "Nevada"),
    ("NH", "New Hampshire"),
    ("NJ", "New Jersey"),
    ("NM", "New Mexico"),
    ("NY", "New York"),
    ("NC", "North Carolina"),
    ("ND", "North Dakota"),
    ("OH", "Ohio"),
    ("OK", "Oklahoma"),
    ("OR", "Oregon"),
    ("PA", "Pennsylvania"),
    ("RI", "Rhode Island"),
    ("SC", "South Carolina"),
    ("SD", "South Dakota"),
    ("TN", "Tennessee"),
    ("TX", "Texas"),
    ("UT", "Utah"),
    ("VT", "Vermont"),
    ("VA", "Virginia"),
    ("WA", "Washington"),
    ("WV", "West Virginia"),
    ("WI", "Wisconsin"),
    ("WY", "Wyoming"),
    ("DC", "District of Columbia"),
    # US territories included in Census Gazetteer Places
    ("PR", "Puerto Rico"),
    ("VI", "U.S. Virgin Islands"),
    ("GU", "Guam"),
    ("AS", "American Samoa"),
    ("MP", "Northern Mariana Islands"),
]

ALLOWED_STATE_CODES = frozenset(code for code, _ in US_STATES)

_PLACE_SUFFIX = re.compile(
    r"\s+(city|town|village|borough|CDP|municipality|metro government|unified government)$",
    re.IGNORECASE,
)


def clean_census_place_name(raw: str) -> str:
    cleaned = _PLACE_SUFFIX.sub("", raw.strip()).strip()
    return cleaned or raw.strip()


def fetch_census_places() -> list[dict]:
    print(f"Downloading Census Gazetteer Places from:\n  {CENSUS_PLACES_ZIP_URL}")
    with urlopen(CENSUS_PLACES_ZIP_URL, timeout=120) as response:
        payload = response.read()

    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        txt_name = next(n for n in archive.namelist() if n.endswith(".txt"))
        raw_text = archive.read(txt_name).decode("utf-8", errors="replace")

    rows: list[dict] = []
    lines = raw_text.splitlines()
    for line in lines[1:]:
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        state_code = parts[0].strip().upper()
        geoid = parts[1].strip()
        census_name = parts[3].strip()
        if len(state_code) != 2 or not geoid or not census_name:
            continue
        if state_code not in ALLOWED_STATE_CODES:
            continue
        display_name = clean_census_place_name(census_name)
        rows.append(
            {
                "geoid": geoid,
                "state_code": state_code,
                "name": display_name,
                "census_name": census_name,
                "normalized_name": normalize_city_name(display_name),
            }
        )
    return rows


def seed_states(client) -> None:
    payload = [{"code": code, "name": name} for code, name in US_STATES]
    client.table("us_states").upsert(payload, on_conflict="code").execute()
    print(f"Seeded {len(payload)} us_states")


def seed_cities(client, cities: list[dict]) -> None:
    total = 0
    for start in range(0, len(cities), BATCH_SIZE):
        batch = cities[start : start + BATCH_SIZE]
        client.table("us_cities").upsert(batch, on_conflict="geoid").execute()
        total += len(batch)
        print(f"  us_cities … {total}/{len(cities)}")
    print(f"Seeded {total} us_cities")


def main() -> None:
    client = get_supabase()
    try:
        seed_states(client)
        cities = fetch_census_places()
        print(f"Parsed {len(cities)} places from Census file")
        seed_cities(client, cities)
    except Exception as exc:
        message = str(exc)
        if "PGRST205" in message or "Could not find the table" in message:
            print(
                "\nERROR: Location tables missing.\n"
                "Run supabase/migrations/003_us_locations.sql in Supabase SQL Editor first.\n",
                file=sys.stderr,
            )
        raise
    print("Location seed complete")


if __name__ == "__main__":
    main()
