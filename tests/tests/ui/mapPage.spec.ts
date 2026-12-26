import {test, expect} from "@playwright/test";
import {HomePage} from "../../pages/homePage";
import {LoginPage} from "../../pages/loginPage";
import {MapPage} from "../../pages/mapPage";

test('Verify that user can add an event on the map', async ({page}) => {
    const homePage = new HomePage(page);
    const loginPage = new LoginPage(page);
    const mapPage = new MapPage(page);
    const userLogin = process.env.USER_LOGIN || '';
    const userPassword = process.env.USER_PASSWORD || '';

    await homePage.goto();
    await homePage.loginButton.click();
    await loginPage.loginFromUI(userLogin, userPassword);
    await homePage.goToMapButton.click();
    await mapPage.addEventToMap("Title", "Description");

    await expect(mapPage.mapStatus).toHaveText("Event added.");
})
