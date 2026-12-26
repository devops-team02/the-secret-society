import { Page } from "@playwright/test";

export class HomePage {
    readonly page: Page;

    constructor(page: Page) {
        this.page = page;
    }

    get loginButton() {
        return this.page.getByRole('link', { name: 'Log in' });
    }

    get signUpButton() {
        return this.page.getByRole('link', { name: 'Sign up' });
    }

    get title() {
        return this.page.getByText('The Secret Society');
    }

    get goToMapButton() {
        return this.page.getByRole('link', { name: 'Go to Map' });
    }

    get profileButton() {
        return this.page.locator("//button[@class='user-button' and contains(@aria-label, 'user menu')]");
    }

    get userNameInProfileMenu() {
        return this.page.locator("//span[@class='user-name']");
    }

    async goto(): Promise<HomePage> {
        await this.page.goto('/');
        return this;
    }

    async getUserNameFromProfileMenu(): Promise<string> {
        const userName = await this.userNameInProfileMenu.textContent();
        return userName || '';
    }
}
