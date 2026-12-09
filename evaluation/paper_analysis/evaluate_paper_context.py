"""Prompt-fixed comparison of bounded paper neighborhoods, using the native OSA engine."""

import argparse
import json
from pathlib import Path

from evaluation.paper_analysis.evaluate_consistent_prompt import execute as execute_native, prepare as prepare_native
from evaluation.paper_analysis.evaluate_relevant_context import digest
from evaluation.paper_analysis.paper_context_windows import add_paper_context
from evaluation.paper_analysis.replay_evidence_context import load, save

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "docs/paper-analysis/changes-007-paper-context.md"


def extra_hashes():
    return {
        str(p.relative_to(ROOT)): digest(p.read_bytes())
        for p in (Path(__file__).resolve(), ROOT / "evaluation/paper_analysis/paper_context_windows.py", PROTOCOL)
    }


def prepare(old_run, output):
    prepare_native(old_run, output)
    frozen = load(output / "plan.json")
    for stage in frozen["stages"]:
        path = output / stage / "plan.json"
        plan = load(path)
        for unit in plan["plans"]:
            control = unit["arms"]["control"]
            paper = Path(plan["dataset"]) / "papers" / unit["paper_id"] / f"paper_{unit['paper_id']}.txt"
            user, details = add_paper_context(
                control["system"], control["user"], unit["input_claims"], paper.read_text(), unit["claim_indices"]
            )
            unit["arms"]["candidate"] = {
                "system": control["system"],
                "user": user,
                "sha256": digest(control["system"] + "\n" + user),
            }
            unit["paper_context"] = {**details, "paper_text_sha256": digest(paper.read_bytes())}
            assert user != control["user"], "No matched paper context in a planned comparison unit"
            unit["system_tokens"]["candidate"] = unit["system_tokens"]["control"]
            unit["context_changed"] = True
        save(path, plan)
        frozen["stages"][stage]["plan_sha256"] = digest(path.read_bytes())
    frozen["experiment_kind"] = "paper_context_only_same_system_code_and_claims"
    frozen["extra_source_sha256"] = extra_hashes()
    frozen["protocol_sha256"] = digest(PROTOCOL.read_bytes())
    (output / "protocol_frozen.md").write_bytes(PROTOCOL.read_bytes())
    save(output / "plan.json", frozen)
    return frozen["stages"]


def execute(output, stage, private_env):
    frozen = load(output / "plan.json")
    if frozen["extra_source_sha256"] != extra_hashes():
        raise AssertionError("Paper-context code or protocol changed")
    return execute_native(output, stage, private_env)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old-run", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--execute", choices=["pilot", "confirmation"])
    p.add_argument("--private-env", type=Path)
    args = p.parse_args()
    if args.execute:
        if not args.private_env:
            p.error("--private-env required")
        result = execute(args.output, args.execute, args.private_env)
    else:
        if not args.old_run:
            p.error("--old-run required")
        result = prepare(args.old_run, args.output)
    print(json.dumps(result, indent=2))
