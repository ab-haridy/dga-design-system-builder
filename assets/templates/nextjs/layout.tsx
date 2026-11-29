import type { Metadata } from "next";
import Script from "next/script";
// dga.css first, so the project's own styles in globals.css can build on it.
// Imported from the project (not linked from /public) so Next bundles the fonts with hashed names.
import "../public/dga/css/dga.css";
import "./globals.css";

export const metadata: Metadata = {
  title: "{{site_name}}",
  description: "{{site_description}}",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="ar" dir="rtl">
      <body>
        {children}
        {/* Mobile menu for .dga-header. Without it the menu links stay visible, stacked. */}
        <Script src="/dga/js/dga-header.js" strategy="afterInteractive" />
      </body>
    </html>
  );
}
