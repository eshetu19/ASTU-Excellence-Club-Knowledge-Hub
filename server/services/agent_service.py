
import json
from typing import Any

from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.tools import FunctionTool
from llama_index.core.llms import ChatMessage
from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.base.llms.base import BaseLLM
from sqlalchemy.orm import Session

from server.services.agent_retrieval import AgentRetrievalAdapter
from server.services.agent_conversation_service import (
    AgentConversationService,
)


AGENT_SYSTEM_PROMPT = """
You are the ASTU Excellence Club Knowledge Hub assistant.

Your purpose is to answer student questions using the official knowledge
available in the knowledge base.

RULES:

1. For factual questions about ASTU Excellence Club, its membership,
   divisions, programs, activities, or educational resources, use the
   search_knowledge_base tool.

2. Never invent club policies, dates, requirements, people, events,
   contacts, or other factual information.

3. Base factual answers on the evidence returned by the search tool.

4. If the tool returns no evidence, clearly explain that the knowledge
   base does not currently contain enough information to answer reliably.

5. If the evidence only partially answers a question, explain what is
   known and what remains unconfirmed.

6. Never describe provisional or unverified information as officially
   confirmed.

7. Do not reveal internal implementation details, API keys, credentials,
   database records, or administrative functionality.

8. Answer clearly and naturally. Use lists when they improve readability.

9. Do not invent document titles or sources. Only cite sources returned
   by the search_knowledge_base tool.

10. Use previous conversation messages to understand follow-up questions.
    When a question depends on earlier context, use that context to
    understand what the student is referring to.
"""


class AgentService:
    def __init__(
        self,
        db: Session,
        embed_model: BaseEmbedding,
        llm: BaseLLM,
    ):
        self.db = db

        self.retrieval_adapter = AgentRetrievalAdapter(
            db=db,
            embed_model=embed_model,
            llm=llm,
        )

        self.conversation_service = AgentConversationService(db=db)

        self.sources: dict[int, dict[str, Any]] = {}

        self.search_tool = FunctionTool.from_defaults(
            fn=self.search_knowledge_base,
            name="search_knowledge_base",
            description=(
                "Search the ASTU Excellence Club knowledge base for "
                "relevant information. Use this tool whenever a student "
                "asks factual questions about the club, membership, "
                "divisions, programs, activities, or educational resources. "
                "Returns evidence excerpts and their document sources."
            ),
        )

        self.agent = FunctionAgent(
            name="ASTUKnowledgeAssistant",
            description=(
                "Answers student questions using the ASTU Excellence "
                "Club knowledge base."
            ),
            system_prompt=AGENT_SYSTEM_PROMPT,
            tools=[self.search_tool],
            llm=llm,
            streaming=False,
            allow_parallel_tool_calls=False,
            early_stopping_method="generate",
        )

    def search_knowledge_base(self, query: str) -> str:
        results = self.retrieval_adapter.search(
            query=query,
            top_k=6,
        )

        for source in results["sources"]:
            document_id = source["document_id"]
            self.sources[document_id] = source

        return json.dumps(results, ensure_ascii=False)

    async def ask(
        self,
        question: str,
        conversation_id: str | None = None,
    ) -> dict:
        if not isinstance(question, str):
            raise TypeError("Question must be a string.")

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        if len(question) > 2000:
            raise ValueError("Question exceeds the maximum allowed length.")

        # Create a new conversation or validate an existing one.
        if conversation_id is None:
            conversation_id = (
                self.conversation_service.create_conversation()
            )
        else:
            self.conversation_service.get_conversation(conversation_id)

        # Retrieve previous messages from the database.
        stored_history = self.conversation_service.get_history(
            conversation_id=conversation_id,
        )

        # Convert stored messages into LlamaIndex ChatMessage objects.
        chat_history = [
            ChatMessage(
                role=message["role"],
                content=message["content"],
            )
            for message in stored_history
        ]

        self.sources.clear()

        # Run the agent with previous conversation context.
        handler = self.agent.run(
            user_msg=question,
            chat_history=chat_history,
            max_iterations=5,
        )

        result = await handler

        answer = (result.response.content or "").strip()

        if not answer:
            raise RuntimeError("The agent returned an empty response.")

        # Persist the completed conversation turn.
        self.conversation_service.add_turn(
            conversation_id=conversation_id,
            user_message=question,
            assistant_message=answer,
        )

        return {
            "answer": answer,
            "sources": list(self.sources.values()),
            "has_evidence": bool(self.sources),
            "conversation_id": conversation_id,
        }
