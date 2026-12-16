import argparse

from arl.storage import DB_PATH, connect, get_case_results


def compare(old_id: int, new_id: int, path=DB_PATH) -> dict:
    conn = connect(path)
    try:
        old = conn.execute("SELECT * FROM runs WHERE id = ?", (old_id,)).fetchone()
        new = conn.execute("SELECT * FROM runs WHERE id = ?", (new_id,)).fetchone()
    finally:
        conn.close()
    if old is None or new is None:
        raise ValueError("Run id not found")
    old_cases = {r["case_id"]: r for r in get_case_results(old_id, path)}
    new_cases = {r["case_id"]: r for r in get_case_results(new_id, path)}
    common = old_cases.keys() & new_cases.keys()
    return {
        "old": dict(old),
        "new": dict(new),
        "pass_rate_delta": round(new["pass_rate"] - old["pass_rate"], 1),
        "latency_delta_ms": round(new["avg_latency_ms"] - old["avg_latency_ms"], 3),
        "regressions": sorted(c for c in common if old_cases[c]["passed"] and not new_cases[c]["passed"]),
        "fixes": sorted(c for c in common if not old_cases[c]["passed"] and new_cases[c]["passed"]),
    }


def format_comparison(d: dict) -> str:
    lines = [
        "",
        f"=== Run #{d['old']['id']} vs Run #{d['new']['id']} ===",
        f"Pass rate: {d['old']['pass_rate']}% -> {d['new']['pass_rate']}% ({d['pass_rate_delta']:+})",
        f"Avg latency: {d['old']['avg_latency_ms']} ms -> {d['new']['avg_latency_ms']} ms ({d['latency_delta_ms']:+})",
        f"Regressions: {', '.join(d['regressions']) if d['regressions'] else 'none'}",
        f"Fixes: {', '.join(d['fixes']) if d['fixes'] else 'none'}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="arl.compare")
    parser.add_argument("old", type=int)
    parser.add_argument("new", type=int)
    args = parser.parse_args(argv)
    d = compare(args.old, args.new)
    print(format_comparison(d))
    return 1 if d["regressions"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
