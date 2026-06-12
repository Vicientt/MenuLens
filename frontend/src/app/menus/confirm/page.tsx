"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";

import { ProcessingOverlay } from "@/components/ProcessingOverlay";
import { Button, Card, Input, PageShell } from "@/components/ui";
import { confirmMenu } from "@/lib/api";
import type { MenuItem } from "@/lib/types";

interface MenuDraft {
  restaurant_id: string;
  image_hash?: string;
  raw_text?: string;
  items: MenuItem[];
}

function ConfirmContent() {
  const router = useRouter();
  const params = useSearchParams();
  const restaurantId = params.get("restaurantId") ?? "";
  const [items, setItems] = useState<MenuItem[]>([]);
  const [draft, setDraft] = useState<MenuDraft | null>(null);
  const [loading, setLoading] = useState(false);
  const [savingCount, setSavingCount] = useState(0);
  const [error, setError] = useState("");

  useEffect(() => {
    const raw = sessionStorage.getItem("menulens_menu_draft");
    if (raw) {
      const parsed = JSON.parse(raw) as MenuDraft;
      setDraft(parsed);
      setItems(parsed.items.length ? parsed.items : [{ name: "" }]);
    } else {
      setItems([{ name: "" }]);
    }
  }, []);

  function updateItem(index: number, field: keyof MenuItem, value: string) {
    setItems((prev) =>
      prev.map((item, i) =>
        i === index
          ? {
              ...item,
              [field]:
                field === "price"
                  ? value
                    ? Number(value)
                    : null
                  : value,
            }
          : item
      )
    );
  }

  async function handleConfirm() {
    const cleaned = items.filter((i) => i.name.trim());
    if (!cleaned.length) {
      setError("Add at least one menu item");
      return;
    }
    setSavingCount(cleaned.length);
    setLoading(true);
    setError("");
    try {
      await confirmMenu({
        restaurant_id: restaurantId || draft?.restaurant_id || "",
        items: cleaned,
        raw_text: draft?.raw_text,
        image_hash: draft?.image_hash,
      });
      sessionStorage.removeItem("menulens_menu_draft");
      const rid = restaurantId || draft?.restaurant_id || "";
      router.push(`/restaurants/${rid}/menu?review=1`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Confirm failed");
      setLoading(false);
      setSavingCount(0);
    }
  }

  const dishCount = savingCount || items.filter((i) => i.name.trim()).length;

  return (
    <>
      <ProcessingOverlay
        open={loading}
        title="Saving menu"
        message={`Processing ${dishCount} dish${dishCount === 1 ? "" : "es"} overall. This may take a minute.`}
      />

      <div className="grid gap-3">
        {items.map((item, index) => (
          <Card key={index}>
            <div className="grid gap-2">
              <Input
                label="Name"
                value={item.name}
                onChange={(e) => updateItem(index, "name", e.target.value)}
                disabled={loading}
              />
              <Input
                label="Price"
                type="number"
                value={item.price ?? ""}
                onChange={(e) => updateItem(index, "price", e.target.value)}
                disabled={loading}
              />
              <Input
                label="Category"
                value={item.category ?? ""}
                onChange={(e) => updateItem(index, "category", e.target.value)}
                disabled={loading}
              />
            </div>
          </Card>
        ))}
      </div>

      <Button
        variant="ghost"
        onClick={() => setItems((prev) => [...prev, { name: "" }])}
        disabled={loading}
      >
        + Add item
      </Button>

      {error ? <p className="text-sm text-danger">{error}</p> : null}

      <Button onClick={handleConfirm} disabled={loading}>
        Save menu
      </Button>
    </>
  );
}

export default function MenuConfirmPage() {
  return (
    <PageShell title="Review menu">
      <Suspense fallback={<p className="text-muted">Loading...</p>}>
        <ConfirmContent />
      </Suspense>
    </PageShell>
  );
}
