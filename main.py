#!/usr/bin/env python3
"""
AI Employee System - Main Entry Point
Personal AI Employee Hackathon 0: Building Autonomous FTEs

This system acts as an autonomous worker that:
- Monitors the Needs_Action folder for new tasks
- Generates AI-powered plans using Qwen
- Executes web automation tasks
- Logs all actions and moves completed tasks to Done folder
"""

import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv

from logger import get_logger, log_info, log_error
from watcher import TaskWatcher


def create_sample_task() -> Path:
    """Create a sample task file for testing."""
    needs_action_dir = Path("Needs_Action")
    needs_action_dir.mkdir(parents=True, exist_ok=True)
    
    sample_task = needs_action_dir / "sample_web_scraping_task.md"
    
    content = """# Sample Web Scraping Task

## Objective
Scrape the example website and extract all headings and paragraphs.

## Target URL
https://example.com

## Requirements
1. Extract all H1, H2, and H3 headings
2. Extract all paragraph text
3. Save the data in multiple formats:
   - output_data.txt (human-readable format)
   - summary.txt (condensed summary)
   - data.json (structured JSON)

## Notes
- Ensure all output files are saved in the output/ folder
- Handle any errors gracefully
- Log all actions taken
"""
    
    with open(sample_task, "w", encoding="utf-8") as f:
        f.write(content)
    
    log_info(f"Sample task created: {sample_task}")
    return sample_task


def print_banner() -> None:
    """Print the application banner."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║           🤖 AI EMPLOYEE SYSTEM                              ║
║   Personal AI Employee Hackathon 0: Building Autonomous FTEs ║
╠══════════════════════════════════════════════════════════════╣
║  Autonomous worker that:                                     ║
║  • Monitors Needs_Action folder for tasks                   ║
║  • Generates AI-powered plans (Intelligent Agent)           ║
║  • Executes web automation                                   ║
║  • Logs all actions                                          ║
║  • Moves completed tasks to Done folder                      ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def main():
    """Main entry point for the AI Employee System."""
    # Load environment variables
    load_dotenv()
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="AI Employee System - Autonomous Task Worker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    # Start continuous monitoring
  python main.py --once             # Run single check cycle
  python main.py --interval 30      # Check every 30 seconds
  python main.py --sample           # Create a sample task
  python main.py --test             # Run system test
        """
    )
    
    parser.add_argument(
        "--interval", "-i",
        type=int,
        default=60,
        help="Check interval in seconds (default: 60)"
    )
    
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run a single check cycle and exit"
    )
    
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Create a sample task file"
    )
    
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run system test"
    )
    
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=None,
        help="Maximum number of monitoring iterations"
    )
    
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Reduce output verbosity"
    )
    
    args = parser.parse_args()
    
    # Print banner
    if not args.quiet:
        print_banner()
    
    # Get logger
    logger = get_logger()
    
    # Handle sample task creation
    if args.sample:
        create_sample_task()
        print("\n✓ Sample task created in Needs_Action folder")
        print("  Run 'python main.py' to process it\n")
        return 0
    
    # Handle system test
    if args.test:
        print("\n🧪 Running System Test...\n")
        return run_system_test()
    
    # Initialize watcher
    try:
        watcher = TaskWatcher(
            check_interval=args.interval
        )
        
        log_info("AI Employee System initialized successfully")
        
        if args.once:
            # Single run mode
            processed = watcher.run_once()
            log_info(f"Single cycle complete. Processed {processed} task(s)")
            return 0 if processed >= 0 else 1
        
        else:
            # Continuous monitoring mode
            watcher.start_monitoring(max_iterations=args.max_iterations)
            return 0
            
    except KeyboardInterrupt:
        log_info("AI Employee System shutting down...")
        return 0
    except Exception as e:
        log_error(f"Fatal error: {str(e)}")
        return 1


def run_system_test() -> int:
    """Run a basic system test."""
    test_passed = True
    
    print("Test 1: Directory Structure")
    print("-" * 40)
    
    required_dirs = ["Needs_Action", "Plans", "Done", "Logs", "output"]
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        dir_path.mkdir(parents=True, exist_ok=True)
        if dir_path.exists():
            print(f"  ✓ {dir_name}/")
        else:
            print(f"  ✗ {dir_name}/ - FAILED")
            test_passed = False
    
    print("\nTest 2: Environment Configuration")
    print("-" * 40)
    
    from dotenv import load_dotenv
    import os
    load_dotenv()
    
    api_key = os.getenv("QWEN_API_KEY") or os.getenv("DASHSCOPE_API_KEY")
    if api_key:
        print("  ✓ Qwen API key configured")
    else:
        print("  ⚠ Qwen API key not set (using fallback mode)")
    
    default_url = os.getenv("DEFAULT_WEBSITE_URL")
    if default_url:
        print(f"  ✓ Default URL: {default_url}")
    else:
        print(f"  ⚠ Default URL not set (using example.com)")
    
    print("\nTest 3: Module Imports")
    print("-" * 40)
    
    try:
        from logger import get_logger as logger_func
        print("  ✓ logger module")
    except ImportError as e:
        print(f"  ✗ logger module - FAILED: {e}")
        test_passed = False
    
    try:
        from agent import get_agent
        print("  ✓ agent module")
    except ImportError as e:
        print(f"  ✗ agent module - FAILED: {e}")
        test_passed = False
    
    try:
        from executor import TaskExecutor
        print("  ✓ executor module")
    except ImportError as e:
        print(f"  ✗ executor module - FAILED: {e}")
        test_passed = False
    
    try:
        from watcher import TaskWatcher
        print("  ✓ watcher module")
    except ImportError as e:
        print(f"  ✗ watcher module - FAILED: {e}")
        test_passed = False
    
    print("\nTest 4: Playwright Availability")
    print("-" * 40)
    
    try:
        from playwright.sync_api import sync_playwright
        print("  ✓ Playwright installed")
        
        # Quick browser test
        try:
            pw = sync_playwright().start()
            browser = pw.chromium.launch(headless=True)
            browser.close()
            pw.stop()
            print("  ✓ Browser launch test passed")
        except Exception as e:
            print(f"  ⚠ Browser launch test failed: {e}")
    except ImportError:
        print("  ⚠ Playwright not installed")
        print("    Install with: pip install playwright")
        print("    Then run: playwright install chromium")
    
    print("\n" + "=" * 40)
    if test_passed:
        print("✅ All critical tests passed!")
        print("\nSystem is ready to run.")
        print("Use 'python main.py' to start monitoring.")
        return 0
    else:
        print("⚠ Some tests failed. Check output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())