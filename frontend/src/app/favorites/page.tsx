"use client";

import { useEffect, useState } from "react";

import { RequireAuth } from "@/components/RequireAuth";
import { Button, Card, PageShell } from "@/components/ui";
import { listSavedRestaurants } from "@/lib/api";
import type { SavedRestaurant } from "@/lib/types";

function FavoritesContent() {
  const [saved, setSaved] = useState<SavedRestaurant[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const data = await listSavedRestaurants();
        setSaved(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Could not load favorites");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  return (
    <PageShell title="Favorites">
      {loading ? <p className="text-muted">Loading...</p> : null}
      {error ? <p className="text-sm text-danger">{error}</p> : null}

      {!loading && saved.length === 0 ? (
        <Card>
          <p className="text-sm text-muted">No favorites yet.</p>
          <div className="mt-4 flex flex-wrap gap-2">
            <Button href="/search">Search restaurants</Button>
          </div>
        </Card>
      ) : null}

      <div className="grid gap-3">
        {saved.map((r) => (
          <Card key={r.restaurant_id}>
            <p className="font-medium text-foreground">{r.label || r.name}</p>
            <p className="text-sm text-muted">
              {r.city}, {r.state}
            </p>
            <p className="mt-1 text-xs text-muted-light">
              {r.has_active_menu ? "Menu on file" : "Menu not uploaded yet"}
            </p>
            <div className="mt-3 flex flex-wrap gap-2">
              {r.has_active_menu ? (
                <>
                  <Button href={`/restaurants/${r.restaurant_id}/menu`}>
                    View menu
                  </Button>
                  <Button
                    href={`/recommend?restaurantId=${r.restaurant_id}`}
                    variant="ghost"
                  >
                    Get recommendation
                  </Button>
                </>
              ) : (
                <Button href={`/menus/upload?restaurantId=${r.restaurant_id}`}>
                  Upload menu
                </Button>
              )}
            </div>
          </Card>
        ))}
      </div>
    </PageShell>
  );
}

export default function FavoritesPage() {
  return (
    <RequireAuth>
      <FavoritesContent />
    </RequireAuth>
  );
}
