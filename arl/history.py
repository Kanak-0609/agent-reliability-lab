from arl.storage import list_runs


def main() -> None:
    runs = list_runs()
    if not runs:
        print("No runs saved yet.")
        return
    print("id | time | suite | agent | pass rate | avg latency")
    for r in runs:
        print(f"{r['id']} | {r['created_at']} | {r['suite']} | {r['agent']} | {r['pass_rate']}% ({r['passed']}/{r['total']}) | {r['avg_latency_ms']} ms")


if __name__ == "__main__":
    main()
