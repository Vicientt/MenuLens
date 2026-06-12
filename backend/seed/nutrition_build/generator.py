from __future__ import annotations

import json
from pathlib import Path

from seed.nutrition_build.menustat import collect_for_entry as menustat_collect
from seed.nutrition_build.models import NutritionRecord, TaxonomyEntry
from seed.nutrition_build.stats import build_group_result
from seed.nutrition_build.usda import UsdaClient


def load_taxonomy(path: Path) -> list[TaxonomyEntry]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [
        TaxonomyEntry(
            dish_group=row["dish_group"],
            meal_course=row["meal_course"],
            query_aliases=row.get("query_aliases") or [],
        )
        for row in raw
    ]


def build_mappings(taxonomy: list[TaxonomyEntry]) -> list[dict]:
    mappings: list[dict] = []
    seen: set[str] = set()
    for entry in taxonomy:
        for alias in entry.query_aliases:
            name = alias.strip()
            if not name:
                continue
            key = name.lower()
            if key in seen:
                continue
            seen.add(key)
            mappings.append(
                {
                    "dish_name": name,
                    "dish_group": entry.dish_group,
                    "confidence": "high",
                }
            )
    return mappings


def run_build(
    *,
    taxonomy_path: Path,
    menustat_path: Path | None,
    out_templates: Path,
    out_mappings: Path,
    out_evidence: Path,
    out_manifest: Path,
    usda_client: UsdaClient | None,
    skip_menustat: bool = False,
) -> dict:
    taxonomy = load_taxonomy(taxonomy_path)
    all_evidence: list[NutritionRecord] = []
    templates: list[dict] = []
    manifest_rows: list[dict] = []

    print(f"Building {len(taxonomy)} dish groups from {taxonomy_path}")

    for index, entry in enumerate(taxonomy, start=1):
        group_records: list[NutritionRecord] = []

        if usda_client and entry.query_aliases:
            print(f"[{index}/{len(taxonomy)}] USDA → {entry.dish_group}")
            group_records.extend(usda_client.collect_for_entry(entry))

        if not skip_menustat and menustat_path and entry.query_aliases:
            print(f"[{index}/{len(taxonomy)}] MenuStat → {entry.dish_group}")
            group_records.extend(menustat_collect(menustat_path, entry))

        result = build_group_result(entry, group_records)
        templates.append(result.to_template_row())
        manifest_rows.append(result.to_manifest_row())
        all_evidence.extend(group_records)

        print(
            f"  evidence={result.evidence_count} "
            f"cal={result.calorie_min}-{result.calorie_max} "
            f"pass={result.quality_pass}"
        )

    mappings = build_mappings(taxonomy)

    out_templates.parent.mkdir(parents=True, exist_ok=True)
    out_mappings.parent.mkdir(parents=True, exist_ok=True)
    out_evidence.parent.mkdir(parents=True, exist_ok=True)
    out_manifest.parent.mkdir(parents=True, exist_ok=True)

    out_templates.write_text(
        json.dumps(templates, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    out_mappings.write_text(
        json.dumps(mappings, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    out_evidence.write_text(
        json.dumps([row.to_dict() for row in all_evidence], indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )
    out_manifest.write_text(
        json.dumps(manifest_rows, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    passed = sum(1 for row in manifest_rows if row["quality_pass"])
    summary = {
        "dish_groups": len(templates),
        "mappings": len(mappings),
        "evidence_rows": len(all_evidence),
        "quality_pass": passed,
        "quality_fail": len(manifest_rows) - passed,
        "templates_out": str(out_templates),
        "mappings_out": str(out_mappings),
        "evidence_out": str(out_evidence),
        "manifest_out": str(out_manifest),
    }
    return summary
