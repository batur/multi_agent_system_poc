#!/usr/bin/env python
import sys
import warnings
from pathlib import Path

from datetime import datetime

from multi_agent_system_poc.crew import LatestAiDevelopmentCrew

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def load_project_spec() -> str:
    """Load the TODO CLI specification from knowledge folder."""
    spec_path = Path(__file__).parent.parent.parent / "knowledge" / "todo_cli_spec.md"
    return spec_path.read_text()

def run():
    """
    Run the crew.
    """
    inputs = {
        "project_spec": load_project_spec(),
        "current_year": str(datetime.now().year)
    }

    try:
        LatestAiDevelopmentCrew().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "project_spec": load_project_spec(),
        'current_year': str(datetime.now().year)
    }
    try:
        LatestAiDevelopmentCrew().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        LatestAiDevelopmentCrew().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "project_spec": load_project_spec(),
        "current_year": str(datetime.now().year)
    }

    try:
        LatestAiDevelopmentCrew().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "user_request": trigger_payload.get("user_request", ""),
        "current_year": ""
    }

    try:
        result = LatestAiDevelopmentCrew().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
