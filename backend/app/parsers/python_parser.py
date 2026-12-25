"""Deterministic Python AST parser for extracting structured code context.

Security Note:
Uses Python's built-in `ast.parse` purely for static syntax tree inspection.
Never executes, evaluates, or dynamically imports submitted source code.
"""

import ast
from pathlib import Path
from typing import List, Optional

from app.schemas.code_context import (
    AssignmentInfo,
    CallInfo,
    ClassInfo,
    CodeContext,
    CodeStatistics,
    ConditionalInfo,
    ExceptionHandlingInfo,
    FunctionInfo,
    ImportInfo,
    LoopInfo,
    ParameterInfo,
)


def _safe_unparse(node: Optional[ast.AST]) -> Optional[str]:
    """Safely unparse an AST node to a compact string."""
    if node is None:
        return None
    try:
        text = ast.unparse(node)
        return text[:160] + "..." if len(text) > 160 else text
    except Exception:
        return None


def _extract_parameters(args: ast.arguments) -> List[ParameterInfo]:
    params: List[ParameterInfo] = []

    positional_only = getattr(args, "posonlyargs", [])
    all_pos = list(positional_only) + list(args.args)
    num_pos_defaults = len(args.defaults)
    first_default_idx = len(all_pos) - num_pos_defaults

    for idx, arg in enumerate(all_pos):
        kind = "positional_only" if idx < len(positional_only) else "positional_or_keyword"
        params.append(
            ParameterInfo(
                name=arg.arg,
                annotation=_safe_unparse(arg.annotation),
                has_default=idx >= first_default_idx,
                kind=kind,
            )
        )

    if args.vararg:
        params.append(
            ParameterInfo(
                name=f"*{args.vararg.arg}",
                annotation=_safe_unparse(args.vararg.annotation),
                kind="var_positional",
            )
        )

    for kwarg, default in zip(args.kwonlyargs, args.kw_defaults):
        params.append(
            ParameterInfo(
                name=kwarg.arg,
                annotation=_safe_unparse(kwarg.annotation),
                has_default=default is not None,
                kind="keyword_only",
            )
        )

    if args.kwarg:
        params.append(
            ParameterInfo(
                name=f"**{args.kwarg.arg}",
                annotation=_safe_unparse(args.kwarg.annotation),
                kind="var_keyword",
            )
        )

    return params


def _count_returns(node: ast.AST) -> int:
    count = 0
    for child in ast.walk(node):
        if isinstance(child, ast.Return):
            count += 1
    return count


class _PythonStructureVisitor(ast.NodeVisitor):
    """AST NodeVisitor that records structural facts without inferring behavior."""

    def __init__(self) -> None:
        self.imports: List[ImportInfo] = []
        self.classes: List[ClassInfo] = []
        self.functions: List[FunctionInfo] = []
        self.conditionals: List[ConditionalInfo] = []
        self.loops: List[LoopInfo] = []
        self.calls: List[CallInfo] = []
        self.assignments: List[AssignmentInfo] = []
        self.exception_handlers: List[ExceptionHandlingInfo] = []
        self._class_stack: List[str] = []

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.imports.append(
                ImportInfo(
                    module=alias.name,
                    names=[alias.name],
                    alias=alias.asname,
                    is_from_import=False,
                    line=node.lineno,
                )
            )
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        module_name = node.module or ("." * node.level)
        names = [alias.name for alias in node.names]
        self.imports.append(
            ImportInfo(
                module=module_name,
                names=names,
                is_from_import=True,
                line=node.lineno,
            )
        )
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        bases = [b for b in (_safe_unparse(base) for base in node.bases) if b is not None]
        class_methods: List[FunctionInfo] = []

        self._class_stack.append(node.name)
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method_info = self._build_function_info(item, is_method=True, parent_class=node.name)
                class_methods.append(method_info)
        self.classes.append(
            ClassInfo(
                name=node.name,
                bases=bases,
                methods=class_methods,
                start_line=node.lineno,
                end_line=getattr(node, "end_lineno", node.lineno),
            )
        )
        self.generic_visit(node)
        self._class_stack.pop()

    def _build_function_info(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        is_method: bool,
        parent_class: Optional[str],
    ) -> FunctionInfo:
        decorators = [d for d in (_safe_unparse(dec) for dec in node.decorator_list) if d is not None]
        return FunctionInfo(
            name=node.name,
            parameters=_extract_parameters(node.args),
            return_annotation=_safe_unparse(node.returns),
            return_statements_count=_count_returns(node),
            is_async=isinstance(node, ast.AsyncFunctionDef),
            is_method=is_method,
            parent_class=parent_class,
            decorators=decorators,
            start_line=node.lineno,
            end_line=getattr(node, "end_lineno", node.lineno),
        )

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        if not self._class_stack:
            self.functions.append(self._build_function_info(node, is_method=False, parent_class=None))
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        if not self._class_stack:
            self.functions.append(self._build_function_info(node, is_method=False, parent_class=None))
        self.generic_visit(node)

    def visit_If(self, node: ast.If) -> None:
        self.conditionals.append(
            ConditionalInfo(
                kind="if",
                test_expression=_safe_unparse(node.test) or "<expr>",
                line=node.lineno,
            )
        )
        self.generic_visit(node)

    def visit_IfExp(self, node: ast.IfExp) -> None:
        self.conditionals.append(
            ConditionalInfo(
                kind="ternary",
                test_expression=_safe_unparse(node.test) or "<expr>",
                line=node.lineno,
            )
        )
        self.generic_visit(node)

    def visit_For(self, node: ast.For) -> None:
        self.loops.append(
            LoopInfo(kind="for", target=_safe_unparse(node.target), line=node.lineno)
        )
        self.generic_visit(node)

    def visit_AsyncFor(self, node: ast.AsyncFor) -> None:
        self.loops.append(
            LoopInfo(kind="async_for", target=_safe_unparse(node.target), line=node.lineno)
        )
        self.generic_visit(node)

    def visit_While(self, node: ast.While) -> None:
        self.loops.append(
            LoopInfo(kind="while", target=_safe_unparse(node.test), line=node.lineno)
        )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        callee = _safe_unparse(node.func) or "<call>"
        kw_names = [kw.arg for kw in node.keywords if kw.arg is not None]
        self.calls.append(
            CallInfo(
                callee=callee,
                arg_count=len(node.args) + len(node.keywords),
                keyword_names=kw_names,
                line=node.lineno,
            )
        )
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        targets = [t for t in (_safe_unparse(tgt) for tgt in node.targets) if t is not None]
        self.assignments.append(
            AssignmentInfo(targets=targets, kind="assign", line=node.lineno)
        )
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        target = _safe_unparse(node.target)
        self.assignments.append(
            AssignmentInfo(targets=[target] if target else [], kind="aug_assign", line=node.lineno)
        )
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        target = _safe_unparse(node.target)
        self.assignments.append(
            AssignmentInfo(
                targets=[target] if target else [],
                kind="ann_assign",
                annotation=_safe_unparse(node.annotation),
                line=node.lineno,
            )
        )
        self.generic_visit(node)

    def visit_Try(self, node: ast.Try) -> None:
        handled: List[str] = []
        has_bare = False
        for handler in node.handlers:
            if handler.type is None:
                has_bare = True
            else:
                exc_name = _safe_unparse(handler.type)
                if exc_name:
                    handled.append(exc_name)

        self.exception_handlers.append(
            ExceptionHandlingInfo(
                handled_exceptions=handled,
                has_bare_except=has_bare,
                has_finally=len(node.finalbody) > 0,
                has_else=len(node.orelse) > 0,
                start_line=node.lineno,
                end_line=getattr(node, "end_lineno", node.lineno),
            )
        )
        self.generic_visit(node)


