AI Agent Engineering Learning Map
From fundamentals to production engineering
1. Agent fundamentals
   - What is an AI Agent?
   - Agent vs chatbot vs RAG.
   - Agent architectures.
   - Reasoning and decision-making.
   - Planning and task decomposition.
2. LLM tool integration
   - Function calling.
   - Tool definitions and schemas.
   - Tool selection.
   - Tool execution.
   - Tool results and error handling.
3. Agent execution
   - Agent loops.
   - ReAct architecture.
   - Plan-and-execute.
   - Reflection and self-correction.
   - Termination conditions.
4. State and memory
   - Conversation history.
   - Short-term memory.
   - Long-term memory.
   - Agent state.
   - Persistent storage.
   - Context-window management.
5. Advanced agent architectures
   - Workflow agents.
   - Multi-agent systems.
   - Agent delegation.
   - Supervisor architectures.
   - Human-in-the-loop.
   - Multi-agent communication.
6. Production agent engineering
   - Guardrails and permissions.
   - Reliability and retries.
   - Observability and tracing.
   - Evaluation and benchmarking.
   - Cost and latency optimization.
   - Security and prompt-injection defense.
7. Advanced integrations
   - RAG agents.
   - API agents.
   - MCP (Model Context Protocol).
   - External service integrations.
   - Event-driven agents.
   - Autonomous workflows.

























   Scenario: A software development agent receives:
Investigate the failing authentication tests, identify the root cause, implement a fix, and verify the solution.

A well-engineered agent should not immediately start modifying files.

It should establish a goal and construct a plan.
9.1 Goal definition
Goal:
- Root cause is identified.
- A minimal code correction is implemented.
- Relevant tests pass.
- Changes are summarized.


9.2 Decomposition
1. Inspect repository structure.
2. Locate authentication implementation.
3. Inspect failing tests and error output.
4. Reproduce the failure.
5. Identify the root cause.
6. Propose a correction.
7. Implement the correction.
8. Run targeted tests.
9. Run regression tests.
10. Report the outcome.


9.3 Dependencies
Inspect repository
       ↓
Locate authentication code
       ↓
Inspect tests and logs
       ↓
Reproduce failure
       ↓
Identify root cause
       ↓
Propose correction
       ↓
Implement correction
       ↓
Run targeted tests
       ↓
Run regression tests
       ↓
Report outcome


Some inspection tasks can run in parallel. The implementation cannot begin until the cause is sufficiently understood.
9.4 Preconditions and postconditions
For the implementation task:

Preconditions
- Relevant source code has been inspected.
- Root cause has been identified.
- Proposed correction has been reviewed.
- The agent has permission to modify the relevant files.
Expected postconditions
- The intended code change exists.
- The modification is limited to the relevant behavior.
- The code passes the targeted test, or a failure is recorded.
The agent should verify actual postconditions rather than simply trusting the LLM's statement that it completed the task.
9.5 Failure recovery
Suppose the targeted test fails after the correction.

The agent should:
1. Capture the new test output.
2. Compare it with the original failure.
3. Determine whether the change introduced a new problem or failed to address the original one.
4. Reassess the diagnosis.
5. Revise the plan if necessary.
6. Apply another correction only within its permissions.
7. Stop after a defined retry or iteration budget.
This is where planning, reasoning, tool execution, observation, and memory begin to operate as one integrated system.

10. Production engineering considerations
A planning system should be designed around more than task generation.
Concern	Engineering requirement
Plan validity	Validate task IDs, dependencies, and graph structure
Preconditions	Confirm required state before execution
Postconditions	Verify actual outcomes
Permissions	Enforce tool access outside the LLM
Resource limits	Set token, time, and API budgets
Termination	Define completion, failure, and iteration limits
Persistence	Store plans and execution state
Recovery	Distinguish retry, alternative action, and replanning
Observability	Log task decisions, tool calls, results, and failures
Concurrency	Prevent conflicting tasks from modifying shared state
Safety	Require approval for sensitive or irreversible operations

One particularly important design principle:

The planner proposes what should happen; the execution controller decides what is allowed to happen.

An LLM should not be the final authority for security, authorization, or irreversible operations.