"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { useAuth } from "@/components/AuthProvider";
import { RequireAuth } from "@/components/RequireAuth";
import { Button, Card, Input, PageShell, SectionTitle } from "@/components/ui";
import {
  getUserDisplayName,
  mapSupabaseAuthError,
  PASSWORD_RULE_HINT,
  validatePasswordChange,
} from "@/lib/auth-validation";
import { supabase } from "@/lib/supabase/client";

function ProfileContent() {
  const router = useRouter();
  const { user, signOut } = useAuth();

  const [name, setName] = useState("");
  const [editingName, setEditingName] = useState(false);
  const [editNameValue, setEditNameValue] = useState("");
  const [nameError, setNameError] = useState("");
  const [nameSuccess, setNameSuccess] = useState("");
  const [savingName, setSavingName] = useState(false);

  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [passwordError, setPasswordError] = useState("");
  const [passwordSuccess, setPasswordSuccess] = useState("");
  const [updatingPassword, setUpdatingPassword] = useState(false);

  useEffect(() => {
    if (!user) return;
    const label = getUserDisplayName(user);
    setName(label);
    setEditNameValue(label);
  }, [user]);

  async function handleSaveName() {
    const trimmed = editNameValue.trim();
    if (!trimmed) {
      setNameError("Name cannot be empty.");
      return;
    }

    setNameError("");
    setNameSuccess("");
    setSavingName(true);
    try {
      const { error } = await supabase.auth.updateUser({
        data: { full_name: trimmed, name: trimmed },
      });
      if (error) throw error;
      setName(trimmed);
      setEditingName(false);
      setNameSuccess("Name updated!");
    } catch (err) {
      setNameError(
        err instanceof Error ? err.message : "Could not update name."
      );
    } finally {
      setSavingName(false);
    }
  }

  async function handleUpdatePassword() {
    setPasswordError("");
    setPasswordSuccess("");

    const validation = validatePasswordChange({ oldPassword, newPassword });
    if (!validation.ok) {
      setPasswordError(validation.message);
      return;
    }

    const email = user?.email;
    if (!email) {
      setPasswordError("Not signed in.");
      return;
    }

    setUpdatingPassword(true);
    try {
      const { error: signInError } = await supabase.auth.signInWithPassword({
        email,
        password: oldPassword,
      });
      if (signInError) {
        setPasswordError("Current password is incorrect.");
        return;
      }

      const { error: updateError } = await supabase.auth.updateUser({
        password: newPassword,
      });
      if (updateError) throw updateError;

      setPasswordSuccess("Password updated successfully.");
      setOldPassword("");
      setNewPassword("");
    } catch (err) {
      const raw = err instanceof Error ? err.message : "Could not update password.";
      if (raw.toLowerCase().includes("reauthentication")) {
        setPasswordError(
          "Please sign out and sign in again, then try changing your password."
        );
      } else {
        setPasswordError(mapSupabaseAuthError(raw));
      }
    } finally {
      setUpdatingPassword(false);
    }
  }

  async function handleLogout() {
    await signOut();
    router.push("/login");
  }

  if (!user) return null;

  return (
    <div className="grid gap-6">
      <Card>
        <SectionTitle>Personal information</SectionTitle>

        <div className="mt-5 grid gap-4">
          <div className="grid gap-2">
            <span className="text-sm font-medium text-foreground">Full name</span>
            {editingName ? (
              <div className="flex flex-wrap gap-2">
                <input
                  value={editNameValue}
                  onChange={(e) => setEditNameValue(e.target.value)}
                  autoFocus
                  className="min-h-12 min-w-[200px] flex-1 rounded-[var(--radius-sm)] border border-border bg-surface-solid px-4 text-foreground outline-none focus:border-accent/50 focus:ring-4 focus:ring-accent/15"
                />
                <Button onClick={handleSaveName} disabled={savingName}>
                  {savingName ? "Saving..." : "Save"}
                </Button>
                <Button
                  variant="ghost"
                  onClick={() => {
                    setEditNameValue(name);
                    setEditingName(false);
                    setNameError("");
                  }}
                  disabled={savingName}
                >
                  Cancel
                </Button>
              </div>
            ) : (
              <div className="flex items-center gap-3">
                <span className="text-base font-medium text-foreground">{name}</span>
                <button
                  type="button"
                  onClick={() => {
                    setEditNameValue(name);
                    setNameError("");
                    setEditingName(true);
                  }}
                  className="text-sm font-medium text-accent hover:text-accent-hover"
                >
                  Edit
                </button>
              </div>
            )}
            {nameError ? (
              <p className="text-sm text-danger">{nameError}</p>
            ) : null}
            {nameSuccess ? (
              <p className="text-sm text-success">{nameSuccess}</p>
            ) : null}
          </div>

          <Input label="Email" type="email" value={user.email ?? ""} readOnly />
          <p className="-mt-2 text-xs text-muted-light">Email cannot be changed here.</p>
        </div>
      </Card>

      <Card>
        <SectionTitle>Change password</SectionTitle>
        <div className="mt-5 grid gap-4">
          <Input
            label="Current password"
            type="password"
            placeholder="Enter current password"
            autoComplete="current-password"
            value={oldPassword}
            onChange={(e) => {
              setOldPassword(e.target.value);
              setPasswordError("");
            }}
          />
          <Input
            label="New password"
            type="password"
            placeholder="At least 8 characters, letters and numbers"
            autoComplete="new-password"
            value={newPassword}
            onChange={(e) => {
              setNewPassword(e.target.value);
              setPasswordError("");
            }}
          />
          <p className="-mt-2 text-xs text-muted-light">{PASSWORD_RULE_HINT}</p>
          <Button onClick={handleUpdatePassword} disabled={updatingPassword}>
            {updatingPassword ? "Updating..." : "Update password"}
          </Button>
          {passwordError ? (
            <p className="text-sm text-danger">{passwordError}</p>
          ) : null}
          {passwordSuccess ? (
            <p className="text-sm text-success">{passwordSuccess}</p>
          ) : null}
        </div>
      </Card>

      <Card>
        <SectionTitle>Account</SectionTitle>
        <div className="mt-5 grid gap-3">
          <Button href="/favorites" variant="ghost">
            Favorites
          </Button>
          <Button variant="ghost" onClick={handleLogout}>
            Sign out
          </Button>
        </div>
      </Card>
    </div>
  );
}

export default function ProfilePage() {
  return (
    <RequireAuth>
      <PageShell title="Account">
        <ProfileContent />
      </PageShell>
    </RequireAuth>
  );
}
