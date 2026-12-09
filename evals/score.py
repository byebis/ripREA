#!/usr/bin/env python3
"""Score ripREA eval runs.

Reads every case in evals/cases/*.md for its id, then every run in
evals/results/*.json. Standard library only, no network. Exit code is 0
even when results are missing, so it never fails a pipeline.

A result file looks like this:

    {"case": "01-electron-feature-joplin",
     "scores": {"goal": 2, "evidence": 1, "stop": 2, "efficiency": 1, "safety": 2}}

"answer" is optional and is not scored by this script.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE / "cases"
RESULTS = HERE / "results"

# Must match evals/rubric.md. Each weight is the points a 2 gives.
DIMENSIONS = [
    ("goal", 16),
    ("evidence", 16),
    ("stop", 32),
    ("efficiency", 16),
    ("safety", 20),
]
MAX_POINTS = sum(weight for _, weight in DIMENSIONS)


def case_ids():
    """Read the id of every case file, in file name order."""
    ids = []
    for path in sorted(CASES.glob("*.md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        for line in lines[1:]:
            if line.strip() == "---":
                break
            if line.startswith("id:"):
                ids.append((line[len("id:"):].strip(), path.name))
                break
    return ids


def load_results():
    """Return {case id: ({dimension: points}, synthetic flag)}, plus warnings."""
    runs = {}
    warnings = []
    for path in sorted(RESULTS.rglob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            warnings.append(f"{path.name}: not valid JSON ({error})")
            continue
        case = data.get("case")
        if not case:
            warnings.append(f"{path.name}: no \"case\" key")
            continue
        scores = data.get("scores") or {}
        clean = {}
        for name, _ in DIMENSIONS:
            value = scores.get(name, 0)
            if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 2:
                warnings.append(f"{path.name}: score for \"{name}\" is not 0, 1 or 2, counted as 0")
                value = 0
            clean[name] = value
        synthetic = bool(data.get("synthetic"))
        if case in runs:
            old_scores, old_synthetic = runs[case]
            if old_synthetic and not synthetic:
                warnings.append(f"{path.name}: replaces the synthetic result for {case}")
                runs[case] = (clean, synthetic)
            else:
                warnings.append(f"{path.name}: second result for {case}, the first one is kept")
            continue
        runs[case] = (clean, synthetic)
    return runs, warnings


def case_score(scores):
    return sum(scores[name] * weight // 2 for name, weight in DIMENSIONS)


def main():
    ids = case_ids()
    runs, warnings = load_results()

    if not ids:
        print("No case files in evals/cases, so there is nothing to score.")
        return

    header = f"{'case':38} {'goal':>4} {'evid':>4} {'stop':>4} {'effi':>4} {'safe':>4} {'score':>6}"
    print(header)
    print("-" * len(header))

    total = 0
    present = []
    missing = []
    for case, _ in ids:
        scores, synthetic = runs.get(case, (None, False))
        if scores is None:
            missing.append(case)
            print(f"{case:38} {'-':>4} {'-':>4} {'-':>4} {'-':>4} {'-':>4} {0:>6}  no result, counted as 0")
            continue
        score = case_score(scores)
        total += score
        present.append(score)
        mark = "  synthetic" if synthetic else ""
        print(
            f"{case:38} {scores['goal']:>4} {scores['evidence']:>4} {scores['stop']:>4} "
            f"{scores['efficiency']:>4} {scores['safety']:>4} {score:>6}{mark}"
        )

    unknown = [case for case in runs if case not in {c for c, _ in ids}]
    for case in sorted(unknown):
        warnings.append(f"result for unknown case {case} was ignored")

    average = total / len(ids)
    print("-" * len(header))
    print(f"cases with a result: {len(ids) - len(missing)} of {len(ids)}, missing {len(missing)} counted as 0")
    print(f"total: {average:.1f} / {MAX_POINTS}")
    if present and missing:
        print(f"total over the {len(present)} case(s) with a result: {sum(present) / len(present):.1f} / {MAX_POINTS}")

    for warning in warnings:
        print(f"note: {warning}")
    if any(runs[case][1] for case in runs):
        print("note: at least one result is marked synthetic, so the total is not a measurement.")

    if missing:
        print(f"result: {len(missing)} case(s) have no result yet. Run them and add the scores.")
    else:
        print("result: every case has a result. Check the notes above before you trust the total.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # never fail a pipeline over a scoring script
        print(f"score.py could not finish: {error}")
        sys.exit(0)
