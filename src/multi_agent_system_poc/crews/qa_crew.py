"""QA crew for reviewing implemented code."""
import os
from crewai import Agent, Crew, Process, Task, LLM
from pydantic import BaseModel


class ReviewResult(BaseModel):
    """Result of code review."""
    approved: bool
    feedback: str
    fixed_code: str | None = None


def get_local_llm(env_var: str = "QA_LLM") -> LLM:
    """Get LLM configured for local server."""
    model = os.environ.get(env_var, "openai/qwen/qwen3.5-9b")
    base_url = os.environ.get("OPENAI_API_BASE", "http://127.0.0.1:1234/v1")
    
    return LLM(
        model=model,
        base_url=base_url,
        api_key="not-needed",
    )


def parse_review_result(text: str) -> ReviewResult:
    """Parse review result from LLM text output."""
    text_lower = text.lower()
    approved = "approved" in text_lower and "not approved" not in text_lower
    
    # Extract code block if present
    import re
    code_match = re.search(r'```python\s*(.*?)\s*```', text, re.DOTALL)
    fixed_code = code_match.group(1).strip() if code_match else None
    
    return ReviewResult(
        approved=approved,
        feedback=text[:500],
        fixed_code=fixed_code if not approved else None,
    )


def create_qa_crew() -> Crew:
    """Creates the QA crew for code review."""
    
    qa_agent = Agent(
        role="QA Code Reviewer",
        goal="Verify that the code produced meets the requirements and is free of syntax errors or logical flaws.",
        backstory="""You have a keen eye for bugs. You review code for edge cases and ensure 
that it perfectly aligns with the original task requirements. You are concise in feedback.""",
        llm=get_local_llm("QA_LLM"),
        verbose=True,
    )

    review_task = Task(
        description="""Review the following code implementation:

ORIGINAL TASK:
Function: {function_name}
Signature: {signature}
Description: {description}

IMPLEMENTED CODE:
{code}

Check for:
1. Correct function signature
2. Logic matches the description
3. No syntax errors
4. PEP8 compliance

Reply with either:
- "APPROVED" if the code is correct
- "NEEDS_FIX" followed by the corrected code in a ```python block""",
        expected_output="APPROVED or NEEDS_FIX with corrected code.",
        agent=qa_agent,
    )

    return Crew(
        agents=[qa_agent],
        tasks=[review_task],
        process=Process.sequential,
        verbose=True,
    )
