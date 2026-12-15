
import asyncio

from server.database.connection import SessionLocal
from server.core.config import settings
from server.main import app
from server.services.agent_retrieval import AgentRetrievalAdapter


async def main():
    # Execute FastAPI startup so app.state models are initialized.
    async with app.router.lifespan_context(app):

        db = SessionLocal()

        try:
            embed_model = app.state.embed_model
            llm = app.state.llm

            adapter = AgentRetrievalAdapter(
                db=db,
                embed_model=embed_model,
                llm=llm,
            )

            results = adapter.search(
                query="Tell me about ASTU Excellence Club",
                top_k=6,
            )

            print("\n--- RETRIEVAL TEST ---")
            print("Vector store:", settings.VECTOR_STORE_DIR)
            print("Has evidence:", results["has_evidence"])
            print("Evidence chunks:", len(results["evidence"]))

            print("\n--- SOURCES ---")
            for source in results["sources"]:
                print(
                    f"- {source['document_title']} "
                    f"(Category: {source['category']})"
                )

            print("\n--- EVIDENCE PREVIEW ---")
            for item in results["evidence"][:2]:
                print("\nDocument:", item["document_title"])
                print("Content:", item["content"][:300])

            print("\nRetrieval test completed.")

        finally:
            db.close()


if __name__ == "__main__":
    asyncio.run(main())
