import argparse
from pathlib import Path

from arl.agents import EchoAgent
from arl.loader import load_suite
from arl.report import format_report, summarize
from arl.repeat import format_repeated_report, run_suite_repeated
from arl.runner import run_suite
from arl.storage import save_run


def build_agent(name: str, system_prompt: str | None = None):
    if name == "gemini":
        from arl.gemini_agent import GeminiAgent

        return GeminiAgent(system_prompt=system_prompt)
    return EchoAgent()


def build_judge(enabled: bool):
    if not enabled:
        return None
    from arl.judge import GeminiJudge

    return GeminiJudge()


def exit_code(pass_rate: float, all_passed: bool, min_pass_rate: float | None) -> int:
    if min_pass_rate is None:
        return 0 if all_passed else 1
    if pass_rate >= min_pass_rate:
        return 0
    print(f"GATE FAILED: pass rate {pass_rate:.1f}% is below the minimum {min_pass_rate:.1f}%")
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="arl", description="Agent Reliability Lab")
    parser.add_argument("suite", help="Path to a YAML test suite")
    parser.add_argument("--agent", choices=["echo", "gemini"], default="echo")
    parser.add_argument("--runs", type=int, default=1, help="Repeat each case N times")
    parser.add_argument("--save", action="store_true", help="Save this run to arl.db")
    parser.add_argument("--judge", action="store_true", help="Enable LLM-as-judge checks")
    parser.add_argument("--system-prompt", help="Path to a system prompt text file")
    parser.add_argument("--min-pass-rate", type=float, help="Exit with an error if the pass rate is below this percent")
    args = parser.parse_args(argv)

    prompt_text = None
    label = args.agent
    if args.system_prompt:
        prompt_text = Path(args.system_prompt).read_text(encoding="utf-8").strip()
        label = f"{args.agent}+{Path(args.system_prompt).stem}"

    suite = load_suite(args.suite)
    agent = build_agent(args.agent, prompt_text)
    judge = build_judge(args.judge)

    if args.runs > 1:
        items = run_suite_repeated(agent, suite, args.runs, judge)
        print(format_repeated_report(items))
        total_runs = sum(i.runs for i in items)
        rate = sum(i.passes for i in items) / total_runs * 100 if total_runs else 0.0
        return exit_code(rate, all(i.passes == i.runs for i in items), args.min_pass_rate)

    results = run_suite(agent, suite, judge)
    print(format_report(results))
    if args.save:
        run_id = save_run(suite.name, label, results)
        print(f"Saved as run #{run_id}")
    rate = summarize(results)["pass_rate"]
    return exit_code(rate, all(r.passed for r in results), args.min_pass_rate)


if __name__ == "__main__":
    raise SystemExit(main())
