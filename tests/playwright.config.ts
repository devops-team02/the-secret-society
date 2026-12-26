import type { PlaywrightTestConfig } from '@playwright/test';
import * as dotenv from 'dotenv';
import { resolve } from 'node:path';

if (!process.env.CI) {
  dotenv.config({ path: resolve(__dirname, 'tests', '.env') });
}


export const config: PlaywrightTestConfig = {
  testDir: './tests',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',
  use: {
    baseURL: process.env.BASE_URL,
    trace: 'on-first-retry',
    headless: true,
    screenshot: 'only-on-failure',

  },

  projects: [
    {
      name: 'chromium',
      use: { browserName: 'chromium' },
    }
  ]
};
export default config;
