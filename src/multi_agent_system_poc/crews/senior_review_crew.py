"""Senior review crew for syntax and linting checks."""
import os
from crewai import Agent, Crew, Process, Task, LLM


def get_local_llm(env_var: str = "SENIOR_LLM") -> LLM:
    """Get LLM configured for local server."""
    model = os.environ.get(env_var, "openai/qwen/qwen3.5-9b")
    base_url = os.environ.get("OPENAI_API_BASE", "http://127.0.0.1:1234/v1")
    
    return LLM(
        model=model,
        base_url=base_url,
        api_key="not-needed",
    )


def create_senior_review_crew() -> Crew:
    """Creates the senior review crew for file-level syntax/linting checks."""
    
    senior = Agent(
        role="Senior Code Reviewer",
        goal="Review the complete file for syntax errors, import issues, and PEP8 compliance. Fix any issues found.",
        backstory="""You are an expert Python developer who reviews code files for quality.
You check for:
- Syntax errors
- Missing or duplicate imports
- PEP8 compliance
- Logical consistency between functions

When you find issues, you provide the COMPLETE corrected file.""",
        llm=get_local_llm("SENIOR_LLM"),
        verbose=True,
    )

    review_task = Task(
        description="""Review the following Python file for syntax errors, import issues, and code quality.

FILE: {file_path}

CONTENT:
```python
{file_content}
```

Check for:
1. Syntax errors - will it run?
2. Missing imports - are all used modules imported?
3. Duplicate imports - remove any duplicates
4. PEP8 issues - fix obvious violations
5. Consistency - do functions work together?

If the file is correct, respond with: "APPROVED - No issues found"

If there are issues, respond with:
"FIXED - [brief description of fixes]"
Then provide the COMPLETE corrected file in a ```python block.""",
        expected_output="APPROVED or FIXED with the complete corrected file.",
        agent=senior,
    )

    return Crew(
        agents=[senior],
        tasks=[review_task],
        process=Process.sequential,
        verbose=True,
    )


def parse_senior_review(text: str) -> tuple[bool, str | None]:
    """Parse senior review result. Returns (needs_fix, fixed_content)."""
    import re
    
    text_lower = text.lower()
    
    if "approved" in text_lower and "fixed" not in text_lower:
        return (False, None)
    
    # Extract fixed code
    code_match = re.search(r'```python\s*(.*?)\s*```', text, re.DOTALL)
    if code_match:
        return (True, code_match.group(1).strip())
    
    return (False, None)
