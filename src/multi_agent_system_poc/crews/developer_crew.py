"""Developer crew for implementing a single coding task."""
from crewai import Agent, Crew, Process, Task


def create_developer_crew(llm: str | None = None) -> Crew:
    """Creates the developer crew for implementing ONE task at a time.
    
    Args:
        llm: Optional LLM string for the junior developer (e.g., "ollama/qwen3.5:9b")
    """
    
    junior_config = {
        "role": "Local Junior Developer",
        "goal": "Implement clean, functional Python code for the SINGLE task provided. Focus on ONE function only, max 15 lines.",
        "backstory": """You are a precise and fast coder. You excel at taking a single, well-defined 
function description and turning it into working code. You adhere strictly to PEP8 standards.

CONSTRAINT: You work on limited hardware. Keep your response SHORT and focused:
- Implement ONLY the one function requested
- No explanations beyond a brief docstring
- Max 15 lines of code""",
        "verbose": True,
        "max_iter": 10,
        "max_execution_time": 300,
        "max_retry_limit": 2,
    }
    
    if llm:
        junior_config["llm"] = llm
    
    junior = Agent(**junior_config)

    coding_task = Task(
        description="""Implement the following SINGLE coding task:

TASK:
Function: {function_name}
File: {file_path}
Signature: {signature}
Description: {description}

CONTEXT (previously implemented code you can reference):
{context}

Write ONLY the code for this ONE function. Keep it under 15 lines.""",
        expected_output="The Python code for the requested function, ready to be added to the file.",
        agent=junior,
    )

    return Crew(
        agents=[junior],
        tasks=[coding_task],
        process=Process.sequential,
        verbose=True,
    )
