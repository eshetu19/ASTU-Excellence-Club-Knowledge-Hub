from llama_index.core import VectorStoreIndex
from llama_index.core.base.base_retriever import BaseRetriever
from llama_index.core.schema import NodeWithScore
from ai_engine.retrieval.filters import filter_approved_nodes

DEFAULT_SIMILARITY_TOP_K=5

def create_retriever(
    index:VectorStoreIndex,
    similarity_top_k:int=DEFAULT_SIMILARITY_TOP_K
    )->BaseRetriever:
    if not isinstance(index,VectorStoreIndex):
        raise TypeError("the index is not vectorStoreindex")
    
    if isinstance(similarity_top_k,bool) or not isinstance(similarity_top_k,int):
        raise TypeError("top_k must be an integer")
    if similarity_top_k <=0:
        raise ValueError("top_k must be greater than zero")
    
    retriever=index.as_retriever(similarity_top_k=similarity_top_k)
    return retriever

def retrieve_nodes(
    retriever:BaseRetriever,
    query:str
)->list[NodeWithScore]:
    if not isinstance(query,str):
        raise TypeError("the query must be a string")
    query=query.strip()
    if not query:
        raise ValueError("the query cannot be empty.")
    nodes=retriever.retrieve(query)
    return nodes



def retrieve_approved_nodes(
    index: VectorStoreIndex,
    query: str,
    approved_top_k: int = DEFAULT_SIMILARITY_TOP_K,
    max_similarity_top_k: int = 50,
) -> list[NodeWithScore]:
    
    if not isinstance(query, str):
       raise TypeError("the query must be a string")

    query = query.strip()

    if not query:
       raise ValueError("the query cannot be empty.")
    
    if isinstance(approved_top_k, bool) or not isinstance(approved_top_k, int):
        raise TypeError("approved_top_k must be an integer")

    if approved_top_k <= 0:
        raise ValueError("approved_top_k must be greater than zero")

    if isinstance(max_similarity_top_k, bool) or not isinstance(max_similarity_top_k, int):
        raise TypeError("max_similarity_top_k must be an integer")

    if max_similarity_top_k < approved_top_k:
        raise ValueError(
            "max_similarity_top_k must be greater than or equal to approved_top_k"
        )

    candidate_limit = approved_top_k

    while True:
        retriever = create_retriever(
            index=index,
            similarity_top_k=candidate_limit,
        )

        retrieved_nodes = retrieve_nodes(
            retriever=retriever,
            query=query,
        )

        approved_nodes = filter_approved_nodes(retrieved_nodes)

        if len(approved_nodes) >= approved_top_k:
            return approved_nodes[:approved_top_k]

        if (
            len(retrieved_nodes) < candidate_limit
            or candidate_limit >= max_similarity_top_k
        ):
            return approved_nodes[:approved_top_k]

        candidate_limit = min(
            candidate_limit * 2,
            max_similarity_top_k,
        )
