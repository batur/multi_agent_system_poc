"""Developer crew for implementing a single coding task."""
import os
from crewai import Agent, Crew, Process, Task, LLM


def get_local_llm(env_var: str = "JUNIOR_LLM") -> LLM:
    """Get LLM configured for local server."""
    model = os.environ.get(env_var, "openai/qwen/qwen3.5-9b")
    base_url = os.environ.get("OPENAI_API_BASE", "http://127.0.0.1:1234/v1")
    
    return LLM(
        model=model,
        base_url=base_url,
        api_key="not-needed",
    )


def create_developer_crew(llm: str | None = None) -> Crew:
    """Creates the developer crew for implementing ONE task at a time.
    
    Args:
        llm: Optional LLM string override (e.g., "ollama/qwen3.5:9b")
    """
    
    # Use provided LLM or get from environment
    if llm:
        llm_config = LLM(
            model=llm,
            base_url=os.environ.get("OPENAI_API_BASE", "http://127.0.0.1:1234/v1"),
            api_key="not-needed",
        )
    else:
        llm_config = get_local_llm("JUNIOR_LLM")
    
    junior = Agent(
        role="Local Junior Developer",
        goal="Implement clean, functional Python code for the SINGLE task provided. Focus on ONE function only, max 15 lines.",
        backstory="""You are a precise and fast coder. You excel at taking a single, well-defined 
function description and turning it into working code. You adhere strictly to PEP8 standards.

CONSTRAINT: You work on limited hardware. Keep your response SHORT and focused:
- Implement ONLY the one function requested
- No explanations beyond a brief docstring
- Max 15 lines of code""",
        llm=llm_config,
        verbose=True,
        max_iter=10,
        max_execution_time=300,
        max_retry_limit=2,
    )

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
