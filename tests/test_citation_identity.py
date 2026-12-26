"""Run offline with python3 tests/test_citation_identity.py."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "skills/Geek-skills-deep-research/scripts/verify_citations.py"
FIXTURES = ROOT / "tests/task_b/fixtures/deep-research"


class CitationIdentityTests(unittest.TestCase):
    def check_report(self, report, sources, expected_issue=None):
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / "report.md"
            pool = Path(directory) / "sources.json"
            draft.write_text(report, encoding="utf-8")
            pool.write_text(json.dumps(sources), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(VERIFIER), str(draft), str(pool)],
                capture_output=True, text=True, encoding="utf-8",
            )
        self.assertEqual(result.returncode, 1 if expected_issue else 0, result.stderr or result.stdout)
        data = json.loads(result.stdout)
        self.assertEqual(data["summary"]["verdict"], "FAIL" if expected_issue else "PASS")
        if expected_issue:
            self.assertIn(expected_issue, {issue["type"] for issue in data["issues"]})
        return data

    def test_existing_examples(self):
        sources = json.loads((FIXTURES / "sources.json").read_text(encoding="utf-8"))
        positive = (FIXTURES / "report-positive.md").read_text(encoding="utf-8")
        invalid = (FIXTURES / "report-invalid-invented-url.md").read_text(encoding="utf-8")
        self.assertEqual(self.check_report(positive, sources)["summary"]["reference_entries"], 5)
        self.check_report(invalid, sources, "INVENTED_URL")

    def test_tracking_parameters_and_page_anchors(self):
        source = "https://example.org/Page?id=ABC&utm_campaign=one#summary"
        cited = "HTTPS://EXAMPLE.ORG/Page?fbclid=12&id=ABC&gclid=3&utm_source=new#methods"
        result = self.check_report(f"原文 [1]\n\n## 参考文献\n[1] [链接]({cited})", [{"url": source}])
        self.assertNotIn("MISSING_URL", {warning["type"] for warning in result["warnings"]})

    def test_different_resources_on_the_same_host_fail(self):
        url = "https://example.org/Article?id=A"
        for other in (
            "https://example.org/Other?id=A",
            "https://example.org/article?id=A",
            "https://example.org/Article?id=a",
            "https://example.org/Article",
            "https://example.org/Article?id=A&id=B",
            "https://example.org/Article?id=A&source=second",
            "https://example.org/Article?id=A&ref=second",
            "https://example.org:8443/Article?id=A",
            "http://example.org/Article?id=A",
            "https://example.org/Article?id=A#/another-page",
        ):
            with self.subTest(other=other):
                self.check_report(f"Claim [1]\n\n## References\n[1] {other}", [{"url": url}], "INVENTED_URL")

    def test_second_unapproved_link_is_not_ignored(self):
        url = "https://example.org/article?id=123"
        other = "https://example.org/article?id=456"
        for reference in (
            f"{url} and {other}",
            f"[Main]({url}#section)[Related]({other})",
            f"{other}\n[1] {url}",
        ):
            with self.subTest(reference=reference):
                report = f"Claim [1]\n\n## References\n[1] {reference}"
                result = self.check_report(report, [{"url": url}], "INVENTED_URL")
                self.assertEqual([issue["url"] for issue in result["issues"]], [other])

    def test_parentheses_in_a_registered_url(self):
        url = "https://example.org/article_(edition)"
        report = f"Claim [1]\n\n## References\n[1] [Main]({url})"
        result = self.check_report(report, [{"url": url}])
        self.assertNotIn("MISSING_URL", {warning["type"] for warning in result["warnings"]})

    def test_offline_reference_still_needs_manual_review(self):
        result = self.check_report("Claim [1]\n\n## References\n[1] Field notes, p. 2", [{"title": "Field notes"}])
        self.assertIn("MISSING_URL", {warning["type"] for warning in result["warnings"]})

    def test_no_inline_citations_cannot_pass(self):
        self.check_report("Claims without references.", [], "NO_CITATIONS")

    def test_run_summary_uses_installed_version_and_cutoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            summary = Path(tmp) / "run-summary.json"
            subprocess.run(
                [sys.executable, str(VERIFIER.with_name("emit_run_summary.py")),
                 "--as-of", "2026-07-30", "--output-type", "brief", "--stakes", "low",
                 "--orchestration", "single-agent", "--output", str(summary)],
                check=True, capture_output=True,
            )
            data = json.loads(summary.read_text(encoding="utf-8"))
            self.assertEqual(data["as_of"], "2026-07-30")
            header = (VERIFIER.parents[1] / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("version: " + data["skill_version"] + "\n", header)

    def test_numbering_checks_still_apply(self):
        url = "https://example.org/article"
        self.check_report("Claim [1]", [{"url": url}], "MISSING_REFERENCE")
        self.check_report(f"Claim [2]\n\n## References\n[2] {url}", [{"url": url}], "NUMBERING_GAP")


if __name__ == "__main__":
    unittest.main()
