export const COURSE_ORDER = ["main", "drink", "dessert", "appetizer", "other"] as const;

export const COURSE_LABELS: Record<string, string> = {
  main: "Main dish",
  drink: "Drink",
  dessert: "Dessert",
  appetizer: "Appetizer",
  other: "Other",
};

export function courseLabel(code: string): string {
  return COURSE_LABELS[code] ?? code.replaceAll("_", " ");
}
