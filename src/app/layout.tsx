import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";
import { AppShell } from "@/components/AppShell";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const mono = JetBrains_Mono({ subsets: ["latin"], variable: "--font-mono" });

export const metadata: Metadata = {
  title: "YouTube Market Intelligence | Research Platform",
  description:
    "Evidence-based international YouTube market research, outlier verification, monetization modeling, and 30-day launch strategy.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} ${mono.variable} dark`}>
      <body className="font-sans bg-[#09090B] text-[#FAFAFA]">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
