# MultiAgentSystemPoc Crew

Welcome to the MultiAgentSystemPoc Crew project, powered by [crewAI](https://crewai.com). This template is designed to help you set up a multi-agent AI system with ease, leveraging the powerful and flexible framework provided by crewAI. Our goal is to enable your agents to collaborate effectively on complex tasks, maximizing their collective intelligence and capabilities.

## Installation

Ensure you have Python >=3.10 <3.14 installed on your system. This project uses [UV](https://docs.astral.sh/uv/) for dependency management and package handling, offering a seamless setup and execution experience.

First, if you haven't already, install uv:

```bash
pip install uv
```

Next, navigate to your project directory and install the dependencies:

(Optional) Lock the dependencies and install them by using the CLI command:

```bash
crewai install
```

### Customizing

**Add your `OPENAI_API_KEY` into the `.env` file**

- Modify `src/multi_agent_system_poc/config/agents.yaml` to define your agents
- Modify `src/multi_agent_system_poc/config/tasks.yaml` to define your tasks
- Modify `src/multi_agent_system_poc/crew.py` to add your own logic, tools and specific args
- Modify `src/multi_agent_system_poc/main.py` to add custom inputs for your agents and tasks

## Running the Project

To kickstart your crew of AI agents and begin task execution, run this from the root folder of your project:

```bash
$ crewai run
```

This command initializes the multi-agent-system-poc Crew, assembling the agents and assigning them tasks as defined in your configuration.

This PoC runs a 3-agent software-delivery pipeline:

- `senior_architect` creates a technical breakdown from your `user_request`
- `junior_developer` generates implementation output based on that plan
- `quality_assurance` reviews and approves/fixes the result

Final output is written to `output/final_review.md`.

## Understanding Your Crew

The multi-agent-system-poc Crew is composed of multiple AI agents, each with unique roles, goals, and backstories. These agents collaborate on a staged series of tasks defined in `config/tasks.yaml`, and task dependencies are orchestrated in `src/multi_agent_system_poc/crew.py`.

To change the problem statement for the PoC, update `user_request` in `src/multi_agent_system_poc/main.py`.

## Support

For support, questions, or feedback regarding the MultiAgentSystemPoc Crew or crewAI.

- Visit our [documentation](https://docs.crewai.com)
- Reach out to us through our [GitHub repository](https://github.com/joaomdmoura/crewai)
- [Join our Discord](https://discord.com/invite/X4JWnZnxPb)
- [Chat with our docs](https://chatg.pt/DWjSBZn)

Let's create wonders together with the power and simplicity of crewAI.
