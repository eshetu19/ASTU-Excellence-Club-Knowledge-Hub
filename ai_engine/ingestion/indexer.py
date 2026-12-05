
from collections.abc import Sequence
from pathlib import Path

from llama_index.core import (
    StorageContext,
    VectorStoreIndex,
    load_index_from_storage,
)
from llama_index.core.base.embeddings.base import BaseEmbedding
from llama_index.core.schema import BaseNode


# Project paths and indexing configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_PERSIST_DIR = PROJECT_ROOT / "storage" / "vector_index"

INSERT_BATCH_SIZE = 64


def _validate_nodes(
    nodes: Sequence[BaseNode],
) -> list[BaseNode]:
    """Validate and normalize Nodes before indexing."""

    if not isinstance(nodes, Sequence) or isinstance(
        nodes, (str, bytes)
    ):
        raise TypeError("Expected a sequence of LlamaIndex Nodes.")

    if not nodes:
        raise ValueError("No Nodes provided for indexing.")

    for node in nodes:
        if not isinstance(node, BaseNode):
            raise TypeError("Every item must be a LlamaIndex Node.")

        if not node.get_content().strip():
            raise ValueError("Cannot index a Node with empty content.")

    return list(nodes)


def build_index(
    nodes: Sequence[BaseNode],
    embed_model: BaseEmbedding,
    persist_dir: str | Path = DEFAULT_PERSIST_DIR,
) -> VectorStoreIndex:
    """
    Build a new vector index and persist it to disk.

    Raises:
        TypeError: If the input contains invalid Nodes.
        ValueError: If no usable Nodes are provided.
        FileExistsError: If the storage directory is not empty.
    """

    valid_nodes = _validate_nodes(nodes)

    path = Path(persist_dir)

    # Prevent accidentally overwriting an existing index.
    if path.exists() and any(path.iterdir()):
        raise FileExistsError(
            f"Index storage already contains data: {path}"
        )

    path.mkdir(parents=True, exist_ok=True)

    # Create the vector index and generate embeddings.
    index = VectorStoreIndex(
        nodes=valid_nodes,
        embed_model=embed_model,
        insert_batch_size=INSERT_BATCH_SIZE,
        show_progress=False,
    )

    # Persist the index to disk.
    index.storage_context.persist(
        persist_dir=str(path)
    )

    return index


def load_index(
    embed_model: BaseEmbedding,
    persist_dir: str | Path = DEFAULT_PERSIST_DIR,
) -> VectorStoreIndex:
    """
    Load an existing vector index from persistent storage.

    Raises:
        FileNotFoundError: If the index directory is missing.
        ValueError: If the directory contains no saved index.
    """

    path = Path(persist_dir)

    if not path.exists() or not path.is_dir():
        raise FileNotFoundError(
            f"Index storage directory does not exist: {path}"
        )

    if not any(path.iterdir()):
        raise ValueError(
            f"No saved index found in: {path}"
        )

    # Reconstruct the storage context.
    storage_context = StorageContext.from_defaults(
        persist_dir=str(path)
    )

    # Restore the existing index.
    index = load_index_from_storage(
        storage_context,
        embed_model=embed_model,
    )

    if not isinstance(index, VectorStoreIndex):
        raise TypeError("The loaded index is not a VectorStoreIndex.")

    return index


def add_nodes(
    index: VectorStoreIndex,
    nodes: Sequence[BaseNode],
    persist_dir: str | Path = DEFAULT_PERSIST_DIR,
) -> VectorStoreIndex:
    """
    Add new Nodes to an existing index and persist the changes.

    Raises:
        TypeError: If the index or Nodes are invalid.
        ValueError: If no usable Nodes are provided.
    """

    if not isinstance(index, VectorStoreIndex):
        raise TypeError("Expected an existing VectorStoreIndex.")

    valid_nodes = _validate_nodes(nodes)

    # Generate embeddings and insert the new Nodes.
    index.insert_nodes(valid_nodes)

    # Save the updated index.
    index.storage_context.persist(
        persist_dir=str(Path(persist_dir))
    )

    return index
