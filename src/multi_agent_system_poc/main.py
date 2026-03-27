#!/usr/bin/env python
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def load_project_spec() -> str:
    """Load the TODO CLI specification from knowledge folder."""
    spec_path = Path(__file__).parent.parent.parent / "knowledge" / "todo_cli_spec.md"
    return spec_path.read_text()


def run():
    """Run the development flow."""
    import os
    from multi_agent_system_poc.flow import DevelopmentFlow, DevelopmentState
    
    # Get junior LLM from env var if set
    junior_llm = os.environ.get("JUNIOR_LLM")
    
    # Initialize state with project spec
    initial_state = DevelopmentState(
        project_spec=load_project_spec(),
        junior_llm=junior_llm,
    )
    
    flow = DevelopmentFlow(state=initial_state)
    result = flow.kickoff()
    
    print("\n" + "="*60)
    print("COMPLETE!")
    print("="*60)
    return result


def run_with_junior_llm(llm: str):
    """Run with a specific LLM for the junior developer."""
    from multi_agent_system_poc.flow import DevelopmentFlow, DevelopmentState
    
    initial_state = DevelopmentState(
        project_spec=load_project_spec(),
        junior_llm=llm,
    )
    
    flow = DevelopmentFlow(state=initial_state)
    return flow.kickoff()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Allow passing junior LLM as argument: python main.py ollama/qwen2.5:7b
        run_with_junior_llm(sys.argv[1])
    else:
        run()
