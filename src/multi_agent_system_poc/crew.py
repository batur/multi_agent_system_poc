from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List

@CrewBase
class LatestAiDevelopmentCrew():
  """PoC multi-agent software delivery crew."""

  agents: List[BaseAgent]
  tasks: List[Task]

  agents_config = 'config/agents.yaml'
  tasks_config = 'config/tasks.yaml'

  @agent
  def senior_architect(self) -> Agent:
    return Agent(
      config=self.agents_config['senior_architect'], # type: ignore[index]
      verbose=True
    )

  @agent
  def junior_developer(self) -> Agent:
    return Agent(
      config=self.agents_config['junior_developer'], # type: ignore[index]
      verbose=True,
      max_iter=10,  # Limit iterations to prevent infinite loops
      max_execution_time=300,  # 5 minute timeout per task
      max_retry_limit=2,  # Limit retries on local LLM
    )

  @agent
  def quality_assurance(self) -> Agent:
    return Agent(
      config=self.agents_config['quality_assurance'], # type: ignore[index]
      verbose=True
    )

  @task
  def project_breakdown_task(self) -> Task:
    return Task(
      config=self.tasks_config['project_breakdown_task'], # type: ignore[index]
    )

  @task
  def coding_task(self) -> Task:
    return Task(
      config=self.tasks_config['coding_task'], # type: ignore[index]
      context=[self.project_breakdown_task()]
    )

  @task
  def review_task(self) -> Task:
    return Task(
      config=self.tasks_config['review_task'], # type: ignore[index]
      context=[self.project_breakdown_task(), self.coding_task()],
      output_file='output/final_review.md'
    )

  @crew
  def crew(self) -> Crew:
    """Creates the multi-agent PoC crew."""
    return Crew(
      agents=self.agents, # Automatically created by the @agent decorator
      tasks=self.tasks, # Automatically created by the @task decorator
      process=Process.sequential,
      verbose=True,
    )