"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";

import { Button, Card, MutedText, PageShell } from "@/components/ui";
import { parseMenuPage } from "@/lib/api";
import {
  combineRawText,
  getMergeStats,
  mergeMenuItems,
  type ParsedMenuPage,
} from "@/lib/menu-merge";

const MAX_PAGES = 4;

type BatchProgress = {
  current: number;
  total: number;
  phase: "waiting" | "processing";
  fileName?: string;
};

function UploadProgressCard({ progress }: { progress: BatchProgress }) {
  const pct =
    progress.phase === "processing"
      ? Math.round((progress.current / progress.total) * 100)
      : Math.round(((progress.current - 1) / progress.total) * 100);

  const label =
    progress.phase === "waiting"
      ? `Please wait before image ${progress.current} of ${progress.total}...`
      : `Processing image ${progress.current} of ${progress.total}...`;

  return (
    <Card className="!p-4">
      <div className="flex items-center justify-between gap-3 text-sm">
        <p className="font-medium text-foreground">{label}</p>
        <span className="shrink-0 tabular-nums text-muted">
          {progress.current}/{progress.total}
        </span>
      </div>
      {progress.fileName ? (
        <p className="mt-1 truncate text-xs text-muted">{progress.fileName}</p>
      ) : null}
      <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-white/10">
        <div
          className="h-full rounded-full bg-accent transition-all duration-500 ease-out"
          style={{ width: `${Math.max(pct, progress.phase === "processing" ? 8 : 4)}%` }}
        />
      </div>
    </Card>
  );
}

