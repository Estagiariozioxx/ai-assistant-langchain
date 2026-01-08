import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  // Modo standalone para Docker (otimiza tamanho da imagem)
  output: "standalone",
};

export default nextConfig;
