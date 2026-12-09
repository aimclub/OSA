import json
from textwrap import dedent

from osa_tool.tools.repository_analysis.repo_callgraph import build_callgraph, main


def write_module(root, path, source):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(dedent(source).lstrip("\n"), encoding="utf-8")


def test_indexes_functions_and_resolves_imports_and_lexical_scopes(tmp_path):
    write_module(tmp_path, "src/demo/__init__.py", "from .helper import load as public_load\n")
    write_module(tmp_path, "src/demo/helper.py", "def load(): pass\n")
    write_module(tmp_path, "src/other/helper.py", "def load(): pass\n")
    write_module(
        tmp_path,
        "src/demo/steps/pipeline.py",
        """
        import other.helper
        import demo.helper as helper
        from .. import public_load

        class Trainer:
            class Stage:
                def __init__(self):
                    pass

                async def run(this):
                    ("Load " "examples.")
                    def local():
                        this.prepare()
                        return helper.load()
                    local()
                    other.helper.load()
                    return public_load()

                def prepare(self):
                    pass

        def launch():
            stage = Trainer.Stage()
            return stage.run()

        def takes_callback(public_load):
            return public_load()
        """,
    )
    graph = build_callgraph(tmp_path)
    nodes = graph.to_dict()["nodes"]
    module = "demo.steps.pipeline"
    stage = f"{module}.Trainer.Stage"
    run = f"{stage}.run"
    local = f"{run}.local"

    assert nodes["demo"]["parent"] is None
    assert nodes[module]["parent"] == "demo"
    assert nodes["demo"]["children"] == ["demo.helper", module]
    assert nodes[f"{module}.Trainer"]["children"] == [stage]
    assert nodes[stage]["parent"] == f"{module}.Trainer"
    assert nodes[run]["kind"] == "method"
    assert nodes[run]["path"] == "src/demo/steps/pipeline.py"
    assert nodes[run]["start_line"] == 10
    assert nodes[run]["end_line"] == 17
    assert nodes[run]["docstring"] == "Load examples."
    assert nodes[run]["source"].startswith("async def run(this):")
    assert nodes[run]["children"] == [local]
    assert nodes[run]["callees"] == ["demo.helper.load", local, "other.helper.load"]
    assert nodes[local]["callees"] == ["demo.helper.load", f"{stage}.prepare"]
    assert nodes["demo.helper.load"]["callers"] == [run, local]
    assert nodes[f"{module}.launch"]["callees"] == [f"{stage}.__init__", run]
    assert nodes[f"{module}.takes_callback"]["calls"][0]["target"] is None
    assert "docstring" not in nodes[local]


def test_call_trees_bound_cycles_and_keep_ambiguous_calls(tmp_path):
    write_module(
        tmp_path,
        "recursive.py",
        """
        def a():
            return b()

        def b():
            a()
            b()
            overloaded()
            foreign()
            "This is not a docstring."

        def overloaded(): pass
        def overloaded(): pass
        """,
    )
    graph = build_callgraph(tmp_path)

    assert graph.nodes["recursive.b"].callees == ["recursive.a", "recursive.b"]
    assert graph.nodes["recursive.b"].docstring is None
    assert [site.target for site in graph.nodes["recursive.b"].calls] == ["recursive.a", "recursive.b", None, None]
    assert [node.qualified_name for node in graph.nodes.values()].count("recursive.overloaded") == 2
    outgoing = graph.call_tree("recursive.a")["children"][0]
    assert [node["id"] for node in outgoing["children"]] == ["recursive.a", "recursive.b"]
    assert all(node["reference"] for node in outgoing["children"])
    incoming = graph.call_tree("recursive.b", direction="callers", max_depth=1)
    assert incoming["children"][0] == {
        "id": "recursive.a",
        "path": "recursive.py",
        "line": 1,
        "children": [],
        "truncated": True,
    }


def test_from_imports_resolve_package_exports_and_submodules(tmp_path):
    write_module(
        tmp_path,
        "pkg/__init__.py",
        """
        from . import sibling
        from .implementation import run as shadowed
        """,
    )
    write_module(tmp_path, "pkg/sibling.py", "def run(): pass\n")
    write_module(tmp_path, "pkg/shadowed.py", "def run(): pass\n")
    write_module(tmp_path, "pkg/implementation.py", "def run(): pass\n")
    write_module(
        tmp_path,
        "driver.py",
        """
        from pkg import shadowed, sibling
        from pkg.shadowed import run as run_submodule
        shadowed()
        sibling.run()
        run_submodule()
        """,
    )
    graph = build_callgraph(tmp_path)

    assert [site.target for site in graph.nodes["driver"].calls] == [
        "pkg.implementation.run",
        "pkg.sibling.run",
        "pkg.shadowed.run",
    ]


