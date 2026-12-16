
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  turbopack: {
    // Keep the project root inside frontend.
    root: process.cwd(),

    // Enable Tailwind CSS processing.
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
