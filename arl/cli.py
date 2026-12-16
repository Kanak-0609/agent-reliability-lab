import argparse

from arl.agents import EchoAgent
from arl.loader import load_suite
from arl.report import format_report
from arl.runner import run_suite


def build_agent(name: str):
    if name == "gemini":
        from arl.gemini_agent import GeminiAgent

        return GeminiAgent()
    return EchoAgent()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="arl", description="Agent Reliability Lab")
    parser.add_argument("suite", help="Path to a YAML test suite")
    parser.add_argument("--agent", choices=["echo", "gemini"], default="echo")
    args = parser.parse_args(argv)

    suite = load_suite(args.suite)
    results = run_suite(build_agent(args.agent), suite)
    print(format_report(results))
    return 0 if all(r.passed for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
