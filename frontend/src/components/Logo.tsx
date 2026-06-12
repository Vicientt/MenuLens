import Link from "next/link";

export function LogoMark({ className = "h-8 w-8" }: { className?: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 40 40"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="ml-lens" x1="8" y1="6" x2="32" y2="34" gradientUnits="userSpaceOnUse">
          <stop stopColor="#0a84ff" />
          <stop offset="1" stopColor="#30d158" />
        </linearGradient>
      </defs>
      <circle cx="20" cy="20" r="18" fill="url(#ml-lens)" opacity="0.18" />
      <circle cx="20" cy="20" r="14" stroke="url(#ml-lens)" strokeWidth="2.5" />
      <circle cx="20" cy="20" r="5.5" fill="url(#ml-lens)" />
      <path
        d="M11 24c2.5-4 5-6 9-6s6.5 2 9 6"
        stroke="url(#ml-lens)"
        strokeWidth="2"
        strokeLinecap="round"
      />
      <path
        d="M13 17h14M16 13h8"
        stroke="url(#ml-lens)"
        strokeWidth="1.75"
        strokeLinecap="round"
        opacity="0.85"
      />
    </svg>
  );
}

export function Logo({
  href = "/about",
  showWordmark = true,
  size = "md",
}: {
  href?: string;
  showWordmark?: boolean;
  size?: "sm" | "md" | "lg";
}) {
  const markSize = size === "sm" ? "h-7 w-7" : size === "lg" ? "h-10 w-10" : "h-8 w-8";
  const textSize =
    size === "sm" ? "text-sm" : size === "lg" ? "text-xl" : "text-base";

  return (
    <Link
      href={href}
      className="group inline-flex items-center gap-2.5 transition-opacity hover:opacity-80"
    >
      <LogoMark className={`${markSize} transition-transform duration-300 group-hover:scale-105`} />
      {showWordmark ? (
        <span className={`${textSize} apple-heading text-foreground`}>MenuLens</span>
      ) : null}
    </Link>
  );
}
