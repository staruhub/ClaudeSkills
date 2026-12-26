"""Exercise blind evaluation without any model or network connection."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import score_routing as scorer


class RoutingScoreTest(unittest.TestCase):
    def setUp(self):
        self.data = scorer.routing.load_all()
        self.items = scorer.questions(self.data, 42)
        self.answers = [
            {"n": n, "skill": pairs[0][0], "mode": pairs[0][1].get("expected_mode")}
            for n, (_, pairs) in self.items.items()
        ]

    def score(self, answers):
        return scorer.score(self.items, answers, set(self.data))

    def test_export_hides_answers_and_covers_installed_skills(self):
        packet = scorer.export(self.items, scorer.routing.SKILLS_DIR)
        self.assertEqual(set(packet["skills"]), set(self.data))
        self.assertTrue(all(set(p) == {"n", "prompt"} for p in packet["prompts"]))
        self.assertEqual(len({p["prompt"] for p in packet["prompts"]}), len(self.items))
        self.assertEqual(self.items, scorer.questions(self.data, 42))
        self.assertNotEqual(self.items, scorer.questions(self.data, 73))

    def test_labels_and_order(self):
        result = self.score(self.answers[::-1])
        self.assertEqual(result["misses"], [])
        self.assertEqual(result["routes_correct"], len(self.items))
        self.assertEqual(result["mode_total"], result["skill_and_mode_correct"])

    def test_boundary_accepts_both_valid_choices_once(self):
        n, pairs = next((n, pairs) for n, (_, pairs) in self.items.items()
                        if len({p[0] for p in pairs}) > 1)
        self.assertTrue(all(row["boundary"] for _, row in pairs))
        self.answers[n - 1]["skill"] = pairs[-1][0]
        self.assertEqual(self.score(self.answers)["misses"], [])

    def test_correct_route_wrong_mode(self):
        next(a for a in self.answers if a["mode"])["mode"] = None
        result = self.score(self.answers)
        self.assertEqual(result["routes_correct"], result["routes_total"])
        self.assertEqual(result["mode_total"] - result["skill_and_mode_correct"], 1)

    def test_incomplete_or_duplicate_responses_rejected(self):
        for bad in [None, self.answers[:-1], self.answers + self.answers[:1],
                    [{"n": 1, "skill": "unknown"}], [{"n": True, "skill": "none"}]]:
            with self.assertRaises(ValueError):
                self.score(bad)


if __name__ == "__main__":
    unittest.main()
