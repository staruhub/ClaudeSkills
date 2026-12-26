#!/usr/bin/env python3
"""Export blind, shuffled routing prompts or score a model's JSON responses.

Use the same eval set and --seed with different --skills-dir snapshots.
The export never includes case IDs, answers, reasons or boundary labels.
"""
import argparse
from contextlib import redirect_stdout
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

import run_routing_evals as routing


def questions(data, seed):
    grouped = defaultdict(list)
    for name, (_, rows) in data.items():
        for row in rows:
            target = name if row["should_trigger"] else row.get("route_to", "none")
            grouped[row["prompt"]].append((target, row))
    prompts = sorted(grouped)
    random.Random(seed).shuffle(prompts)
    return {i: (p, grouped[p]) for i, p in enumerate(prompts, 1)}


def export(items, directory):
    skills = sorted(directory.glob(f"{routing.PREFIX}*/SKILL.md"))
    names = [routing.short_name(p.parent.name) for p in skills]
    if set(names) != {routing.short_name(p.name) for p in routing.SKILLS_DIR.glob("Geek-skills-*") if p.is_dir()}:
        raise ValueError("snapshot must have the same set of skills")
    return {
        "task": "Classify each request independently. Never execute it. Choose one primary skill or none. "
                "Return only a JSON array of {n, skill, mode}. Use null when no mode applies.",
        "modes": {
            "deck-studio": ["outline", "content", "visual"],
            "deep-research": ["brief", "full", "delta"],
            "product-manager": ["grill-me-to-doc", "prd", "review", "consult"],
            "wechat-article-writer": ["article", "image-prompts", "layout", "full-pipeline"],
        },
        "skills": {name: routing.read_description(name, directory) for name in names},
        "prompts": [{"n": i, "prompt": p} for i, (p, _) in items.items()],
    }


def score(items, answers, candidates):
    if not isinstance(answers, list):
        raise ValueError("expected a JSON array")
    by_id = {}
    for row in answers:
        if not isinstance(row, dict) or type(row.get("n")) is not int or row["n"] not in items:
            raise ValueError(f"unknown or invalid row: {row!r}")
        if row["n"] in by_id:
            raise ValueError(f"duplicate prediction: {row['n']}")
        if not isinstance(row.get("skill"), str) or row["skill"] not in candidates | {"none"}:
            raise ValueError(f"invalid skill: {row!r}")
        by_id[row["n"]] = row
    if set(items) != set(by_id):
        raise ValueError(f"missing predictions: {sorted(set(items) - set(by_id))}")
    hits = mode_hits = mode_count = 0
    misses = []
    for i, (_, labels) in items.items():
        answer = by_id[i]
        accepted = {target for target, _ in labels}
        modes = {(target, row["expected_mode"]) for target, row in labels if "expected_mode" in row}
        route_ok = answer["skill"] in accepted
        hits += route_ok
        mode_count += bool(modes)
        mode_ok = any((answer["skill"], answer.get("mode")) == pair for pair in modes)
        mode_hits += mode_ok
        if not route_ok or (modes and not mode_ok):
            misses.append({"ids": [row["id"] for _, row in labels], "got": answer,
                           "expected": sorted(accepted), "expected_modes": sorted(modes)})
    return {"routes_correct": hits, "routes_total": len(items),
            "skill_and_mode_correct": mode_hits, "mode_total": mode_count, "misses": misses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--skills-dir", type=Path, default=routing.SKILLS_DIR)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--export", type=Path)
    action.add_argument("--score", type=Path)
    args = parser.parse_args()
    data = routing.load_all()
    with redirect_stdout(sys.stderr):
        if not data or routing.validate(data):
            return 1
    items = questions(data, args.seed)
    try:
        packet = export(items, args.skills_dir)
        if args.export:
            with args.export.open("x", encoding="utf-8") as out:
                json.dump(packet, out, ensure_ascii=False, indent=2)
            return 0
        answers = json.loads(args.score.read_text(encoding="utf-8"))
        result = score(items, answers, set(packet["skills"]))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return int(bool(result["misses"]))
    except (ValueError, OSError) as exc:
        print(f"routing eval error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
