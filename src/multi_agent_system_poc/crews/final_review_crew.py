"""Final review crew for project completion check and README generation."""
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


def create_final_review_crew() -> Crew:
    """Creates the final review crew for project completion."""
    
    senior = Agent(
        role="Senior Project Lead",
        goal="Review the completed project, verify all tasks are done, and create comprehensive documentation.",
        backstory="""You are a senior project lead responsible for final quality assurance.
You review the entire project to ensure:
- All planned tasks were implemented
- Code files are complete and functional
- Documentation is clear and helpful

You create professional README files that help users understand and use the project.""",
        llm=get_local_llm("SENIOR_LLM"),
        verbose=True,
    )

    final_review_task = Task(
        description="""Review the completed project and create a README.md file.

ORIGINAL SPECIFICATION:
{project_spec}

IMPLEMENTED TASKS:
{completed_tasks}

GENERATED FILES:
{file_list}

FILE CONTENTS:
{file_contents}

Your tasks:
1. Verify all required functionality from the spec was implemented
2. Note any missing features or issues
3. Create a comprehensive README.md that includes:
   - Project title and description
   - Features list
   - Installation instructions
   - Usage examples (with actual CLI commands)
   - Project structure
   - Any known limitations

Output the complete README.md content in a ```markdown block.""",
        expected_output="A complete README.md file content in markdown format.",
        agent=senior,
    )

    return Crew(
        agents=[senior],
        tasks=[final_review_task],
        process=Process.sequential,
        verbose=True,
    )


def parse_readme_content(text: str) -> str:
    """Extract README content from LLM output."""
    import re
    
    # Try markdown block
    match = re.search(r'```markdown\s*(.*?)\s*```', text, re.DOTALL)
    if match:
        return match.group(1).strip()
    
    # Try generic code block
    match = re.search(r'```\s*(.*?)\s*```', text, re.DOTALL)
    if match:
        return match.group(1).strip()
    
    # Try to find README-like content (starts with #)
    match = re.search(r'(#\s+.+)', text, re.DOTALL)
    if match:
        return match.group(1).strip()
    
    return text.strip()
