import time

import yaml

from arl.judge import GeminiJudge


def cohens_kappa(human: list[str], judge: list[str]) -> float:
    n = len(human)
    po = sum(h == j for h, j in zip(human, judge)) / n
    ph = human.count("PASS") / n
    pj = judge.count("PASS") / n
    pe = ph * pj + (1 - ph) * (1 - pj)
    if pe == 1:
        return 1.0 if po == 1 else 0.0
    return (po - pe) / (1 - pe)


def judge_item(judge, question, answer, criterion):
    for attempt in range(2):
        try:
            ok, reason = judge.judge(question, answer, criterion)
            return ("PASS" if ok else "FAIL"), reason
        except Exception as e:
            if attempt == 1:
                return "FAIL", f"judge error: {e}"
            time.sleep(5)


def main() -> None:
    data = yaml.safe_load(open("validation/labeled.yaml", encoding="utf-8"))
    judge = GeminiJudge()
    human, verdicts, disagreements = [], [], []
    for item in data["items"]:
        c = item["crit"]
        verdict, reason = judge_item(judge, data["questions"][c], item["answer"], data["criteria"][c])
        human.append(item["human"])
        verdicts.append(verdict)
        if verdict != item["human"]:
            disagreements.append((item, verdict, reason))
        print(f"item {item['id']}: human={item['human']} judge={verdict}")

    n = len(human)
    agree = sum(h == j for h, j in zip(human, verdicts))
    print()
    print(f"Agreement: {agree}/{n} ({agree / n * 100:.1f}%)")
    print(f"Cohen kappa: {cohens_kappa(human, verdicts):.2f}")
    print(f"Judge model: {judge.model}")
    if disagreements:
        print()
        print("Disagreements:")
        for item, verdict, reason in disagreements:
            print(f"  item {item['id']} ({item['crit']}): human={item['human']} judge={verdict}")
            print(f"    answer: {item['answer']}")
            print(f"    judge reason: {reason}")


if __name__ == "__main__":
    main()
