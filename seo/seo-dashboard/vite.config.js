import { defineConfig } from 'vite';

export default defineConfig({
  base: './', // relative paths -> dist/ works from file:// too
  build: {
    outDir: 'dist',
    assetsInlineLimit: 0,
  },
});