#!/usr/bin/env python3
"""Create and check research records. Checks structure, not scientific truth."""

import argparse
from datetime import date
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit


def new_run(question, mode="evidence", max_iterations=3):
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question must be a nonempty string")
    if mode not in ("evidence", "computational"):
        raise ValueError("mode must be evidence or computational")
    if type(max_iterations) is not int or max_iterations < 1:
        raise ValueError("max_iterations must be a positive integer")
    return {
        "version": 1,
        "question": question,
        "mode": mode,
        "status": "planning",
        "budget": {"max_iterations": max_iterations, "iterations_used": 0},
        "sources": [],
        "claims": [],
        "decisions": [],
        "review": {"verdict": "pending", "reviewer": "", "critical_open": 0, "notes": ""},
        "closeout": {"answer": "", "limitations": "", "next_step": "", "reason": ""},
    }


def validate_run(data, run_dir):
    """Return actionable errors; do not fetch URLs or interpret claim meaning."""
    errors = []
    base = Path(run_dir).resolve()

    def obj(value, label):
        if not isinstance(value, dict):
            errors.append(f"{label}: expected an object")
            return {}
        return value

    def array(value, label):
        if not isinstance(value, list):
            errors.append(f"{label}: expected an array")
            return []
        return value

    def string(value, label, nonempty=False):
        if not isinstance(value, str) or (nonempty and not value.strip()):
            errors.append(f"{label}: expected {'a nonempty ' if nonempty else 'a '}string")
            return False
        return True

    def choice(value, label, values):
        if not isinstance(value, str) or value not in values:
            errors.append(f"{label}: expected one of {', '.join(values)}")
            return False
        return True

    def integer(value, label, minimum=0):
        if type(value) is not int or value < minimum:
            errors.append(f"{label}: expected an integer >= {minimum}")
            return False
        return True

    def unique_id(record, label, seen):
        value = record.get("id")
        if string(value, f"{label}.id", True):
            if value in seen:
                errors.append(f"{label}.id: duplicate ID {value!r}")
            else:
                seen.add(value)
                return value
        return None

    record = obj(data, "run")
    if type(record.get("version")) is not int or record.get("version") != 1:
        errors.append("version: expected integer 1")
    string(record.get("question"), "question", True)
    choice(record.get("mode"), "mode", ("evidence", "computational"))
    choice(record.get("status"), "status", ("planning", "running", "blocked", "complete"))
    budget = obj(record.get("budget"), "budget")
    valid_max = integer(budget.get("max_iterations"), "budget.max_iterations", 1)
    valid_used = integer(budget.get("iterations_used"), "budget.iterations_used")
    if valid_max and valid_used and budget["iterations_used"] > budget["max_iterations"]:
        errors.append("budget.iterations_used: exceeds max_iterations")

    sources, source_ids = {}, set()
    for index, value in enumerate(array(record.get("sources"), "sources")):
        label = f"sources[{index}]"
        source = obj(value, label)
        source_id = unique_id(source, label, source_ids)
        if source_id is not None:
            sources[source_id] = source
        string(source.get("title"), f"{label}.title", True)
        choice(source.get("access"), f"{label}.access", ("full", "partial", "unavailable"))
        string(source.get("limitations"), f"{label}.limitations", source.get("access") == "partial")
        accessed = source.get("accessed_at")
        if string(accessed, f"{label}.accessed_at", True):
            try:
                if len(accessed) != 10 or date.fromisoformat(accessed).isoformat() != accessed:
                    raise ValueError()
            except ValueError:
                errors.append(f"{label}.accessed_at: expected a valid YYYY-MM-DD date")
        location = source.get("location")
        if string(location, f"{label}.location", True):
            try:
                parsed = urlsplit(location)
                if parsed.scheme:
                    if parsed.scheme not in ("http", "https") or not parsed.hostname:
                        errors.append(f"{label}.location: remote sources require an http(s) URL with a host")
                else:
                    path = Path(location)
                    resolved = (base / path).resolve()
                    if path.is_absolute() or not resolved.is_relative_to(base):
                        errors.append(f"{label}.location: local paths must stay inside the run directory")
                    elif not resolved.is_file():
                        errors.append(f"{label}.location: local source file does not exist")
            except (ValueError, OSError, RuntimeError):
                errors.append(f"{label}.location: invalid URL or local path")

    claims = array(record.get("claims"), "claims")
    claim_ids = set()
    for index, value in enumerate(claims):
        label = f"claims[{index}]"
        claim = obj(value, label)
        unique_id(claim, label, claim_ids)
        string(claim.get("text"), f"{label}.text", True)
        choice(claim.get("kind"), f"{label}.kind", ("observation", "inference", "hypothesis"))
        choice(claim.get("status"), f"{label}.status", ("supported", "contested", "unresolved", "refuted"))
        choice(claim.get("confidence"), f"{label}.confidence", ("low", "medium", "high"))
        string(claim.get("limits"), f"{label}.limits", claim.get("kind") in ("inference", "hypothesis"))
        relations = set()
        for evidence_index, evidence_value in enumerate(array(claim.get("evidence"), f"{label}.evidence")):
            evidence_label = f"{label}.evidence[{evidence_index}]"
            evidence = obj(evidence_value, evidence_label)
            string(evidence.get("locator"), f"{evidence_label}.locator", True)
            string(evidence.get("note"), f"{evidence_label}.note", True)
            valid_relation = choice(evidence.get("relation"), f"{evidence_label}.relation", ("supports", "contradicts"))
            source_id = evidence.get("source_id")
            if string(source_id, f"{evidence_label}.source_id", True):
                if source_id not in sources:
                    errors.append(f"{evidence_label}.source_id: unknown source {source_id!r}")
                elif sources[source_id].get("access") == "unavailable":
                    errors.append(f"{evidence_label}: unavailable sources cannot serve as evidence")
                elif sources[source_id].get("access") in ("full", "partial") and valid_relation:
                    relations.add(evidence["relation"])
        required = {"supported": {"supports"}, "refuted": {"contradicts"},
                    "contested": {"supports", "contradicts"}}.get(claim.get("status") if isinstance(claim.get("status"), str) else "", set())
        if required - relations:
            errors.append(f"{label}: {claim.get('status')} requires accessible {', '.join(sorted(required))} evidence")

    for index, value in enumerate(array(record.get("decisions"), "decisions")):
        label = f"decisions[{index}]"
        decision = obj(value, label)
        if integer(decision.get("iteration"), f"{label}.iteration") and valid_used:
            if decision["iteration"] > budget["iterations_used"]:
                errors.append(f"{label}.iteration: cannot exceed iterations_used")
        string(decision.get("action"), f"{label}.action", True)
        string(decision.get("rationale"), f"{label}.rationale", True)

    review = obj(record.get("review"), "review")
    choice(review.get("verdict"), "review.verdict", ("pending", "pass", "revise", "blocked"))
    string(review.get("reviewer"), "review.reviewer", review.get("verdict") == "pass")
    integer(review.get("critical_open"), "review.critical_open")
    string(review.get("notes"), "review.notes")
    if review.get("verdict") == "pass" and review.get("critical_open") != 0:
        errors.append("review: pass requires critical_open = 0")

    complete = record.get("status") == "complete"
    closeout = obj(record.get("closeout"), "closeout")
    for key in ("answer", "limitations", "next_step", "reason"):
        string(closeout.get(key), f"closeout.{key}", complete)
    if complete:
        if not claims:
            errors.append("complete: requires at least one claim")
        if review.get("verdict") != "pass":
            errors.append("complete: requires review.verdict = pass")
    return errors


