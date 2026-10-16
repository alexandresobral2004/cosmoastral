/**
 * Atenção: o Next 14 só lê next.config.js ou next.config.mjs (o antigo next.config.cjs era ignorado).
 * O alias '@' vem do tsconfig.json (paths), então não precisa de configuração de webpack.
 * @type {import('next').NextConfig}
 */
const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  images: {
    remotePatterns: [{ protocol: 'https', hostname: 'cosmoastral.com.br' }],
  },
  // O service worker nunca pode ficar preso em cache, senão uma correção demora dias para chegar ao celular.
  async headers() {
    return [
      { source: '/sw.js', headers: [
        { key: 'Cache-Control', value: 'no-cache, no-store, must-revalidate' },
        { key: 'Service-Worker-Allowed', value: '/' },
      ] },
    ];
  },
  // Proxy da API no mesmo site (necessário para o cookie de login no modo NEXT_PUBLIC_AUTH_MODE=cookie).
  // Defina BACKEND_URL (ex.: https://seu-backend.railway.app) e deixe NEXT_PUBLIC_API_URL vazio.
  async rewrites() {
    const backend = process.env.BACKEND_URL;
    return backend ? [{ source: '/api/:path*', destination: `${backend.replace(/\/$/, '')}/api/:path*` }] : [];
  },
};

export default nextConfig;
