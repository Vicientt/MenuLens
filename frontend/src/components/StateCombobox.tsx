"use client";

import { useEffect, useRef, useState } from "react";

import { listStates } from "@/lib/api";
import type { UsState } from "@/lib/types";

const inputClass =
  "min-h-12 w-full rounded-[var(--radius-sm)] border border-border bg-surface-solid px-4 text-[15px] text-foreground outline-none transition-all placeholder:text-muted-light focus:border-accent/50 focus:ring-4 focus:ring-accent/15";

export function StateCombobox({
  value,
  code,
  onChange,
}: {
  value: string;
  code: string;
  onChange: (code: string, display: string) => void;
}) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState(value);
  const [options, setOptions] = useState<UsState[]>([]);
  const [loading, setLoading] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setQuery(value);
  }, [value]);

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
    if (!open && !query.trim()) return;

    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await listStates({ q: query.trim() });
        setOptions(res.results);
      } catch {
        setOptions([]);
      } finally {
        setLoading(false);
      }
    }, 200);

    return () => clearTimeout(timer);
  }, [query, open]);

  function selectState(state: UsState) {
    onChange(state.code, `${state.name} (${state.code})`);
    setQuery(`${state.name} (${state.code})`);
    setOpen(false);
  }

  const hasMatch = code.length === 2;

  return (
    <div ref={containerRef} className="relative flex flex-col gap-2">
      <label className="text-sm font-medium text-foreground">State</label>
      <input
        className={inputClass}
        placeholder="Search state"
        value={query}
        onChange={(e) => {
          setQuery(e.target.value);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        autoComplete="off"
      />
      {open && (options.length > 0 || loading) ? (
        <ul className="glass-panel-solid absolute top-full z-10 mt-2 max-h-52 w-full overflow-auto rounded-[var(--radius-sm)] py-1">
          {loading ? (
            <li className="px-4 py-2.5 text-sm text-muted">Loading states...</li>
          ) : (
            options.map((s) => (
              <li key={s.code}>
                <button
                  type="button"
                  className="w-full px-4 py-2.5 text-left text-[15px] text-foreground transition-colors hover:bg-white/6"
                  onClick={() => selectState(s)}
                >
                  {s.name} ({s.code})
                </button>
              </li>
            ))
          )}
        </ul>
      ) : null}
      {query && !hasMatch && !open && !loading ? (
        <p className="text-xs text-warning">Choose a state from the list.</p>
      ) : null}
    </div>
  );
}
