"use client";

import { useEffect, useMemo, useState } from "react";

import { Card } from "@/components/ui";
import { formatDishName, formatPrice, groupByMealCourse } from "@/lib/classified-menu";
import type { MenuItem } from "@/lib/types";

const searchInputClass =
  "min-h-11 w-full rounded-[var(--radius-sm)] border border-border bg-surface-solid px-4 text-[15px] text-foreground outline-none transition-all placeholder:text-muted-light focus:border-accent/50 focus:ring-4 focus:ring-accent/15";

function MenuItemCard({ item }: { item: MenuItem }) {
  const price = formatPrice(item.price);
  const calories =
    item.calorie_min != null && item.calorie_max != null
      ? `${item.calorie_min}–${item.calorie_max} cal`
      : null;
  const displayName = formatDishName(item.name);

  return (
    <Card tone="neutral" className="!p-3">
      <p className="text-sm font-medium leading-snug text-foreground line-clamp-2">
        {displayName}
      </p>
      {item.category ? (
        <p className="mt-1 text-[11px] leading-tight text-muted line-clamp-1">
          {formatDishName(item.category)}
        </p>
      ) : null}
      <div className="mt-2 flex flex-wrap items-center justify-between gap-x-2 gap-y-0.5 text-xs tabular-nums">
        {price ? (
          <span className="font-medium text-foreground">{price}</span>
        ) : (
          <span />
        )}
        {calories ? <span className="text-muted">{calories}</span> : null}
      </div>
    </Card>
  );
}

function filterItemsByQuery(items: MenuItem[], query: string): MenuItem[] {
  const q = query.trim().toLowerCase();
  if (!q) return items;
  return items.filter((item) => {
    const name = item.name.toLowerCase();
    const category = item.category?.toLowerCase() ?? "";
    return name.includes(q) || category.includes(q);
  });
}

export function ClassifiedMenuSections({
  items,
  className = "",
}: {
  items: MenuItem[];
  className?: string;
}) {
  const sections = groupByMealCourse(items);
  const [activeCourse, setActiveCourse] = useState(
    sections[0]?.meal_course ?? "main"
  );
  const [searchQuery, setSearchQuery] = useState("");

  useEffect(() => {
    setSearchQuery("");
  }, [activeCourse]);

  if (!sections.length) {
    return <p className="text-sm text-muted">No menu items yet.</p>;
  }

  const activeSection =
    sections.find((section) => section.meal_course === activeCourse) ?? sections[0];

  const filteredItems = useMemo(
    () => filterItemsByQuery(activeSection.items, searchQuery),
    [activeSection.items, searchQuery]
  );

  return (
    <div className={`grid gap-6 ${className}`}>
      <div
        role="tablist"
        aria-label="Menu courses"
        className="flex gap-2 overflow-x-auto pb-1 pt-1 [-ms-overflow-style:none] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
      >
        {sections.map((section) => {
          const isActive = section.meal_course === activeSection.meal_course;
          return (
            <button
              key={section.meal_course}
              type="button"
              role="tab"
              aria-selected={isActive}
              onClick={() => setActiveCourse(section.meal_course)}
              className={`shrink-0 rounded-full px-4 py-2 text-sm font-medium transition-all duration-200 ${
                isActive
                  ? "bg-pill-active-bg text-pill-active-fg shadow-[0_2px_12px_rgba(0,0,0,0.25)]"
                  : "border border-border bg-surface-solid/60 text-muted hover:border-border-strong hover:text-foreground"
              }`}
            >
              {section.label}
              <span
                className={`ml-1.5 tabular-nums ${isActive ? "text-pill-active-fg/60" : "text-muted-light"}`}
              >
                {section.items.length}
              </span>
            </button>
          );
        })}
      </div>

      <div role="tabpanel" className="grid gap-4">
        <label className="sr-only" htmlFor="menu-dish-search">
          Search dishes in {activeSection.label}
        </label>
        <input
          id="menu-dish-search"
          type="search"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder={`Search ${activeSection.label.toLowerCase()}...`}
          className={searchInputClass}
          autoComplete="off"
        />

        {filteredItems.length === 0 ? (
          <p className="text-sm text-muted">
            {searchQuery.trim()
              ? `No dishes match "${searchQuery.trim()}".`
              : "No dishes in this section."}
          </p>
        ) : (
          <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 sm:gap-3 lg:grid-cols-4">
            {filteredItems.map((item) => (
              <MenuItemCard key={item.id ?? item.name} item={item} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
