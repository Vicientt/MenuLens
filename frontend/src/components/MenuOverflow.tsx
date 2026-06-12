"use client";

import { useEffect, useRef, useState } from "react";

import { ClassifiedMenuSections } from "@/components/ClassifiedMenuSections";
import { Button } from "@/components/ui";
import { getActiveMenu } from "@/lib/api";
import type { ActiveMenu } from "@/lib/types";

export function MenuOverflow({ restaurantId }: { restaurantId: string }) {
  const [menuOpen, setMenuOpen] = useState(false);
  const [menuOpenPending, setMenuOpenPending] = useState(false);
  const [menu, setMenu] = useState<ActiveMenu | null>(null);
  const [error, setError] = useState("");
  const rootRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!menuOpen) return;

    function onPointerDown(event: MouseEvent) {
      if (!rootRef.current?.contains(event.target as Node)) {
        setMenuOpen(false);
      }
    }

    document.addEventListener("mousedown", onPointerDown);
    return () => document.removeEventListener("mousedown", onPointerDown);
  }, [menuOpen]);

  async function openFullMenu() {
    setMenuOpen(false);
    setMenuOpenPending(true);
    setError("");
    try {
      const data = await getActiveMenu(restaurantId);
      setMenu(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load menu");
    } finally {
      setMenuOpenPending(false);
    }
  }

  return (
    <>
      <div className="relative" ref={rootRef}>
        <button
          type="button"
          aria-label="Menu options"
          aria-expanded={menuOpen}
          aria-haspopup="menu"
          onClick={() => setMenuOpen((open) => !open)}
          className="inline-flex h-11 w-11 items-center justify-center rounded-full border border-border bg-surface-solid text-xl leading-none text-muted backdrop-blur-sm transition-all hover:border-border-strong hover:text-foreground active:scale-95"
        >
          ⋮
        </button>
        {menuOpen ? (
          <div
            role="menu"
            className="glass-panel-solid absolute bottom-full right-0 z-20 mb-2 min-w-44 overflow-hidden rounded-[var(--radius-sm)] py-1"
          >
            <button
              type="button"
              role="menuitem"
              className="block w-full px-4 py-2.5 text-left text-[15px] text-foreground transition-colors hover:bg-white/6"
              onClick={openFullMenu}
            >
              Full menu
            </button>
          </div>
        ) : null}
      </div>

      {menuOpenPending ? (
        <div className="fixed inset-0 z-40 flex items-end justify-center bg-black/60 p-4 backdrop-blur-md sm:items-center">
          <div className="glass-panel-solid rounded-[var(--radius-lg)] px-8 py-10">
            <p className="text-sm text-muted">Loading menu...</p>
          </div>
        </div>
      ) : null}

      {menu ? (
        <div
          className="fixed inset-0 z-40 flex items-end justify-center bg-black/60 p-4 backdrop-blur-md sm:items-center"
          onClick={() => setMenu(null)}
        >
          <div
            className="glass-panel-solid flex max-h-[85vh] w-full max-w-2xl flex-col overflow-hidden rounded-[var(--radius-lg)]"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="border-b border-border px-6 py-5">
              <h2 className="apple-heading text-xl text-foreground">Full menu</h2>
              <p className="mt-1 text-sm text-muted">{menu.restaurant_name}</p>
            </div>
            <div className="overflow-y-auto px-6 py-5">
              <ClassifiedMenuSections items={menu.items} />
            </div>
            <div className="border-t border-border px-6 py-4">
              <Button variant="ghost" onClick={() => setMenu(null)}>
                Close
              </Button>
            </div>
          </div>
        </div>
      ) : null}

      {error ? (
        <div className="fixed inset-0 z-40 flex items-end justify-center bg-black/60 p-4 backdrop-blur-md sm:items-center">
          <div className="glass-panel-solid w-full max-w-md rounded-[var(--radius-lg)] p-6">
            <p className="text-sm text-danger">{error}</p>
            <div className="mt-5">
              <Button variant="ghost" onClick={() => setError("")}>
                Close
              </Button>
            </div>
          </div>
        </div>
      ) : null}
    </>
  );
}
