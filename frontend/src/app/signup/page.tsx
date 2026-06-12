"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { FormEvent, Suspense, useEffect, useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import { Button, Card, Input, PageShell } from "@/components/ui";
import {
  mapSupabaseAuthError,
  PASSWORD_RULE_HINT,
  validateSignUp,
} from "@/lib/auth-validation";
import { supabase } from "@/lib/supabase/client";

function SignUpContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const redirect = searchParams.get("redirect") ?? "/";
  const { user, loading } = useAuth();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!loading && user) {
      router.replace(redirect);
    }
  }, [user, loading, router, redirect]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setMessage("");

    const validation = validateSignUp({ name, email, password, confirmPassword });
    if (!validation.ok) {
      setError(validation.message);
      return;
    }

    setBusy(true);
    try {
      const trimmedName = name.trim();
      const trimmedEmail = email.trim();
      const { data, error: signUpError } = await supabase.auth.signUp({
        email: trimmedEmail,
        password,
        options: {
          data: {
            full_name: trimmedName,
            name: trimmedName,
          },
        },
      });
      if (signUpError) throw signUpError;

      if (data.session) {
        router.replace(redirect);
        return;
      }

      setMessage(
        "Account created. Check your email to confirm, then sign in."
      );
    } catch (err) {
      const raw = err instanceof Error ? err.message : "Registration failed";
      setError(mapSupabaseAuthError(raw));
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return <p className="text-center text-muted">Loading...</p>;
  }

  return (
    <Card className="w-full">
      <form className="grid gap-4" onSubmit={handleSubmit}>
      <Input
        label="Full name"
        type="text"
        placeholder="Jane Doe"
        autoComplete="name"
        required
        value={name}
        onChange={(e) => {
          setName(e.target.value);
          setError("");
        }}
      />

      <Input
        label="Email"
        type="email"
        autoComplete="email"
        required
        value={email}
        onChange={(e) => {
          setEmail(e.target.value);
          setError("");
        }}
      />

      <Input
        label="Password"
        type="password"
        placeholder="••••••••"
        autoComplete="new-password"
        required
        value={password}
        onChange={(e) => {
          setPassword(e.target.value);
          setError("");
        }}
      />

      <p className="-mt-2 text-xs text-muted-light">{PASSWORD_RULE_HINT}</p>

      <Input
        label="Confirm password"
        type="password"
        placeholder="••••••••"
        autoComplete="new-password"
        required
        value={confirmPassword}
        onChange={(e) => {
          setConfirmPassword(e.target.value);
          setError("");
        }}
      />

      {error ? (
        <p className="rounded-[var(--radius-sm)] border border-danger/20 bg-danger/5 px-4 py-3 text-sm text-danger">
          {error}
        </p>
      ) : null}
      {message ? (
        <p className="rounded-[var(--radius-sm)] border border-success/20 bg-success/5 px-4 py-3 text-sm text-success">
          {message}
        </p>
      ) : null}

      <Button type="submit" disabled={busy}>
        {busy ? "Creating account..." : "Create account"}
      </Button>

      <div className="flex items-center gap-3 text-sm text-muted-light">
        <div className="h-px flex-1 bg-border" />
        <span>or</span>
        <div className="h-px flex-1 bg-border" />
      </div>

      <Button href={`/login?redirect=${encodeURIComponent(redirect)}`} variant="ghost">
        Back to log in
      </Button>
      </form>
    </Card>
  );
}

export default function SignUpPage() {
  return (
    <PageShell title="Create account" centered>
      <Suspense fallback={<p className="text-center text-muted">Loading...</p>}>
        <SignUpContent />
      </Suspense>
    </PageShell>
  );
}
