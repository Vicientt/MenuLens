"use client";

import { useParams, useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import { ClassifiedMenuSections } from "@/components/ClassifiedMenuSections";
import { ConfirmDialog } from "@/components/ConfirmDialog";
import { Button, PageShell } from "@/components/ui";
import {
  getActiveMenu,
  getRestaurantSavedStatus,
  saveRestaurant,
  unsaveRestaurant,
} from "@/lib/api";
import type { ActiveMenu } from "@/lib/types";

function RestaurantMenuContent() {
  const params = useParams();
  const router = useRouter();
  const searchParams = useSearchParams();
  const { user } = useAuth();
  const restaurantId = params.restaurantId as string;
  const fromUpload = searchParams.get("review") === "1";
  const [menu, setMenu] = useState<ActiveMenu | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const [savedLoading, setSavedLoading] = useState(false);
  const [toggling, setToggling] = useState(false);
  const [confirmAction, setConfirmAction] = useState<"save" | "unsave" | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const data = await getActiveMenu(restaurantId);
        setMenu(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load menu");
      } finally {
        setLoading(false);
      }
    }
    if (restaurantId) load();
  }, [restaurantId]);

  useEffect(() => {
    async function loadSavedStatus() {
      if (!user || !restaurantId) {
        setSaved(false);
        return;
      }
      setSavedLoading(true);
      try {
        const status = await getRestaurantSavedStatus(restaurantId);
        setSaved(status.saved);
      } catch {
        setSaved(false);
      } finally {
        setSavedLoading(false);
      }
    }
    loadSavedStatus();
  }, [user, restaurantId]);

  function handleToggleSaveClick() {
    if (!restaurantId) return;
    if (!user) {
      const returnTo = fromUpload
        ? `/restaurants/${restaurantId}/menu?review=1`
        : `/restaurants/${restaurantId}/menu`;
      router.push(`/login?redirect=${encodeURIComponent(returnTo)}`);
      return;
    }
    setConfirmAction(saved ? "unsave" : "save");
  }

  async function handleConfirmToggleSave() {
    if (!restaurantId || !confirmAction) return;

    setToggling(true);
    setError("");
    try {
      if (confirmAction === "unsave") {
        await unsaveRestaurant(restaurantId);
        setSaved(false);
      } else {
        await saveRestaurant({ restaurant_id: restaurantId });
        setSaved(true);
      }
      setConfirmAction(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update saved status");
    } finally {
      setToggling(false);
    }
  }

  const recommendHref = user
    ? `/recommend?restaurantId=${restaurantId}`
    : `/login?redirect=${encodeURIComponent(`/recommend?restaurantId=${restaurantId}`)}`;

  function saveButtonLabel(): string {
    if (!user) return "Log in to save";
    if (savedLoading || toggling) return saved ? "Removing..." : "Saving...";
    return saved ? "Saved · Remove" : "Add to favorites";
  }

  return (
    <>
      {loading ? <p className="text-muted">Loading menu...</p> : null}
      {error ? <p className="text-sm text-danger">{error}</p> : null}

      {!loading && error && !menu ? (
        <div className="grid gap-4">
          <p className="text-sm text-muted">This restaurant does not have a menu yet.</p>
          <Button href={`/menus/upload?restaurantId=${restaurantId}`}>Upload menu</Button>
        </div>
      ) : null}

      {menu ? (
        <div className="grid gap-5">
          <p className="text-sm text-muted">
            {menu.restaurant_name} · {menu.city}, {menu.state}
          </p>

          <div className="flex flex-wrap gap-3">
            <Button
              onClick={handleToggleSaveClick}
              disabled={Boolean(user) && (savedLoading || toggling)}
              variant={saved && user ? "secondary" : "primary"}
            >
              {saveButtonLabel()}
            </Button>
            <Button href={recommendHref}>Get recommendation</Button>
          </div>

          <ClassifiedMenuSections
            items={menu.items}
            className="mt-6 border-t border-border pt-8"
          />
        </div>
      ) : null}

      <ConfirmDialog
        open={confirmAction === "save"}
        title="Save to favorites?"
        message={`Add ${menu?.restaurant_name ?? "this restaurant"} to your favorites?`}
        confirmLabel="Save"
        busy={toggling}
        onConfirm={handleConfirmToggleSave}
        onCancel={() => setConfirmAction(null)}
      />

      <ConfirmDialog
        open={confirmAction === "unsave"}
        title="Remove from favorites?"
        message={`Remove ${menu?.restaurant_name ?? "this restaurant"} from your favorites?`}
        confirmLabel="Remove"
        tone="danger"
        busy={toggling}
        onConfirm={handleConfirmToggleSave}
        onCancel={() => setConfirmAction(null)}
      />
    </>
  );
}

export default function RestaurantMenuPage() {
  return (
    <PageShell title="Menu" wide>
      <Suspense fallback={<p>Loading...</p>}>
        <RestaurantMenuContent />
      </Suspense>
    </PageShell>
  );
}
