import { Page, Locator, expect } from '@playwright/test';

export class MapPage {
  readonly page: Page;
  readonly map: Locator;
  readonly eventContainer: Locator;
  readonly titleInputField: Locator;
  readonly descriptionInputField: Locator;
  readonly dateInputField: Locator;
  readonly addEventButton: Locator;
  readonly mapStatus: Locator

  constructor(page: Page) {
    this.page = page;
    this.map = page.locator('.leaflet-container');
    this.eventContainer = page.locator("//form[@class='event-form']");
    this.titleInputField = this.eventContainer.locator("//label[text()= 'Title']//input");
    this.descriptionInputField = this.eventContainer.locator("//label[text()= 'Description']//textarea");
    this.dateInputField = this.eventContainer.locator("//label[text()= 'Date']//input");
    this.addEventButton = page.getByRole('button', { name: 'Add event' });
    this.mapStatus = page.locator('.map-status');
  }

  async getMapStatus(): Promise<string> {
    const status = await this.mapStatus.textContent();
    return status || '';
  }

  async addEventToMap(title: string = "", description: string = "", date: string = "2027-01-15T14:30") {
    await this.clickRandomMapLocation();
    await this.titleInputField.fill(title);
    await this.descriptionInputField.fill(description);
    await this.dateInputField.fill(date);
    await this.addEventButton.click();
  }

  async goto(): Promise<MapPage> {
    await this.page.goto('/map');
    return this;
  }

  async clickRandomMapLocation(margin = 80) {
    await expect(this.map).toBeVisible();

    const box = await this.map.boundingBox();

    if (!box) {
      throw new Error('Map is not visible');
    }

    if (box.width <= margin * 2 || box.height <= margin * 2) {
      throw new Error('Map is too small');
    }

    const x = Math.floor(
      Math.random() * (box.width - margin * 2) + margin
    );

    const y = Math.floor(
      Math.random() * (box.height - margin * 2) + margin
    );

    await this.map.click({
      position: { x, y }
    });

    return { x, y };
  }
}
