"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";

import { RequireAuth } from "@/components/RequireAuth";
import { Button, Input, PageShell, Select } from "@/components/ui";
import {
  budgetFieldLabel,
  caloriesFieldLabel,
  validateRecommendGoalForm,
} from "@/lib/goal-form";
import { recommendMenu } from "@/lib/api";
import type { GoalType } from "@/lib/types";

const GOALS: { value: GoalType; label: string }[] = [
  { value: "cutting", label: "Cutting" },
  { value: "maintain", label: "Maintain" },
  { value: "bulking", label: "Bulking" },
  { value: "high_protein", label: "High protein" },
  { value: "under_calories", label: "Under calories" },
  { value: "budget", label: "Budget" },
  { value: "filling", label: "Filling" },
];

function RecommendContent() {
  const router = useRouter();
  const params = useSearchParams();
  const restaurantId = params.get("restaurantId") ?? "";
  const [goal, setGoal] = useState<GoalType>("cutting");
  const [caloriesLeft, setCaloriesLeft] = useState("");
  const [budget, setBudget] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit() {
    if (!restaurantId) return;

    const validation = validateRecommendGoalForm({
      goal,
      caloriesLeft,
      budget,
    });
    if (!validation.ok) {
      setError(validation.message);
      return;
    }

    setLoading(true);
    setError("");
    try {
      const result = await recommendMenu({
        restaurant_id: restaurantId,
        goal,
        calories_left: validation.caloriesLeft,
        budget: validation.budget,
      });
      sessionStorage.setItem("menulens_results", JSON.stringify(result));
      router.push(`/results?restaurantId=${restaurantId}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Recommendation failed");
      setLoading(false);
    }
  }

  if (!restaurantId) {
    return <p className="text-danger">Missing restaurant ID.</p>;
  }

  return (
    <div className="grid gap-4">
      <Select
        label="Today's goal"
        value={goal}
        onChange={(e) => {
          setGoal(e.target.value as GoalType);
          setError("");
        }}
      >
        {GOALS.map((g) => (
          <option key={g.value} value={g.value}>
            {g.label}
          </option>
        ))}
      </Select>

      <Input
        label={caloriesFieldLabel(goal)}
        type="number"
        min={1}
        step={1}
        value={caloriesLeft}
        onChange={(e) => {
          setCaloriesLeft(e.target.value);
          setError("");
        }}
      />

      <Input
        label={budgetFieldLabel(goal)}
        type="number"
        min={1}
        step="0.01"
        value={budget}
        onChange={(e) => {
          setBudget(e.target.value);
          setError("");
        }}
      />

      {error ? <p className="text-sm text-danger">{error}</p> : null}

      <Button onClick={handleSubmit} disabled={loading}>
        {loading ? "Ranking dishes..." : "Get recommendation"}
      </Button>
    </div>
  );
}

export default function RecommendPage() {
  return (
    <RequireAuth>
      <PageShell title="Set your goal">
        <Suspense fallback={<p>Loading...</p>}>
          <RecommendContent />
        </Suspense>
      </PageShell>
    </RequireAuth>
  );
}
