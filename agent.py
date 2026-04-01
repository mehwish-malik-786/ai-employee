"""
Agent Module - Gemini AI Plan Generator
Generates intelligent AI-powered plans using Google Gemini API.
"""

import os
import re
import json
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from logger import get_logger

logger = get_logger()


class GeminiAgent:
    """AI agent powered by Google Gemini API for intelligent plan generation."""

    def __init__(self):
        """Initialize the Gemini agent with API credentials."""
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")
        self.client = None
        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize the Gemini client with fallback handling."""
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found in environment variables")
            logger.warning("Running in fallback mode without AI capabilities")
            return

        try:
            from google.genai import Client
            self.client = Client(api_key=self.api_key)
            logger.info(f"Gemini client initialized with model: {self.model_name}")
        except ImportError:
            logger.error("google.genai package not installed. Install with: pip install google-genai")
            logger.warning("Running in fallback mode without AI capabilities")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {str(e)}")
            logger.warning("Running in fallback mode without AI capabilities")

    def generate_plan(self, task: str, task_name: str = "Task") -> str:
        """
        Generate a comprehensive AI execution plan using Gemini API.

        Args:
            task: The task content
            task_name: Name of the task

        Returns:
            Formatted execution plan
        """
        if self.client:
            try:
                return self._generate_with_gemini(task, task_name)
            except Exception as e:
                logger.error(f"Gemini API call failed: {str(e)}")
                logger.info("Falling back to template-based plan generation")
                return self._generate_fallback_plan(task, task_name)
        else:
            logger.info("Using fallback plan generation (no API client)")
            return self._generate_fallback_plan(task, task_name)

    def _generate_with_gemini(self, task: str, task_name: str) -> str:
        """Generate plan using Gemini API."""
        prompt = self._build_gemini_prompt(task, task_name)

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )

            if response and response.text:
                plan_text = response.text.strip()
                return self._format_gemini_response(plan_text, task_name)
            else:
                logger.warning("Empty response from Gemini API")
                return self._generate_fallback_plan(task, task_name)

        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise

    def _build_gemini_prompt(self, task: str, task_name: str) -> str:
        """Build the prompt for Gemini API."""
        return f"""You are an AI Employee assistant that creates structured execution plans for tasks.

Analyze the following task and generate a comprehensive execution plan.

TASK NAME: {task_name}
TASK CONTENT:
{task}

Generate a plan with the following exact structure:

=== Objective ===
[Clear, concise statement of what needs to be accomplished]

=== Steps ===
[Numbered list of detailed steps to complete the task, including sub-steps where relevant]

=== Expected Output ===
[Bullet list of all deliverables and outputs that will be produced]

=== Completion Criteria ===
[Checklist of criteria that must be met for task completion]

Make the plan practical, actionable, and specific to the task content. Include relevant technical details, tools, and best practices. If the task involves web scraping, data processing, analysis, or automation, include appropriate technical steps.

Return ONLY the structured plan without any additional commentary."""

    def _format_gemini_response(self, response_text: str, task_name: str) -> str:
        """Format the Gemini response into the standard plan format."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        header = f"""=== AI EXECUTION PLAN ===
Generated: {timestamp}
Task: {task_name}

"""

        # Ensure all required sections exist
        plan = response_text

        # Add missing sections with defaults
        if "=== Objective ===" not in plan:
            plan = "=== Objective ===\nComplete the specified task with proper execution and documentation.\n\n" + plan

        if "=== Steps ===" not in plan:
            plan = plan + "\n\n=== Steps ===\n1. Analyze task requirements\n2. Execute systematically\n3. Verify results\n4. Document completion"

        if "=== Expected Output ===" not in plan:
            plan = plan + "\n\n=== Expected Output ===\n• Task-specific deliverables\n• Completion documentation\n• Logs/app.log - Execution log"

        if "=== Completion Criteria ===" not in plan:
            plan = plan + "\n\n=== Completion Criteria ===\n✓ All required outputs generated and saved\n✓ Task file moved to Done folder\n✓ Actions logged to Logs/app.log\n✓ Plan saved to Plans/ folder"

        # Add AI Analysis Notes section
        footer = """
=== AI Analysis Notes ===
- Generated by: Google Gemini AI
- Model: {model}
- Confidence Score: HIGH

