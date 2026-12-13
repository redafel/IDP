"""SUS (System Usability Scale) scorer. Usage: python docs/test/sus_calculator.py
Enter each participant's 10 answers (1-5) in PARTICIPANTS below. Odd items score (answer - 1), even items (5 - answer);
sum x 2.5 gives 0-100. Prints per-participant scores and mean +/- SD (sample SD)."""
from statistics import mean, stdev

# label, language, device, seconds to read bill+saving+peak, answers Q1..Q10  <- fill with REAL answers only
PARTICIPANTS = [
    # ("P1", "EN", "Laptop", 4.2, [4, 2, 5, 1, 4, 2, 5, 1, 4, 2]),
]


def sus(a):
    return 2.5 * sum((x - 1) if i % 2 == 0 else (5 - x) for i, x in enumerate(a))


if __name__ == "__main__":
    if not PARTICIPANTS:
        raise SystemExit("Fill PARTICIPANTS with your real data first.")
    print("| Participant | Language | Device | Read time (s) | SUS |\n|---|---|---|---|---|")
    scores = []
    for p, lang, dev, sec, ans in PARTICIPANTS:
        s = sus(ans)
        scores.append(s)
        print(f"| {p} | {lang} | {dev} | {sec:.1f} | {s:.1f} |")
    print(f"\nSUS mean = {mean(scores):.1f}, SD = {stdev(scores) if len(scores) > 1 else 0:.1f}  (n={len(scores)})")
