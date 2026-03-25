/** @type {import('next').NextConfig} */
const replitDomain = process.env.REPLIT_DEV_DOMAIN

const apiUrl = process.env.NEXT_PUBLIC_API_URL
  || (replitDomain ? `https://${replitDomain}:8000` : 'http://localhost:8000')

const nextConfig = {
  env: {
    NEXT_PUBLIC_API_URL: apiUrl,
  },
  // Allow all hosts for Replit proxy compatibility
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Frame-Options', value: 'SAMEORIGIN' },
        ],
      },
    ]
  },
}

module.exports = nextConfig
