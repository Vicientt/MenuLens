"use client";

import { useEffect } from "react";

export function ProcessingOverlay({
  open,
  title,
  message,
  warning = "Please do not reload or leave this page.",
}: {
  open: boolean;
  title: string;
  message: string;
  warning?: string;
}) {
  useEffect(() => {
    if (!open) return;

    function onBeforeUnload(event: BeforeUnloadEvent) {
      event.preventDefault();
      event.returnValue = "";
    }

    window.addEventListener("beforeunload", onBeforeUnload);
    return () => window.removeEventListener("beforeunload", onBeforeUnload);
  }, [open]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 p-6 backdrop-blur-md"
      role="alertdialog"
      aria-modal="true"
      aria-busy="true"
      aria-labelledby="processing-overlay-title"
      aria-describedby="processing-overlay-message processing-overlay-warning"
    >
      <div className="glass-panel-solid flex max-w-sm flex-col items-center rounded-[var(--radius-lg)] px-8 py-10 text-center">
        <div
          className="h-12 w-12 animate-spin rounded-full border-[3px] border-white/15 border-t-accent"
          aria-hidden="true"
        />
        <h2
          id="processing-overlay-title"
          className="apple-heading mt-6 text-lg text-foreground"
        >
          {title}
        </h2>
        <p id="processing-overlay-message" className="mt-2 text-sm leading-relaxed text-muted">
          {message}
        </p>
        <p
          id="processing-overlay-warning"
          className="mt-4 text-xs leading-relaxed text-muted-light"
        >
          {warning}
        </p>
      </div>
    </div>
  );
}
