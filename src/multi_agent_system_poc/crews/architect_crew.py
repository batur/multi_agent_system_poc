"""Architect crew for splitting project spec into atomic tasks."""
import os
import json
import re
from crewai import Agent, Crew, Process, Task, LLM
from pydantic import BaseModel


class CodingTask(BaseModel):
    """A single atomic coding task."""
    task_number: int
    function_name: str
    file_path: str
    signature: str
    description: str
    dependencies: list[str] = []
    
    def __init__(self, **data):
        # Convert int dependencies to strings
        if "dependencies" in data and data["dependencies"]:
            data["dependencies"] = [str(d) for d in data["dependencies"]]
        super().__init__(**data)


class TaskBreakdown(BaseModel):
    """List of atomic coding tasks from the architect."""
    tasks: list[CodingTask]


def get_local_llm(env_var: str = "SENIOR_LLM") -> LLM:
    """Get LLM configured for local server."""
    model = os.environ.get(env_var, "openai/qwen/qwen3.5-9b")
    base_url = os.environ.get("OPENAI_API_BASE", "http://127.0.0.1:1234/v1")
    
    return LLM(
        model=model,
        base_url=base_url,
        api_key="not-needed",
    )


def parse_tasks_from_text(text: str) -> TaskBreakdown:
    """Parse task breakdown from LLM text output."""
    tasks = []
    
    # Debug: save raw output
    import os
    os.makedirs("output", exist_ok=True)
    with open("output/architect_raw_output.txt", "w") as f:
        f.write(text)
    print(f"\n[DEBUG] Saved raw architect output to output/architect_raw_output.txt")
    print(f"[DEBUG] Output length: {len(text)} chars")
    print(f"[DEBUG] First 500 chars: {text[:500]}")
    
    # Try to find JSON block (various formats)
    json_patterns = [
        r'```json\s*(.*?)\s*```',
        r'```\s*([\[\{].*?[\]\}])\s*```',
        r'(\[\s*\{.*?\}\s*\])',  # Bare JSON array
    ]
    
    for pattern in json_patterns:
        json_match = re.search(pattern, text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(1))
                if isinstance(data, dict) and "tasks" in data:
                    return TaskBreakdown(**data)
                elif isinstance(data, list):
                    return TaskBreakdown(tasks=[CodingTask(**t) for t in data])
            except (json.JSONDecodeError, ValueError) as e:
                print(f"[DEBUG] JSON parse failed: {e}")
                continue
    
    # Fallback: parse structured text format
    # Look for patterns like "1. Function: name" or "Task 1:" etc.
    task_blocks = re.split(r'\n(?=\d+[\.\):]|\n(?:Task|TASK)\s*\d+)', text)
    
    for block in task_blocks:
        if not block.strip():
            continue
            
        # Extract task number
        num_match = re.search(r'^(\d+)', block)
        if not num_match:
            continue
        task_num = int(num_match.group(1))
        
        # Extract function name
        func_match = re.search(r'(?:Function|function|Name|name)[:\s]+[`]?(\w+)[`]?', block)
        func_name = func_match.group(1) if func_match else f"task_{task_num}"
        
        # Extract file path
        file_match = re.search(r'(?:File|file|Path|path)[:\s]+[`]?([\w/\._]+)[`]?', block)
        file_path = file_match.group(1) if file_match else "todo_cli/main.py"
        
        # Extract signature
        sig_match = re.search(r'(?:Signature|signature)[:\s]+[`]?([^\n`]+)[`]?', block)
        if not sig_match:
            sig_match = re.search(r'(def\s+\w+\([^)]*\)[^:]*:?)', block)
        signature = sig_match.group(1).strip() if sig_match else f"def {func_name}()"
        
        # Extract description
        desc_match = re.search(r'(?:Description|description)[:\s]+([^\n]+)', block)
        description = desc_match.group(1).strip() if desc_match else block[:100]
        
        tasks.append(CodingTask(
            task_number=task_num,
            function_name=func_name,
            file_path=file_path,
            signature=signature,
            description=description,
            dependencies=[],
        ))
    
    if tasks:
        print(f"[DEBUG] Parsed {len(tasks)} tasks from text format")
        return TaskBreakdown(tasks=tasks)
    
    # Last resort: create placeholder with raw output reference
    print("[DEBUG] Failed to parse any tasks - check output/architect_raw_output.txt")
    tasks.append(CodingTask(
        task_number=1,
        function_name="parse_failed",
        file_path="error.py",
        signature="def parse_failed() -> None",
        description="Failed to parse architect output. Check output/architect_raw_output.txt",
        dependencies=[],
    ))
    
    return TaskBreakdown(tasks=tasks)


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
        llm=get_local_llm("SENIOR_LLM"),
        verbose=True,
    )

    breakdown_task = Task(
        description="""Read the following technical specification document and split it into atomic coding tasks.

SPECIFICATION:
{project_spec}

Output your response as a JSON array with this format:
```json
[
  {{"task_number": 1, "function_name": "create_task", "file_path": "todo_cli/models.py", "signature": "def create_task(description: str) -> Task", "description": "Creates a new Task with UUID and timestamp", "dependencies": []}},
  ...
]
```

Create 8-12 tasks, each describing ONE function to implement.""",
        expected_output="A JSON array of atomic coding tasks, ordered by dependency.",
        agent=architect,
    )

    return Crew(
        agents=[architect],
        tasks=[breakdown_task],
        process=Process.sequential,
        verbose=True,
    )
