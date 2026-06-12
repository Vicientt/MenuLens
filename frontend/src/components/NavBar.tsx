"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { useAuth } from "@/components/AuthProvider";
import { Logo } from "@/components/Logo";

function NavLink({ href, children }: { href: string; children: React.ReactNode }) {
  const pathname = usePathname();
  const active = pathname === href || pathname.startsWith(`${href}/`);

  return (
    <Link
      href={href}
      className={`rounded-full px-3.5 py-1.5 text-[13px] font-medium transition-all duration-200 ${
        active
          ? "bg-white/12 text-foreground"
          : "text-muted hover:bg-white/6 hover:text-foreground"
      }`}
    >
      {children}
    </Link>
  );
}

export function NavBar() {
  const { user, loading } = useAuth();
  const pathname = usePathname();

  const loginHref = `/login${
    pathname && pathname !== "/login" && pathname !== "/signup"
      ? `?redirect=${encodeURIComponent(pathname)}`
      : ""
  }`;

  return (
    <header className="nav-bar sticky top-0 z-50">
      <div className="mx-auto flex max-w-5xl items-center justify-between gap-4 px-5 py-3 sm:px-6">
        <Logo size="md" />

        {loading ? (
          <span className="text-sm text-muted-light">...</span>
        ) : (
          <nav className="flex flex-wrap items-center justify-end gap-1 sm:gap-1.5">
            <NavLink href="/about">About</NavLink>
            <NavLink href="/search">Search</NavLink>
            {user ? (
              <>
                <NavLink href="/favorites">Favorites</NavLink>
                <Link
                  href="/profile"
                  className={`rounded-full px-3.5 py-1.5 text-[13px] font-medium transition-all duration-200 ${
                    pathname === "/profile"
                      ? "bg-white/12 text-foreground"
                      : "text-muted hover:bg-white/6 hover:text-foreground"
                  }`}
                >
                  Account
                </Link>
              </>
            ) : (
              <Link
                href={loginHref}
                className="ml-1 inline-flex min-h-9 items-center rounded-full bg-accent px-4 text-[13px] font-medium text-white shadow-[0_2px_10px_rgba(10,132,255,0.35)] transition-all hover:bg-accent-hover active:scale-[0.98]"
              >
                Log in
              </Link>
            )}
          </nav>
        )}
      </div>
    </header>
  );
}
