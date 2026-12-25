"""Input validation service for InvariantX.

Treats all submitted source code and filenames as untrusted data.
"""

import ast
from pathlib import Path
from typing import Optional

from app.core.config import get_settings
from app.core.exceptions import InputValidationError


ALLOWED_EXTENSIONS = {".py"}


def validate_submission(
    filename: str,
    source_code: str,
    business_requirements: Optional[str] = None,
) -> tuple[str, str, Optional[str]]:
    """Validate submitted Python source code, filename, and business requirements.

    Returns sanitized (filename, source_code, business_requirements).
    Raises InputValidationError on invalid input.
    """
    settings = get_settings()

    clean_filename = Path(filename.strip() or "submitted_code.py").name
    if not clean_filename:
        clean_filename = "submitted_code.py"

    ext = Path(clean_filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise InputValidationError(
            "Unsupported file extension.",
            detail=f"Only Python (.py) files are supported in v1.0. Received '{ext or 'none'}'.",
        )

    if source_code is None or not source_code.strip():
        raise InputValidationError(
            "Source code cannot be empty.",
            detail="Please paste Python source code or upload a non-empty .py file.",
        )

    byte_size = len(source_code.encode("utf-8"))
    if byte_size > settings.max_file_size_bytes:
        raise InputValidationError(
            "Submitted source code exceeds maximum file size limit.",
            detail=f"Size {byte_size} bytes exceeds limit of {settings.max_file_size_bytes} bytes.",
        )

    if len(source_code) > settings.max_source_chars:
        raise InputValidationError(
            "Submitted source code exceeds maximum character limit.",
            detail=f"Length {len(source_code)} characters exceeds limit of {settings.max_source_chars}.",
        )

    if business_requirements is not None:
        trimmed_req = business_requirements.strip()
        if len(trimmed_req) > settings.max_business_requirements_chars:
            raise InputValidationError(
                "Business requirements exceed maximum character limit.",
                detail=(
                    f"Length {len(trimmed_req)} characters exceeds limit of "
                    f"{settings.max_business_requirements_chars}."
                ),
            )
        business_requirements = trimmed_req or None

    # Validate Python syntax statically without executing any code
    try:
        ast.parse(source_code, filename=clean_filename)
    except SyntaxError as exc:
        raise InputValidationError(
            "Invalid Python syntax.",
            detail=f"SyntaxError at line {exc.lineno or 1}, column {exc.offset or 1}: {exc.msg}",
        ) from exc

    return clean_filename, source_code, business_requirements
