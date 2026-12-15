import asyncio
from sqlalchemy import inspect
from server.main import app
from server.database.connection import engine


async def main():
    async with app.router.lifespan_context(app):
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        for table in ("agent_conversations", "agent_messages"):
            print(f"{table}: {'FOUND' if table in tables else 'MISSING'}")

        assert "agent_conversations" in tables
        assert "agent_messages" in tables

        print("Conversation tables: PASSED")


asyncio.run(main())