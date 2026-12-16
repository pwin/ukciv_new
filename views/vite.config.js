import { defineConfig } from 'vite';
import wasm from 'vite-plugin-wasm';

// semops-wasm is SemOps System's bundler build: its glue imports the .wasm as an ES module, which
// vite-plugin-wasm makes work, and uses top-level await, so the build targets ES2022.
//
// `vite build` copies the partitions (public/data) into dist, so the page works anywhere on its own.
// `vite build --mode github` leaves them out: the page then loads them from the repository on GitHub, at
// the URL in .env.github.
export default defineConfig(({ mode }) => ({
  base: './',
  publicDir: mode === 'github' ? false : 'public',
  plugins: [wasm()],
  build: { outDir: 'dist', target: 'es2022' },
  optimizeDeps: { exclude: ['semops-wasm'] },
}));
