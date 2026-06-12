/** Password: min 8 chars, at least one letter and one number (TigerCook rules). */
export const PASSWORD_REGEX = /^(?=.*[A-Za-z])(?=.*\d).{8,}$/;

export const PASSWORD_RULE_HINT =
  "Password must be at least 8 characters long and contain both letters and numbers";

export type SignUpValidationResult =
  | { ok: true }
  | { ok: false; message: string };

export function validateSignUp(input: {
  name: string;
  email: string;
  password: string;
  confirmPassword: string;
}): SignUpValidationResult {
  if (!input.name.trim()) {
    return { ok: false, message: "Please fill your name!" };
  }
  if (!input.email.trim()) {
    return { ok: false, message: "Please enter your email." };
  }
  if (input.password !== input.confirmPassword) {
    return {
      ok: false,
      message: "Password and confirm password are not the same!",
    };
  }
  if (!PASSWORD_REGEX.test(input.password)) {
    return { ok: false, message: PASSWORD_RULE_HINT };
  }
  return { ok: true };
}

export function validatePasswordChange(input: {
  oldPassword: string;
  newPassword: string;
}): SignUpValidationResult {
  if (!input.oldPassword || !input.newPassword) {
    return { ok: false, message: "Please fill in both fields." };
  }
  if (!PASSWORD_REGEX.test(input.newPassword)) {
    return {
      ok: false,
      message:
        "New password must be at least 8 characters and include letters and numbers.",
    };
  }
  return { ok: true };
}

export function mapSupabaseAuthError(message: string): string {
  const lower = message.toLowerCase();
  if (lower.includes("already registered") || lower.includes("already been registered")) {
    return "This email is already registered.";
  }
  if (lower.includes("weak") || lower.includes("password")) {
    return PASSWORD_RULE_HINT;
  }
  if (lower.includes("invalid email")) {
    return "Invalid email address.";
  }
  return message || "Something went wrong. Please try again.";
}

export function getUserDisplayName(
  user: { email?: string; user_metadata?: Record<string, unknown> } | null
): string {
  if (!user) return "";
  const meta = user.user_metadata ?? {};
  const fullName =
    typeof meta.full_name === "string"
      ? meta.full_name.trim()
      : typeof meta.name === "string"
        ? meta.name.trim()
        : "";
  if (fullName) return fullName;
  if (user.email) return user.email.split("@")[0] ?? user.email;
  return "";
}
