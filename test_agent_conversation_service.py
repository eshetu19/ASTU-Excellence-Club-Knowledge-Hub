from server.database.connection import SessionLocal
from server.services.agent_conversation_service import AgentConversationService


db = SessionLocal()

try:
    service = AgentConversationService(db)

    # 1. Create a conversation
    conversation_id = service.create_conversation()
    print("Conversation creation: PASSED")

    # 2. Save a conversation turn
    service.add_turn(
        conversation_id=conversation_id,
        user_message="What is ASTU Excellence Club?",
        assistant_message="It is a student-led club at ASTU.",
    )
    print("Message storage: PASSED")

    # 3. Retrieve conversation history
    history = service.get_history(conversation_id)

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"

    print("History retrieval: PASSED")

    # 4. Verify chronological order
    assert history[0]["content"] == "What is ASTU Excellence Club?"
    assert history[1]["content"] == "It is a student-led club at ASTU."

    print("Message ordering: PASSED")

    # 5. Verify nonexistent conversations are rejected
    try:
        service.get_history("00000000-0000-0000-0000-000000000000")
        raise AssertionError("Nonexistent conversation was accepted.")
    except LookupError:
        print("Conversation validation: PASSED")

    print("\nAll conversation service tests passed.")

finally:
    db.close()