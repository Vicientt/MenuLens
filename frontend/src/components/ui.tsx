import Link from "next/link";
import { ReactNode } from "react";

export function PageShell({
  title,
  subtitle,
  children,
  wide,
  centered,
}: {
  title: string;
  subtitle?: string;
  children: ReactNode;
  wide?: boolean;
  centered?: boolean;
}) {
  return (
    <main
      className={`mx-auto flex w-full flex-1 flex-col px-5 sm:px-6 ${
        centered
          ? "min-h-[calc(100dvh-3.5rem)] items-center justify-center py-10"
          : "gap-8 py-10 sm:py-14"
      } ${wide ? "max-w-6xl" : centered ? "max-w-md" : "max-w-2xl"}`}
    >
      <div className={centered ? "w-full text-center" : ""}>
        <h1 className="apple-display text-3xl text-foreground sm:text-4xl">{title}</h1>
        {subtitle ? (
          <p
            className={`mt-3 text-base leading-relaxed text-muted sm:text-lg ${
              centered ? "mx-auto max-w-sm" : "max-w-xl"
            }`}
          >
            {subtitle}
          </p>
        ) : null}
      </div>
      <div className={centered ? "mt-8 w-full" : ""}>{children}</div>
    </main>
  );
}

export function Button({
  children,
  href,
  onClick,
  variant = "primary",
  type = "button",
  disabled,
  className = "",
}: {
  children: ReactNode;
  href?: string;
  onClick?: () => void;
  variant?: "primary" | "secondary" | "ghost";
  type?: "button" | "submit";
  disabled?: boolean;
  className?: string;
}) {
  const base =
    "inline-flex min-h-11 items-center justify-center rounded-full px-6 py-2.5 text-sm font-medium transition-all duration-200 active:scale-[0.98]";
  const styles = {
    primary:
      "bg-accent text-white shadow-[0_4px_14px_rgba(10,132,255,0.35)] hover:bg-accent-hover hover:shadow-[0_6px_20px_rgba(10,132,255,0.4)]",
    secondary:
      "bg-[var(--btn-secondary-bg)] text-[var(--btn-secondary-fg)] shadow-[0_4px_14px_rgba(0,0,0,0.3)] hover:bg-[var(--btn-secondary-hover)]",
    ghost:
      "border border-border bg-surface-solid/60 text-accent backdrop-blur-sm hover:bg-surface-solid hover:border-border-strong",
  }[variant];
  const combined = `${base} ${styles} ${disabled ? "pointer-events-none opacity-40" : ""} ${className}`;

  if (href) {
    return (
      <Link href={href} className={combined}>
        {children}
      </Link>
    );
  }
  return (
    <button type={type} onClick={onClick} className={combined} disabled={disabled}>
      {children}
    </button>
  );
}

export function Card({
  children,
  tone = "neutral",
  className = "",
}: {
  children: ReactNode;
  tone?: "best" | "okay" | "avoid" | "neutral";
  className?: string;
}) {
  const accent = {
    best: "border-l-[3px] border-l-success",
    okay: "border-l-[3px] border-l-warning",
    avoid: "border-l-[3px] border-l-danger",
    neutral: "",
  }[tone];

  return (
    <div
      className={`glass-panel rounded-[var(--radius-md)] p-5 transition-shadow duration-300 hover:shadow-[var(--shadow-soft)] ${accent} ${className}`}
    >
      {children}
    </div>
  );
}

const fieldClass =
  "min-h-12 w-full rounded-[var(--radius-sm)] border border-border bg-surface-solid px-4 text-[15px] text-foreground outline-none transition-all placeholder:text-muted-light focus:border-accent/50 focus:ring-4 focus:ring-accent/15";

export function Input({
  label,
  className = "",
  ...props
}: React.InputHTMLAttributes<HTMLInputElement> & { label: string; className?: string }) {
  return (
    <label className="flex flex-col gap-2 text-sm font-medium text-foreground">
      {label}
      <input className={`${fieldClass} ${className}`} {...props} />
    </label>
  );
}

export function Select({
  label,
  children,
  className = "",
  ...props
}: React.SelectHTMLAttributes<HTMLSelectElement> & {
  label: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <label className="flex flex-col gap-2 text-sm font-medium text-foreground">
      {label}
      <select className={`${fieldClass} ${className}`} {...props}>
        {children}
      </select>
    </label>
  );
}

export function SectionTitle({ children }: { children: ReactNode }) {
  return (
    <h2 className="apple-heading text-lg text-foreground sm:text-xl">{children}</h2>
  );
}

export function MutedText({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return <p className={`text-sm leading-relaxed text-muted ${className}`}>{children}</p>;
}