def _unique_properties(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON property {key!r}")
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="create a new run directory; refuse existing paths")
    init.add_argument("path", type=Path)
    init.add_argument("--question", required=True)
    init.add_argument("--mode", choices=("evidence", "computational"), default="evidence")
    init.add_argument("--max-iterations", type=int, default=3)
    check = commands.add_parser("check", help="check run.json without fetching URLs")
    check.add_argument("path", type=Path, help="run directory")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            data = new_run(args.question, args.mode, args.max_iterations)
            args.path.mkdir(parents=True, exist_ok=False)
            with (args.path / "run.json").open("x", encoding="utf-8") as output:
                json.dump(data, output, ensure_ascii=False, indent=2, allow_nan=False)
                output.write("\n")
            print(f"Created {args.path / 'run.json'}")
            return 0
        with (args.path / "run.json").open(encoding="utf-8") as source:
            data = json.load(source, object_pairs_hook=_unique_properties,
                             parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f"invalid JSON constant {value}")))
        errors = validate_run(data, args.path)
        if errors:
            for error in errors:
                print(f"ERROR: {error}", file=sys.stderr)
            return 1
        print("Record checks passed. Scientific validity and source accuracy still require review.")
        return 0
    except (OSError, ValueError, RuntimeError, RecursionError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
