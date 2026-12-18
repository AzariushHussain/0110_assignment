import type { NextConfig } from "next";

const backend = process.env.API_URL ?? "http://127.0.0.1:8000";
const config: NextConfig = {
  turbopack: {
    rules: {
      "*.css": { loaders: ["@tailwindcss/turbopack"], as: "*.css" },
    },
  },
  devIndicators: false,
  async rewrites() {
    return ["/auth/:path*", "/inquiries", "/inquiries/:path*", "/studios"].map(
      (source) => ({
        source: source.startsWith("/auth") ? source : "/api" + source,
        destination: backend + source,
      }),
    );
  },
};

export default config;
