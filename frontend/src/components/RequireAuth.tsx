"use client";

import { Suspense, useEffect } from "react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/components/AuthProvider";

function RequireAuthContent({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) {
      router.replace(`/login?redirect=${encodeURIComponent(window.location.pathname + window.location.search)}`);
    }
  }, [user, loading, router]);

  if (loading) {
    return <p className="mx-auto max-w-2xl px-5 py-14 text-muted">Checking sign-in...</p>;
  }

  if (!user) return null;

  return <>{children}</>;
}

export function RequireAuth({ children }: { children: React.ReactNode }) {
  return (
    <Suspense fallback={<p className="mx-auto max-w-2xl px-5 py-14 text-muted">Checking sign-in...</p>}>
      <RequireAuthContent>{children}</RequireAuthContent>
    </Suspense>
  );
}
