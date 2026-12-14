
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

REVIEW_STATUS_PRESENTATION = {
    "pending": ("⏳", "Pending"),
    "approved": ("✅", "Approved"),
    "rejected": ("❌", "Rejected"),
}

PROCESSING_STATUS_PRESENTATION = {
    "pending": ("⏳", "Pending"),
    "processing": ("🔄", "Processing"),
    "completed": ("✅", "Completed"),
    "failed": ("❌", "Failed"),
}

REJECTION_CATEGORY_LABELS = {
    "confidential_info": "Confidential information",
    "inaccurate_or_outdated": "Inaccurate or outdated information",
    "not_relevant": "Not relevant to the Knowledge Hub",
    "incomplete_or_unreadable": "Incomplete or unreadable document",
    "other": "Other",
}


def format_file_size(size: object) -> str:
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


def render_document_card(document: dict) -> None:
    if not isinstance(document, dict):
        return

    title = document.get("title")
    filename = document.get("original_filename")
    file_type = document.get("file_type")
    file_size = document.get("file_size")
    category_id = document.get("category_id")
    review_status = document.get("review_status")
    rejection_category = document.get("rejection_category")
    rejection_reason = document.get("rejection_reason")
    processing_status = document.get("processing_status")
    processing_error = document.get("processing_error")
    created_at = document.get("created_at")

    if not isinstance(title, str) or not title.strip():
        title = "Untitled document"

    if not isinstance(filename, str) or not filename.strip():
        filename = "Unknown filename"

    if not isinstance(file_type, str):
        file_type = ""

    file_type = file_type.lower().lstrip(".")
    file_icon = FILE_ICONS.get(file_type, "📁")

    if not isinstance(review_status, str):
        review_status = "unknown"
    else:
        review_status = review_status.lower()

    if not isinstance(processing_status, str):
        processing_status = "unknown"
    else:
        processing_status = processing_status.lower()

    with st.container(border=True):

        st.markdown(f"### {file_icon} {title}")
        st.caption(filename)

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

        if (
            isinstance(category_id, int)
            and not isinstance(category_id, bool)
        ):
            st.caption(f"Category ID: {category_id}")
        else:
            st.caption("Category unavailable")

        st.caption(f"Created: {format_date(created_at)}")

        st.divider()

        status_col1, status_col2 = st.columns(2)

        with status_col1:
            icon, label = REVIEW_STATUS_PRESENTATION.get(
                review_status,
                ("⚪", "Unknown"),
            )

            st.markdown(
                f"{icon} **Review status:** {label}"
            )

        with status_col2:
            icon, label = PROCESSING_STATUS_PRESENTATION.get(
                processing_status,
                ("⚪", "Unknown"),
            )

            st.markdown(
                f"{icon} **Processing:** {label}"
            )

        if review_status == "approved":
            st.success(
                "This document has been approved for student access."
            )

        elif review_status == "pending":
            st.info(
                "This document is awaiting administrator review."
            )

        elif review_status == "rejected":
            st.error("This document has been rejected.")

            if isinstance(rejection_category, str):
                category_label = REJECTION_CATEGORY_LABELS.get(
                    rejection_category,
                    rejection_category.replace("_", " ").title(),
                )

                st.markdown(
                    f"**Rejection category:** {category_label}"
                )

            if isinstance(rejection_reason, str) and rejection_reason.strip():
                st.markdown(
                    f"**Rejection reason:** {rejection_reason}"
                )

        if processing_status == "failed":
            if isinstance(processing_error, str) and processing_error.strip():
                st.warning(
                    f"Processing error: {processing_error}"
                )
            else:
                st.warning(
                    "Document processing failed. "
                    "Administrator action may be required."
                )
