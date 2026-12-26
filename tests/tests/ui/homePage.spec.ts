import { test, expect } from '@playwright/test';
import { HomePage } from '../../pages/homePage';

test('Verify home page elements for unauthorized users', async ({ page }) => {
  const homePage = new HomePage(page);
  await homePage.goto();

  await expect.soft(homePage.title).toBeVisible();
  await expect.soft(homePage.loginButton).toBeVisible();
  await expect.soft(homePage.signUpButton).toBeVisible();
  await expect.soft(homePage.goToMapButton).toBeVisible();
});
