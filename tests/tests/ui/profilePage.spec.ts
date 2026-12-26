import {test, expect} from "@playwright/test";
import {HomePage} from "../../pages/homePage";
import {LoginPage} from "../../pages/loginPage";
import {ProfilePage} from "../../pages/profilePage";

test('Verify that user can edit his username from profile page', async ({page}) => {
    const homePage = new HomePage(page);
    const loginPage = new LoginPage(page);
    const profilePage = new ProfilePage(page);
    const userLogin = process.env.USER_LOGIN || '';
    const userPassword = process.env.USER_PASSWORD || '';
    let currentUserName = "";
    const newUserName = "NewUsername";

    try {
        await homePage.goto();
        await homePage.loginButton.click();
        await loginPage.loginFromUI(userLogin, userPassword);
        currentUserName = await homePage.getUserNameFromProfileMenu();
        await profilePage.goto();
        await profilePage.editUsername(newUserName);
        await homePage.goto();

        await expect(await homePage.getUserNameFromProfileMenu()).toEqual(newUserName);
    }
    finally {
        await profilePage.goto();
        await profilePage.editUsername(currentUserName);
    }
})
