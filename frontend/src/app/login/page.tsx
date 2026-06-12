"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { FormEvent, Suspense, useEffect, useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import { Button, Card, Input, PageShell } from "@/components/ui";
import { mapSupabaseAuthError } from "@/lib/auth-validation";
import { supabase } from "@/lib/supabase/client";

function LoginContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const redirect = searchParams.get("redirect") ?? "/about";
  const { user, loading } = useAuth();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!loading && user) {
      router.replace(redirect);
    }
  }, [user, loading, router, redirect]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError("");

    if (!email.trim() || !password.trim()) {
      setError("Enter your email and password.");
      setBusy(false);
      return;
    }

    try {
      const { error: signInError } = await supabase.auth.signInWithPassword({
        email: email.trim(),
        password,
      });
      if (signInError) throw signInError;
      router.replace(redirect);
    } catch (err) {
      const raw = err instanceof Error ? err.message : "Authentication failed";
      if (raw.toLowerCase().includes("invalid login credentials")) {
        setError("Invalid email or password.");
      } else {
        setError(mapSupabaseAuthError(raw));
      }
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return <p className="text-center text-muted">Loading...</p>;
  }

  const signUpHref = `/signup?redirect=${encodeURIComponent(redirect)}`;

  return (
    <Card className="w-full">
      <form className="grid gap-4" onSubmit={handleSubmit}>
      <Input
        label="Email"
        type="email"
        autoComplete="email"
        required
        value={email}
        onChange={(e) => setEmail(e.target.value)}
      />

      <Input
        label="Password"
        type="password"
        placeholder="••••••••"
        autoComplete="current-password"
        required
        value={password}
        onChange={(e) => setPassword(e.target.value)}
      />

      {error ? (
        <p className="rounded-[var(--radius-sm)] border border-danger/20 bg-danger/5 px-4 py-3 text-sm text-danger">
          {error}
        </p>
      ) : null}

      <Button type="submit" disabled={busy}>
        {busy ? "Signing in..." : "Log in"}
      </Button>

      <div className="flex items-center gap-3 text-sm text-muted-light">
        <div className="h-px flex-1 bg-border" />
        <span>or</span>
        <div className="h-px flex-1 bg-border" />
      </div>

      <Button href={signUpHref} variant="ghost">
        Create an account
      </Button>
      </form>
    </Card>
  );
}

export default function LoginPage() {
  return (
    <PageShell title="Log in" centered>
      <Suspense fallback={<p className="text-center text-muted">Loading...</p>}>
        <LoginContent />
      </Suspense>
    </PageShell>
  );
}
