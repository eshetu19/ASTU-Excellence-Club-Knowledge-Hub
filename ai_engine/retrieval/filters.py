
from collections.abc import Sequence

from llama_index.core.schema import NodeWithScore


def _is_publicly_approved(
    node: NodeWithScore,
) -> bool:
    

    metadata = node.metadata

    if not isinstance(metadata, dict):
        return False

    return (
        metadata.get("visibility") == "public"
        and metadata.get("verification_status") == "verified"
        and metadata.get("approved_for_public") is True
    )


def filter_public_nodes(
    nodes: Sequence[NodeWithScore],
) -> list[NodeWithScore]:
    

    if not isinstance(nodes, Sequence) or isinstance(
        nodes, (str, bytes)
    ):
        raise TypeError(
            "Expected a sequence of LlamaIndex NodeWithScore objects."
        )

    for node in nodes:
        if not isinstance(node, NodeWithScore):
            raise TypeError(
                "Every item must be a LlamaIndex NodeWithScore."
            )

    return [
        node
        for node in nodes
        if _is_publicly_approved(node)
    ]
