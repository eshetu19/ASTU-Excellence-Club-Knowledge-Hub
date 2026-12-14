# ASTU Excellence Club Knowledge Hub
# RAG and AI Agent Feature Examples

## Purpose

This document defines the expected behavior of the Knowledge Hub through realistic student interactions.

Each example demonstrates:
- What a student asks.
- How an ordinary RAG system handles the question.
- How an Agent-assisted RAG system handles the question.
- What capability the example demonstrates.

These examples will serve as:
1. Architectural design requirements.
2. Implementation references.
3. Agent behavior specifications.
4. Testing and evaluation scenarios.

The goal is not to add generic AI features. Every capability must improve how students discover, understand, and use the knowledge available in the Knowledge Hub.

---

## 1. Basic Knowledge Retrieval

**Classification:** RAG baseline

**Student:**

"What divisions does ASTU Excellence Club have?"

**Ordinary RAG:**

1. Embeds the student's question.
2. Searches the club knowledge base.
3. Retrieves the relevant section about club divisions.
4. Passes the retrieved information and question to the LLM.
5. Generates an answer listing the divisions.
6. Provides supporting sources.

**Agent-assisted RAG:**

No Agent is necessary. This is a straightforward knowledge retrieval question.

**Expected behavior:**

The system accurately identifies and explains the club divisions using approved knowledge sources.

**What this demonstrates:**

Basic semantic retrieval, grounded generation, and source citation.

---

## 2. Multi-Part Question Handling

**Classification:** Agent feature

**Student:**

"I'm interested in AI, but I don't know whether I should start with Python or machine learning. What should I learn first, and which club division is relevant?"

**Ordinary RAG:**

1. Embeds the entire question.
2. Retrieves chunks related to AI, Python, machine learning, and club divisions.
3. Generates an answer using the retrieved context.

The answer may be incomplete if retrieval does not adequately cover every part of the question.

**Agent-assisted RAG:**

1. Recognizes that the question contains multiple related tasks.
2. Separates the learning-path question from the club-division question.
3. Searches educational materials for beginner prerequisites.
4. Searches club knowledge for the relevant division.
5. Evaluates whether the retrieved evidence addresses both questions.
6. Combines the findings into a coherent response.
7. Identifies anything it cannot establish from available sources.

**Expected behavior:**

The student receives an answer covering both the learning prerequisites and the relevant club division, with supporting evidence.

**What this demonstrates:**

Query decomposition, task planning, and multi-step retrieval.

---

## 3. Adaptive Retrieval When Evidence Is Insufficient

**Classification:** Agent feature

**Student:**

"Does the AI division teach machine learning to complete beginners?"

**Ordinary RAG:**

1. Retrieves documents mentioning the AI division.
2. Generates an answer based on the retrieved context.

If the documents only describe the division's general responsibilities, the model might incorrectly assume that it teaches beginners.

**Agent-assisted RAG:**

1. Searches for information about the AI division.
2. Examines whether the retrieved information explicitly describes its teaching activities.
3. Recognizes that the available evidence does not establish whether beginners are taught.
4. Performs a more targeted search for relevant educational materials.
5. Evaluates the additional evidence.
6. Explains what is confirmed and what remains unknown.

**Expected behavior:**

The system distinguishes documented facts from assumptions and does not invent information about the division.

**What this demonstrates:**

Evidence evaluation, adaptive retrieval, and controlled multi-step execution.

---

## 4. Comparing Information From Multiple Sources

**Classification:** Agent feature

**Student:**

"I'm interested in cybersecurity and software development. What is the difference between these two areas, and which one should I explore first?"

**Ordinary RAG:**

1. Retrieves information about cybersecurity.
2. Retrieves information about software development.
3. Generates a combined answer.

**Agent-assisted RAG:**

1. Identifies the two subjects being compared.
2. Retrieves educational material about cybersecurity.
3. Retrieves educational material about software development.
4. Checks whether both sources provide comparable information.
5. Identifies differences in their concepts, skills, and learning prerequisites.
6. Explains the differences.
7. Provides a suggested starting point based on the student's stated interests and available evidence.

**Expected behavior:**

The student receives a structured comparison grounded in relevant educational materials.

**What this demonstrates:**

Multi-source retrieval, evidence synthesis, and comparative reasoning.

---

## 5. Handling Ambiguous Questions Through Clarification

**Classification:** Agent feature

**Student:**

"Tell me about the development division."

**Ordinary RAG:**

Retrieves information about the development division and generates a general answer.

**Agent-assisted RAG:**

1. Recognizes that the question is broad.
2. Determines whether the available information supports a useful general answer.
3. If necessary, asks what the student wants to know: responsibilities, projects, technologies, or learning prerequisites.
4. Uses the student's clarification to perform more targeted retrieval.
5. Produces an answer relevant to the clarified request.

**Expected behavior:**

The system provides a useful general answer when possible and asks for clarification when it would materially improve the result.

**What this demonstrates:**

Ambiguity detection, clarification, and task refinement.

---

## 6. Conversational Context and Follow-Up Questions

**Classification:** Agent feature

**Student — First question:**

"What is competitive programming?"

**Assistant:**

Explains competitive programming using available educational materials.

**Student — Follow-up:**

