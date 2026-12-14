
from pathlib import Path

from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.llms.google_genai import GoogleGenAI

from ai_engine.ingestion.indexer import load_index
from ai_engine.retrieval.retriever import (
    create_retriever,
    retrieve_nodes,
    retrieve_approved_nodes,
)
from ai_engine.retrieval.filters import filter_approved_nodes
from ai_engine.generation.prompts import (
    load_knowledge_assistant_prompt,
)
from ai_engine.generation.response_generator import (
    generate_response,
    NO_EVIDENCE_RESPONSE,
)
from server.core.config import settings


PROJECT_ROOT = Path(__file__).resolve().parent

INDEX_DIRECTORY = PROJECT_ROOT / "storage" / "vector_index"

SAMPLE_DOCUMENT_ID = "astu-excellence-club-sample-v1"


def create_ai_models():
    if settings.AI_PROVIDER != "google_genai":
        raise RuntimeError(
            "Only the Google GenAI provider is supported."
        )

    if (
        settings.GOOGLE_API_KEY is None
        or not settings.GOOGLE_API_KEY.get_secret_value()
    ):
        raise RuntimeError(
            "GOOGLE_API_KEY is missing from the environment."
        )

    api_key = settings.GOOGLE_API_KEY.get_secret_value()
    embedding_model = settings.EMBEDDING_MODEL

    
    if not embedding_model.startswith("models/"):
        embedding_model = f"models/{embedding_model}"

    embed_model = GoogleGenAIEmbedding(
        model_name=embedding_model,
        api_key=api_key,
    )

    llm = GoogleGenAI(
        model=settings.AI_MODEL,
        api_key=api_key,
    )

    return embed_model, llm


def main():
    
    print("Initializing AI models...")

    embed_model, llm = create_ai_models()

    print("AI models initialized successfully.")

    print("\nLoading persisted vector index...")

    index = load_index(
        embed_model=embed_model,
        persist_dir=INDEX_DIRECTORY,
    )

    print("Vector index loaded successfully.")

    query = "Which divisions does the ASTU Excellence Club have?"

    print(f"\nStudent question: {query}")

    retriever = create_retriever(
        index=index,
        similarity_top_k=5,
    )

    retrieved_nodes = retrieve_nodes(
        retriever=retriever,
        query=query,
    )

    if not retrieved_nodes:
        raise RuntimeError(
            "Retrieval returned no relevant Nodes."
        )

    print(f"\nRetrieved Nodes: {len(retrieved_nodes)}")

    sample_nodes = [
        node
        for node in retrieved_nodes
        if node.metadata.get("document_id") == SAMPLE_DOCUMENT_ID
    ]

    if not sample_nodes:
        raise RuntimeError(
            "The provisional sample document was not retrieved."
        )

    print("Sample document retrieval: PASSED")

    
    approved_nodes = filter_approved_nodes(sample_nodes)

    if approved_nodes:
        raise RuntimeError(
            "Approved filtering failed: provisional Nodes were approved."
        )

    print("Approved access filtering: PASSED")
    print("Provisional document correctly rejected.")
    print("\nTesting progressive approved retrieval...")

    progressive_nodes = retrieve_approved_nodes(
          index=index,
          query=query,
          approved_top_k=5,
       )

    if any(
       node.metadata.get("review_status") != "approved"
    for node in progressive_nodes
    ):
     raise RuntimeError(
        "Progressive retrieval returned unapproved Nodes."
    )

    print(
       f"Progressive retrieval: PASSED "
       f"({len(progressive_nodes)} approved Nodes returned)"
    )

    prompt = load_knowledge_assistant_prompt()

    approved_response = generate_response(
        query=query,
        nodes=approved_nodes,
        llm=llm,
        prompt=prompt,
    )

    if approved_response.response != NO_EVIDENCE_RESPONSE:
        raise RuntimeError(
            "The system did not abstain when approved evidence was missing."
        )

    print("Approved answer abstention: PASSED")

    print("\nRunning isolated generation test...")

    test_response = generate_response(
        query=query,
        nodes=sample_nodes,
        llm=llm,
        prompt=prompt,
    )

    if not test_response.response.strip():
        raise RuntimeError("Generation returned an empty answer.")

    if not test_response.metadata.get("sources"):
        raise RuntimeError("No source manifest was generated.")

    print("\nGenerated test answer:")
    print(test_response.response)

    print("\nSource manifest:")

    for source in test_response.metadata["sources"]:
        print(
            f"- {source['label']}: {source['file_name']}"
        )

    print("\nAI ENGINE TEST COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