def test_cli_supports_explicit_import_roots_and_records_syntax_errors(tmp_path, capsys):
    write_module(tmp_path, "lib/pack.py", 'def helper():\n    """Résumé."""\n')
    write_module(tmp_path, "lib/start.py", "from pack import helper\nhelper()\n")
    write_module(tmp_path, "lib/broken.py", "def bad(\n")
    write_module(tmp_path, "excluded.py", "raise RuntimeError('should never execute')\n")
    output = tmp_path / "callgraph.json"
    args = [str(tmp_path), "--source-root", "lib"]

    main([*args, "--output", str(output)])
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data["roots"] == ["broken", "pack", "start"]
    assert data["nodes"]["pack.helper"]["docstring"] == "Résumé."
    assert data["diagnostics"][0]["path"] == "lib/broken.py"
    assert data["nodes"]["start"]["calls"][0] == {
        "expression": "helper",
        "line": 2,
        "column": 1,
        "target": "pack.helper",
    }

    main([*args, "--symbol", "pack.helper", "--direction", "callers"])
    assert json.loads(capsys.readouterr().out)["children"][0]["id"] == "start"


def test_ordered_writes_branches_and_redefinitions(tmp_path):
    write_module(
        tmp_path,
        "app.py",
        """
        class A:
            def run(self): pass
        class B:
            def run(self): pass
        client = A()
        client.run()
        client = B()
        client.run()
        if condition:
            client = A()
        client.run()
        client = A()
        client.run()
        def helper(): pass
        helper()
        def helper(): pass
        helper()
    """,
    )
    graph = build_callgraph(tmp_path)
    sites = graph.nodes["app"].calls
    assert [s.target for s in sites if s.expression == "client.run"] == ["app.A.run", "app.B.run", None, "app.A.run"]
    first, second = [s.target for s in sites if s.expression == "helper"]
    assert first == "app.helper"
    assert second != first and graph.nodes[second].qualified_name == first


def test_instance_attributes_and_constructor_expression_receivers(tmp_path):
    write_module(tmp_path, "service.py", "class Service:\n    def run(self): pass\n")
    write_module(
        tmp_path,
        "app.py",
        """
        class Client:
            def __init__(this):
                from service import Service as Local
                this.service = Local()
            def use(self):
                self.service.run()
            @staticmethod
            def external(self):
                self.service.run()
        from service import Service
        async def run(items, factory):
            await Service().run()
            items[0].run()
            factory()().run()
            Client.service.run()
    """,
    )
    graph = build_callgraph(tmp_path)
    assert graph.nodes["app.Client.use"].callees == ["service.Service.run"]
    assert graph.nodes["app.Client.external"].callees == []
    sites = {s.expression: s.target for s in graph.nodes["app.run"].calls}
    assert sites["Service().run"] == "service.Service.run"
    for unknown in ["items[0].run", "factory()().run", "Client.service.run"]:
        assert sites[unknown] is None


def test_lambda_and_comprehension_bindings(tmp_path):
    write_module(
        tmp_path,
        "run.py",
        """
        def work(): pass
        def items(): pass
        def outer():
            callback = lambda: work()
            callback()
            return [work() for work in items() if work()]
        def shadowed():
            return lambda work: work()
    """,
    )
    graph = build_callgraph(tmp_path)
    outer = graph.nodes["run.outer"]
    closure = graph.nodes[outer.children[0]]
    assert closure.parent == outer.id
    assert closure.callees == ["run.work"]
    assert closure.source == "lambda: work()"
    assert set(outer.callees) == {closure.id, "run.items"}
    assert [s.target for s in outer.calls if s.expression == "work"] == [None, None]
    assert graph.nodes[graph.nodes["run.shadowed"].children[0]].calls[0].target is None


def test_pruning_and_source_option(tmp_path):
    for directory in ["venv", "build", "dist", "node_modules", ".tox", ".pytest_cache"]:
        write_module(tmp_path, f"{directory}/junk.py", "def generated(): pass")
    write_module(tmp_path, "src/app.py", 'def run():\n    """Start."""\n')
    graph = build_callgraph(tmp_path, include_source=False)
    assert set(graph.nodes) == {"app", "app.run"}
    assert "source" not in graph.to_dict()["nodes"]["app.run"]
    assert graph.nodes["app.run"].docstring == "Start."
    assert "junk.generated" in build_callgraph(tmp_path, source_roots=["build"]).nodes


def test_typing_overloads_select_runtime_implementation(tmp_path):
    write_module(
        tmp_path,
        "api.py",
        """
        from typing import overload as signature
        class API:
            @signature
            def load(self, value: str): ...
            @signature
            def load(self, value: int): ...
            def load(self, value): return value
        def use():
            API().load(42)
    """,
    )
    nodes = build_callgraph(tmp_path).nodes
    target = nodes["api.use"].calls[0].target
    assert nodes[target].source == "def load(self, value): return value"
    assert len([n for n in nodes.values() if n.qualified_name == "api.API.load"]) == 3
