import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ATSChecker — Resume Intelligence",
  description: "Understand resume readability and job alignment with evidence-backed analysis.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
