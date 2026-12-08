"""Build and navigate a static Python call graph without importing repository code.

The lexical hierarchy and call edges are independent. An unresolved call keeps
its spelling and location so it can still be inspected alongside the source.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import tokenize
from bisect import bisect_right
from collections import defaultdict, deque
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Literal

from tree_sitter import Node

from osa_tool.operations.codebase.docstring_generation.adapters.python_adapter import (
    PythonAdapter,
)
from osa_tool.operations.codebase.docstring_generation.core.source_view import (
    SourceView,
)

Direction = Literal["callers", "callees"]


@dataclass
class CallSite:
    """A syntactic call with a one-based line and UTF-8 byte column."""

    expression: str
    line: int
    column: int
    target: str | None = None


@dataclass
class Symbol:
    """A module, class, function, or method and its source location."""

    id: str
    qualified_name: str
    name: str
    kind: str
    path: str
    parent: str | None
    start_line: int
    end_line: int
    source: str | None = None
    docstring: str | None = None
    children: list[str] = field(default_factory=list)
    callers: list[str] = field(default_factory=list)
    callees: list[str] = field(default_factory=list)
    calls: list[CallSite] = field(default_factory=list)


@dataclass
class RepositoryCallGraph:
    """Symbols indexed by ID, with containment and calls available in both directions.

    Real packages contain their modules. Namespace-only directories appear in
    qualified names. Nested functions include their enclosing symbol in the ID.
    """

    nodes: dict[str, Symbol] = field(default_factory=dict)
    roots: list[str] = field(default_factory=list)
    diagnostics: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict:
        nodes = {}
        for symbol_id, symbol in self.nodes.items():
            entry = asdict(symbol)
            for key in ("docstring", "source"):
                if entry[key] is None:
                    del entry[key]
            nodes[symbol_id] = entry
        return {"roots": self.roots, "nodes": nodes, "diagnostics": self.diagnostics}

    def call_tree(self, symbol_id: str, *, direction: Direction = "callees", max_depth: int = 2) -> dict:
        """Expand a bounded caller or callee tree, marking repeated nodes as references."""
        if direction not in ("callers", "callees"):
            raise ValueError(f"Unknown call direction: {direction}")
        if max_depth < 0:
            raise ValueError("max_depth must be nonnegative")

        def entry(symbol: Symbol) -> dict:
            return {"id": symbol.id, "path": symbol.path, "line": symbol.start_line, "children": []}

        root = entry(self.nodes[symbol_id])
        queue = deque([(root, 0)])
        discovered = {symbol_id}
        while queue:
            current, depth = queue.popleft()
            neighbors = getattr(self.nodes[current["id"]], direction)
            if depth == max_depth:
                if neighbors:
                    current["truncated"] = True
                continue
            for neighbor in neighbors:
                child = entry(self.nodes[neighbor])
                current["children"].append(child)
                if neighbor in discovered:
                    child["reference"] = True
                    continue
                discovered.add(neighbor)
                queue.append((child, depth + 1))
        return root


@dataclass(frozen=True)
class _Import:
    module: str
    member: str | None = None


@dataclass(frozen=True)
class _Instance:
    constructor: tuple[str, ...]


_Binding = str | _Import | _Instance | None
_ResolutionPath = set[tuple[str, str]]
_BINDING_FIELDS = {
    "assignment": "left",
    "augmented_assignment": "left",
    "for_statement": "left",
    "as_pattern": "alias",
    "named_expression": "name",
}


class _Source(SourceView):
    def __init__(self, source: str) -> None:
        super().__init__(source)
        # Byte offsets also work with Tree-sitter versions affected by the Point refcount bug.
        self.line_starts = [0, *(match.end() for match in re.finditer(b"\n", self.bytes))]

    def position(self, offset: int) -> tuple[int, int]:
        line = bisect_right(self.line_starts, offset)
        return line, offset - self.line_starts[line - 1] + 1


@dataclass
class _Scope:
    symbol: Symbol
    package: str
    bindings: dict[str, set[_Binding]] = field(default_factory=lambda: defaultdict(set))
    pending_calls: list[tuple[CallSite, tuple[str, ...]]] = field(default_factory=list)


def _dotted_parts(node: Node | None, view: SourceView) -> tuple[str, ...]:
    if node is None:
        return ()
    if node.type == "identifier":
        return (view.text(node),)
    if node.type == "parenthesized_expression" and len(node.named_children) == 1:
        return _dotted_parts(node.named_children[0], view)
    if node.type == "attribute":
        receiver = _dotted_parts(node.child_by_field_name("object"), view)
        name = node.child_by_field_name("attribute")
        if receiver and name:
            return (*receiver, view.text(name))
    return ()


def _docstring(body: Node, view: SourceView) -> str | None:
    first = next((child for child in body.named_children if child.type != "comment"), None)
    if first is None or first.type != "expression_statement" or len(first.named_children) != 1:
        return None
    expression = first.named_children[0]
    while expression.type == "parenthesized_expression" and len(expression.named_children) == 1:
        expression = expression.named_children[0]
    if expression.type not in ("string", "concatenated_string"):
        return None
    try:
        value = ast.literal_eval(view.text(expression))
    except (ValueError, SyntaxError):
        return None
    return value if isinstance(value, str) else None


def _parameter_name(parameter: Node, view: SourceView) -> str | None:
    name = parameter.child_by_field_name("name") or parameter
    if name.type in ("typed_parameter", "list_splat_pattern", "dictionary_splat_pattern"):
        name = name.named_children[0] if name.named_children else name
        return _parameter_name(name, view)
    return view.text(name) if name.type == "identifier" else None


def _bound_names(target: Node, view: SourceView) -> Iterable[str]:
    if target.type == "identifier":
        yield view.text(target)
    elif target.type in ("pattern_list", "tuple_pattern", "list_pattern", "list_splat_pattern", "as_pattern_target"):
        for child in target.named_children:
            yield from _bound_names(child, view)


class _Builder:
    def __init__(self) -> None:
        self.graph = RepositoryCallGraph()
        self.parser = PythonAdapter().build_parser()
        self.scopes: dict[str, _Scope] = {}
        self.modules: dict[str, list[str]] = defaultdict(list)

    def _add_symbol(
        self,
        qualified_name: str,
        kind: str,
        path: str,
        node: Node,
        body: Node,
        package: str,
        view: _Source,
        parent: _Scope | None = None,
    ) -> _Scope:
        symbol_id = qualified_name
        start_line, column = view.position(node.start_byte)
        if symbol_id in self.scopes:
            symbol_id = f"{qualified_name}@{path}:{start_line}:{column}"
        symbol = Symbol(
            id=symbol_id,
            qualified_name=qualified_name,
            name=qualified_name.rsplit(".", 1)[-1],
            kind=kind,
            path=path,
            parent=parent.symbol.id if parent else None,
            start_line=start_line,
            end_line=view.position(max(node.start_byte, node.end_byte - 1))[0],
            source=view.text(node) if kind in ("function", "method") else None,
            docstring=_docstring(body, view),
        )
        scope = _Scope(symbol, package)
        self.scopes[symbol_id] = scope
        self.graph.nodes[symbol_id] = symbol
        if parent:
            parent.symbol.children.append(symbol_id)
            parent.bindings[symbol.name].add(symbol_id)
        else:
            self.modules[qualified_name].append(symbol_id)
            self.graph.roots.append(symbol_id)
        return scope

    def add_module(self, file: Path, path: str, module: str, package: str) -> None:
        try:
            with tokenize.open(file) as stream:
                view = _Source(stream.read())
        except (OSError, SyntaxError, UnicodeError) as error:
            self.graph.diagnostics.append({"path": path, "message": str(error)})
            return
        tree = self.parser.parse(view.bytes)
        root = tree.root_node
        if root.has_error:
            self.graph.diagnostics.append({"path": path, "message": "Tree-sitter recovered from syntax errors"})
        scope = self._add_symbol(module, "module", path, root, root, package, view)
        self._scan(root, scope, view)

    def _scan(self, node: Node, scope: _Scope, view: _Source) -> None:
        definition = node.child_by_field_name("definition") if node.type == "decorated_definition" else node
        if definition and definition.type in ("function_definition", "class_definition"):
            self._scan_definition(node, definition, scope, view)
            return
        if node.type == "lambda":
            # A lambda body runs in a separate, anonymous scope.
            return
        if node.type in ("import_statement", "import_from_statement"):
            self._scan_import(node, scope, view)
            return
        if node.type == "call":
            target = node.child_by_field_name("function")
            if target:
                line, column = view.position(target.start_byte)
                site = CallSite(view.text(target), line, column)
                scope.pending_calls.append((site, _dotted_parts(target, view)))
        self._scan_bindings(node, scope, view)
        for child in node.named_children:
            self._scan(child, scope, view)

    def _scan_definition(self, span: Node, definition: Node, parent: _Scope, view: _Source) -> None:
        name = definition.child_by_field_name("name")
        body = definition.child_by_field_name("body")
        if not name or not body:
            return
        kind = "class" if definition.type == "class_definition" else "function"
        if kind == "function" and parent.symbol.kind == "class":
            kind = "method"
        qualified_name = f"{parent.symbol.qualified_name}.{view.text(name)}"
        scope = self._add_symbol(qualified_name, kind, parent.symbol.path, span, body, parent.package, view, parent)

        parameters = definition.child_by_field_name("parameters")
        if parameters:
            for parameter in parameters.named_children:
                param_name = _parameter_name(parameter, view)
                if param_name:
                    scope.bindings[param_name].add(None)
            first = parameters.named_children[0] if parameters.named_children else None
            receiver = (
                _parameter_name(first, view)
                if first and first.type not in ("list_splat_pattern", "dictionary_splat_pattern")
                else None
            )
            static = any(
                child.type == "decorator" and view.text(child).lstrip("@").strip().split(".")[-1] == "staticmethod"
                for child in span.named_children
            )
            if receiver and kind == "method" and not static:
                scope.bindings[receiver] = {parent.symbol.id}

        if span != definition:
            for child in span.named_children:
                if child != definition:
                    self._scan(child, parent, view)
        for child in definition.named_children:
            self._scan(child, scope if child == body else parent, view)

    @staticmethod
    def _scan_import(node: Node, scope: _Scope, view: SourceView) -> None:
        module = node.child_by_field_name("module_name")
        prefix = view.text(module) if module else ""
        if prefix.startswith("."):
            relative = prefix.lstrip(".")
            levels = len(prefix) - len(relative)
            package = scope.package.split(".") if scope.package else []
            if levels > len(package):
                return
            prefix = ".".join([*package[: len(package) - levels + 1], *([relative] if relative else [])])

        for item in node.children_by_field_name("name"):
            name = item.child_by_field_name("name") if item.type == "aliased_import" else item
            alias = item.child_by_field_name("alias")
            if not name:
                continue
            imported = view.text(name)
            local = view.text(alias) if alias else imported.split(".")[0]
            if module:
                target = _Import(prefix, imported)
            else:
                target = _Import(imported if alias else local)
            scope.bindings[local].add(target)

    @staticmethod
    def _scan_bindings(node: Node, scope: _Scope, view: SourceView) -> None:
        if node.type in ("global_statement", "nonlocal_statement"):
            for child in node.named_children:
                scope.bindings[view.text(child)].add(None)
            return
        name_field = _BINDING_FIELDS.get(node.type)
        target = node.child_by_field_name(name_field) if name_field else None
        if not target:
            return
        value = node.child_by_field_name("right") if node.type == "assignment" else None
        binding = None
        if target.type == "identifier" and value and value.type == "call":
            constructor = _dotted_parts(value.child_by_field_name("function"), view)
            if constructor:
                binding = _Instance(constructor)
        for name in _bound_names(target, view):
            scope.bindings[name].add(binding)

    def _lookup(self, scope: _Scope, parts: tuple[str, ...], active: _ResolutionPath) -> str | None:
        """Find a lexical name, skipping enclosing class namespaces."""
        while True:
            if parts[0] in scope.bindings:
                return self._member(scope.symbol.id, parts, active)
            if scope.symbol.kind == "module":
                return None
            parent = scope.symbol.parent
            while parent and self.scopes[parent].symbol.kind == "class":
                parent = self.scopes[parent].symbol.parent
            if not parent:
                return None
            scope = self.scopes[parent]

    def _member(self, symbol_id: str, parts: tuple[str, ...], active: _ResolutionPath) -> str | None:
        if not parts:
            return symbol_id
        key = (symbol_id, parts[0])
        scope = self.scopes[symbol_id]
        bindings = scope.bindings.get(parts[0], ())
        if key in active or len(bindings) != 1:
            return None
        binding = next(iter(bindings))
        active.add(key)
        try:
            return self._binding_target(binding, scope, parts[1:], active)
        finally:
            active.remove(key)

    def _binding_target(
        self, binding: _Binding, scope: _Scope, tail: tuple[str, ...], active: _ResolutionPath
    ) -> str | None:
        if isinstance(binding, str):
            if tail and self.graph.nodes[binding].kind in ("function", "method"):
                return None
            return self._member(binding, tail, active)
        if isinstance(binding, _Instance) and tail:
            class_id = self._lookup(scope, binding.constructor, active)
            if class_id and self.graph.nodes[class_id].kind == "class":
                return self._member(class_id, tail, active)
        if isinstance(binding, _Import):
            return self._import_target(binding, tail, active)
        return None

    def _import_target(self, binding: _Import, tail: tuple[str, ...], active: _ResolutionPath) -> str | None:
        parts = (*binding.module.split("."), *tail)
        if binding.member:
            modules = self.modules.get(binding.module, ())
            if len(modules) > 1:
                return None
            if modules:
                module = self.scopes[modules[0]]
                if binding.member in module.bindings and (module.symbol.id, binding.member) not in active:
                    return self._member(module.symbol.id, (binding.member, *tail), active)
            parts = (*binding.module.split("."), binding.member, *tail)
        for length in range(len(parts), 0, -1):
            modules = self.modules.get(".".join(parts[:length]))
            if modules:
                return self._member(modules[0], parts[length:], active) if len(modules) == 1 else None
        return None

    def resolve_calls(self) -> None:
        for scope in self.scopes.values():
            symbol = scope.symbol
            targets = set()
            for site, parts in scope.pending_calls:
                target = self._lookup(scope, parts, set()) if parts else None
                if target and self.graph.nodes[target].kind == "class":
                    target = self._member(target, ("__init__",), set()) or target
                if target and self.graph.nodes[target].kind != "module":
                    site.target = target
                    targets.add(target)
                symbol.calls.append(site)
            symbol.callees.extend(sorted(targets))
            for target in symbol.callees:
                self.graph.nodes[target].callers.append(symbol.id)

    def link_packages(self) -> None:
        packages = {
            name: self.graph.nodes[ids[0]]
            for name, ids in self.modules.items()
            if len(ids) == 1 and Path(self.graph.nodes[ids[0]].path).name == "__init__.py"
        }
        roots = []
        for symbol_id in self.graph.roots:
            symbol = self.graph.nodes[symbol_id]
            prefix = symbol.qualified_name.rpartition(".")[0]
            while prefix:
                package = packages.get(prefix)
                if package and Path(symbol.path).is_relative_to(Path(package.path).parent):
                    symbol.parent = package.id
                    package.children.append(symbol_id)
                    break
                prefix = prefix.rpartition(".")[0]
            if symbol.parent is None:
                roots.append(symbol_id)
        self.graph.roots = roots


def _module_name(file: Path, source_root: Path) -> tuple[str, str]:
    relative = file.relative_to(source_root).with_suffix("")
    parts = relative.parts
    if (source_root / "__init__.py").is_file():
        parts = (source_root.name, *parts)
    if parts[-1] == "__init__":
        package = ".".join(parts[:-1])
        return package, package
    return ".".join(parts), ".".join(parts[:-1])


def build_callgraph(repository: str | Path, *, source_roots: Iterable[str | Path] = ()) -> RepositoryCallGraph:
    """Index Python files under a repository using a flat or conventional src layout.

    Explicit source roots are import search paths relative to the repository.
    Resolution is flow-insensitive and uses lexical names, explicit imports,
    and simple class receivers. Runtime dispatch and unresolved imports are
    retained as call sites with a null target.
    """
    root = Path(repository).resolve()
    if not root.is_dir():
        raise ValueError(f"Repository is not a directory: {root}")
    roots = {(root / path).resolve() for path in source_roots}
    if not roots:
        roots.add(root)
        src = root / "src"
        if src.is_dir() and not src.is_symlink() and not (src / "__init__.py").exists():
            roots.add(src)
    for path in roots:
        if not path.is_relative_to(root) or not path.is_dir():
            raise ValueError(f"Source root must be a directory inside the repository: {path}")

    builder = _Builder()
    for base in sorted(roots):
        for directory, dirs, files in os.walk(base):
            current = Path(directory)
            dirs[:] = sorted(
                name
                for name in dirs
                if not name.startswith(".")
                and name != "__pycache__"
                and current / name not in roots
                and not (current / name).is_symlink()
            )
            for name in sorted(files):
                file = current / name
                if name.startswith(".") or file.suffix != ".py" or file.is_symlink() or not file.is_file():
                    continue
                module, package = _module_name(file, base)
                builder.add_module(file, file.relative_to(root).as_posix(), module, package)
    builder.link_packages()
    builder.resolve_calls()
    return builder.graph


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    parser.add_argument("--source-root", type=Path, action="append", default=[], help="Python import root, repeatable")
    parser.add_argument("--output", type=Path, help="Write JSON to this path instead of stdout")
    parser.add_argument("--symbol", help="Show the call tree rooted at this symbol ID")
    parser.add_argument("--direction", choices=("callers", "callees"), default="callees")
    parser.add_argument("--depth", type=int, default=2)
    args = parser.parse_args(argv)
    if args.depth < 0:
        parser.error("--depth must be nonnegative")
    try:
        graph = build_callgraph(args.repository, source_roots=args.source_root)
        if args.symbol is None:
            payload = graph.to_dict()
        elif args.symbol in graph.nodes:
            payload = graph.call_tree(args.symbol, direction=args.direction, max_depth=args.depth)
        else:
            parser.error(f"unknown symbol ID: {args.symbol}")
        result = json.dumps(payload, indent=2, ensure_ascii=False)
        if args.output:
            args.output.write_text(result + "\n", encoding="utf-8")
        else:
            print(result)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
