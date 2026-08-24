import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    // Use unoptimized for external URLs to bypass Next.js image proxy
    // (avoids SSL certificate issues with corporate proxies in development)
    unoptimized: true,
    remotePatterns: [
      {
        protocol: "https",
        hostname: "images.unsplash.com",
      },
      {
        protocol: "https",
        hostname: "unsplash.com",
      },
    ],
  },
};

export default nextConfig;
