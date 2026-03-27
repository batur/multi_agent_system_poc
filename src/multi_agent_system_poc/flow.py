"""Flow for orchestrating the multi-agent development process.

This flow:
1. Architect splits the spec into atomic tasks
2. For EACH task (one at a time):
   - Junior Developer implements it
   - QA reviews it
3. Collects all implemented code
"""
import os
from pydantic import BaseModel
from crewai.flow.flow import Flow, listen, start

from multi_agent_system_poc.crews.architect_crew import (
    create_architect_crew,
    parse_tasks_from_text,
    TaskBreakdown,
    CodingTask,
)
from multi_agent_system_poc.crews.developer_crew import create_developer_crew
from multi_agent_system_poc.crews.qa_crew import create_qa_crew, parse_review_result
from multi_agent_system_poc.crews.senior_review_crew import create_senior_review_crew, parse_senior_review
from multi_agent_system_poc.crews.final_review_crew import create_final_review_crew, parse_readme_content


class ImplementedFunction(BaseModel):
    """A successfully implemented function."""
    task: CodingTask
    code: str
    approved: bool


class DevelopmentState(BaseModel):
    """State for the development flow."""
    project_spec: str = ""
    tasks: list[CodingTask] = []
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
        
        # Parse tasks from raw text output (LM Studio doesn't support structured output)
        breakdown = parse_tasks_from_text(result.raw)
        self.state.tasks = breakdown.tasks
        
        print(f"\n✓ Architect created {len(self.state.tasks)} tasks")
        for t in self.state.tasks:
            print(f"  {t.task_number}. {t.function_name} ({t.file_path})")

    @listen(split_into_tasks)
    def process_all_tasks(self) -> str:
        """Process all tasks one at a time in a loop."""
        total = len(self.state.tasks)
        
        for idx, task in enumerate(self.state.tasks):
            print("\n" + "="*60)
            print(f"PHASE 2: Junior implementing task {idx + 1}/{total}")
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
            
            # Parse review from raw text (LM Studio doesn't support structured output)
            review = parse_review_result(qa_result.raw)
            approved = review.approved
            final_code = review.fixed_code if review.fixed_code else code
            print(f"✓ QA: {'APPROVED' if approved else 'FIXED'}")
            
            # Store implemented function
            self.state.implemented.append(ImplementedFunction(
                task=task,
                code=final_code,
                approved=approved,
            ))
            
            # Save to actual file
            self._save_code_to_file(task.file_path, task.function_name, final_code)
            
            # Senior reviews the complete file for syntax/linting
            self._senior_file_review(task.file_path)
        
        # Final senior review - check completeness and create README
        print("\n" + "="*60)
        print("PHASE 3: Senior Final Review & Documentation")
        print("="*60 + "\n")
        
        self._final_project_review()
        
        # Generate final output
        print("\n" + "="*60)
        print("PHASE 4: Final Output")
        print("="*60 + "\n")
        
        output = self._generate_final_output()
        
        # Save to file
        output_path = "output/implemented_code.md"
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

    def _save_code_to_file(self, file_path: str, function_name: str, code: str) -> None:
        """Save code to actual file, creating or appending as needed."""
        # Prepend output folder
        full_path = os.path.join("output", file_path)
        
        # Create directories if needed
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        
        # Clean up the code - extract just the code, no markdown
        clean_code = self._extract_code(code)
        
        # Check if file exists
        if os.path.exists(full_path):
            # Read existing content
            with open(full_path, "r") as f:
                existing = f.read()
            
            # Append new function with separator
            with open(full_path, "a") as f:
                f.write(f"\n\n# {function_name}\n")
                f.write(clean_code)
            print(f"  📝 Appended to {full_path}")
        else:
            # Create new file with imports header
            with open(full_path, "w") as f:
                f.write(f"# {file_path}\n")
                f.write(f"# Auto-generated by multi-agent system\n\n")
                f.write(clean_code)
            print(f"  📄 Created {full_path}")

    def _extract_code(self, raw: str) -> str:
        """Extract clean code from LLM output, removing markdown."""
        import re
        
        # Try to extract code from markdown blocks
        code_match = re.search(r'```python\s*(.*?)\s*```', raw, re.DOTALL)
        if code_match:
            return code_match.group(1).strip()
        
        # Try generic code block
        code_match = re.search(r'```\s*(.*?)\s*```', raw, re.DOTALL)
        if code_match:
            return code_match.group(1).strip()
        
        # Return as-is if no markdown
        return raw.strip()

    def _senior_file_review(self, file_path: str) -> None:
        """Senior agent reviews the complete file for syntax/linting issues."""
        full_path = os.path.join("output", file_path)
        
        if not os.path.exists(full_path):
            return
        
        # Read current file content
        with open(full_path, "r") as f:
            file_content = f.read()
        
        print("\n" + "-"*40)
        print(f"Senior reviewing {file_path}...")
        print("-"*40 + "\n")
        
        review_crew = create_senior_review_crew()
        result = review_crew.kickoff(inputs={
            "file_path": file_path,
            "file_content": file_content,
        })
        
        needs_fix, fixed_content = parse_senior_review(result.raw)
        
        if needs_fix and fixed_content:
            # Overwrite file with fixed content
            with open(full_path, "w") as f:
                f.write(fixed_content)
            print(f"  🔧 Senior fixed {full_path}")
        else:
            print(f"  ✅ Senior approved {full_path}")

    def _final_project_review(self) -> None:
        """Final review: check completeness and create README."""
        output_dir = "output"
        
        # Get list of generated files
        file_list = []
        file_contents = []
        for root, dirs, files in os.walk(output_dir):
            for file in files:
                if file.endswith('.py'):
                    rel_path = os.path.relpath(os.path.join(root, file), output_dir)
                    file_list.append(rel_path)
                    
                    full_path = os.path.join(root, file)
                    with open(full_path, "r") as f:
                        content = f.read()
                    file_contents.append(f"### {rel_path}\n```python\n{content}\n```")
        
        # Build completed tasks summary
        completed_tasks = "\n".join([
            f"- {impl.task.task_number}. {impl.task.function_name} ({impl.task.file_path}): {impl.task.description}"
            for impl in self.state.implemented
        ])
        
        print("Reviewing project completeness...")
        print(f"  Files generated: {len(file_list)}")
        print(f"  Tasks completed: {len(self.state.implemented)}")
        
        # Create final review crew
        review_crew = create_final_review_crew()
        result = review_crew.kickoff(inputs={
            "project_spec": self.state.project_spec,
            "completed_tasks": completed_tasks,
            "file_list": "\n".join(file_list),
            "file_contents": "\n\n".join(file_contents),
        })
        
        # Parse and save README
        readme_content = parse_readme_content(result.raw)
        readme_path = os.path.join(output_dir, "README.md")
        
        with open(readme_path, "w") as f:
            f.write(readme_content)
        
        print(f"  📝 Created {readme_path}")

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
