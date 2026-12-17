# ASTU Excellence Club Knowledge Hub

An AI-powered knowledge platform for students of Adama Science and Technology University (ASTU), providing access to ASTU Excellence Club information and educational resources through a conversational AI assistant.

The platform combines Retrieval-Augmented Generation (RAG), an AI Agent, document management, and a web-based interface.

## 1. Project Overview

The ASTU Excellence Club Knowledge Hub provides two main interfaces:

- **Student Interface:** Allows students to explore knowledge resources and ask questions through an AI assistant.
- **Admin Interface:** Allows authenticated administrators to manage knowledge documents and maintain the platform's knowledge base.

The AI assistant uses information retrieved from approved knowledge documents to generate evidence-grounded responses and provide document source references.

## 2. Main Features

### Student Features

- Ask questions about ASTU Excellence Club and its educational resources.
- Receive answers generated using retrieved knowledge-base evidence.
- View document sources associated with answers.
- Continue conversations with contextual follow-up questions.
- Receive an explicit response when the available evidence is insufficient.
- Explore the platform's information and resource pages.

### Admin Features

- Register an administrator using an invitation code.
- Log in using email and password.
- Access protected administrative functionality.
- Upload PDF and TXT knowledge documents.
- Assign documents to knowledge categories.
- View and filter uploaded documents.
- Preview and download uploaded documents.
- Update document information.
- Replace an existing document's file while preserving its record identity.
- Approve or reject processed documents.
- Revoke document approval.
- Delete documents.

### Knowledge Management

- Process uploaded documents and extract their content.
- Generate embeddings and store document representations in a persistent vector index.
- Associate indexed content with document metadata.
- Track document processing and review statuses.
- Restrict student retrieval to approved and successfully processed documents.
- Automatically initialize the configured document categories during application startup.

## 3. System Architecture

The application consists of three main layers.

### 3.1 AI Engine

The AI Engine handles the underlying RAG functionality.

Its responsibilities include:

- Document ingestion and text extraction.
- Text embedding generation.
- Vector index creation and persistence.
- Semantic retrieval of relevant document passages.
- Evidence filtering.
- Context-based answer generation.

The vector index is persisted in the configured storage directory.

### 3.2 Backend — FastAPI

The FastAPI backend manages application logic and provides the API consumed by the frontend.

Its responsibilities include:

- Admin authentication and registration.
- Document and category management.
- Document processing and approval workflows.
- RAG question-answering endpoints.
- AI Agent orchestration.
- Conversation persistence.
- Database operations.
- Request validation and error handling.

The backend uses SQLAlchemy for database interactions and Pydantic schemas for request and response validation.

### 3.3 Frontend — Streamlit

The Streamlit application provides the user interface.

It includes:

- Student-facing pages.
- AI assistant chat interface.
- Conversation state management.
- Source citation display.
- Admin authentication interface.
- Administrative dashboard and document management interface.

The frontend communicates with the FastAPI backend through HTTP requests.

## 4. AI Agent Architecture

