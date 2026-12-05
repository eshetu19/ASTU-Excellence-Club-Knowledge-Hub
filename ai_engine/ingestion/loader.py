#recieve file path
#identify format
#validate file
#Extract content
#create document 
#handle errors
#return results
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from llama_index.core import Document


SUPPORTED_EXTENSIONS = {".pdf", ".txt"}

ALLOWED_METADATA_FIELDS = {
    "document_id",
    "category",
    "visibility",
    "verification_status",
    "approved_for_public",
}


def _build_metadata(
    file_path: Path,
    metadata: dict[str, Any] | None,
) -> dict[str, Any]:
    
    supplied_metadata = metadata or {}

    source_metadata = {
        key: value
        for key, value in supplied_metadata.items()
        if key in ALLOWED_METADATA_FIELDS and value is not None
    }

    return {
        "file_name": file_path.name,
        "file_type": file_path.suffix.lower().lstrip("."),
        "visibility": "private",
        "verification_status": "provisional",
        "approved_for_public": False,
        **source_metadata,
    }


def _load_pdf(
    file_path: Path,
    metadata: dict[str, Any],
) -> list[Document]:
   
    try:
        reader = PdfReader(str(file_path), strict=False)

        if reader.is_encrypted:
            raise ValueError(
                f"Encrypted PDF files are not supported: {file_path.name}"
            )

        documents = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = text.strip()

            if not text:
                continue

            page_metadata = {
                **metadata,
                "page_number": page_number,
            }

            document_id = metadata.get("document_id")

            page_id = (
                f"{document_id}:page:{page_number}"
                if document_id
                else None
            )

            documents.append(
                Document(
                    id_=page_id,
                    text=text,
                    metadata=page_metadata,
                )
            )

        if not documents:
            raise ValueError(
                f"No extractable text found in PDF: {file_path.name}. "
                "The file may be empty or scanned."
            )

        return documents

    except PdfReadError as error:
        raise ValueError(
            f"Unable to read PDF: {file_path.name}"
        ) from error


def _load_txt(
    file_path: Path,
    metadata: dict[str, Any],
) -> list[Document]:
    
    try:
        text = file_path.read_text(encoding="utf-8-sig").strip()

    except UnicodeDecodeError as error:
        raise ValueError(
            f"Unsupported text encoding: {file_path.name}"
        ) from error

    if not text:
        raise ValueError(
            f"Text file contains no readable content: {file_path.name}"
        )

    document_id = metadata.get("document_id")

    document = Document(
        id_=document_id,
        text=text,
        metadata=metadata,
    )

    return [document]


def load_document(
    file_path: str | Path,
    metadata: dict[str, Any] | None = None,
) -> list[Document]:
    
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document does not exist: {path.name}"
        )

    if not path.is_file():
        raise ValueError(
            f"Expected a file, received a directory: {path.name}"
        )

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {path.suffix}"
        )

    if path.stat().st_size == 0:
        raise ValueError(
            f"Document is empty: {path.name}"
        )

    document_metadata = _build_metadata(path, metadata)

    if path.suffix.lower() == ".pdf":
        return _load_pdf(path, document_metadata)

    if path.suffix.lower() == ".txt":
        return _load_txt(path, document_metadata)

    raise ValueError(
        f"Unsupported file format: {path.suffix}"
    )
