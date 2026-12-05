
from collections.abc import Sequence

from llama_index.core import Document
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import BaseNode



CHUNK_SIZE = 512
CHUNK_OVERLAP = 50


def chunk_documents(
    documents: Sequence[Document],
) -> list[BaseNode]:
    
   
    if not isinstance(documents, Sequence) or isinstance(
        documents, (str, bytes)
    ):
        raise TypeError(
            "Expected a sequence of LlamaIndex Documents."
        )

    if not documents:
        raise ValueError(
            "No documents provided for chunking."
        )

    for document in documents:
        if not isinstance(document, Document):
            raise TypeError(
                "Every item must be a LlamaIndex Document."
            )

    
    valid_documents = [
        document
        for document in documents
        if document.text and document.text.strip()
    ]

    if not valid_documents:
        raise ValueError(
            "No documents contain usable text."
        )

    
    splitter = SentenceSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        include_metadata=True,
        include_prev_next_rel=True,
    )

  
    nodes = splitter.get_nodes_from_documents(
        valid_documents,
        show_progress=False,
    )

  
    if not nodes:
        raise ValueError(
            "Chunking did not produce any Nodes."
        )

    return nodes
