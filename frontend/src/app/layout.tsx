import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

import { AmbientBackground } from "@/components/AmbientBackground";
import { NavBar } from "@/components/NavBar";
import { AuthProvider } from "@/components/AuthProvider";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
  display: "swap",
});

export const metadata: Metadata = {
  title: "MenuLens",
  description: "Decide what to order at local restaurants based on your goals",
  icons: {
    icon: "/icon.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} h-full antialiased`}>
      <body className="relative flex min-h-full flex-col text-foreground">
        <AmbientBackground />
        <AuthProvider>
          <NavBar />
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
