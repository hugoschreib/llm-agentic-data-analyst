/** @type {import('next').NextConfig} */
console.log("Loading next.config.mjs. BACKEND_URL:", process.env.BACKEND_URL);
const nextConfig = {
  async rewrites() {
    console.log("Rewrites called. BACKEND_URL:", process.env.BACKEND_URL);
    const backendUrl = process.env.BACKEND_URL || 'http://backend:8000';
    return [
      {
        source: '/api/:path*',
        destination: `${backendUrl}/api/:path*`,
      },
    ]
  },
};

export default nextConfig;
