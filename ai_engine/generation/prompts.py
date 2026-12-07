
from pathlib import Path
from string import Formatter

from llama_index.core.prompts import PromptTemplate



PROJECT_ROOT = Path(__file__).resolve().parents[2]


PROMPT_FILE = (
    PROJECT_ROOT
    / "prompts"
    / "knowledge_assistant.txt"
)


REQUIRED_TEMPLATE_VARIABLES = {
    "context_str",
    "query_str",
}


def _validate_template_variables(
    template_text: str,
) -> None:
    

    try:
        variables = {
            field_name
            for _, field_name, _, _ in Formatter().parse(template_text)
            if field_name is not None
        }

    except ValueError as error:
        raise ValueError(
            "The prompt contains invalid template syntax."
        ) from error

    missing_variables = (
        REQUIRED_TEMPLATE_VARIABLES - variables
    )

    unexpected_variables = (
        variables - REQUIRED_TEMPLATE_VARIABLES
    )

    if missing_variables:
        raise ValueError(
            "Prompt is missing required variables: "
            f"{sorted(missing_variables)}"
        )

    if unexpected_variables:
        raise ValueError(
            "Prompt contains unsupported variables: "
            f"{sorted(unexpected_variables)}"
        )


def load_knowledge_assistant_prompt() -> PromptTemplate:
    

    if not PROMPT_FILE.is_file():
        raise FileNotFoundError(
            f"Knowledge assistant prompt not found: {PROMPT_FILE}"
        )

    template_text = PROMPT_FILE.read_text(
        encoding="utf-8"
    ).strip()

    if not template_text:
        raise ValueError(
            "The knowledge assistant prompt is empty."
        )

    _validate_template_variables(template_text)

    return PromptTemplate(
        template=template_text
    )
