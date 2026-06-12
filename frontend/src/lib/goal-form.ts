import type { GoalType } from "@/lib/types";

export function goalRequiresCalories(goal: GoalType): boolean {
  return goal === "cutting" || goal === "under_calories";
}

export function goalRequiresBudget(goal: GoalType): boolean {
  return goal === "budget";
}

export function caloriesFieldLabel(_goal: GoalType): string {
  return "Calories left today";
}

export function budgetFieldLabel(_goal: GoalType): string {
  return "Budget ($)";
}

export type RecommendGoalFormResult =
  | {
      ok: true;
      caloriesLeft?: number;
      budget?: number;
    }
  | { ok: false; message: string };

function parsePositiveNumber(
  raw: string,
  label: string
): { ok: true; value: number } | { ok: false; message: string } {
  const trimmed = raw.trim();
  if (!trimmed) {
    return { ok: false, message: `${label} is required.` };
  }
  const value = Number(trimmed);
  if (!Number.isFinite(value) || value <= 0) {
    return { ok: false, message: `${label} must be a number greater than 0.` };
  }
  return { ok: true, value };
}

function parseOptionalPositiveNumber(
  raw: string,
  label: string
): { ok: true; value?: number } | { ok: false; message: string } {
  const trimmed = raw.trim();
  if (!trimmed) return { ok: true, value: undefined };
  const value = Number(trimmed);
  if (!Number.isFinite(value) || value <= 0) {
    return { ok: false, message: `${label} must be a number greater than 0.` };
  }
  return { ok: true, value };
}

export function validateRecommendGoalForm(input: {
  goal: GoalType;
  caloriesLeft: string;
  budget: string;
}): RecommendGoalFormResult {
  const caloriesLabel = "Calories left";
  const budgetLabel = "Budget";

  let caloriesLeft: number | undefined;
  let budget: number | undefined;

  if (goalRequiresCalories(input.goal)) {
    const parsed = parsePositiveNumber(input.caloriesLeft, caloriesLabel);
    if (!parsed.ok) return parsed;
    caloriesLeft = parsed.value;
  } else {
    const parsed = parseOptionalPositiveNumber(input.caloriesLeft, caloriesLabel);
    if (!parsed.ok) return parsed;
    caloriesLeft = parsed.value;
  }

  if (goalRequiresBudget(input.goal)) {
    const parsed = parsePositiveNumber(input.budget, budgetLabel);
    if (!parsed.ok) return parsed;
    budget = parsed.value;
  } else {
    const parsed = parseOptionalPositiveNumber(input.budget, budgetLabel);
    if (!parsed.ok) return parsed;
    budget = parsed.value;
  }

  return { ok: true, caloriesLeft, budget };
}
