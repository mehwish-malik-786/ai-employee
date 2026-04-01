"""
Watcher Module - Folder Monitoring System
Continuously monitors the Needs_Action folder for new tasks.
"""

import os
import time
from typing import List, Optional, Callable
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from logger import get_logger
from agent import get_agent
from executor import TaskExecutor

logger = get_logger()


class TaskWatcher:
    """Monitors the Needs_Action folder for new tasks."""
    
    def __init__(
        self,
        needs_action_dir: str = "Needs_Action",
        plans_dir: str = "Plans",
        done_dir: str = "Done",
        logs_dir: str = "Logs",
        check_interval: int = 60
    ):
        """
        Initialize the task watcher.
        
        Args:
            needs_action_dir: Directory to monitor for new tasks
            plans_dir: Directory to save generated plans
            done_dir: Directory for completed tasks
            logs_dir: Directory for log files
            check_interval: Time between checks in seconds
        """
        self.needs_action_dir = Path(needs_action_dir)
        self.plans_dir = Path(plans_dir)
        self.done_dir = Path(done_dir)
        self.logs_dir = Path(logs_dir)
        self.check_interval = check_interval
        
        # Initialize components
        self.agent = get_agent()
        self.executor = TaskExecutor()
        
        # Track processed files to avoid duplicates
        self._processed_files = set()
        
        # Create directories
        self._ensure_directories()
        
        logger.info(f"TaskWatcher initialized")
        logger.info(f"Monitoring: {self.needs_action_dir}")
        logger.info(f"Check interval: {self.check_interval} seconds")
    
    def _ensure_directories(self) -> None:
        """Create all required directories if they don't exist."""
        dirs = [
            self.needs_action_dir,
            self.plans_dir,
            self.done_dir,
            self.logs_dir,
            Path("output")
        ]
        
        for dir_path in dirs:
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.debug(f"Directory ensured: {dir_path}")
    
    def get_task_files(self) -> List[Path]:
        """
        Get all task files in the Needs_Action folder.
        
        Returns:
            List of Path objects for task files
        """
        if not self.needs_action_dir.exists():
            return []
        
        task_files = []
        for file_path in self.needs_action_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in [".md", ".txt"]:
                # Skip already processed files
                if str(file_path) not in self._processed_files:
                    task_files.append(file_path)
        
        # Sort by modification time (oldest first)
        task_files.sort(key=lambda p: p.stat().st_mtime)
        
        return task_files
    
    def process_task(self, task_path: Path) -> bool:
        """
        Process a single task file.
        
        Args:
            task_path: Path to the task file
            
        Returns:
            True if processing successful
        """
        task_name = task_path.stem
        logger.task_start(task_name)
        
        try:
            # Step 1: Read task content
            task_content = self.executor.read_task_file(task_path)
            if not task_content:
                logger.task_error(task_name, "Could not read task file")
                return False
            
            logger.debug(f"Task content length: {len(task_content)} characters")
            
            # Step 2: Generate plan using AI
            logger.info(f"Generating AI plan for: {task_name}")
            plan = self.agent.generate_plan(task_content, task_name)
            
            if not plan:
                logger.task_error(task_name, "Failed to generate plan")
                return False
            
            # Step 3: Save plan
            plan_path = self.executor.save_plan(plan, task_name, self.plans_dir)
            if plan_path:
                logger.plan_generated(task_name)
                logger.info(f"Plan saved to: {plan_path}")
            
            # Step 4: Check if task involves web scraping
            content_lower = task_content.lower()
            if any(word in content_lower for word in ["website", "web", "url", "scrape", "extract", "http"]):
                logger.info("Task involves web automation - executing scraping")
                
                # Extract URL from task if present
                url = self._extract_url(task_content)
                
                # Execute web scraping
                scrape_result = self.executor.execute_web_scraping(url)
                
                if scrape_result["success"]:
                    logger.info("Web scraping completed successfully")
                else:
                    logger.warning(f"Web scraping completed with issues: {scrape_result.get('error', 'Unknown error')}")
            
            # Step 5: Move task to Done folder
            if self.executor.move_task_to_done(task_path, self.done_dir):
                logger.task_complete(task_name)
                self._processed_files.add(str(task_path))
                return True
            
            logger.task_error(task_name, "Failed to move task to Done folder")
            return False
            
        except Exception as e:
            logger.task_error(task_name, str(e))
            return False
    
    def _extract_url(self, content: str) -> Optional[str]:
        """
        Extract URL from task content.
        
        Args:
            content: Task content
            
        Returns:
            URL if found, None otherwise
        """
        import re
        
        # Common URL patterns
        url_patterns = [
            r'https?://[^\s<>"{}|\\^`\[\]]+',
            r'www\.[^\s<>"{}|\\^`\[\]]+',
        ]
        
        for pattern in url_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                url = matches[0]
                # Add http:// if www. without protocol
                if url.startswith("www.") and not url.startswith("http"):
                    url = "https://" + url
                logger.debug(f"Extracted URL: {url}")
                return url
        
        # Return default URL if none found
        return None
    
    def check_and_process(self) -> int:
        """
        Check for new tasks and process them.
        
        Returns:
            Number of tasks processed
        """
        task_files = self.get_task_files()
        
        if not task_files:
            logger.debug("No new tasks found")
            return 0
        
        processed_count = 0
        for task_path in task_files:
            if self.process_task(task_path):
                processed_count += 1
        
        logger.info(f"Processed {processed_count}/{len(task_files)} tasks")
        return processed_count
    
    def start_monitoring(self, max_iterations: Optional[int] = None) -> None:
        """
        Start continuous monitoring of the Needs_Action folder.
        
        Args:
            max_iterations: Maximum number of iterations (None for infinite)
        """
        logger.info("=" * 60)
        logger.info("🤖 AI EMPLOYEE SYSTEM - STARTING MONITORING")
        logger.info("=" * 60)
        logger.info(f"Monitoring folder: {self.needs_action_dir.absolute()}")
        logger.info(f"Check interval: {self.check_interval} seconds")
        logger.info(f"Press Ctrl+C to stop")
        logger.info("=" * 60)
        
        iteration = 0
        try:
            while True:
                iteration += 1
                
                # Check and process tasks
                processed = self.check_and_process()
                
                if processed > 0:
                    logger.info(f"Cycle {iteration}: Processed {processed} task(s)")
                else:
                    logger.debug(f"Cycle {iteration}: No new tasks")
                
                # Check for max iterations
                if max_iterations and iteration >= max_iterations:
                    logger.info(f"Reached maximum iterations ({max_iterations})")
                    break
                
                # Wait for next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.critical(f"Monitoring error: {str(e)}")
            raise
        
        logger.info("Monitoring session ended")
    
    def run_once(self) -> int:
        """
        Run a single check and process cycle.
        
        Returns:
            Number of tasks processed
        """
        logger.info("Running single check cycle...")
        return self.check_and_process()