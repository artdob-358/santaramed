import { defineConfig } from 'astro/config';

// SITE / BASE задаются при сборке (GitHub Pages: https://<user>.github.io/<repo>/)
export default defineConfig({
  site: process.env.SITE || 'https://example.github.io',
  base: process.env.BASE || '/',
  trailingSlash: 'always',
  build: { format: 'directory' },
});
