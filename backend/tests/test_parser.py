"""Unit tests for the deterministic Python AST parser."""

from app.parsers.python_parser import PythonASTParser


def test_parse_valid_python_structure():
    code = '''
import os
from decimal import Decimal

class Account:
    def __init__(self, balance: Decimal) -> None:
        self.balance = balance

    def deposit(self, amount: Decimal) -> Decimal:
        if amount <= 0:
            raise ValueError("Invalid")
        self.balance += amount
        return self.balance

def helper(items: list[int]) -> int:
    total = 0
    for item in items:
        try:
            total += item
        except Exception:
            pass
    return total
'''
    parser = PythonASTParser()
    ctx = parser.parse(code, filename="account.py")

    assert ctx.syntax_valid is True
    assert ctx.syntax_error is None
    assert ctx.module_name == "account"
    assert ctx.statistics.import_count == 2
    assert ctx.statistics.class_count == 1
    assert ctx.statistics.method_count == 2
    assert ctx.statistics.function_count == 1
    assert ctx.statistics.conditional_count == 1
    assert ctx.statistics.loop_count == 1
    assert ctx.statistics.exception_block_count == 1
    assert ctx.statistics.type_annotated_functions == 3

    assert ctx.imports[0].module == "os"
    assert ctx.imports[1].module == "decimal"
    assert ctx.imports[1].names == ["Decimal"]
    assert ctx.classes[0].name == "Account"
    assert len(ctx.classes[0].methods) == 2
    assert ctx.functions[0].name == "helper"
    assert ctx.functions[0].return_statements_count == 1


def test_parse_invalid_syntax():
    code = "def broken(:\n    pass"
    parser = PythonASTParser()
    ctx = parser.parse(code, filename="broken.py")

    assert ctx.syntax_valid is False
    assert ctx.syntax_error is not None
    assert "SyntaxError" in ctx.syntax_error
    assert ctx.statistics.class_count == 0


def test_parse_empty_source():
    parser = PythonASTParser()
    ctx = parser.parse("   \n  ", filename="empty.py")

    assert ctx.syntax_valid is False
    assert ctx.syntax_error == "Source code is empty."
    assert ctx.statistics.non_empty_lines == 0
