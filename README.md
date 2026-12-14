ASTU Excellence Club Knowledge Hub — RAG & Agent Feature Examples
These examples define the intended product behavior. They are not a commitment to implement every possible feature.
1. Basic knowledge retrieval
RAG baseline
Student:

"What divisions does ASTU Excellence Club have?"

Ordinary RAG:
1. Searches the club knowledge base.
2. Retrieves the relevant section about club divisions.
3. Generates an answer listing the divisions.
4. Provides supporting sources.
Agent-assisted RAG:

No Agent is necessary. This is a straightforward retrieval question.

What this demonstrates: Our RAG system must handle simple factual questions accurately before we introduce agentic complexity.
2. Multi-part question handling
Agent feature
Student:

"I'm interested in AI, but I don't know whether I should start with Python or machine learning. What should I learn first, and which club division is relevant?"

Ordinary RAG:
1. Embeds the entire question.
2. Retrieves chunks related to AI, Python, machine learning, and club divisions.
3. Generates an answer using the retrieved context.
It might work, but the retrieval may not adequately cover every part of the question.

Agent-assisted RAG:
1. Recognizes that the question contains multiple related tasks.
2. Separates the learning-path question from the club-division question.
3. Searches educational materials for beginner prerequisites.
4. Searches club knowledge for the relevant division.
5. Evaluates whether the retrieved evidence addresses both questions.
6. Combines the findings into a coherent response.
7. Identifies anything it cannot establish from available sources.
What this demonstrates: Query decomposition and multi-step retrieval.
3. Adaptive retrieval when evidence is insufficient
Agent feature
Student:

"Does the AI division teach machine learning to complete beginners?"

Ordinary RAG:
1. Retrieves documents mentioning the AI division.
2. Generates an answer based on the retrieved context.
If the documents only describe the division's general responsibilities, the model might incorrectly assume that it teaches beginners.

Agent-assisted RAG:
1. Searches for information about the AI division.
2. Examines whether the retrieved information explicitly describes its teaching activities.
3. Recognizes that the available evidence does not establish whether beginners are taught.
4. Performs a more targeted search for relevant educational materials.
5. Evaluates the additional evidence.
6. Explains what is confirmed and what remains unknown.
What this demonstrates: Evidence evaluation and adaptive retrieval.
4. Comparing information from multiple sources
Agent feature
Student:

"I'm interested in cybersecurity and software development. What is the difference between these two areas, and which one should I explore first?"

Ordinary RAG:
1. Retrieves information about cybersecurity.
2. Retrieves information about software development.
3. Generates a combined answer.
Agent-assisted RAG:
1. Identifies the two subjects being compared.
2. Retrieves educational material about cybersecurity.
3. Retrieves educational material about software development.
4. Checks whether both sources provide comparable information.
5. Identifies differences in their concepts, skills, and learning prerequisites.
6. Explains the differences.
7. Provides a suggested starting point based on the student's stated interests and available evidence.
What this demonstrates: Multi-source reasoning and evidence synthesis.
5. Clarifying ambiguous questions
Agent feature
Student:

"Tell me about the development division."

Ordinary RAG:

Retrieves information about the development division and generates an answer.

Agent-assisted RAG:
1. Recognizes that the question is broad.
2. Determines whether the available information supports a useful general answer.
3. If necessary, asks what the student wants to know: responsibilities, projects, technologies, or learning prerequisites.
4. Uses the student's clarification to perform a more targeted retrieval.
5. Produces an answer relevant to the clarified request.
What this demonstrates: Contextual clarification rather than blindly answering every ambiguous question.
6. Conversational context and follow-up questions
Agent feature
Student — First question:

"What is competitive programming?"

Assistant:

Explains competitive programming using the available educational materials.

Student — Follow-up:

"Which programming language should I learn for it?"

Ordinary RAG:

Might treat the second question independently and retrieve general programming information.

Agent-assisted RAG:
1. Understands that "it" refers to competitive programming.
2. Preserves the relevant conversational context.
3. Searches for programming-language recommendations supported by the knowledge base.
4. Explains the findings in the context of competitive programming.
5. Avoids presenting unsupported club-specific recommendations as facts.
What this demonstrates: Context-aware question interpretation and conversational memory.
7. Handling questions outside the knowledge base
RAG baseline + Agent safeguard
Student:

"What is the exact registration date for the next ASTU Excellence Club recruitment?"

Ordinary RAG:
1. Searches the knowledge base.
2. Finds no reliable supporting information.
3. Should communicate that the information is unavailable.
Agent-assisted RAG:
1. Identifies that the question concerns a potentially changing announcement.
2. Searches the available knowledge base.
3. Recognizes that no current recruitment date is available.
4. Does not invent a date or treat historical information as current.
5. Explains the limitation and directs the student toward the club's official communication channel, if appropriate.
What this demonstrates: Scope awareness, uncertainty handling, and refusal to fabricate information.
8. Building a learning path from multiple knowledge sources
Agent feature
Student:

"I want to become a backend developer. I'm a beginner. Can you help me understand what I should learn first and what topics I should study afterward?"

Ordinary RAG:

Retrieves relevant backend development materials and generates an answer.

Agent-assisted RAG:
1. Identifies the student's goal and experience level.
2. Searches for beginner programming resources.
3. Searches for relevant backend development materials.
4. Identifies prerequisite relationships between the topics.
5. Organizes the retrieved knowledge into a logical learning sequence.
6. Explains why each stage comes before the next.
7. Identifies missing learning resources rather than inventing materials supposedly available in the Knowledge Hub.
What this demonstrates: Goal-oriented multi-step retrieval and structured synthesis.
9. Consolidated feature and test-case register
Here is the initial list we can use as our architectural reference.
#	Example	Main capability	Classification
1	Basic club question	Semantic retrieval	RAG
2	AI learning + division	Query decomposition	Agent
3	Beginner AI division question	Adaptive retrieval	Agent
4	Cybersecurity vs development	Multi-source synthesis	Agent
5	Ambiguous division question	Clarification	Agent
6	Follow-up questions	Conversation context	Agent
7	Unavailable recruitment date	Uncertainty and scope handling	RAG + Agent
8	Backend learning path	Goal-oriented retrieval	Agent
10. Important architectural distinction
Not everything an Agent does needs a separate tool.

For example:
- Query decomposition is an Agent reasoning capability.
- Evidence evaluation is an Agent orchestration capability.
- Conversation context is a state-management capability.
- Searching the knowledge base is a tool capability.
- Generating embeddings is an existing RAG capability.
- File extraction and indexing remain deterministic ingestion operations.
We should implement these responsibilities in the appropriate layers rather than turning every feature into a tool.
Our working rule: Every feature we implement must have a concrete student scenario, an expected execution process, and a measurable acceptance test.

We can keep extending this example library, but I recommend treating these eight as our initial baseline. Once we have agreed on the examples, we can use them to redesign the architecture and identify exactly which Agent capabilities are justified.