
import math

import streamlit as st


def format_relevance_score(score: object) -> str | None:
    """Format a valid similarity score for display."""

    if not isinstance(score, (int, float)):
        return None

    if isinstance(score, bool) or not math.isfinite(score):
        return None

    return f"{score:.3f}"


def render_source_citation(source: dict) -> None:
    """Render an individual document citation."""

    if not isinstance(source, dict):
        return

    document_title = source.get("document_title")
    filename = source.get("filename")
    page_number = source.get("page_number")
    relevance_score = source.get("relevance_score")

    if not isinstance(document_title, str) or not document_title.strip():
        document_title = "Untitled document"

    if not isinstance(filename, str) or not filename.strip():
        filename = "Unknown filename"

    title = document_title.strip()
    filename = filename.strip()

    with st.expander(f"📄 {title}"):

        st.markdown(f"**Document:** {title}")

        st.caption(f"Filename: {filename}")

        if isinstance(page_number, int) and not isinstance(page_number, bool):
            if page_number > 0:
                st.caption(f"Page: {page_number}")
        else:
            st.caption("Document-level reference")

        formatted_score = format_relevance_score(
            relevance_score
        )

        if formatted_score is not None:
            st.caption(
                f"Retrieval similarity score: {formatted_score}"
            )


def render_source_citations(sources: list) -> None:
    """Render all unique source citations for an answer."""

    if not isinstance(sources, list) or not sources:
        return

    unique_sources = []
    seen_sources = set()

    for source in sources:

        if not isinstance(source, dict):
            continue

        document_id = source.get("document_id")
        page_number = source.get("page_number")

        # Use document ID and page number to identify duplicates.
        source_key = (document_id, page_number)

        if source_key in seen_sources:
            continue

        seen_sources.add(source_key)
        unique_sources.append(source)

    if not unique_sources:
        return

    st.markdown("#### 📚 Sources")

    st.caption(
        f"{len(unique_sources)} supporting source(s) retrieved"
    )

    for source in unique_sources:
        render_source_citation(source)
