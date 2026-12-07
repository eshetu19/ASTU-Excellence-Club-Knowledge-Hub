
import os
from pathlib import Path

from dotenv import load_dotenv

from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.llms.google_genai import GoogleGenAI

from ai_engine.ingestion.indexer import load_index
from ai_engine.retrieval.retriever import (
    create_retriever,
    retrieve_nodes,
)
from ai_engine.retrieval.filters import filter_public_nodes
from ai_engine.generation.prompts import (
    load_knowledge_assistant_prompt,
)
from ai_engine.generation.response_generator import (
    generate_response,
    NO_EVIDENCE_RESPONSE,
)


PROJECT_ROOT = Path(__file__).resolve().parent

INDEX_DIRECTORY = PROJECT_ROOT / "storage" / "vector_index"

SAMPLE_DOCUMENT_ID = "astu-excellence-club-sample-v1"


def create_ai_models():
    
    load_dotenv()

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY is missing from the environment."
        )

    embed_model = GoogleGenAIEmbedding(
        model_name="models/gemini-embedding-001",
        api_key=api_key,
    )

    llm = GoogleGenAI(
        model="gemini-3.8-flash",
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

    
    public_nodes = filter_public_nodes(sample_nodes)

    if public_nodes:
        raise RuntimeError(
            "Public filtering failed: provisional Nodes were approved."
        )

    print("Public access filtering: PASSED")
    print("Provisional document correctly rejected.")

    prompt = load_knowledge_assistant_prompt()

     public_response = generate_response(
        query=query,
        nodes=public_nodes,
        llm=llm,
        prompt=prompt,
    )

    if public_response.response != NO_EVIDENCE_RESPONSE:
        raise RuntimeError(
            "The system did not abstain when public evidence was missing."
        )

    print("Public answer abstention: PASSED")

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
