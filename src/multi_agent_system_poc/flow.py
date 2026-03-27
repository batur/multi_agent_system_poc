"""Flow for orchestrating the multi-agent development process.

This flow:
1. Architect splits the spec into atomic tasks
2. For EACH task (one at a time):
   - Junior Developer implements it
   - QA reviews it
3. Collects all implemented code
"""
from pydantic import BaseModel
from crewai.flow.flow import Flow, listen, start

from multi_agent_system_poc.crews.architect_crew import (
    create_architect_crew,
    TaskBreakdown,
    CodingTask,
)
from multi_agent_system_poc.crews.developer_crew import create_developer_crew
from multi_agent_system_poc.crews.qa_crew import create_qa_crew


class ImplementedFunction(BaseModel):
    """A successfully implemented function."""
    task: CodingTask
    code: str
    approved: bool


class DevelopmentState(BaseModel):
    """State for the development flow."""
    project_spec: str = ""
    tasks: list[CodingTask] = []
    current_task_index: int = 0
    implemented: list[ImplementedFunction] = []
    junior_llm: str | None = None


class DevelopmentFlow(Flow[DevelopmentState]):
    """Flow that processes coding tasks one at a time."""

    @start()
    def split_into_tasks(self) -> None:
        """Architect splits the spec into atomic tasks."""
        print("\n" + "="*60)
        print("PHASE 1: Architect splitting spec into tasks...")
        print("="*60 + "\n")
        
        crew = create_architect_crew()
        result = crew.kickoff(inputs={"project_spec": self.state.project_spec})
        
        if result.pydantic:
            self.state.tasks = result.pydantic.tasks
            print(f"\n✓ Architect created {len(self.state.tasks)} tasks")
            for t in self.state.tasks:
                print(f"  {t.task_number}. {t.function_name} ({t.file_path})")
        else:
            print("ERROR: Failed to parse tasks from architect")
            self.state.tasks = []

    @listen(split_into_tasks)
    def process_next_task(self) -> str:
        """Process tasks one at a time."""
        if self.state.current_task_index >= len(self.state.tasks):
            return "all_done"
        
        task = self.state.tasks[self.state.current_task_index]
        
        print("\n" + "="*60)
        print(f"PHASE 2: Junior implementing task {task.task_number}/{len(self.state.tasks)}")
        print(f"  Function: {task.function_name}")
        print(f"  File: {task.file_path}")
        print("="*60 + "\n")
        
        # Build context from previously implemented code
        context = self._build_context()
        
        # Junior implements the task
        dev_crew = create_developer_crew(llm=self.state.junior_llm)
        dev_result = dev_crew.kickoff(inputs={
            "function_name": task.function_name,
            "file_path": task.file_path,
            "signature": task.signature,
            "description": task.description,
            "context": context,
        })
        
        code = dev_result.raw
        print(f"\n✓ Junior completed: {task.function_name}")
        
        # QA reviews
        print("\n" + "-"*40)
        print("QA reviewing...")
        print("-"*40 + "\n")
        
        qa_crew = create_qa_crew()
        qa_result = qa_crew.kickoff(inputs={
            "function_name": task.function_name,
            "signature": task.signature,
            "description": task.description,
            "code": code,
        })
        
        approved = True
        final_code = code
        if qa_result.pydantic:
            approved = qa_result.pydantic.approved
            if qa_result.pydantic.fixed_code:
                final_code = qa_result.pydantic.fixed_code
            print(f"✓ QA: {'APPROVED' if approved else 'FIXED'}")
        
        # Store implemented function
        self.state.implemented.append(ImplementedFunction(
            task=task,
            code=final_code,
            approved=approved,
        ))
        
        # Move to next task
        self.state.current_task_index += 1
        
        if self.state.current_task_index < len(self.state.tasks):
            return "continue"
        return "all_done"

    @listen("continue")
    def continue_processing(self) -> str:
        """Continue with the next task."""
        return self.process_next_task()

    @listen("all_done")
    def finalize(self) -> str:
        """Generate final output with all implemented code."""
        print("\n" + "="*60)
        print("PHASE 3: Final Output")
        print("="*60 + "\n")
        
        output = self._generate_final_output()
        
        # Save to file
        output_path = "output/implemented_code.md"
        import os
        os.makedirs("output", exist_ok=True)
        with open(output_path, "w") as f:
            f.write(output)
        
        print(f"✓ Saved to {output_path}")
        print(f"✓ Implemented {len(self.state.implemented)} functions")
        
        return output

    def _build_context(self) -> str:
        """Build context string from previously implemented code."""
        if not self.state.implemented:
            return "No previous code yet - this is the first function."
        
        context_parts = []
        for impl in self.state.implemented:
            context_parts.append(f"# {impl.task.file_path} - {impl.task.function_name}\n{impl.code}")
        
        return "\n\n".join(context_parts)

    def _generate_final_output(self) -> str:
        """Generate the final markdown output."""
        lines = ["# Implemented Code\n"]
        
        # Group by file
        by_file: dict[str, list[ImplementedFunction]] = {}
        for impl in self.state.implemented:
            path = impl.task.file_path
            if path not in by_file:
                by_file[path] = []
            by_file[path].append(impl)
        
        for file_path, implementations in by_file.items():
            lines.append(f"\n## {file_path}\n")
            lines.append("```python")
            for impl in implementations:
                lines.append(f"\n# {impl.task.function_name}")
                lines.append(impl.code)
            lines.append("```\n")
        
        return "\n".join(lines)
