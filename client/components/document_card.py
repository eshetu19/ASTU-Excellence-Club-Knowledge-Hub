
from datetime import datetime
import math

import streamlit as st


FILE_ICONS = {
    "pdf": "📕",
    "txt": "📄",
    "doc": "📝",
    "docx": "📝",
    "xls": "📊",
    "xlsx": "📊",
    "ppt": "📊",
    "pptx": "📊",
}


STATUS_PRESENTATION = {
    "pending": ("⏳", "Pending"),
    "processing": ("🔄", "Processing"),
    "completed": ("✅", "Completed"),
    "failed": ("❌", "Failed"),
    "provisional": ("🟡", "Provisional"),
    "verified": ("✅", "Verified"),
    "private": ("🔒", "Private"),
    "public": ("🌐", "Public"),
}


def format_file_size(size: object) -> str:
    """Convert a file size in bytes into a readable format."""

    if (
        not isinstance(size, (int, float))
        or isinstance(size, bool)
        or not math.isfinite(size)
        or size < 0
    ):
        return "Size unavailable"

    if size < 1024:
        return f"{size:.0f} B"

    units = ["KB", "MB", "GB", "TB"]
    value = float(size) / 1024

    for unit in units:
        if value < 1024 or unit == "TB":
            return f"{value:.2f} {unit}"
        value /= 1024

    return "Size unavailable"


def format_date(date_value: object) -> str:
    """Format a document creation date."""

    if isinstance(date_value, datetime):
        return date_value.strftime("%b %d, %Y")

    if isinstance(date_value, str):
        try:
            parsed_date = datetime.fromisoformat(
                date_value.replace("Z", "+00:00")
            )
            return parsed_date.strftime("%b %d, %Y")
        except ValueError:
            return "Date unavailable"

    return "Date unavailable"


def get_status_color(status: str) -> str:
    """Return a Streamlit color for a document status."""

    colors = {
        "completed": "green",
        "verified": "green",
        "public": "blue",
        "processing": "blue",
        "pending": "orange",
        "provisional": "orange",
        "failed": "red",
        "private": "gray",
    }

    return colors.get(status.lower(), "gray")


def render_document_card(document: dict) -> None:
    """Render a reusable document information card."""

    if not isinstance(document, dict):
        return

    title = document.get("title")
    filename = document.get("original_filename")
    file_type = document.get("file_type")
    file_size = document.get("file_size")
    category_id = document.get("category_id")
    visibility = document.get("visibility")
    verification_status = document.get("verification_status")
    approved_for_public = document.get("approved_for_public")
    processing_status = document.get("processing_status")
    created_at = document.get("created_at")

    if not isinstance(title, str) or not title.strip():
        title = "Untitled document"

    if not isinstance(filename, str) or not filename.strip():
        filename = "Unknown filename"

    if not isinstance(file_type, str):
        file_type = ""

    file_type = file_type.lower().lstrip(".")
    file_icon = FILE_ICONS.get(file_type, "📁")

    if not isinstance(visibility, str):
        visibility = "unknown"

    if not isinstance(verification_status, str):
        verification_status = "unknown"

    if not isinstance(processing_status, str):
        processing_status = "unknown"

    visibility = visibility.lower()
    verification_status = verification_status.lower()
    processing_status = processing_status.lower()

    with st.container(border=True):

        # Document heading.
        st.markdown(f"### {file_icon} {title}")

        st.caption(filename)

        # Basic file information.
        col1, col2 = st.columns(2)

        with col1:
            st.caption(
                f"File type: {file_type.upper() or 'Unknown'}"
            )

        with col2:
            st.caption(
                f"Size: {format_file_size(file_size)}"
            )

        st.divider()

        # Document classification.
        if isinstance(category_id, int) and not isinstance(category_id, bool):
            st.caption(f"Category ID: {category_id}")
        else:
            st.caption("Category unavailable")

        st.caption(f"Created: {format_date(created_at)}")

        # Document statuses.
        status_col1, status_col2 = st.columns(2)

        with status_col1:
            icon, label = STATUS_PRESENTATION.get(
                processing_status,
                ("⚪", "Unknown"),
            )

            st.markdown(
                f"{icon} **Processing:** {label}"
            )

        with status_col2:
            icon, label = STATUS_PRESENTATION.get(
                verification_status,
                ("⚪", "Unknown"),
            )

            st.markdown(
                f"{icon} **Verification:** {label}"
            )

        visibility_icon, visibility_label = STATUS_PRESENTATION.get(
            visibility,
            ("⚪", "Unknown"),
        )

        st.markdown(
            f"{visibility_icon} **Visibility:** {visibility_label}"
        )

        # Approval is separate from visibility.
        if approved_for_public is True:
            st.success("Approved for public access")
        elif approved_for_public is False:
            st.warning("Not approved for public access")
        else:
            st.caption("Approval status unavailable")
