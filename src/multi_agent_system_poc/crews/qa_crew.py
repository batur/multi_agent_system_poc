"""QA crew for reviewing implemented code."""
from crewai import Agent, Crew, Process, Task
from pydantic import BaseModel


class ReviewResult(BaseModel):
    """Result of code review."""
    approved: bool
    feedback: str
    fixed_code: str | None = None


def create_qa_crew() -> Crew:
    """Creates the QA crew for code review."""
    
    qa_agent = Agent(
        role="QA Code Reviewer",
        goal="Verify that the code produced meets the requirements and is free of syntax errors or logical flaws.",
        backstory="""You have a keen eye for bugs. You review code for edge cases and ensure 
that it perfectly aligns with the original task requirements. You are concise in feedback.""",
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

If there are issues, provide the corrected code.""",
        expected_output="Review result: APPROVED or NEEDS_FIX with specific feedback and corrected code if needed.",
        agent=qa_agent,
        output_pydantic=ReviewResult,
    )

    return Crew(
        agents=[qa_agent],
        tasks=[review_task],
        process=Process.sequential,
        verbose=True,
    )
