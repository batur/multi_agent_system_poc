"""Architect crew for splitting project spec into atomic tasks."""
from crewai import Agent, Crew, Process, Task, LLM
from pydantic import BaseModel


class CodingTask(BaseModel):
    """A single atomic coding task."""
    task_number: int
    function_name: str
    file_path: str
    signature: str
    description: str
    dependencies: list[str]


class TaskBreakdown(BaseModel):
    """List of atomic coding tasks from the architect."""
    tasks: list[CodingTask]


def create_architect_crew() -> Crew:
    """Creates the architect crew for task breakdown."""
    
    architect = Agent(
        role="Senior Software Architect",
        goal="Read the provided technical specification and split it into small, atomic coding tasks. Each task must be a SINGLE function (max 15 lines).",
        backstory="""You are an expert at breaking down specifications into bite-sized tasks. 
You read the complete spec and create a prioritized list of coding tasks, each one small 
enough for a junior developer on limited hardware to complete in under 5 minutes.

RULES:
- Each task = ONE function only
- Include exact function signature and expected behavior
- Order tasks by dependency (models first, then storage, then commands, then main)""",
        verbose=True,
    )

    breakdown_task = Task(
        description="""Read the following technical specification document and split it into atomic coding tasks.

SPECIFICATION:
{project_spec}

Create a numbered list of coding tasks. Each task should specify:
1. Function name and file location
2. Function signature with type hints  
3. Brief description of what it does
4. Any dependencies on other tasks (by task number)""",
        expected_output="A structured list of 8-12 atomic coding tasks, ordered by dependency. Each task describes ONE function to implement.",
        agent=architect,
        output_pydantic=TaskBreakdown,
    )

    return Crew(
        agents=[architect],
        tasks=[breakdown_task],
        process=Process.sequential,
        verbose=True,
    )
