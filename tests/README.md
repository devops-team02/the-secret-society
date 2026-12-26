# How to setup the Playwright and how to run tests
1. You need to have npx and node installed (to check you can run npx --version and node --version)
2. Run
```
cd test
npm ci
npx playwritght install chromium
```
3. Copy .env.example into .env file and change credentials to your own credentials in web app
4. Launch an app via 'docker compose up', wait until all services are available
5. In terminal run command 'npx playwright test'. This will run all discovered tests
6. You should see an output in Test Result window near terminal
7. To open last HTML report run: npx playwright show-report

# Run a single test file
npx playwright test tests/todo-page.spec.ts
# Run tests in interactive UI mode
npx playwright test --ui
# Run tests in headed mode
npx playwright test --headed

## Structure of the basic test framework
pages - Page Object Model with locators and methods of all pages
tests - folder with tests separated by UI/API
.env - contains env variables such as username and password to login
playwright.config.ts - Playwright config with base url, timeouts and other settings
