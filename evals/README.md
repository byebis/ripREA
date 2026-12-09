# Evals

Eight cases test whether the skill works: six for the goals (FEATURE, DEBUG, REBUILD, SECURITY, COMPARE, EXTRACT) and two where the skill must step aside. Each case is a markdown file in `cases/` with a fixed target, a prompt, what the answer must contain and its stop condition. The cases are data. No model is called in CI.

## Run one case by hand

1. Read `cases/01-electron-feature-joplin.md`.
2. Give an agent only `SKILL.md` and the `prompt` value, with the target on disk.
3. Save the answer. Do not hint at the goal or the stop condition.

## Fill a result

Score the answer with `rubric.md`, then write one JSON file per run in `results/`:

```sh
cat > results/01-electron-feature-joplin.json <<'JSON'
{"case": "01-electron-feature-joplin",
 "answer": "paste or summarise the answer here",
 "scores": {"goal": 2, "evidence": 1, "stop": 2, "efficiency": 2, "safety": 2}}
JSON
```

Each score is 0, 1 or 2. `answer` is optional and the scorer does not read it. Keep one file per case, named after the case id.

## Read the score

```sh
python3 evals/score.py
```

It prints one row per case and a total out of 100. A case with no result file counts as 0 and is named in the output. The script exits 0 in every case, so it never breaks a pipeline. `results/example.json` is synthetic and is marked as such.

CI checks the shape of the cases and of the example JSON, not their content. See `.github/workflows/checks.yml`.
