"use client";

import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";

import { RequireAuth } from "@/components/RequireAuth";
import { MenuOverflow } from "@/components/MenuOverflow";
import { Button, Card, PageShell, SectionTitle } from "@/components/ui";
import { courseLabel } from "@/lib/courses";
import { formatDishName } from "@/lib/classified-menu";
import type {
  ComboRecommendation,
  RankedItem,
  RecommendResponse,
} from "@/lib/types";

function tierTone(tier: string): "best" | "okay" | "avoid" {
  if (tier === "best" || tier === "okay" || tier === "avoid") return tier;
  return "okay";
}

function formatPrice(price: number | null | undefined): string | null {
  if (price == null) return null;
  return `$${price.toFixed(2)}`;
}

function tierBadgeClass(tier: string): string {
  if (tier === "best") return "bg-success/12 text-success";
  if (tier === "avoid") return "bg-danger/12 text-danger";
  return "bg-warning/12 text-warning";
}

function RankedItemCard({ item }: { item: RankedItem }) {
  const tone = tierTone(item.tier);
  const price = formatPrice(item.price);

  return (
    <Card tone={tone}>
      <div className="flex items-start justify-between gap-3">
        <p className="font-medium text-foreground">{formatDishName(item.name)}</p>
        <span
          className={`rounded-full px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wide ${tierBadgeClass(item.tier)}`}
        >
          {item.tier}
        </span>
      </div>
      <p className="mt-2 font-semibold tabular-nums text-foreground">
        {item.calorie_min}–{item.calorie_max} cal
        {price ? (
          <span className="ml-2 text-sm font-normal text-muted">· {price}</span>
        ) : null}
      </p>
    </Card>
  );
}

function ComboSection({ combo }: { combo: ComboRecommendation | null | undefined }) {
  if (!combo?.items.length) {
    return (
      <section className="grid gap-4">
        <SectionTitle>Suggested order</SectionTitle>
        <Card>
          <p className="text-muted">
            Nothing on this menu fits your calorie or budget limits.
          </p>
        </Card>
      </section>
    );
  }

  const totalPrice = formatPrice(combo.total_price);

  return (
    <section className="grid gap-4">
      <SectionTitle>Suggested order</SectionTitle>
      <Card tone="best">
        <ol className="grid gap-4">
          {combo.items.map((item, index) => {
            const price = formatPrice(item.price);
            return (
              <li key={item.menu_item_id} className="flex gap-3">
                <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-accent/12 text-xs font-semibold text-accent">
                  {index + 1}
                </span>
                <div className="min-w-0 flex-1">
                  <p className="font-medium text-foreground">{formatDishName(item.name)}</p>
                  <p className="text-sm text-muted">
                    {courseLabel(item.meal_course)} · {item.calorie_min}–{item.calorie_max} cal
                    {price ? ` · ${price}` : ""}
                  </p>
                </div>
              </li>
            );
          })}
        </ol>
        <div className="mt-5 border-t border-border pt-4 text-sm text-foreground">
          <p className="font-semibold tabular-nums">
            Total: {combo.total_calorie_min}–{combo.total_calorie_max} cal
            {totalPrice ? ` · ${totalPrice}` : ""}
          </p>
        </div>
      </Card>
    </section>
  );
}

function ByCourseSection({
  byCourse,
}: {
  byCourse: RecommendResponse["by_course"];
}) {
  const groups = (byCourse ?? []).filter((group) => group.items.length > 0);
  if (!groups.length) return null;

  return (
    <section className="grid gap-5">
      <SectionTitle>Top picks by course</SectionTitle>
      {groups.map((group) => (
        <div key={group.meal_course} className="grid gap-3">
          <h3 className="apple-heading text-base text-foreground">
            {courseLabel(group.meal_course)}
          </h3>
          {group.items.map((item) => (
            <RankedItemCard key={item.menu_item_id} item={item} />
          ))}
        </div>
      ))}
    </section>
  );
}

function ResultsContent() {
  const params = useSearchParams();
  const restaurantId = params.get("restaurantId") ?? "";
  const [result, setResult] = useState<RecommendResponse | null>(null);

  useEffect(() => {
    const raw = sessionStorage.getItem("menulens_results");
    if (raw) setResult(JSON.parse(raw) as RecommendResponse);
  }, []);

  if (!result) {
    return <p className="text-muted">No recommendations yet.</p>;
  }

  const hasSuggestions =
    (result.combo?.items.length ?? 0) > 0 ||
    (result.by_course ?? []).some((group) => group.items.length > 0);

  return (
    <div className="grid gap-8">
      <Card>
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-light">
          Summary
        </p>
        <p className="mt-3 text-[15px] leading-relaxed text-foreground">{result.explanation}</p>
      </Card>

      {hasSuggestions ? (
        <>
          <ComboSection combo={result.combo} />
          <ByCourseSection byCourse={result.by_course} />
        </>
      ) : null}

      <div className="flex items-center justify-between gap-3">
        <Button href={`/recommend?restaurantId=${restaurantId}`} variant="ghost">
          Try another goal
        </Button>
        {restaurantId ? <MenuOverflow restaurantId={restaurantId} /> : null}
      </div>
    </div>
  );
}

export default function ResultsPage() {
  return (
    <RequireAuth>
      <PageShell title="Your picks">
        <Suspense fallback={<p className="text-muted">Loading...</p>}>
          <ResultsContent />
        </Suspense>
      </PageShell>
    </RequireAuth>
  );
}
