import {test, expect} from "@playwright/test";
import {HomePage} from "../../pages/homePage";
import {LoginPage} from "../../pages/loginPage";

test('Verify that user can login via valid credentials', async ({page}) => {
    const homePage = new HomePage(page);
    const loginPage = new LoginPage(page);
    const userLogin = process.env.USER_LOGIN || '';
    const userPassword = process.env.USER_PASSWORD || '';

    await homePage.goto();
    await homePage.loginButton.click();
    await loginPage.loginFromUI(userLogin, userPassword);

    await expect.soft(homePage.goToMapButton).toBeVisible();
    await expect.soft(homePage.loginButton).not.toBeVisible();
    await expect.soft(homePage.signUpButton).not.toBeVisible();
    await expect.soft(homePage.profileButton).toBeVisible();
})

test('Verify that user cannot login via invalid credentials', async ({page}) => {
    const homePage = new HomePage(page);
    const loginPage = new LoginPage(page);
    const userLogin = "gangster@gmail.com";
    const userPassword = "invalidpassword";

    await homePage.goto();
    await homePage.loginButton.click();
    await loginPage.loginFromUI(userLogin, userPassword);;

    await expect.soft(loginPage.wrongCredentialsError).toBeVisible();
    await expect.soft(homePage.goToMapButton).not.toBeVisible();
    await expect.soft(homePage.loginButton).not.toBeVisible();
})