---
AI Employee System | Autonomous Task Execution
""".format(model=self.model_name)

        return header + plan + footer

    def _generate_fallback_plan(self, task: str, task_name: str) -> str:
        """Generate plan using template-based approach when API is unavailable."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        analysis = self._analyze_task(task)

        header = f"""=== AI EXECUTION PLAN ===
Generated: {timestamp}
Task: {task_name}
Complexity: {analysis['complexity'].upper()}
(Fallback Mode - Gemini API unavailable)
"""

        # Get template-specific content
        template = analysis['primary_type']['template']

        if template == 'web_scraping':
            objective = self._get_scraping_objective(task, analysis)
            steps = self._get_scraping_steps(analysis)
            output = self._get_scraping_output()
        elif template == 'analysis':
            objective = self._get_analysis_objective(task)
            steps = self._get_analysis_steps()
            output = self._get_analysis_output()
        elif template == 'summarization':
            objective = self._get_summarize_objective(task)
            steps = self._get_summarize_steps()
            output = self._get_summarize_output()
        elif template == 'automation':
            objective = self._get_automation_objective(task)
            steps = self._get_automation_steps()
            output = self._get_automation_output()
        elif template == 'data_processing':
            objective = self._get_data_objective(task)
            steps = self._get_data_steps()
            output = self._get_data_output()
        elif template == 'file_operation':
            objective = self._get_file_objective(task)
            steps = self._get_file_steps()
            output = self._get_file_output()
        elif template == 'report_generation':
            objective = self._get_report_objective(task)
            steps = self._get_report_steps()
            output = self._get_report_output()
        else:
            objective = self._get_general_objective(task)
            steps = self._get_general_steps()
            output = self._get_general_output()

        plan = f"""{header}

=== Objective ===
{objective}

=== Steps ===
{steps}

=== Expected Output ===
{output}

=== Completion Criteria ===
✓ All required outputs generated and saved
✓ Task file moved to Done folder
✓ Actions logged to Logs/app.log
✓ Plan saved to Plans/ folder

=== AI Analysis Notes ===
- Detected Task Type: {analysis['primary_type']['type']}
- URLs Found: {len(analysis['urls'])}
- Requirements Identified: {len(analysis['requirements'])}
- Mode: FALLBACK (Template-based)

---
AI Employee System | Autonomous Task Execution
"""

        return plan

    def _analyze_task(self, task_content: str) -> Dict:
        """Analyze task content to determine type and requirements."""
        TASK_PATTERNS = {
            'scraping': {
                'keywords': ['scrape', 'scraping', 'extract', 'website', 'web', 'url', 'http', 'html', 'parse'],
                'plan_template': 'web_scraping'
            },
            'analysis': {
                'keywords': ['analyze', 'analysis', 'investigate', 'research', 'study', 'examine', 'review'],
                'plan_template': 'analysis'
            },
            'summarize': {
                'keywords': ['summarize', 'summary', 'brief', 'overview', 'condense', 'abstract'],
                'plan_template': 'summarization'
            },
            'automation': {
                'keywords': ['automate', 'automation', 'script', 'batch', 'scheduled', 'recurring'],
                'plan_template': 'automation'
            },
            'data_processing': {
                'keywords': ['process', 'transform', 'convert', 'format', 'json', 'csv', 'data'],
                'plan_template': 'data_processing'
            },
            'file_operation': {
                'keywords': ['file', 'document', 'read', 'write', 'save', 'copy', 'move', 'delete'],
                'plan_template': 'file_operation'
            },
            'report': {
                'keywords': ['report', 'document', 'generate', 'create', 'compile'],
                'plan_template': 'report_generation'
            }
        }

        content_lower = task_content.lower()
        detected_types = []

        for task_type, config in TASK_PATTERNS.items():
            score = sum(1 for keyword in config['keywords'] if keyword in content_lower)
            if score > 0:
                detected_types.append({
                    'type': task_type,
                    'score': score,
                    'template': config['plan_template']
                })

        detected_types.sort(key=lambda x: x['score'], reverse=True)
        urls = self._extract_urls(task_content)
        requirements = self._extract_requirements(task_content)

        word_count = len(task_content.split())
        if word_count < 50:
            complexity = 'simple'
        elif word_count < 200:
            complexity = 'medium'
        else:
            complexity = 'complex'

        return {
            'primary_type': detected_types[0] if detected_types else {'type': 'general', 'template': 'general'},
            'all_types': detected_types,
            'urls': urls,
            'requirements': requirements,
            'complexity': complexity
        }

    def _extract_urls(self, content: str) -> List[str]:
        """Extract URLs from content."""
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, content, re.IGNORECASE)
        return urls

    def _extract_requirements(self, content: str) -> List[str]:
        """Extract numbered or bulleted requirements."""
        requirements = []
        numbered = re.findall(r'\d+\.\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
        requirements.extend(numbered)
        bullets = re.findall(r'[-*•]\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
        requirements.extend(bullets)
        return requirements[:10]

    # ========== OBJECTIVE TEMPLATES ==========

    def _get_scraping_objective(self, task: str, analysis: Dict) -> str:
        urls = analysis['urls']
        if urls:
            return f"Extract structured data from the specified website(s) and save in multiple formats for further processing.\n\nTarget URL(s):\n" + "\n".join(f"  • {url}" for url in urls)
        return "Extract structured data from the specified website and save in multiple formats."

    def _get_analysis_objective(self, task: str) -> str:
        return "Perform comprehensive analysis of the given subject, identify key patterns and insights, and document findings in a structured format."

    def _get_summarize_objective(self, task: str) -> str:
        return "Create a concise summary that captures the essential information while maintaining clarity and accuracy."

    def _get_automation_objective(self, task: str) -> str:
        return "Design and implement an automated workflow to handle repetitive tasks efficiently with minimal manual intervention."

    def _get_data_objective(self, task: str) -> str:
        return "Process and transform data into the required format, ensuring data integrity and proper structure."

    def _get_file_objective(self, task: str) -> str:
        return "Perform the specified file operations with proper error handling and logging."

    def _get_report_objective(self, task: str) -> str:
        return "Generate a comprehensive report with all required sections, data visualizations, and actionable insights."

    def _get_general_objective(self, task: str) -> str:
        return "Execute the task systematically with proper planning, error handling, and documentation."

    # ========== STEPS TEMPLATES ==========

    def _get_scraping_steps(self, analysis: Dict) -> str:
        urls = analysis['urls']
        target_url = urls[0] if urls else "target website"

        return f"""1. Initialize browser automation (Playwright)
   - Launch headless Chromium browser
   - Configure viewport and user agent
   - Set appropriate timeouts

2. Navigate to target website
   - Load URL: {target_url}
   - Wait for page to fully load
   - Handle any cookies/consent dialogs

3. Extract content structure
   - Parse all H1 headings (main titles)
   - Parse all H2 headings (sections)
   - Parse all H3 headings (subsections)
   - Extract all paragraph text
   - Collect relevant links and metadata

4. Process extracted data
   - Clean and normalize text content
   - Remove duplicates and empty entries
   - Structure data in hierarchical format

5. Save outputs in multiple formats
   - output_data.txt: Human-readable format
   - summary.txt: Condensed overview with statistics
   - data.json: Structured JSON for programmatic access

6. Verify and log results
   - Confirm all files created successfully
   - Log extraction statistics
   - Move task to Done folder"""

    def _get_analysis_steps(self) -> str:
        return """1. Gather and review all available information
   - Read task requirements thoroughly
   - Identify key questions to answer
   - List available data sources

2. Perform systematic analysis
   - Break down complex elements
   - Identify patterns and relationships
   - Compare against known benchmarks

3. Document findings
   - Create structured analysis report
   - Include supporting evidence
   - Highlight key insights

4. Validate conclusions
   - Cross-reference with source material
   - Check for logical consistency
   - Identify any limitations

5. Prepare final deliverables
   - Format report for readability
   - Add executive summary
   - Save to appropriate location"""

    def _get_summarize_steps(self) -> str:
        return """1. Read and comprehend source material
   - Identify main themes and key points
   - Note important facts and figures
   - Mark critical conclusions

2. Extract essential information
   - Filter out redundant content
   - Keep only high-value information
   - Preserve original meaning

3. Draft summary
   - Write concise paragraphs
   - Use clear, simple language
   - Maintain logical flow

4. Review and refine
   - Check accuracy against source
   - Ensure completeness
   - Optimize for readability

5. Finalize and save
   - Format for presentation
   - Add metadata (source, date)
   - Save to output location"""

    def _get_automation_steps(self) -> str:
        return """1. Analyze the workflow to automate
   - Map current manual process
   - Identify automation opportunities
   - Define success criteria

2. Design automation solution
   - Select appropriate tools
   - Plan error handling
   - Define logging requirements

3. Implement automation script
   - Write clean, modular code
   - Add configuration options
   - Include documentation

4. Test thoroughly
   - Run test scenarios
   - Verify edge cases
   - Confirm error handling

5. Deploy and monitor
   - Set up scheduled execution
   - Configure notifications
   - Monitor performance"""

    def _get_data_steps(self) -> str:
        return """1. Understand data requirements
   - Review input format specifications
   - Identify output format needs
   - Note any transformation rules

2. Load and validate input data
   - Read source files/APIs
   - Validate data structure
   - Handle missing values

3. Transform data
   - Apply required transformations
   - Convert data types
   - Restructure as needed

4. Validate output
   - Check data integrity
   - Verify format compliance
   - Run quality checks

5. Export results
   - Save in required formats
   - Document transformations
   - Archive source data"""

    def _get_file_steps(self) -> str:
        return """1. Locate source files
   - Scan specified directories
   - Verify file existence
   - Check permissions

2. Validate file contents
   - Read file data
   - Verify format/encoding
   - Check for corruption

3. Perform requested operation
   - Execute file operation
   - Handle errors gracefully
   - Log all actions

4. Verify results
   - Confirm operation success
   - Check destination files
   - Validate integrity

5. Clean up and report
   - Remove temporary files
   - Generate status report
   - Update task status"""

    def _get_report_steps(self) -> str:
        return """1. Define report structure
   - Identify required sections
   - Determine data sources
   - Plan visualizations

2. Gather content
   - Collect relevant data
   - Research background info
   - Compile statistics

3. Write report sections
   - Executive summary
   - Main body with findings
   - Conclusions and recommendations

4. Add visualizations
   - Create charts/graphs
   - Format tables
   - Add captions

5. Finalize report
   - Proofread content
   - Format consistently
   - Export to required formats"""

    def _get_general_steps(self) -> str:
        return """1. Analyze task requirements
   - Read task description carefully
   - Identify key objectives
   - Note any constraints

2. Plan execution approach
   - Break into manageable steps
   - Identify required resources
   - Plan for error handling

3. Execute systematically
   - Follow planned steps
   - Monitor progress
   - Adapt as needed

4. Verify results
   - Check against requirements
   - Validate outputs
   - Document any issues

5. Complete and log
   - Save all outputs
   - Update task status
   - Log completion"""

    # ========== OUTPUT TEMPLATES ==========

    def _get_scraping_output(self) -> str:
        return """• output_data.txt - Complete extracted content with headings and paragraphs
• summary.txt - Statistical overview and key topics
• data.json - Structured JSON with metadata, headings, paragraphs, and links
• Logs/app.log - Detailed execution log with timestamps"""

    def _get_analysis_output(self) -> str:
        return """• analysis_report.md - Comprehensive analysis document
• key_findings.txt - Bullet-point summary of main insights
• data.json - Structured findings with supporting evidence
• Logs/app.log - Execution log"""

    def _get_summarize_output(self) -> str:
        return """• summary.txt - Concise summary of source material
• key_points.txt - Bullet-point highlights
• metadata.json - Source information and statistics
• Logs/app.log - Execution log"""

    def _get_automation_output(self) -> str:
        return """• automation_script.py - Executable automation code
• config.json - Configuration file
• README.md - Usage documentation
• Logs/app.log - Execution log"""

    def _get_data_output(self) -> str:
        return """• processed_data.json - Transformed data in JSON format
• data_quality_report.txt - Validation results
• transformation_log.csv - Record of all transformations
• Logs/app.log - Execution log"""

    def _get_file_output(self) -> str:
        return """• Operation status report
• File manifest (if applicable)
• Error log (if any errors occurred)
• Logs/app.log - Execution log"""

    def _get_report_output(self) -> str:
        return """• final_report.pdf - Formatted report document
• executive_summary.txt - One-page summary
• data_appendix.json - Supporting data
• Logs/app.log - Execution log"""

    def _get_general_output(self) -> str:
        return """• Task-specific outputs as required
• Completion status documentation
• Logs/app.log - Detailed execution log"""

    def save_plan(self, task: str, plan: str) -> str:
        """
        Save the generated plan to the Plans folder.

        Args:
            task: The task content (used for filename)
            plan: The plan content to save

        Returns:
            Path to the saved plan file
        """
        try:
            plans_dir = Path("Plans")
            plans_dir.mkdir(parents=True, exist_ok=True)

            task_name = task.split('\n')[0][:50] if task else "task"
            task_name = re.sub(r'[^a-zA-Z0-9_-]', '_', task_name)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            plan_filename = f"PLAN_{task_name}_{timestamp}.md"
            plan_path = plans_dir / plan_filename

            with open(plan_path, "w", encoding="utf-8") as f:
                f.write(plan)

            logger.info(f"Plan saved: {plan_path}")
            return str(plan_path)

        except Exception as e:
            logger.error(f"Error saving plan: {str(e)}")
            return ""


# Global agent instance
_agent: Optional[GeminiAgent] = None


def get_agent() -> GeminiAgent:
    """Get or create the global agent instance."""
    global _agent
    if _agent is None:
        _agent = GeminiAgent()
    return _agent
