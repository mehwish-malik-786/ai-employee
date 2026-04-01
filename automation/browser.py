"""Browser automation module using Playwright."""

from playwright.sync_api import sync_playwright


class Browser:
    """Handles browser operations using Playwright."""

    def __init__(self, headless=False):
        """Initialize browser with optional headless mode."""
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.page = None

    def open(self, url):
        """Open a website in the browser."""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.page = self.browser.new_page()
        self.page.goto(url)
        return self.page

    def extract_data(self, selector):
        """Extract data from the page using a CSS selector."""
        if not self.page:
            return None
        
        elements = self.page.query_selector_all(selector)
        data = [element.inner_text() for element in elements]
        return data

    def get_page_content(self):
        """Get the full page content."""
        if not self.page:
            return None
        return self.page.content()

    def close(self):
        """Close the browser."""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
