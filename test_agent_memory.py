import asyncio

from server.main import app
from server.database.connection import SessionLocal
from server.services.agent_service import AgentService


async def main():
    async with app.router.lifespan_context(app):
        db = SessionLocal()

        try:
            agent = AgentService(
                db=db,
                embed_model=app.state.embed_model,
                llm=app.state.llm,
            )

            # First conversation turn
            first = await agent.ask(
                "What is ASTU Excellence Club?"
            )

            conversation_id = first["conversation_id"]

            print("\nFIRST QUESTION:")
            print(first["answer"])
            print("Conversation ID:", conversation_id)

            assert conversation_id
            assert first["answer"]

            # Second turn: depends on previous context
            second = await agent.ask(
                "What divisions does it have?",
                conversation_id=conversation_id,
            )

            print("\nFOLLOW-UP QUESTION:")
            print(second["answer"])

            assert second["conversation_id"] == conversation_id
            assert second["answer"]

            # Verify both turns were persisted
            from server.services.agent_conversation_service import (
                AgentConversationService,
            )

            conversation_service = AgentConversationService(db)
            history = conversation_service.get_history(
                conversation_id,
                limit=20,
            )

            assert len(history) == 4
            assert history[0]["role"] == "user"
            assert history[1]["role"] == "assistant"
            assert history[2]["role"] == "user"
            assert history[3]["role"] == "assistant"

            print("\nPERSISTED HISTORY:")
            for message in history:
                print(f"{message['role']}: {message['content'][:150]}")

            print("\nMulti-turn conversation memory: PASSED")

        finally:
            db.close()


asyncio.run(main())