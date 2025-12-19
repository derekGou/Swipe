import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  test: {
    include: ['__tests__/**/*.test.{ts,tsx}'],
    environment: 'happy-dom',
    globals: true,
    setupFiles: ['./vitest.setup.ts'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html', 'lcov'],
      include: [
        'hooks/**/*.{ts,tsx}',
        'lib/**/*.{ts,tsx}',
      ],
      exclude: [
        'node_modules/**',
        '**/*.d.ts',
        '**/*.config.*',
        '**/types.ts',
        'app/**', // Exclude app pages (primarily UI/layout code)
        'components/**', // Exclude all components (UI-heavy, low business logic)
      ],
      thresholds: {
        lines: 70,
        functions: 70,
        branches: 60, // Lower threshold for complex conditional logic in hooks
        statements: 70,
      },
      reportsDirectory: '../tests/coverage/frontend',
    },
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './'),
    },
  },
});
