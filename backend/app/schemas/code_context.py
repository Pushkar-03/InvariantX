"""Structured Pydantic schemas for Python AST code intelligence."""

from typing import List, Optional

from pydantic import BaseModel, Field


class ImportInfo(BaseModel):
    module: str
    names: List[str] = Field(default_factory=list)
    alias: Optional[str] = None
    is_from_import: bool = False
    line: int


class ParameterInfo(BaseModel):
    name: str
    annotation: Optional[str] = None
    has_default: bool = False
    kind: str = "positional_or_keyword"


class FunctionInfo(BaseModel):
    name: str
    parameters: List[ParameterInfo] = Field(default_factory=list)
    return_annotation: Optional[str] = None
    return_statements_count: int = 0
    is_async: bool = False
    is_method: bool = False
    parent_class: Optional[str] = None
    decorators: List[str] = Field(default_factory=list)
    start_line: int
    end_line: int


class ClassInfo(BaseModel):
    name: str
    bases: List[str] = Field(default_factory=list)
    methods: List[FunctionInfo] = Field(default_factory=list)
    start_line: int
    end_line: int


class ConditionalInfo(BaseModel):
    kind: str  # "if", "elif", "ternary"
    test_expression: str
    line: int


class LoopInfo(BaseModel):
    kind: str  # "for", "async_for", "while"
    target: Optional[str] = None
    line: int


class CallInfo(BaseModel):
    callee: str
    arg_count: int = 0
    keyword_names: List[str] = Field(default_factory=list)
    line: int


class AssignmentInfo(BaseModel):
    targets: List[str] = Field(default_factory=list)
    kind: str  # "assign", "aug_assign", "ann_assign"
    annotation: Optional[str] = None
    line: int


class ExceptionHandlingInfo(BaseModel):
    handled_exceptions: List[str] = Field(default_factory=list)
    has_bare_except: bool = False
    has_finally: bool = False
    has_else: bool = False
    start_line: int
    end_line: int


class CodeStatistics(BaseModel):
    total_lines: int = 0
    non_empty_lines: int = 0
    import_count: int = 0
    class_count: int = 0
    function_count: int = 0
    method_count: int = 0
    conditional_count: int = 0
    loop_count: int = 0
    call_count: int = 0
    assignment_count: int = 0
    exception_block_count: int = 0
    type_annotated_functions: int = 0


class CodeContext(BaseModel):
    """Complete deterministic AST representation of a Python module."""

    module_name: str
    filename: str
    syntax_valid: bool = True
    syntax_error: Optional[str] = None
    imports: List[ImportInfo] = Field(default_factory=list)
    classes: List[ClassInfo] = Field(default_factory=list)
    functions: List[FunctionInfo] = Field(default_factory=list)
    conditionals: List[ConditionalInfo] = Field(default_factory=list)
    loops: List[LoopInfo] = Field(default_factory=list)
    calls: List[CallInfo] = Field(default_factory=list)
    assignments: List[AssignmentInfo] = Field(default_factory=list)
    exception_handlers: List[ExceptionHandlingInfo] = Field(default_factory=list)
    statistics: CodeStatistics = Field(default_factory=CodeStatistics)
    numbered_excerpt: str = ""
