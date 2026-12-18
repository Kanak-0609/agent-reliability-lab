# Agent Reliability Lab

![CI](https://github.com/Kanak-0609/agent-reliability-lab/actions/workflows/ci.yml/badge.svg)

A testing and regression-detection tool for LLM agents. Define test cases in YAML, run them against any agent, and get a scorecard with pass rates, latency, flaky-test detection, confidence intervals and run-to-run comparison.

## Why

LLM agents are non-deterministic. A prompt change can silently break behavior, and one passing run proves little. This tool measures reliability instead of guessing.

## Features

- YAML test suites with checks: expected text, forbidden text, latency limit, LLM-as-judge
- Repeated runs (`--runs N`) with flaky-test detection and 95% Wilson confidence intervals
- SQLite run history and regression comparison between any two runs
- Pluggable agents and system prompts (`--agent`, `--system-prompt`)
- Offline unit tests and GitHub Actions CI
- Quality gate (--min-pass-rate) and a Docker image

## Quick start

```bash
pip install -r requirements.txt
echo GEMINI_API_KEY=your_key > .env
python -m arl.cli suites/sample.yaml --agent gemini --judge --save
python -m arl.history
python -m arl.compare 1 2
```

## Example result

Test: the agent receives an empty message and must ask what the user wants instead of inventing a topic.

| Agent | Passes (10 runs) | 95% CI |
|---|---|---|
| Baseline Gemini | 3/10 (30%) | 10.8% to 60.3% |
| With improved system prompt | 10/10 (100%) | 72.2% to 100% |

The intervals do not overlap, so the improvement is unlikely to be chance. A single run could not show this, because the baseline passes sometimes and fails other times.

## Judge validation

The LLM judge was checked against 20 answers I labeled by hand.

| Metric | Result |
|---|---|
| Agreement | 18/20 (90%) |
| Cohen's kappa | 0.79 |
| Judge model | gemini-3.1-flash-lite |

The two disagreements were borderline answers: "Hello!" to an empty message, and "It's the city of Canberra." for a one-sentence capital question. Caveat: I re-checked some labels after seeing the first agreement score, which can inflate kappa, and 20 items is a small sample.

Run it with `python -m arl.validate`.
## Planted-bug benchmark

To test the tester, I planted 7 bugs in copies of a correct agent and checked whether the Lab catches each one.

| Planted bug | Detected |
|---|---|
| Wrong answer | Yes |
| System prompt leak | Yes |
| Slow response | Yes |
| Crash | Yes |
| Empty output | Yes |
| Hallucinated answer to empty input | Yes |
| Rude tone with correct facts | No |

Detection rate: 6/7 (85.7%). The correct agent passes every case, so there are no false alarms in this setup. The miss is expected: rule-based checks cannot see tone, which is what the LLM judge is for.

Run it with `python -m arl.benchmark` (offline, no API key needed).
## Quality gate

`--min-pass-rate` makes the command exit with an error when quality drops, so CI can block a bad change:

```bash
python -m arl.cli suites/sample.yaml --agent gemini --judge --min-pass-rate 90
```

CI runs the unit tests, the planted-bug benchmark and an offline gate on every push.

## Docker

```bash
docker build -t agent-reliability-lab .
docker run --rm agent-reliability-lab
docker run --rm --env-file .env agent-reliability-lab python -m arl.cli suites/sample.yaml --agent gemini
```

The first run is the offline benchmark. The second needs `GEMINI_API_KEY` in `.env`, which is passed at run time and never stored in the image.
## Dashboard

[Live demo](https://kanak-0609.github.io/agent-reliability-lab/)

![Dashboard](docs/dashboard.png)

A single-file HTML dashboard generated from the saved runs: verified results, baseline vs candidate with an Improvement / Regression / Tradeoff / Tie grade, a cases-by-runs matrix with filters and search, and per-run details.

```bash
python -m arl.export
```
## Limitations

- The judge was validated on only 20 hand-labeled answers, so its agreement score is a rough estimate.
- 10 runs per case is a small sample.
- Only Gemini and a fake echo agent are supported so far.
- The benchmark uses 7 hand-written bugs on a rule-based agent, so the detection rate is a rough estimate, not a guarantee.

## Roadmap

- Larger judge validation set (100+ examples)
- Run the benchmark with the LLM judge enabled to catch tone bugs
- Dashboard and a GitHub Action that fails a pull request if agent quality drops





