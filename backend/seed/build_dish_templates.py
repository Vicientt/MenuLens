"""One-time build: generate dish_templates from USDA + MenuStat evidence.

Usage (from backend/):
  PYTHONPATH=. python -m seed.build_dish_templates

See seed/source_data/README.md for API keys and file downloads.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from seed.nutrition_build.generator import run_build
from seed.nutrition_build.usda import UsdaClient

SEED_DIR = Path(__file__).parent
DEFAULT_TAXONOMY = SEED_DIR / "dish_taxonomy.json"
DEFAULT_MENUSTAT = SEED_DIR / "source_data" / "menustat_2022.xlsx"
DEFAULT_TEMPLATES_OUT = SEED_DIR / "dish_templates.generated.json"
DEFAULT_MAPPINGS_OUT = SEED_DIR / "dish_name_mappings.generated.json"
DEFAULT_EVIDENCE_OUT = SEED_DIR / "build_output" / "nutrition_evidence.json"
DEFAULT_MANIFEST_OUT = SEED_DIR / "build_output" / "build_manifest.json"
DEFAULT_USDA_CACHE = SEED_DIR / "build_output" / "usda_cache"


def main() -> None:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Build dish_templates from nutrition evidence")
    parser.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    parser.add_argument("--menustat-file", type=Path, default=DEFAULT_MENUSTAT)
    parser.add_argument("--out", type=Path, default=DEFAULT_TEMPLATES_OUT)
    parser.add_argument("--mappings-out", type=Path, default=DEFAULT_MAPPINGS_OUT)
    parser.add_argument("--evidence-out", type=Path, default=DEFAULT_EVIDENCE_OUT)
    parser.add_argument("--manifest-out", type=Path, default=DEFAULT_MANIFEST_OUT)
    parser.add_argument(
        "--cache-usda",
        action="store_true",
        help="Cache USDA responses under build_output/usda_cache/ (only useful when re-running build)",
    )
    parser.add_argument(
        "--usda-delay",
        type=float,
        default=0.4,
        help="Seconds to wait after each USDA API call (rate limit safety, default 0.4)",
    )
    parser.add_argument("--skip-usda", action="store_true")
    parser.add_argument("--skip-menustat", action="store_true")
    args = parser.parse_args()

    usda_client: UsdaClient | None = None
    if not args.skip_usda:
        api_key = os.getenv("USDA_FDC_API_KEY", "").strip()
        if not api_key:
            print(
                "ERROR: USDA_FDC_API_KEY is missing.\n"
                "1. Get a free key: https://fdc.nal.usda.gov/api-guide.html\n"
                "2. Add to backend/.env:\n"
                "   USDA_FDC_API_KEY=your_key_here\n"
                "Or rerun with --skip-usda (MenuStat-only; lower quality).",
                file=sys.stderr,
            )
            sys.exit(1)
        usda_client = UsdaClient(
            api_key,
            cache_dir=DEFAULT_USDA_CACHE if args.cache_usda else None,
            request_delay_s=args.usda_delay,
        )

    menustat_path = None if args.skip_menustat else args.menustat_file
    if menustat_path and not menustat_path.exists():
        print(
            f"ERROR: MenuStat file not found: {menustat_path}\n"
            "Download from https://www.menustat.org/data.html and save as:\n"
            f"  {DEFAULT_MENUSTAT}\n"
            "Or rerun with --skip-menustat (USDA-only).",
            file=sys.stderr,
        )
        sys.exit(1)

    summary = run_build(
        taxonomy_path=args.taxonomy,
        menustat_path=menustat_path,
        out_templates=args.out,
        out_mappings=args.mappings_out,
        out_evidence=args.evidence_out,
        out_manifest=args.manifest_out,
        usda_client=usda_client,
        skip_menustat=args.skip_menustat,
    )

    print("\nBuild complete:")
    for key, value in summary.items():
        print(f"  {key}: {value}")
    print("\nNext step:")
    print("  cd backend && PYTHONPATH=. python -m seed.seed_data")


if __name__ == "__main__":
    main()
