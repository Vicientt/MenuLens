import type { MenuItem } from "@/lib/types";

export interface ParsedMenuPage {
  pageIndex: number;
  fileName: string;
  imageHash: string;
  rawText?: string | null;
  items: MenuItem[];
}

export function mergeMenuItems(pages: ParsedMenuPage[]): MenuItem[] {
  const seen = new Set<string>();
  const merged: MenuItem[] = [];
  for (const page of pages) {
    for (const item of page.items) {
      const key = item.name.trim().toLowerCase();
      if (!key || seen.has(key)) continue;
      seen.add(key);
      merged.push({
        name: item.name.trim(),
        description: item.description,
        price: item.price,
        category: item.category,
      });
    }
  }
  return merged;
}

/** Per-page OCR counts vs deduplicated total (same dish name on multiple pages counts once). */
export function getMergeStats(pages: ParsedMenuPage[]): {
  extracted: number;
  unique: number;
  duplicatesRemoved: number;
} {
  const extracted = pages.reduce((sum, page) => sum + page.items.length, 0);
  const unique = mergeMenuItems(pages).length;
  return {
    extracted,
    unique,
    duplicatesRemoved: extracted - unique,
  };
}

export function combineRawText(pages: ParsedMenuPage[]): string {
  return pages
    .map((p) => p.rawText?.trim())
    .filter(Boolean)
    .join("\n\n--- page break ---\n\n");
}
