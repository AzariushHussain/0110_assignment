import { SessionProvider } from "@/components/session";
import type { Metadata } from "next";
import "@fontsource-variable/dm-sans/index.css";
import "@fontsource-variable/newsreader/index.css";
import "./globals.css";

export const metadata: Metadata = {
  title: "Formline — Studio inquiries",
  description:
    "Find an architecture studio, send a project brief and keep your conversations in one place.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <SessionProvider>{children}</SessionProvider>
      </body>
    </html>
  );
}
