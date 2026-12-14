
from pathlib import Path
from typing import Any

from llama_index.core import VectorStoreIndex
from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.base.llms.base import BaseLLM
from llama_index.core.base.response.schema import Response

from ai_engine.ingestion.loader import load_document
from ai_engine.ingestion.chunker import chunk_documents
from ai_engine.ingestion.indexer import (
    DEFAULT_PERSIST_DIR,
    add_nodes,
    build_index,
    load_index,
)

from ai_engine.retrieval.retriever import retrieve_approved_nodes
from ai_engine.generation.prompts import (
    load_knowledge_assistant_prompt,
)
from ai_engine.generation.response_generator import (
    generate_response,
)


def ingest_document(
    file_path: str | Path,
    embed_model: BaseEmbedding,
    metadata: dict[str, Any] | None = None,
    persist_dir: str | Path = DEFAULT_PERSIST_DIR,
) -> VectorStoreIndex:
    

    
    documents = load_document(
        file_path=file_path,
        metadata=metadata,
    )

    
    nodes = chunk_documents(documents)

   
    index_path = Path(persist_dir)

    if index_path.exists() and not index_path.is_dir():
        raise NotADirectoryError(
            f"Index persistence path is not a directory: {index_path}"
        )

    index_exists = (
        index_path.exists()
        and any(index_path.iterdir())
    )

    
    if not index_exists:
        return build_index(
            nodes=nodes,
            embed_model=embed_model,
            persist_dir=index_path,
        )

    index = load_index(
        embed_model=embed_model,
        persist_dir=index_path,
    )

    return add_nodes(
        index=index,
        nodes=nodes,
        persist_dir=index_path,
    )


def answer_question(
    query: str,
    index: VectorStoreIndex,
    llm: BaseLLM,
    similarity_top_k: int = 5,
) -> Response:
    

    
    approved_nodes = retrieve_approved_nodes(
        
             index=index,
             query=query,
             approved_top_k=similarity_top_k,
     )

    
    prompt = load_knowledge_assistant_prompt()

   
    response = generate_response(
        query=query,
        nodes=approved_nodes,
        llm=llm,
        prompt=prompt,
    )

    return response
