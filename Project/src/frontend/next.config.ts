import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Disable React Strict Mode to prevent "Worker was destroyed" errors in development
  // Note: Strict Mode is helpful for catching bugs, only disable if the errors are problematic
  reactStrictMode: false,
};

export default nextConfig;