function UploadContent() {
  const router = useRouter();
  const params = useSearchParams();
  const restaurantId = params.get("restaurantId") ?? "";
  const [pages, setPages] = useState<ParsedMenuPage[]>([]);
  const [loading, setLoading] = useState(false);
  const [batchProgress, setBatchProgress] = useState<BatchProgress | null>(null);
  const [error, setError] = useState("");

  const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
  const PAGE_DELAY_MS = 4000;

  async function handleAddFiles(fileList: FileList | null) {
    const files = Array.from(fileList ?? []);
    if (!files.length || !restaurantId) return;

    const remaining = MAX_PAGES - pages.length;
    if (remaining <= 0) {
      setError(`You can upload up to ${MAX_PAGES} menu pages.`);
      return;
    }

    const filesToProcess = files.slice(0, remaining);
    const skipped = files.length - filesToProcess.length;
    const batchTotal = filesToProcess.length;

    setLoading(true);
    setError(
      skipped > 0
        ? `Only ${remaining} more page${remaining === 1 ? "" : "s"} allowed (max ${MAX_PAGES}). Extra files were skipped.`
        : ""
    );
    setBatchProgress(null);

    const failures: string[] = [];
    let parsedInBatch = 0;

    try {
      for (let i = 0; i < filesToProcess.length; i++) {
        const file = filesToProcess[i];
        const imageNumber = i + 1;

        if (i > 0 || pages.length > 0) {
          setBatchProgress({
            current: imageNumber,
            total: batchTotal,
            phase: "waiting",
            fileName: file.name,
          });
          await sleep(PAGE_DELAY_MS);
        }

        setBatchProgress({
          current: imageNumber,
          total: batchTotal,
          phase: "processing",
          fileName: file.name,
        });

        try {
          const pageIndex = pages.length + parsedInBatch + 1;
          const res = await parseMenuPage(restaurantId, file, pageIndex);
          const page: ParsedMenuPage = {
            pageIndex: res.page_index,
            fileName: file.name,
            imageHash: res.image_hash,
            rawText: res.raw_text,
            items: res.items.map(({ name, description, price, category }) => ({
              name,
              description,
              price,
              category,
            })),
          };
          parsedInBatch += 1;
          setPages((prev) => [...prev, page]);
        } catch (err) {
          const msg = err instanceof Error ? err.message : "Parse failed";
          failures.push(
            `${file.name}: ${
              msg.includes("quota") || msg.includes("429")
                ? `${msg} Try again in a minute.`
                : msg
            }`
          );
        }
      }

      if (failures.length) {
        setError((prev) =>
          [prev, failures.join("\n")].filter(Boolean).join("\n")
        );
      }
    } finally {
      setLoading(false);
      setBatchProgress(null);
    }
  }

  function handleContinue() {
    if (!pages.length) return;
    const merged = mergeMenuItems(pages);
    sessionStorage.setItem(
      "menulens_menu_draft",
      JSON.stringify({
        restaurant_id: restaurantId,
        image_hash: pages[0]?.imageHash,
        image_hashes: pages.map((p) => p.imageHash),
        raw_text: combineRawText(pages),
        items: merged,
        page_count: pages.length,
      })
    );
    router.push(`/menus/confirm?restaurantId=${restaurantId}`);
  }

  const mergeStats = getMergeStats(pages);
  const totalItems = mergeStats.unique;
  const atMaxPages = pages.length >= MAX_PAGES;
  const canAddMore = !loading && !atMaxPages;

  if (!restaurantId) {
    return <p className="text-danger">Missing restaurant ID.</p>;
  }

  return (
    <div className="grid gap-4">
      <MutedText>
        Upload up to {MAX_PAGES} menu photos at a time ({pages.length} of {MAX_PAGES}{" "}
        added).
      </MutedText>

      <Card>
        <label
          className={`flex min-h-44 flex-col items-center justify-center gap-3 rounded-[var(--radius-md)] border-2 border-dashed p-8 text-center transition-all ${
            canAddMore
              ? "cursor-pointer border-border bg-surface-solid/40 hover:border-accent/50 hover:bg-surface-solid/70"
              : "cursor-not-allowed border-border/60 bg-surface-solid/20 opacity-60"
          }`}
        >
          <span className="text-sm font-medium text-foreground">
            {atMaxPages ? "Maximum pages reached" : "Add menu page(s)"}
          </span>
          {!atMaxPages ? (
            <span className="text-xs text-muted">
              Select one or more images — {MAX_PAGES - pages.length} slot
              {MAX_PAGES - pages.length === 1 ? "" : "s"} left
            </span>
          ) : null}
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            capture="environment"
            multiple
            disabled={!canAddMore}
            className="hidden"
            onChange={(e) => {
              const input = e.target;
              void (async () => {
                await handleAddFiles(input.files);
                input.value = "";
              })();
            }}
          />
        </label>
      </Card>

      {loading && batchProgress ? <UploadProgressCard progress={batchProgress} /> : null}

      {pages.length > 0 ? (
        <Card>
          <p className="font-medium text-foreground">
            {pages.length} page{pages.length > 1 ? "s" : ""} · {totalItems} unique items
          </p>
          {mergeStats.duplicatesRemoved > 0 ? (
            <p className="mt-1 text-xs text-muted">
              {mergeStats.extracted} items read across pages; {mergeStats.duplicatesRemoved}{" "}
              duplicate{mergeStats.duplicatesRemoved === 1 ? "" : "s"} merged (same dish name
              on more than one page).
            </p>
          ) : null}
          <ul className="mt-2 space-y-1 text-xs text-muted">
            {pages.map((page) => (
              <li key={`${page.pageIndex}-${page.imageHash}`}>
                Page {page.pageIndex}: {page.fileName} — {page.items.length} items read
              </li>
            ))}
          </ul>
        </Card>
      ) : null}

      {error ? <p className="whitespace-pre-line text-sm text-danger">{error}</p> : null}

      <Button
        variant="secondary"
        onClick={handleContinue}
        disabled={!pages.length || loading}
      >
        Continue ({totalItems} items)
      </Button>
    </div>
  );
}

export default function MenuUploadPage() {
  return (
    <PageShell title="Upload menu">
      <Suspense fallback={<p className="text-muted">Loading...</p>}>
        <UploadContent />
      </Suspense>
    </PageShell>
  );
}
