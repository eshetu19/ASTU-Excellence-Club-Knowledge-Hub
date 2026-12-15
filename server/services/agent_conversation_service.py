
from uuid import uuid4

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from server.models.agent_conversation import AgentConversation, AgentMessage


class AgentConversationService:
    MAX_HISTORY_MESSAGES = 20
    MAX_MESSAGE_LENGTH = 20000

    def __init__(self, db: Session):
        self.db = db

    def create_conversation(self) -> str:
        conversation_id = str(uuid4())

        conversation = AgentConversation(id=conversation_id)
        self.db.add(conversation)
        self.db.commit()

        return conversation_id

    def get_conversation(self, conversation_id: str) -> AgentConversation:
        if not conversation_id or not isinstance(conversation_id, str):
            raise ValueError("A valid conversation ID is required.")

        conversation = self.db.get(AgentConversation, conversation_id)

        if conversation is None:
            raise LookupError("Conversation not found.")

        return conversation

    def get_history(
        self,
        conversation_id: str,
        limit: int = MAX_HISTORY_MESSAGES,
    ) -> list[dict]:
        self.get_conversation(conversation_id)

        if isinstance(limit, bool) or not isinstance(limit, int):
            raise ValueError("History limit must be an integer.")

        if not 1 <= limit <= self.MAX_HISTORY_MESSAGES:
            raise ValueError(
                f"History limit must be between 1 and "
                f"{self.MAX_HISTORY_MESSAGES}."
            )

        statement = (
            select(AgentMessage)
            .where(AgentMessage.conversation_id == conversation_id)
            .order_by(desc(AgentMessage.id))
            .limit(limit)
        )

        messages = list(self.db.scalars(statement).all())
        messages.reverse()

        return [
            {
                "role": message.role,
                "content": message.content,
            }
            for message in messages
        ]

    def add_turn(
        self,
        conversation_id: str,
        user_message: str,
        assistant_message: str,
    ) -> None:
        self.get_conversation(conversation_id)

        for name, content in (
            ("User message", user_message),
            ("Assistant message", assistant_message),
        ):
            if not isinstance(content, str) or not content.strip():
                raise ValueError(f"{name} cannot be empty.")

            if len(content) > self.MAX_MESSAGE_LENGTH:
                raise ValueError(f"{name} exceeds the maximum length.")

        try:
            self.db.add_all(
                [
                    AgentMessage(
                        conversation_id=conversation_id,
                        role="user",
                        content=user_message.strip(),
                    ),
                    AgentMessage(
                        conversation_id=conversation_id,
                        role="assistant",
                        content=assistant_message.strip(),
                    ),
                ]
            )

            conversation = self.get_conversation(conversation_id)
            conversation.updated_at = func.now()

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise
