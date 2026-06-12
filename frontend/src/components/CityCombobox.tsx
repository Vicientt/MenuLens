"use client";

import { useEffect, useRef, useState } from "react";

import { listCities } from "@/lib/api";
import type { UsCity } from "@/lib/types";

const inputClass =
  "min-h-12 w-full rounded-[var(--radius-sm)] border border-border bg-surface-solid px-4 text-[15px] text-foreground outline-none transition-all placeholder:text-muted-light focus:border-accent/50 focus:ring-4 focus:ring-accent/15 disabled:bg-white/[0.03] disabled:text-muted-light";

export function CityCombobox({
  stateCode,
  value,
  onChange,
  disabled,
}: {
  stateCode: string;
  value: string;
  onChange: (city: string) => void;
  disabled?: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState(value);
  const [options, setOptions] = useState<UsCity[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedCity, setSelectedCity] = useState("");
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setQuery(value);
    setSelectedCity(value);
  }, [value]);

  useEffect(() => {
    setQuery("");
    setSelectedCity("");
    setOptions([]);
  }, [stateCode]);

  useEffect(() => {
    function handleClickOutside(e: MouseEvent) {
      if (!containerRef.current?.contains(e.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  useEffect(() => {
    if (disabled || stateCode.length !== 2) {
      setOptions([]);
      return;
    }
    if (!open && !query.trim()) return;

    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await listCities({
          state: stateCode,
          q: query.trim(),
        });
        setOptions(res.results);
      } catch {
        setOptions([]);
      } finally {
        setLoading(false);
      }
    }, 200);

    return () => clearTimeout(timer);
  }, [stateCode, query, open, disabled]);

  function selectCity(city: UsCity) {
    setSelectedCity(city.name);
    onChange(city.name);
    setQuery(city.name);
    setOpen(false);
  }

  const hasMatch = selectedCity.length > 0 && query === selectedCity;

  return (
    <div ref={containerRef} className="relative flex flex-col gap-2">
      <label className="text-sm font-medium text-foreground">City</label>
      <input
        className={inputClass}
        placeholder={disabled ? "Select a state first" : "Search city"}
        value={query}
        disabled={disabled}
        onChange={(e) => {
          setQuery(e.target.value);
          setSelectedCity("");
          onChange(e.target.value);
          setOpen(true);
        }}
        onFocus={() => {
          if (!disabled) setOpen(true);
        }}
        autoComplete="off"
      />
      {open && !disabled && (options.length > 0 || loading) ? (
        <ul className="glass-panel-solid absolute top-full z-10 mt-2 max-h-52 w-full overflow-auto rounded-[var(--radius-sm)] py-1">
          {loading ? (
            <li className="px-4 py-2.5 text-sm text-muted">Loading cities...</li>
          ) : (
            options.map((c) => (
              <li key={c.geoid}>
                <button
                  type="button"
                  className="w-full px-4 py-2.5 text-left text-[15px] text-foreground transition-colors hover:bg-white/6"
                  onClick={() => selectCity(c)}
                >
                  {c.name}
                </button>
              </li>
            ))
          )}
        </ul>
      ) : null}
      {query && !hasMatch && !open && !loading && !disabled ? (
        <p className="text-xs text-warning">Choose a city from the list.</p>
      ) : null}
    </div>
  );
}
