import type { Metadata, Viewport } from "next";
import "./globals.css";
import { I18nProvider } from "@/hooks/useI18n";
import { TerminalShell } from "@/components/TerminalShell";

export const metadata: Metadata = {
  title: "NextGen Market AI — NSE India Trading Intelligence",
  description: "Indian Stock Market Intelligence & AI Trading Signals Platform (Signals Only)",
  manifest: "/manifest.json",
};

export const viewport: Viewport = {
  themeColor: "#090b0f",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body>
        <I18nProvider>
          <TerminalShell>{children}</TerminalShell>
        </I18nProvider>
      </body>
    </html>
  );
}
