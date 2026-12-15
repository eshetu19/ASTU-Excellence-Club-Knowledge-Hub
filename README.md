
# ASTU Excellence Club Knowledge Hub

An AI-powered knowledge platform for ASTU Excellence Club students, built with FastAPI, LlamaIndex, Google Gemini, and Streamlit.

The platform combines an existing Retrieval-Augmented Generation (RAG) system with an agent-assisted conversational interface.

## Current Architecture

### 1. Existing RAG System

The original RAG implementation remains available independently.

Its responsibilities include:
- Loading the persisted knowledge-base index.
- Retrieving relevant document passages.
- Filtering retrieved evidence against current database approval status.
- Generating answers using Google Gemini.
- Returning supporting source information.

### 2. AI Agent

The agent provides a conversational interface over the existing knowledge base.

Currently implemented capabilities:

- **Knowledge-base search:** Uses the `search_knowledge_base` tool to retrieve relevant approved evidence.
- **Grounded responses:** Answers factual questions using retrieved knowledge.
- **Evidence awareness:** Communicates when available information is insufficient.
- **Conversation memory:** Persists conversations and supplies previous messages as context.
- **Follow-up handling:** Uses conversational history to interpret follow-up questions.
- **Source references:** Returns document sources associated with retrieved evidence.
- **Domain awareness:** Focuses on ASTU Excellence Club information and educational resources.

The agent reuses the existing retrieval implementation. It does not independently manage document ingestion, indexing, or approval.

## Architecture Boundaries

| Component | Responsibility |
|---|---|
| AI Engine | Existing embeddings, indexing, and retrieval |
| FastAPI | API endpoints and application services |
| RAG Service | Existing direct question-answering workflow |
| Agent Service | Agent orchestration and tool execution |
| Agent Retrieval Adapter | Read-only access to approved knowledge |
| Conversation Service | Persistent conversation history |
| Streamlit Client | Student-facing chat interface |

The original RAG endpoint remains separate from the agent endpoint.

- Existing RAG: `POST /api/chat/`
- AI Agent: `POST /api/agent/chat/`

## Security and Evidence

- Student knowledge retrieval is read-only.
- The agent has no administrative tools.
- Document approval is checked against the database, not trusted solely from vector metadata.
- Unapproved or incompletely processed documents must not be exposed.
- The agent must not invent club policies, dates, requirements, or sources.

## Agent Development Roadmap

The following capabilities are planned improvements, not claims about the current implementation.

| Capability | Status |
|---|---|
| Knowledge-base search tool | Implemented |
| Grounded answer generation | Implemented |
| Persistent conversation history | Implemented |
| Context-aware follow-up questions | Implemented |
| Source references | Implemented |
| Query decomposition | Planned |
| Adaptive retrieval | Planned |
| Multi-source evidence synthesis | Planned |
| Clarification workflows | Planned |
| Goal-oriented learning paths | Planned |

Each planned capability should have:
1. A concrete student scenario.
2. A defined execution process.
3. Measurable acceptance criteria.
4. Tests demonstrating that the capability works.

## Technology Stack

- Python
- FastAPI
- LlamaIndex
- Google Gemini
- SQLAlchemy
- Streamlit
- SQLite (development database)

## Development Principle

The agent should extend the existing RAG system rather than unnecessarily replace it.

Retrieval, document processing, indexing, and approval enforcement remain separate from agent orchestration.

New capabilities should be introduced incrementally and validated through actual application behavior.