"Which programming language should I learn for it?"

**Ordinary RAG:**

May treat the second question independently and retrieve general programming information without understanding what "it" refers to.

**Agent-assisted RAG:**

1. Understands that "it" refers to competitive programming.
2. Preserves the relevant conversational context.
3. Searches for programming-language recommendations supported by the knowledge base.
4. Explains the findings in the context of competitive programming.
5. Avoids presenting unsupported club-specific recommendations as facts.

**Expected behavior:**

The system understands follow-up questions without requiring the student to repeat the entire conversation.

**What this demonstrates:**

Conversation state, contextual question interpretation, and context-aware retrieval.

---

## 7. Handling Questions Outside the Knowledge Base

**Classification:** RAG baseline + Agent safeguard

**Student:**

"What is the exact registration date for the next ASTU Excellence Club recruitment?"

**Ordinary RAG:**

1. Searches the knowledge base.
2. Finds no reliable supporting information.
3. Communicates that the information is unavailable.

**Agent-assisted RAG:**

1. Identifies that the question concerns potentially changing information.
2. Searches the available knowledge base.
3. Recognizes that no current recruitment date is available.
4. Does not invent a date or treat historical information as current.
5. Explains the limitation.
6. Directs the student toward the club's official communication channel, if appropriate.

**Expected behavior:**

The system acknowledges its knowledge limitations and avoids generating unsupported answers.

**What this demonstrates:**

Scope awareness, uncertainty handling, and evidence-grounded responses.

---

## 8. Building a Learning Path From Multiple Knowledge Sources

**Classification:** Agent feature

**Student:**

"I want to become a backend developer. I'm a beginner. Can you help me understand what I should learn first and what topics I should study afterward?"

**Ordinary RAG:**

Retrieves relevant backend development materials and generates an answer.

**Agent-assisted RAG:**

1. Identifies the student's goal and experience level.
2. Searches for beginner programming resources.
3. Searches for relevant backend development materials.
4. Identifies prerequisite relationships between the topics.
5. Organizes the retrieved knowledge into a logical learning sequence.
6. Explains why each stage comes before the next.
7. Identifies missing learning resources rather than inventing materials supposedly available in the Knowledge Hub.

**Expected behavior:**

The student receives a structured learning path based on the actual educational resources available in the Knowledge Hub.

**What this demonstrates:**

Goal-oriented task planning, multi-step retrieval, and structured synthesis.

---

# 9. Feature and Evaluation Register

| No. | Example | Main capability | Classification |
|---|---|---|---|
| 1 | Basic club question | Semantic retrieval | RAG |
| 2 | AI learning + division | Query decomposition | Agent |
| 3 | Beginner AI division question | Adaptive retrieval | Agent |
| 4 | Cybersecurity vs development | Multi-source synthesis | Agent |
| 5 | Ambiguous division question | Clarification | Agent |
| 6 | Follow-up questions | Conversation context | Agent |
| 7 | Unavailable recruitment date | Uncertainty and scope handling | RAG + Agent |
| 8 | Backend learning path | Goal-oriented retrieval | Agent |

---

# 10. Architectural Responsibilities

Not every capability requires a separate Agent tool.

| Responsibility | Architectural layer |
|---|---|
| Document extraction | RAG ingestion |
| Text cleaning | RAG ingestion |
| Chunking | RAG ingestion |
| Embedding generation | RAG ingestion |
| Index construction | RAG ingestion |
| Semantic search | RAG retrieval |
| Query decomposition | Agent orchestration |
| Tool selection | Agent orchestration |
| Multi-step execution | Agent orchestration |
| Evidence evaluation | Agent orchestration |
| Conversation context | Conversation state |
| Answer generation | LLM |
| Citation handling | RAG response layer |
| Access control | Backend application logic |

The Agent should use existing RAG capabilities rather than duplicating their responsibilities.

---

# 11. Implementation Principles

1. Preserve the existing RAG system wherever its implementation is correct and reliable.
2. Do not introduce tools unless a real use case requires them.
3. Do not turn deterministic backend operations into unnecessary Agent actions.
4. Do not introduce multi-agent architecture without a demonstrated need.
5. Keep retrieval and generation grounded in approved knowledge sources.
6. Evaluate retrieval quality independently of Agent behavior.
7. Introduce Agent capabilities incrementally.
8. Test each capability against its corresponding student scenario.
9. Measure whether Agent-assisted execution improves the results compared with ordinary RAG.
10. Prefer a smaller, reliable system over a larger system with unnecessary features.

---

# 12. Definition of Success

The Knowledge Hub should successfully:

- Answer straightforward club questions using RAG.
- Retrieve educational resources accurately.
- Handle complex questions requiring multiple retrieval steps.
- Recognize when information is insufficient.
- Ask useful clarifying questions.
- Understand conversational follow-ups.
- Synthesize information from multiple relevant sources.
- Generate learning paths from available educational materials.
- Cite supporting evidence.
- Avoid fabricating club information or educational resources.

**Final architectural principle:**

The purpose of the Agent is not to make the Knowledge Hub appear more intelligent by adding generic features. Its purpose is to overcome real limitations of ordinary RAG and improve how students interact with and benefit from the knowledge base.