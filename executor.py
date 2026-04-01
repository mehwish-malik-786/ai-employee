"""
Executor Module - Web Automation with Playwright
Handles browser automation, web scraping, and file operations.
"""

import os
import json
import shutil
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

try:
    from playwright.sync_api import sync_playwright, Page, Browser
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Warning: Playwright not installed. Install with: pip install playwright")

from logger import get_logger

logger = get_logger()


class WebScraper:
    """Web scraper using Playwright for browser automation."""
    
    def __init__(self, headless: bool = True, timeout: int = 30000):
        """
        Initialize the web scraper.
        
        Args:
            headless: Run browser in headless mode
            timeout: Page load timeout in milliseconds
        """
        self.headless = headless
        self.timeout = timeout
        self.playwright = None
        self.browser = None
        self.page = None
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
    
    def start(self) -> None:
        """Start the browser."""
        if not PLAYWRIGHT_AVAILABLE:
            logger.error("Playwright is not installed")
            return
        
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=self.headless)
            self.page = self.browser.new_page()
            self.page.set_default_timeout(self.timeout)
            logger.debug("Browser started successfully")
        except Exception as e:
            logger.error(f"Error starting browser: {str(e)}")
            raise
    
    def close(self) -> None:
        """Close the browser."""
        try:
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            logger.debug("Browser closed")
        except Exception as e:
            logger.error(f"Error closing browser: {str(e)}")
    
    def navigate(self, url: str) -> bool:
        """
        Navigate to a URL.
        
        Args:
            url: URL to navigate to
            
        Returns:
            True if navigation successful
        """
        if not self.page:
            logger.error("Browser not started")
            return False
        
        try:
            logger.web_scraping(url)
            response = self.page.goto(url, wait_until="domcontentloaded")
            
            if response and response.ok:
                logger.debug(f"Successfully loaded: {url}")
                return True
            else:
                status = response.status if response else "Unknown"
                logger.warning(f"Navigation returned status: {status}")
                return True  # Page still loaded even if not 200
                
        except Exception as e:
            logger.error(f"Navigation error: {str(e)}")
            return False
    
    def extract_content(self) -> Dict[str, Any]:
        """
        Extract headings and paragraphs from the current page.
        
        Returns:
            Dictionary containing extracted content
        """
        if not self.page:
            logger.error("Browser not started")
            return {}
        
        try:
            # Extract content using JavaScript
            content = self.page.evaluate("""
                () => {
                    const extractText = (element) => {
                        return element ? element.textContent.trim() : '';
                    };
                    
                    const extractAll = (selector) => {
                        return Array.from(document.querySelectorAll(selector))
                            .map(el => el.textContent.trim())
                            .filter(text => text.length > 0);
                    };
                    
                    return {
                        title: document.title,
                        url: window.location.href,
                        h1: extractAll('h1'),
                        h2: extractAll('h2'),
                        h3: extractAll('h3'),
                        paragraphs: extractAll('p'),
                        links: Array.from(document.querySelectorAll('a[href]'))
                            .map(a => ({
                                text: a.textContent.trim(),
                                href: a.href
                            }))
                            .filter(link => link.text.length > 0)
                            .slice(0, 50)
                    };
                }
            """)
            
            logger.debug(f"Extracted content: {len(content.get('paragraphs', []))} paragraphs, "
                        f"{len(content.get('h1', []))} h1, {len(content.get('h2', []))} h2")
            
            return content
            
        except Exception as e:
            logger.error(f"Error extracting content: {str(e)}")
            return {}
    
    def screenshot(self, path: str) -> bool:
        """
        Take a screenshot of the current page.
        
        Args:
            path: Path to save screenshot
            
        Returns:
            True if successful
        """
        if not self.page:
            return False
        
        try:
            self.page.screenshot(path=path, full_page=True)
            logger.debug(f"Screenshot saved: {path}")
            return True
        except Exception as e:
            logger.error(f"Screenshot error: {str(e)}")
            return False


