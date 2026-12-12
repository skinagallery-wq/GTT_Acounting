import type { Metadata } from "next";
import "./globals.css";

const siteUrl = process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000";

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: {
    default: "GTT Accounting | Business Accounting Software",
    template: "%s | GTT Accounting",
  },
  description:
    "Manage invoices, expenses, cash flow and double-entry accounting with GTT Accounting. A bilingual business finance platform designed for Iran and international markets.",
  applicationName: "GTT Accounting",
  keywords: [
    "business accounting software",
    "accounting app",
    "invoice management",
    "expense tracking",
    "double-entry bookkeeping",
    "multi-currency accounting",
    "نرم افزار حسابداری شرکتی",
    "اپلیکیشن حسابداری",
    "مدیریت مالی شرکت",
  ],
  openGraph: {
    title: "GTT Accounting | Clearer finances. Better decisions.",
    description:
      "A bilingual accounting platform for businesses operating in Iran and international markets.",
    siteName: "GTT Accounting",
    type: "website",
    locale: "en_US",
  },
  robots: { index: true, follow: true },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
