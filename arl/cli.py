import argparse

from arl.agents import EchoAgent
from arl.loader import load_suite
from arl.report import format_report
from arl.repeat import format_repeated_report, run_suite_repeated
from arl.runner import run_suite
from arl.storage import save_run


def build_agent(name: str):
    if name == "gemini":
        from arl.gemini_agent import GeminiAgent

        return GeminiAgent()
    return EchoAgent()


def build_judge(enabled: bool):
    if not enabled:
        return None
    from arl.judge import GeminiJudge

    return GeminiJudge()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="arl", description="Agent Reliability Lab")
    parser.add_argument("suite", help="Path to a YAML test suite")
    parser.add_argument("--agent", choices=["echo", "gemini"], default="echo")
    parser.add_argument("--runs", type=int, default=1, help="Repeat each case N times")
    parser.add_argument("--save", action="store_true", help="Save this run to arl.db")
    parser.add_argument("--judge", action="store_true", help="Enable LLM-as-judge checks")
    args = parser.parse_args(argv)

    suite = load_suite(args.suite)
    agent = build_agent(args.agent)
    judge = build_judge(args.judge)

    if args.runs > 1:
        items = run_suite_repeated(agent, suite, args.runs, judge)
        print(format_repeated_report(items))
        return 0 if all(i.passes == i.runs for i in items) else 1

    results = run_suite(agent, suite, judge)
    print(format_report(results))
    if args.save:
        run_id = save_run(suite.name, args.agent, results)
        print(f"Saved as run #{run_id}")
    return 0 if all(r.passed for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