The conversational assistant is implemented using the LlamaIndex \`FunctionAgent\` framework and Google Gemini.

The Agent is named \`ASTUKnowledgeAssistant\`.

It has one registered tool:

**\`search_knowledge_base\`**

This tool allows the Agent to search the existing knowledge base when answering factual questions.

The Agent workflow is:

1. Receive a student's question and conversation context.
2. Interpret the question using the system instructions and language model.
3. Invoke \`search_knowledge_base\` when knowledge-base information is required.
4. Retrieve relevant passages through the Agent Retrieval Adapter.
5. Return the retrieved evidence and document sources to the Agent.
6. Generate a response grounded in the available evidence.
7. Return the answer, source references, evidence status, and conversation identifier.

### Agent Retrieval Adapter

The \`AgentRetrievalAdapter\` connects the Agent's search tool to the existing RAG retrieval implementation.

It reuses the \`ChatService\` retrieval functionality rather than maintaining a separate vector retrieval system.

It also verifies document approval and processing status against the database before returning evidence.

### Conversation History

The Agent uses a conversation service to persist student conversations and messages in the database.

Previous messages are supplied as chat history when processing subsequent questions, allowing the Agent to interpret follow-up questions using conversation context.

### Evidence Handling

The Agent's system instructions require it to:

- Use the knowledge-base search tool for factual club-related questions.
- Avoid inventing information.
- Answer using retrieved evidence.
- Explain when evidence is insufficient.
- Distinguish partially supported information from confirmed information.
- Cite only sources returned by the retrieval tool.

## 5. Document Processing and Approval Workflow

Uploaded documents pass through the following workflow:

1. **Upload:** An authenticated administrator uploads a PDF or TXT file with a title and category.
2. **Validation:** The backend validates the file type, size, filename, and content.
3. **Database Record:** The document is saved with pending review and processing statuses.
4. **Processing:** The AI Engine extracts the document content, generates embeddings, and adds its representation to the vector index.
5. **Review:** The administrator examines the processed document.
6. **Approval or Rejection:** The administrator approves or rejects the document.
7. **Student Retrieval:** Only documents with an approved review status and completed processing status are eligible for student knowledge retrieval.

Document approval and processing status are checked against the database during retrieval. Vector metadata alone is not treated as the authority for document access.

### Document Categories

The application initializes these categories:

1. Club Overview
2. Divisions
3. Programs and Events
4. Tutorials and Learning Resources
5. Community Services
6. Policies and Official Documents

## 6. API Structure

The FastAPI backend exposes the following main API routes:

| Route | Method | Purpose |
|---|---|---|
| \`/health\` | GET | Application health check |
| \`/api/auth/register\` | POST | Register an administrator |
| \`/api/auth/login\` | POST | Authenticate an administrator |
| \`/api/auth/me\` | GET | Retrieve the authenticated administrator |
| \`/api/categories/\` | GET | Retrieve active document categories |
| \`/api/documents/\` | GET | List and filter documents |
| \`/api/documents/\` | POST | Upload a document |
| \`/api/documents/{id}\` | GET | Retrieve document information |
| \`/api/documents/{id}\` | PATCH | Update document information |
| \`/api/documents/{id}/approve\` | POST | Approve a document |
| \`/api/documents/{id}/reject\` | POST | Reject a document |
| \`/api/documents/{id}/revoke-approval\` | POST | Revoke document approval |
| \`/api/documents/{id}/file\` | PUT | Replace a document file |
| \`/api/documents/{id}/preview\` | GET | Preview a document |
| \`/api/documents/{id}/download\` | GET | Download a document |
| \`/api/documents/{id}/process\` | POST | Process a document |
| \`/api/documents/{id}\` | DELETE | Delete a document |
| \`/api/chat/\` | POST | Existing RAG question-answering endpoint |
| \`/api/agent/chat/\` | POST | AI Agent conversational endpoint |

Administrative document operations require administrator authentication.

Interactive API documentation is available at \`/docs\` when the backend is running.

## 7. Security and Access Control

The application implements the following controls:

- Password hashing for administrator credentials.
- JWT-based administrator authentication.
- Invitation-code-based administrator registration.
- Registration rate limiting.
- Protected administrative API routes.
- Input validation through Pydantic schemas.
- File type and size validation.
- Database-authoritative document approval checks.
- Student-facing knowledge retrieval without administrative privileges.
- Separation between student-facing and administrative functionality.

The AI Agent has read-only knowledge-base search functionality and does not have administrative tools.

## 8. Technology Stack

| Area | Technologies |
|---|---|
| Programming Language | Python |
| AI Agent | LlamaIndex FunctionAgent |
| RAG Framework | LlamaIndex |
| Large Language Model | Google Gemini |
| Embeddings | Google Gemini Embedding |
| Backend | FastAPI |
| Database ORM | SQLAlchemy |
| Data Validation | Pydantic |
| Authentication | JWT, password hashing |
| Vector Index | LlamaIndex VectorStoreIndex |
| Frontend | Streamlit |
| HTTP Communication | Requests |
| API Server | Uvicorn |

## 9. Project Structure

\`\`\`text
ASTU-Excellence-Club-Knowledge-Hub/
│
├── ai_engine/
│   ├── generation/
│   ├── ingestion/
│   └── retrieval/
│
├── server/
│   ├── api/
│   │   ├── routes/
│   │   └── dependencies.py
│   ├── core/
│   ├── database/
│   ├── models/
│   ├── schemas/
│   └── services/
│
├── client/
│   ├── components/
│   ├── pages/
│   └── app.py
│
├── storage/
│   ├── uploads/
│   └── vector_index/
│
├── seed_categories.py
├── run.py
├── requirements.txt
└── README.md
\`\`\`

## 10. Local Setup

### Prerequisites

- Python 3.11 or later.
- Google AI API key.
- Git.

### Clone the Repository

\`\`\`bash
git clone https://github.com/eshetu19/ASTU-Excellence-Club-Knowledge-Hub.git

cd ASTU-Excellence-Club-Knowledge-Hub
\`\`\`

### Create a Virtual Environment

\`\`\`bash
python -m venv venv
\`\`\`

Activate it on Windows:

\`\`\`powershell
venv\\Scripts\\activate
\`\`\`

Activate it on Linux or macOS:

\`\`\`bash
source venv/bin/activate
\`\`\`

### Install Dependencies

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### Configure Environment Variables

Create a \`.env\` file in the project root.

\`\`\`env
SECRET_KEY=your-random-secret-key-at-least-32-characters-long
GOOGLE_API_KEY=your-google-genai-api-key

AI_PROVIDER=google_genai
AI_MODEL=your-configured-gemini-model
EMBEDDING_MODEL=gemini-embedding-001

DATABASE_URL=sqlite:///./storage/knowledge_hub.db
ADMIN_INVITATION_CODE=your-admin-invitation-code

BACKEND_API_URL=http://127.0.0.1:8000
DEMO_MODE=false
\`\`\`

The database URL and other application settings can be configured through environment variables. The example above uses SQLite for local development.

Keep \`.env\` and all credentials private. Do not commit API keys, invitation codes, or secret keys to the repository.

### Start the FastAPI Backend

From the project root:

\`\`\`bash
uvicorn server.main:app --reload
\`\`\`

The backend runs at:

\`\`\`text
http://127.0.0.1:8000
\`\`\`

API documentation:

\`\`\`text
http://127.0.0.1:8000/docs
\`\`\`

### Start the Streamlit Frontend

Open another terminal, activate the virtual environment, and run:

\`\`\`bash
streamlit run client/app.py
\`\`\`

The Streamlit application will display its local URL in the terminal.

## 11. Deployment

The application is deployed using Render.

- **Student and Admin Frontend:** https://astu-exellence-knowledge-hub.onrender.com
- **FastAPI Backend:** https://astu-knowledge-hub-api.onrender.com

The frontend communicates with the deployed backend through its configured backend API URL.

Production configuration, database connection, AI credentials, and other sensitive values are supplied through environment variables.

---

**ASTU Excellence Club Knowledge Hub**  
An AI-powered platform for accessing and managing ASTU Excellence Club knowledge.