class TaskExecutor:
    """Executes tasks including web automation and file operations."""
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize the task executor.
        
        Args:
            output_dir: Directory for output files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Configuration from environment
        self.default_url = os.getenv("DEFAULT_WEBSITE_URL", "https://example.com")
        self.scrape_timeout = int(os.getenv("SCRAPE_TIMEOUT", "30000"))
    
    def execute_web_scraping(self, url: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute web scraping on a URL.
        
        Args:
            url: URL to scrape (uses default if not provided)
            
        Returns:
            Dictionary with scraping results
        """
        url = url or self.default_url
        results = {
            "success": False,
            "url": url,
            "timestamp": datetime.now().isoformat(),
            "content": {},
            "error": None
        }
        
        if not PLAYWRIGHT_AVAILABLE:
            results["error"] = "Playwright not installed"
            logger.error(results["error"])
            return results
        
        try:
            with WebScraper(headless=True, timeout=self.scrape_timeout) as scraper:
                if scraper.navigate(url):
                    content = scraper.extract_content()
                    results["content"] = content
                    results["success"] = True
                    
                    # Save outputs
                    self._save_outputs(content)
                    
        except Exception as e:
            results["error"] = str(e)
            logger.error(f"Web scraping error: {str(e)}")
        
        return results
    
    def _save_outputs(self, content: Dict[str, Any]) -> None:
        """
        Save extracted content to output files.
        
        Args:
            content: Extracted content dictionary
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 1. Save output_data.txt - Raw extracted content
        output_data_path = self.output_dir / "output_data.txt"
        with open(output_data_path, "w", encoding="utf-8") as f:
            f.write(f"Web Scraping Output\n")
            f.write(f"==================\n")
            f.write(f"Timestamp: {timestamp}\n")
            f.write(f"URL: {content.get('url', 'N/A')}\n")
            f.write(f"Title: {content.get('title', 'N/A')}\n\n")
            
            f.write("HEADINGS (H1)\n")
            f.write("-------------\n")
            for h1 in content.get("h1", []):
                f.write(f"• {h1}\n")
            
            f.write("\nHEADINGS (H2)\n")
            f.write("-------------\n")
            for h2 in content.get("h2", []):
                f.write(f"• {h2}\n")
            
            f.write("\nHEADINGS (H3)\n")
            f.write("-------------\n")
            for h3 in content.get("h3", []):
                f.write(f"• {h3}\n")
            
            f.write("\nPARAGRAPHS\n")
            f.write("----------\n")
            for i, p in enumerate(content.get("paragraphs", [])[:50], 1):
                f.write(f"{i}. {p}\n\n")
        
        logger.debug(f"Saved output data: {output_data_path}")
        
        # 2. Save summary.txt - Condensed summary
        summary_path = self.output_dir / "summary.txt"
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(f"Web Scraping Summary\n")
            f.write(f"===================\n")
            f.write(f"Timestamp: {timestamp}\n")
            f.write(f"URL: {content.get('url', 'N/A')}\n")
            f.write(f"Title: {content.get('title', 'N/A')}\n\n")
            
            f.write(f"Content Statistics:\n")
            f.write(f"  - H1 Headings: {len(content.get('h1', []))}\n")
            f.write(f"  - H2 Headings: {len(content.get('h2', []))}\n")
            f.write(f"  - H3 Headings: {len(content.get('h3', []))}\n")
            f.write(f"  - Paragraphs: {len(content.get('paragraphs', []))}\n")
            f.write(f"  - Links: {len(content.get('links', []))}\n\n")
            
            # Add first few headings as preview
            all_headings = content.get("h1", []) + content.get("h2", []) + content.get("h3", [])
            if all_headings:
                f.write("Key Topics (First 5 Headings):\n")
                for heading in all_headings[:5]:
                    f.write(f"  • {heading}\n")
        
        logger.debug(f"Saved summary: {summary_path}")
        
        # 3. Save data.json - Structured JSON data
        data_path = self.output_dir / "data.json"
        with open(data_path, "w", encoding="utf-8") as f:
            json.dump({
                "metadata": {
                    "timestamp": timestamp,
                    "url": content.get("url", ""),
                    "title": content.get("title", "")
                },
                "headings": {
                    "h1": content.get("h1", []),
                    "h2": content.get("h2", []),
                    "h3": content.get("h3", [])
                },
                "paragraphs": content.get("paragraphs", []),
                "links": content.get("links", [])
            }, f, indent=2, ensure_ascii=False)
        
        logger.debug(f"Saved JSON data: {data_path}")
    
    def move_task_to_done(self, task_path: Path, done_dir: Path = Path("Done")) -> bool:
        """
        Move a completed task to the Done folder.
        
        Args:
            task_path: Path to the task file
            done_dir: Destination Done directory
            
        Returns:
            True if successful
        """
        try:
            done_dir.mkdir(parents=True, exist_ok=True)
            
            # Add completion timestamp to task file
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            dest_path = done_dir / task_path.name
            
            # If destination exists, add number suffix
            counter = 1
            while dest_path.exists():
                stem = task_path.stem
                suffix = task_path.suffix
                dest_path = done_dir / f"{stem}_completed_{counter}{suffix}"
                counter += 1
            
            shutil.move(str(task_path), str(dest_path))
            logger.file_moved(str(task_path), str(dest_path))
            logger.info(f"Task completed and moved to Done folder")
            
            return True
            
        except Exception as e:
            logger.error(f"Error moving task to Done: {str(e)}")
            return False
    
    def save_plan(self, plan: str, task_name: str, plans_dir: Path = Path("Plans")) -> Path:
        """
        Save a generated plan to the Plans folder.
        
        Args:
            plan: The plan content
            task_name: Name of the task
            plans_dir: Plans directory
            
        Returns:
            Path to the saved plan file
        """
        try:
            plans_dir.mkdir(parents=True, exist_ok=True)
            
            # Create plan filename from task name
            safe_name = "".join(c if c.isalnum() or c in " -_" else "_" for c in task_name)
            plan_filename = f"{safe_name}_plan.md"
            plan_path = plans_dir / plan_filename
            
            # Add header with timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            full_plan = f"""# AI-Generated Plan
**Task:** {task_name}
**Generated:** {timestamp}

---

{plan}
"""
            
            with open(plan_path, "w", encoding="utf-8") as f:
                f.write(full_plan)
            
            logger.debug(f"Plan saved: {plan_path}")
            return plan_path
            
        except Exception as e:
            logger.error(f"Error saving plan: {str(e)}")
            return None
    
    def read_task_file(self, task_path: Path) -> Optional[str]:
        """
        Read content from a task file.
        
        Args:
            task_path: Path to the task file
            
        Returns:
            File content or None if error
        """
        try:
            with open(task_path, "r", encoding="utf-8") as f:
                content = f.read()
            logger.debug(f"Read task file: {task_path}")
            return content
            
        except Exception as e:
            logger.error(f"Error reading task file: {str(e)}")
            return None