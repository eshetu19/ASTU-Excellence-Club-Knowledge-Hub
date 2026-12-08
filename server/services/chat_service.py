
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

    # ---------------------------------------------------------
    # Index management
    # ---------------------------------------------------------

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

    # ---------------------------------------------------------
    # Public evidence filtering
    # ---------------------------------------------------------

    def _filter_approved_nodes(self, nodes: list) -> list:
        """
        Keep only Nodes belonging to currently verified,
        publicly visible, approved database documents.
        """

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

            document = self.db.get(Document, document_id)

            if document is None:
                continue

            if document.processing_status != "completed":
                continue

            if document.visibility != "public":
                continue

            if document.verification_status != "verified":
                continue

            if not document.approved_for_public:
                continue

            approved_nodes.append(node_with_score)

        return approved_nodes

    # ---------------------------------------------------------
    # Source citations
    # ---------------------------------------------------------

    def _extract_sources(
        self,
        nodes: list,
    ) -> list[SourceCitation]:
        """Build citations from the approved evidence."""

        sources = []
        seen_sources = set()

        for node_with_score in nodes:
            node = node_with_score.node

            try:
                document_id = int(
                    node.metadata.get("document_id")
                )
            except (TypeError, ValueError):
                continue

            document = self.db.get(Document, document_id)

            if document is None:
                continue

            page_number = node.metadata.get("page_number")

            source_key = (document_id, page_number)

            if source_key in seen_sources:
                continue

            seen_sources.add(source_key)

            score = node_with_score.score

            sources.append(
                SourceCitation(
                    document_id=document.id,
                    document_title=document.title,
                    filename=document.original_filename,
                    page_number=page_number,
                    relevance_score=(
                        float(score) if score is not None else None
                    ),
                )
            )

        return sources

    # ---------------------------------------------------------
    # Question answering
    # ---------------------------------------------------------

    def ask_question(
        self,
        request: ChatRequest,
    ) -> ChatResponse:
        """
        Retrieve approved evidence and generate a grounded answer.
        """

        question = request.question.strip()

        if not question:
            raise ApplicationValidationError(
                "Please provide a question."
            )

        try:
            index = self._get_index()

            retriever = create_retriever(
                index=index,
                similarity_top_k=SIMILARITY_TOP_K,
            )

            retrieved_nodes = retrieve_nodes(
                retriever=retriever,
                query=question,
            )

            # Revalidate permissions against current database records.
            approved_nodes = self._filter_approved_nodes(
                retrieved_nodes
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

        except (ApplicationValidationError, DocumentProcessingError):
            raise

        except APIError as error:
            if error.code in (429, 503):
                logger.warning(
                    "Google GenAI request temporarily unavailable (HTTP %s).",
                    error.code,
                )
                raise AIProviderUnavailableError() from error

            logger.exception("Google GenAI request failed.")
            raise DocumentProcessingError(
                "Unable to generate an answer. Please try again later."
            ) from error

        except Exception as error:
            logger.exception(
                "Question answering failed."
            )

            raise DocumentProcessingError(
                "Unable to generate an answer. Please try again later."
            ) from error
