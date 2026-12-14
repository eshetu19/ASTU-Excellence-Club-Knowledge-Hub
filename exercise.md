12. Practical engineering assignment
Before moving to tool integration, design a small planning engine yourself.

Scenario: Build a research assistant that accepts a topic and produces a research report using external search tools.

Your assignment:
1. Define its initial state and goal conditions.
2. Decompose the goal into at least six tasks.
3. Identify task dependencies.
4. Represent the plan using Python dictionaries or Pydantic.
5. Define preconditions and expected outputs for each task.
6. Implement a basic task-status tracker.
7. Define what happens when a search tool fails.
8. Set a maximum retry count and termination condition.
Acceptance criteria:
- The system cannot execute a task while its dependencies are incomplete.
- Completed tasks are not unnecessarily repeated.
- Failed tasks have an explicit recovery strategy.
- The system can identify when the goal has been achieved.
- The planner cannot bypass application permissions.
Don't build the entire agent yet. Focus on the planning mechanism.