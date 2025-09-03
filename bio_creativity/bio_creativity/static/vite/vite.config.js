import { defineConfig } from 'vite';

export default defineConfig({
  build: {
    outDir: '../dist',
    emptyOutDir: true,
    rollupOptions: {
      input: './main.js',
      output: {
        entryFileNames: 'main.js',
      },
    },
  },
});