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

## Limitations

- The LLM judge has not yet been validated against human labels.
- 10 runs per case is a small sample.
- Only Gemini and a fake echo agent are supported so far.

## Roadmap

- Judge validation against human-labeled examples (Cohen's kappa)
- Planted-bug benchmark to measure detection rate
- Dashboard and a GitHub Action that fails a pull request if agent quality drops
