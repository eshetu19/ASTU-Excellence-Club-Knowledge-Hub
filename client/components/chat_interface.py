
import logging

import requests
import streamlit as st

from client.components.source_citation import render_source_citations


logger = logging.getLogger(__name__)

API_BASE_URL = "http://127.0.0.1:8000/api"
AGENT_ENDPOINT = f"{API_BASE_URL}/agent/chat/"
REQUEST_TIMEOUT = 120


def initialize_chat_state() -> None:
    defaults = {
        "chat_messages": [],
        "conversation_id": None,
    }

    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value

    # Reset legacy 32-character conversation IDs from the old RAG chat.
    conversation_id = st.session_state.conversation_id

    if conversation_id is not None:
        if (
            not isinstance(conversation_id, str)
            or len(conversation_id) != 36
        ):
            st.session_state.conversation_id = None
            st.session_state.chat_messages = []


def start_new_conversation() -> None:
    st.session_state.chat_messages = []
    st.session_state.conversation_id = None
    st.rerun()


def send_question(question: str) -> dict:
    payload = {
        "question": question,
        "conversation_id": st.session_state.conversation_id,
    }

    try:
        response = requests.post(
            AGENT_ENDPOINT,
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()
        result = response.json()

        required_fields = {
            "answer",
            "sources",
            "has_evidence",
            "conversation_id",
        }

        if not isinstance(result, dict):
            raise ValueError("Invalid API response format.")

        if not required_fields.issubset(result):
            raise ValueError(
                "The API response is missing required fields."
            )

        if not isinstance(result["answer"], str):
            raise ValueError("Invalid answer returned by the API.")

        if not isinstance(result["sources"], list):
            raise ValueError("Invalid source information returned by the API.")

        if not isinstance(result["has_evidence"], bool):
            raise ValueError("Invalid evidence status returned by the API.")

        if (
            not isinstance(result["conversation_id"], str)
            or len(result["conversation_id"]) != 36
        ):
            raise ValueError("Invalid conversation ID returned by the API.")

        return result

    except requests.exceptions.Timeout as error:
        logger.warning("Agent API request timed out.")
        raise RuntimeError(
            "The assistant took too long to respond. Please try again."
        ) from error

    except requests.exceptions.ConnectionError as error:
        logger.warning("Unable to connect to the agent API.")
        raise RuntimeError(
            "Unable to connect to the assistant. Please try again later."
        ) from error

    except requests.exceptions.HTTPError as error:
        status_code = (
            error.response.status_code
            if error.response is not None
            else None
        )

        logger.warning(
            "Agent API returned HTTP status %s.",
            status_code,
        )

        if status_code == 404:
            raise RuntimeError(
                "This conversation could not be found. "
                "Please start a new conversation."
            ) from error

        if status_code in (429, 502, 503, 504):
            raise RuntimeError(
                "The assistant is temporarily unavailable. "
                "Please try again later."
            ) from error

        raise RuntimeError(
            "The assistant could not process your question. Please try again."
        ) from error

    except ValueError as error:
        logger.exception("Invalid response received from agent API.")
        raise RuntimeError(
            "The assistant returned an invalid response."
        ) from error


def render_message(message: dict) -> None:
    role = message["role"]
    content = message["content"]

    with st.chat_message(role):
        st.markdown(content)

        if role == "assistant":
            if message.get("has_evidence") is False:
                st.caption("No approved supporting evidence was found.")

            sources = message.get("sources", [])

            if sources:
                render_source_citations(sources)


def render_chat_history() -> None:
    for message in st.session_state.chat_messages:
        render_message(message)


def render_chat_interface() -> None:
    initialize_chat_state()

    # Allow students to start a fresh conversation.
    if st.session_state.chat_messages:
        if st.button(
            "＋ New conversation",
            key="new_agent_conversation",
        ):
            start_new_conversation()

    render_chat_history()

    question = st.chat_input(
        "Ask anything about ASTU Excellence Club..."
    )

    if not question:
        return

    question = question.strip()

    if not question:
        return

    user_message = {
        "role": "user",
        "content": question,
    }

    st.session_state.chat_messages.append(user_message)
    render_message(user_message)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):

            try:
                result = send_question(question)

                # Save the backend-generated conversation ID.
                st.session_state.conversation_id = (
                    result["conversation_id"]
                )

                assistant_message = {
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result["sources"],
                    "has_evidence": result["has_evidence"],
                }

            except RuntimeError as error:
                st.error(str(error))

                assistant_message = {
                    "role": "assistant",
                    "content": (
                        "I couldn't process your question right now. "
                        "Please try again."
                    ),
                    "sources": [],
                    "has_evidence": False,
                }

            except Exception:
                logger.exception("Unexpected agent interface error.")

                st.error(
                    "An unexpected error occurred. Please try again."
                )

                assistant_message = {
                    "role": "assistant",
                    "content": (
                        "Something went wrong while processing "
                        "your question."
                    ),
                    "sources": [],
                    "has_evidence": False,
                }

        st.session_state.chat_messages.append(assistant_message)

        st.markdown(assistant_message["content"])

        if assistant_message["sources"]:
            render_source_citations(
                assistant_message["sources"]
            )

        elif assistant_message["has_evidence"] is False:
            st.caption("No approved supporting evidence was found.")
