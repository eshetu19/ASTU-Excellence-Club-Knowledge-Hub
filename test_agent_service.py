
import asyncio

from server.database.connection import SessionLocal
from server.main import app
from server.services.agent_service import AgentService


async def main():
    async with app.router.lifespan_context(app):

        db = SessionLocal()

        try:
            agent_service = AgentService(
                db=db,
                embed_model=app.state.embed_model,
                llm=app.state.llm,
            )

            question = "What is ASTU Excellence Club and what divisions does it have?"

            print("\nQuestion:", question)
            print("\nRunning agent...\n")

            result = await agent_service.ask(question)

            print("--- AGENT ANSWER ---")
            print(result["answer"])

            print("\n--- SOURCES ---")
            for source in result["sources"]:
                print(
                    f"- {source['document_title']} "
                    f"(Category: {source['category']})"
                )

            print("\n--- RESULT STATUS ---")
            print("Has evidence:", result["has_evidence"])
            print("Source count:", len(result["sources"]))

            print("\nAgent execution test completed.")

        finally:
            db.close()


if __name__ == "__main__":
    asyncio.run(main())