def build_numbered_source(source_code: str, max_lines: int = 300) -> str:
    """Create a line-numbered excerpt for bounded LLM context."""
    lines = source_code.splitlines()
    numbered = [f"{idx:4d} | {line}" for idx, line in enumerate(lines[:max_lines], start=1)]
    if len(lines) > max_lines:
        numbered.append(f"... ({len(lines) - max_lines} more lines truncated)")
    return "\n".join(numbered)


class PythonASTParser:
    """Independent Python AST parser returning structured CodeContext."""

    def parse(self, source_code: str, filename: str = "submitted_code.py") -> CodeContext:
        module_name = Path(filename).stem or "submitted_code"
        lines = source_code.splitlines()
        total_lines = len(lines)
        non_empty_lines = sum(1 for line in lines if line.strip())

        if not source_code.strip():
            return CodeContext(
                module_name=module_name,
                filename=filename,
                syntax_valid=False,
                syntax_error="Source code is empty.",
                statistics=CodeStatistics(total_lines=total_lines, non_empty_lines=0),
            )

        try:
            tree = ast.parse(source_code, filename=filename)
        except SyntaxError as exc:
            error_msg = f"SyntaxError at line {exc.lineno or 1}, column {exc.offset or 1}: {exc.msg}"
            return CodeContext(
                module_name=module_name,
                filename=filename,
                syntax_valid=False,
                syntax_error=error_msg,
                statistics=CodeStatistics(
                    total_lines=total_lines,
                    non_empty_lines=non_empty_lines,
                ),
            )

        visitor = _PythonStructureVisitor()
        visitor.visit(tree)

        method_count = sum(len(cls.methods) for cls in visitor.classes)
        all_callables = list(visitor.functions) + [m for c in visitor.classes for m in c.methods]
        type_annotated_functions = sum(
            1
            for fn in all_callables
            if fn.return_annotation is not None
            or any(p.annotation is not None for p in fn.parameters if p.name not in ("self", "cls"))
        )

        stats = CodeStatistics(
            total_lines=total_lines,
            non_empty_lines=non_empty_lines,
            import_count=len(visitor.imports),
            class_count=len(visitor.classes),
            function_count=len(visitor.functions),
            method_count=method_count,
            conditional_count=len(visitor.conditionals),
            loop_count=len(visitor.loops),
            call_count=len(visitor.calls),
            assignment_count=len(visitor.assignments),
            exception_block_count=len(visitor.exception_handlers),
            type_annotated_functions=type_annotated_functions,
        )

        return CodeContext(
            module_name=module_name,
            filename=filename,
            syntax_valid=True,
            imports=visitor.imports,
            classes=visitor.classes,
            functions=visitor.functions,
            conditionals=visitor.conditionals,
            loops=visitor.loops,
            calls=visitor.calls,
            assignments=visitor.assignments,
            exception_handlers=visitor.exception_handlers,
            statistics=stats,
            numbered_excerpt=build_numbered_source(source_code),
        )
