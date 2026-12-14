
import logging
import uuid

from google.genai.errors import APIError
from llama_index.core import VectorStoreIndex
from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.base.llms.base import BaseLLM
from sqlalchemy.orm import Session

from ai_engine.generation.prompts import (
    load_knowledge_assistant_prompt,
)
from ai_engine.generation.response_generator import (
    generate_response,
)
from ai_engine.ingestion.indexer import load_index
from ai_engine.retrieval.retriever import (
    create_retriever,
    retrieve_nodes,
)

from server.core.config import settings
from server.core.exceptions import (
    AIProviderUnavailableError,
    ApplicationValidationError,
    DocumentProcessingError,
)
from server.models.document import Document
from server.schemas.chat import (
    ChatRequest,
    ChatResponse,
    SourceCitation,
)


logger = logging.getLogger(__name__)

SIMILARITY_TOP_K = 10
MAX_SIMILARITY_TOP_K = 50


class ChatService:
    """Business logic for public knowledge-base questions."""

    def __init__(
        self,
        db: Session,
        embed_model: BaseEmbedding,
        llm: BaseLLM,
    ):
        self.db = db
        self.embed_model = embed_model
        self.llm = llm

    # INDEX MANAGEMENT

    def _get_index(self) -> VectorStoreIndex:
        """Load the persisted knowledge-base index."""

        try:
            return load_index(
                embed_model=self.embed_model,
                persist_dir=settings.VECTOR_STORE_DIR,
            )

        except (FileNotFoundError, ValueError) as error:
            raise DocumentProcessingError(
                "The knowledge base is not available yet."
            ) from error

        except Exception as error:
            logger.exception("Failed to load the knowledge index.")

            raise DocumentProcessingError(
                "Unable to access the knowledge base."
            ) from error

    # CURRENT DATABASE APPROVAL FILTERING

    def _filter_approved_nodes(
        self,
        nodes: list,
        document_status_cache: dict[int, bool] | None = None,
    ) -> list:
        """
        Keep only Nodes belonging to documents that are currently
        approved and successfully processed in the database.

        Database state is authoritative. Vector metadata alone
        must never grant access to a document.
        """

        if document_status_cache is None:
            document_status_cache = {}

        approved_nodes = []

        for node_with_score in nodes:
            node = node_with_score.node
            document_id = node.metadata.get("document_id")

            if document_id is None:
                continue

            try:
                document_id = int(document_id)
            except (TypeError, ValueError):
                continue

            if document_id not in document_status_cache:
                document = self.db.get(Document, document_id)

                document_status_cache[document_id] = (
                    document is not None
                    and document.review_status == "approved"
                    and document.processing_status == "completed"
                )

            if document_status_cache[document_id]:
                approved_nodes.append(node_with_score)

        return approved_nodes

    # PROGRESSIVE APPROVED RETRIEVAL

    def _retrieve_approved_nodes(
        self,
        index: VectorStoreIndex,
        query: str,
    ) -> list:
        """
        Expand retrieval until enough currently approved evidence
        is found or the search limit is reached.

        Candidate limits: 10 -> 20 -> 40 -> 50.
        """

        candidate_limit = SIMILARITY_TOP_K
        document_status_cache = {}

        while True:
            retriever = create_retriever(
                index=index,
                similarity_top_k=candidate_limit,
            )

            retrieved_nodes = retrieve_nodes(
                retriever=retriever,
                query=query,
            )

            approved_nodes = self._filter_approved_nodes(
                nodes=retrieved_nodes,
                document_status_cache=document_status_cache,
            )

            if len(approved_nodes) >= SIMILARITY_TOP_K:
                return approved_nodes[:SIMILARITY_TOP_K]

            if len(retrieved_nodes) < candidate_limit:
                return approved_nodes

            if candidate_limit >= MAX_SIMILARITY_TOP_K:
                return approved_nodes

            candidate_limit = min(
                candidate_limit * 2,
                MAX_SIMILARITY_TOP_K,
            )

    # SOURCE CITATIONS

    def _extract_sources(
        self,
        nodes: list,
    ) -> list[SourceCitation]:
        """
        Return unique titles of documents that are still approved
        and successfully processed in the database.
        """

        sources = []
        seen_document_ids = set()

        for node_with_score in nodes:
            node = node_with_score.node

            try:
                document_id = int(
                    node.metadata.get("document_id")
                )
            except (TypeError, ValueError):
                continue

            if document_id in seen_document_ids:
                continue

            document = self.db.get(Document, document_id)

            if document is None:
                continue

            if (
                document.review_status != "approved"
                or document.processing_status != "completed"
            ):
                continue

            seen_document_ids.add(document_id)

            sources.append(
                SourceCitation(
                    document_title=document.title,
                )
            )

        return sources

    # QUESTION ANSWERING

    def ask_question(
        self,
        request: ChatRequest,
    ) -> ChatResponse:
        """Retrieve approved evidence and generate a grounded answer."""

        question = request.question.strip()

        if not question:
            raise ApplicationValidationError(
                "Please provide a question."
            )

        try:
            index = self._get_index()

            approved_nodes = self._retrieve_approved_nodes(
                index=index,
                query=question,
            )

            prompt = load_knowledge_assistant_prompt()

            response = generate_response(
                query=question,
                nodes=approved_nodes,
                llm=self.llm,
                prompt=prompt,
            )

            sources = self._extract_sources(approved_nodes)
            answer = response.response or ""

            return ChatResponse(
                answer=answer,
                sources=sources,
                has_evidence=bool(approved_nodes),
                conversation_id=(
                    request.conversation_id or uuid.uuid4().hex
                ),
            )

        except (
            ApplicationValidationError,
            DocumentProcessingError,
        ):
            raise

        except APIError as error:
            if error.code in (429, 503):
                logger.warning(
                    "Google GenAI request temporarily unavailable "
                    "(HTTP %s).",
                    error.code,
                )
                raise AIProviderUnavailableError() from error

            logger.exception("Google GenAI request failed.")

            raise DocumentProcessingError(
                "Unable to generate an answer. Please try again later."
            ) from error

        except Exception as error:
            logger.exception("Question answering failed.")

            raise DocumentProcessingError(
                "Unable to generate an answer. Please try again later."
            ) from error
