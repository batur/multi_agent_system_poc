# Python TODO CLI - Technical Specification

## Project Overview

A simple command-line TODO application that allows users to manage tasks with basic CRUD operations.

## Requirements

### Functional Requirements

1. **Add Task**: User can add a new task with a description
2. **List Tasks**: User can view all tasks with their status
3. **Remove Task**: User can remove a task by its ID

### Non-Functional Requirements

- Pure Python 3.10+ (no external dependencies for core logic)
- Tasks stored in a JSON file for persistence
- Unit test coverage for all core functions

---

## Architecture

```
todo_cli/
├── __init__.py
├── models.py      # Task data model
├── storage.py     # JSON file persistence
├── commands.py    # CLI command handlers
└── main.py        # Entry point with argparse
tests/
├── __init__.py
├── test_models.py
├── test_storage.py
└── test_commands.py
```

---

## Detailed Component Specifications

### 1. models.py - Task Data Model

**Class: Task**

```python
@dataclass
class Task:
    id: str           # UUID string
    description: str  # Task description
    created_at: str   # ISO format timestamp
```

**Functions to implement:**

- `create_task(description: str) -> Task` - Creates a new Task with generated UUID and current timestamp

---

### 2. storage.py - JSON Persistence

**Constants:**

- `DEFAULT_FILE = "todos.json"`

**Functions to implement:**

- `load_tasks(filepath: str = DEFAULT_FILE) -> list[Task]`
  - Reads JSON file and returns list of Task objects
  - Returns empty list if file doesn't exist

- `save_tasks(tasks: list[Task], filepath: str = DEFAULT_FILE) -> None`
  - Saves list of Task objects to JSON file
  - Creates file if it doesn't exist

---

### 3. commands.py - Command Handlers

**Functions to implement:**

- `add_task(description: str) -> Task`
  - Creates new task, loads existing tasks, appends new task, saves all
  - Returns the created Task

- `list_tasks() -> list[Task]`
  - Loads and returns all tasks

- `remove_task(task_id: str) -> bool`
  - Loads tasks, removes task with matching ID, saves remaining tasks
  - Returns True if task was found and removed, False otherwise

---

### 4. main.py - CLI Entry Point

**Commands:**

```bash
python -m todo_cli add "Buy groceries"
python -m todo_cli list
python -m todo_cli remove <task_id>
```

**Implementation:**

- Use `argparse` with subparsers for each command
- Print user-friendly output for each operation

---

## Unit Tests Specification

### test_models.py

- `test_create_task_generates_uuid` - Verify UUID is generated
- `test_create_task_sets_description` - Verify description is set
- `test_create_task_sets_timestamp` - Verify timestamp is set

### test_storage.py

- `test_load_tasks_empty_file` - Returns empty list when file missing
- `test_save_and_load_tasks` - Round-trip save/load works correctly

### test_commands.py

- `test_add_task_returns_task` - Add returns created task
- `test_list_tasks_returns_all` - List returns all added tasks
- `test_remove_task_success` - Remove existing task returns True
- `test_remove_task_not_found` - Remove non-existent returns False

---

## Constraints for Implementation

**IMPORTANT: Each function should be implemented as a separate atomic task.**

- Each function is max 15 lines of code
- No function should have more than 3 parameters
- All functions must have type hints
- All functions must have a single-line docstring
