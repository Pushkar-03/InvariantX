"""Unit tests for input validation service."""

import pytest

from app.core.exceptions import InputValidationError
from app.services.validation_service import validate_submission


def test_valid_submission():
    filename, code, req = validate_submission("test.py", "x = 1\n", "  Must be positive  ")
    assert filename == "test.py"
    assert code == "x = 1\n"
    assert req == "Must be positive"


def test_empty_source_rejected():
    with pytest.raises(InputValidationError, match="empty"):
        validate_submission("test.py", "   \n  ")


def test_unsupported_extension_rejected():
    with pytest.raises(InputValidationError, match="Unsupported file extension"):
        validate_submission("script.js", "console.log(1);")


def test_invalid_syntax_rejected():
    with pytest.raises(InputValidationError, match="Invalid Python syntax"):
        validate_submission("bad.py", "def foo(:\n pass")


def test_oversized_input_rejected():
    huge_code = "x = 1\n" * 50000
    with pytest.raises(InputValidationError, match="exceeds maximum"):
        validate_submission("huge.py", huge_code)
