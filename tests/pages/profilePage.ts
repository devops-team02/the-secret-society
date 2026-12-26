import { Page } from "@playwright/test";

export class ProfilePage {
    readonly page: Page;

    constructor(page: Page) {
        this.page = page;
    }

    get editUsernameButton() {
        return this.page.getByRole('button', { name: 'Change name' });
    }

    get usernameInput() {
        return this.page.getByLabel('Name');
    }

    get saveButton() {
        return this.page.getByRole('button', { name: 'Save' });
    }

    async goto(): Promise<ProfilePage> {
        await this.page.goto('/profile');
        return this;
    }

    async editUsername(newUsername: string): Promise<void> {
        await this.editUsernameButton.click();
        await this.usernameInput.fill(newUsername);
        await this.saveButton.click();
    }
}
