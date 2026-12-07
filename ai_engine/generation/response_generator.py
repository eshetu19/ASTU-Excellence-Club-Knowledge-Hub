
from collections.abc import Sequence
from typing import Any

from llama_index.core.base.llms.base import BaseLLM
from llama_index.core.base.response.schema import Response
from llama_index.core.prompts import PromptTemplate
from llama_index.core.schema import MetadataMode, NodeWithScore


NO_EVIDENCE_RESPONSE = (
    "I couldn't find sufficient verified information "
    "in the available club documents to answer that question."
)


def _format_source_context(
    nodes: Sequence[NodeWithScore],
) -> tuple[str, list[dict[str, Any]]]:
    

    context_parts = []
    source_manifest = []

    for index, result in enumerate(nodes, start=1):
        metadata = result.metadata

        source_label = f"Source {index}"

        file_name = metadata.get(
            "file_name",
            "Unknown source",
        )

        page_number = metadata.get("page_number")

        source_header = f"[{source_label} | {file_name}"

        if page_number is not None:
            source_header += f" | Page {page_number}"

        source_header += "]"

        passage = result.node.get_content(
            metadata_mode=MetadataMode.NONE
        ).strip()

        context_parts.append(
            f"{source_header}\n{passage}"
        )

        source_manifest.append(
            {
                "label": source_label,
                "node_id": result.node_id,
                "file_name": file_name,
                "page_number": page_number,
                "document_id": metadata.get("document_id"),
            }
        )

    context = "\n\n".join(context_parts)

    return context, source_manifest


def generate_response(
    query: str,
    nodes: Sequence[NodeWithScore],
    llm: BaseLLM,
    prompt: PromptTemplate,
) -> Response:
    

    if not isinstance(query, str):
        raise TypeError(
            "The query must be a string."
        )

    query = query.strip()

    if not query:
        raise ValueError(
            "The query cannot be empty."
        )

    if not isinstance(nodes, Sequence) or isinstance(
        nodes, (str, bytes)
    ):
        raise TypeError(
            "Expected a sequence of NodeWithScore objects."
        )

    if not isinstance(llm, BaseLLM):
        raise TypeError(
            "Expected a configured LlamaIndex BaseLLM."
        )

    if not isinstance(prompt, PromptTemplate):
        raise TypeError(
            "Expected a LlamaIndex PromptTemplate."
        )

    for node in nodes:
        if not isinstance(node, NodeWithScore):
            raise TypeError(
                "Every item must be a NodeWithScore."
            )

        if not node.node.get_content(
            metadata_mode=MetadataMode.NONE
        ).strip():
            raise ValueError(
                "Retrieved Nodes must contain usable text."
            )


    if not nodes:
        return Response(
            response=NO_EVIDENCE_RESPONSE,
            source_nodes=[],
            metadata={
                "sources": [],
            },
        )

  
    context, source_manifest = _format_source_context(
        nodes
    )

    
    formatted_prompt = prompt.format(
        context_str=context,
        query_str=query,
    )

    llm_response = llm.complete(
        formatted_prompt
    )

    answer = llm_response.text.strip()

    if not answer:
        raise RuntimeError(
            "The language model returned an empty response."
        )

    
    return Response(
        response=answer,
        source_nodes=list(nodes),
        metadata={
            "sources": source_manifest,
        },
    )
