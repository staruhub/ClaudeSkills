"""Rescore archived choices using the routing data from this checkout."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import score_routing as scorer


def main():
    data = scorer.routing.load_all()
    runs = json.loads((HERE / "predictions.json").read_text(encoding="utf-8"))
    for label, samples in runs.items():
        for seed, predictions in samples.items():
            answers = [{"n": i, "skill": skill, "mode": mode}
                       for i, (skill, mode) in enumerate(predictions, 1)]
            report = scorer.score(scorer.questions(data, int(seed)), answers, set(data))
            missed = ", ".join("/".join(m["ids"]) for m in report["misses"])
            print(f"{label} seed {seed} | routes {report['routes_correct']}/{report['routes_total']} "
                  f"| modes {report['skill_and_mode_correct']}/{report['mode_total']} | {missed}")


if __name__ == "__main__":
    main()
