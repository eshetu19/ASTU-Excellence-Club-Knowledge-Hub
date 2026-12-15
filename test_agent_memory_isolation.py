from server.database.connection import SessionLocal
from server.services.agent_conversation_service import (
    AgentConversationService,
)

db = SessionLocal()

try:
    service = AgentConversationService(db)

    # Create two independent conversations
    conversation_a = service.create_conversation()
    conversation_b = service.create_conversation()

    # Save different messages
    service.add_turn(
        conversation_a,
        "Question from student A",
        "Answer for student A",
    )

    service.add_turn(
        conversation_b,
        "Question from student B",
        "Answer for student B",
    )

    history_a = service.get_history(conversation_a)
    history_b = service.get_history(conversation_b)

    assert len(history_a) == 2
    assert len(history_b) == 2

    assert all(
        "student A" in message["content"]
        for message in history_a
    )

    assert all(
        "student B" in message["content"]
        for message in history_b
    )

    assert conversation_a != conversation_b

    print("Conversation isolation: PASSED")

finally:
    db.close()