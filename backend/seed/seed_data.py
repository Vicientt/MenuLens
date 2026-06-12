"""Seed dish_templates and dish_name_mappings into Supabase.

Prerequisites:
  1. Run the nutrition build pipeline first:
       cd backend && PYTHONPATH=. python -m seed.build_dish_templates
  2. See seed/source_data/README.md for USDA key + MenuStat download.

Usage (from backend/):
  PYTHONPATH=. python -m seed.seed_data
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

from app.db.supabase_client import get_supabase
from app.utils.normalize import normalize_dish_name

load_dotenv()

SEED_DIR = Path(__file__).parent
GENERATED_TEMPLATES = SEED_DIR / "dish_templates.generated.json"
GENERATED_MAPPINGS = SEED_DIR / "dish_name_mappings.generated.json"


def _load_json(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _require_generated(path: Path, label: str) -> None:
    if path.exists():
        return
    print(
        f"ERROR: Missing {label}: {path}\n\n"
        "Run the build pipeline first:\n"
        "  cd backend\n"
        "  PYTHONPATH=. python -m seed.build_dish_templates\n\n"
        "Setup guide: backend/seed/source_data/README.md",
        file=sys.stderr,
    )
    sys.exit(1)


def seed_templates() -> None:
    _require_generated(GENERATED_TEMPLATES, "generated dish templates")
    client = get_supabase()
    templates = _load_json(GENERATED_TEMPLATES)
    client.table("dish_templates").upsert(templates, on_conflict="dish_group").execute()
    print(f"Seeded {len(templates)} dish templates from {GENERATED_TEMPLATES.name}")


def seed_mappings() -> None:
    _require_generated(GENERATED_MAPPINGS, "generated dish name mappings")
    client = get_supabase()
    mappings_raw = _load_json(GENERATED_MAPPINGS)
    mappings = [
        {
            "dish_name": row["dish_name"],
            "normalized_dish_name": normalize_dish_name(row["dish_name"]),
            "dish_group": row["dish_group"],
            "confidence": row.get("confidence", "high"),
            "source": "seed_build",
        }
        for row in mappings_raw
    ]
    client.table("dish_name_mappings").upsert(
        mappings, on_conflict="normalized_dish_name"
    ).execute()
    print(f"Seeded {len(mappings)} dish name mappings from {GENERATED_MAPPINGS.name}")


def main() -> None:
    seed_templates()
    seed_mappings()
    print("Seed complete")


if __name__ == "__main__":
    main()
