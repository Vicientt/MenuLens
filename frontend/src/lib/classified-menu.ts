import { COURSE_ORDER, courseLabel } from "@/lib/courses";
import type { MenuItem } from "@/lib/types";

export function formatPrice(price: number | null | undefined): string | null {
  if (price == null) return null;
  return Number.isInteger(price) ? `$${price}` : `$${price.toFixed(2)}`;
}

/** Title case for display — e.g. "GRILLED SALMON" → "Grilled Salmon". */
export function formatDishName(name: string): string {
  return name
    .trim()
    .split(/\s+/)
    .map((word) => {
      if (!word) return word;
      return word.charAt(0).toUpperCase() + word.slice(1).toLowerCase();
    })
    .join(" ");
}

export function groupByMealCourse(
  items: MenuItem[]
): { meal_course: string; label: string; items: MenuItem[] }[] {
  const groups = new Map<string, MenuItem[]>();
  for (const item of items) {
    const key = item.meal_course?.trim() || "other";
    const list = groups.get(key) ?? [];
    list.push(item);
    groups.set(key, list);
  }

  const ordered: { meal_course: string; label: string; items: MenuItem[] }[] =
    COURSE_ORDER.filter((course) => groups.has(course)).map((course) => ({
      meal_course: course,
      label: courseLabel(course),
      items: groups.get(course) ?? [],
    }));

  for (const [course, courseItems] of groups.entries()) {
    if (!COURSE_ORDER.includes(course as (typeof COURSE_ORDER)[number])) {
      ordered.push({
        meal_course: course,
        label: courseLabel(course),
        items: courseItems,
      });
    }
  }

  return ordered;
}
