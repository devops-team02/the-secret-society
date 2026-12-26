import { Page } from "@playwright/test";

export class LoginPage {
    readonly page: Page;

    constructor(page: Page) {
        this.page = page;
    }

    get usernameInput() {
        return this.page.getByLabel('Email');
    }

    get passwordInput() {
        return this.page.getByLabel('Password');
    }

    get loginButton() {
        return this.page.getByRole('button', { name: 'Log in' });
    }

    get wrongCredentialsError() {
        return this.page.getByText('Wrong email or password.');
    }

    async goto(): Promise<LoginPage> {
        await this.page.goto('/login');
        return this;
    }

    async loginFromUI(username: string, password: string): Promise<void> {
        await this.usernameInput.fill(username);
        await this.passwordInput.fill(password);
        await this.loginButton.click();
    }
}
