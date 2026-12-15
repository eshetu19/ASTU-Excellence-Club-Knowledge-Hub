
from sqlalchemy import select
from sqlalchemy.orm import Session

from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.base.llms.base import BaseLLM

from server.models.category import Category
from server.models.document import Document
from server.services.chat_service import ChatService


class AgentRetrievalAdapter:
    """
    Provides approved knowledge-base evidence to the AI agent.

    Reuses the existing ChatService retrieval implementation.
    Does not modify the index, ingestion pipeline, or existing RAG.
    """

    MAX_RESULTS = 10
    MAX_QUERY_LENGTH = 2000

    def __init__(
        self,
        db: Session,
        embed_model: BaseEmbedding,
        llm: BaseLLM,
    ):
        self.db = db

        self.chat_service = ChatService(
            db=db,
            embed_model=embed_model,
            llm=llm,
        )

    def search(
        self,
        query: str,
        top_k: int = 6,
    ) -> dict:
        """
        Retrieve relevant evidence from currently approved documents.

        Returns evidence chunks and their source metadata.
        """

        # Validate query.
        if not isinstance(query, str):
            raise TypeError("Query must be a string.")

        query = query.strip()

        if not query:
            raise ValueError("Query cannot be empty.")

        if len(query) > self.MAX_QUERY_LENGTH:
            raise ValueError(
                "Query exceeds the maximum allowed length."
            )

        # Validate result limit.
        if isinstance(top_k, bool) or not isinstance(top_k, int):
            raise TypeError("top_k must be an integer.")

        if not 1 <= top_k <= self.MAX_RESULTS:
            raise ValueError(
                f"top_k must be between 1 and {self.MAX_RESULTS}."
            )

        # Reuse the existing RAG index and secure retrieval.
        index = self.chat_service._get_index()

        retrieved_nodes = (
            self.chat_service._retrieve_approved_nodes(
                index=index,
                query=query,
            )
        )

        retrieved_nodes = retrieved_nodes[:top_k]

        if not retrieved_nodes:
            return {
                "query": query,
                "has_evidence": False,
                "evidence": [],
                "sources": [],
            }

        # Collect document IDs from retrieved nodes.
        document_ids = set()

        for node_with_score in retrieved_nodes:
            document_id = (
                node_with_score.node.metadata.get("document_id")
            )

            try:
                document_id = int(document_id)
            except (TypeError, ValueError):
                continue

            document_ids.add(document_id)

        if not document_ids:
            return {
                "query": query,
                "has_evidence": False,
                "evidence": [],
                "sources": [],
            }

        # Recheck current database state.
        # This is deliberately separate from vector metadata.
        rows = self.db.execute(
            select(
                Document.id,
                Document.title,
                Document.review_status,
                Document.processing_status,
                Category.name,
            )
            .join(
                Category,
                Document.category_id == Category.id,
            )
            .where(Document.id.in_(document_ids))
        ).all()

        approved_documents = {}

        for row in rows:
            (
                document_id,
                title,
                review_status,
                processing_status,
                category_name,
            ) = row

            if (
                review_status == "approved"
                and processing_status == "completed"
            ):
                approved_documents[document_id] = {
                    "document_title": title,
                    "category": category_name,
                }

        # Only return chunks belonging to currently approved documents.
        evidence = []
        sources = {}
        
        for node_with_score in retrieved_nodes:
            node = node_with_score.node

            try:
                document_id = int(
                    node.metadata.get("document_id")
                )
            except (TypeError, ValueError):
                continue

            document = approved_documents.get(document_id)

            if document is None:
                continue

            content = node.get_content().strip()

            if not content:
                continue

            evidence.append(
                {
                    "content": content,
                    "document_id": document_id,
                    "document_title": document["document_title"],
                    "category": document["category"],
                    "relevance_score": (
                        float(node_with_score.score)
                        if node_with_score.score is not None
                        else None
                    ),
                }
            )

            sources[document_id] = {
                "document_id": document_id,
                "document_title": document["document_title"],
                "category": document["category"],
            }

        return {
            "query": query,
            "has_evidence": bool(evidence),
            "evidence": evidence,
            "sources": list(sources.values()),
        }
