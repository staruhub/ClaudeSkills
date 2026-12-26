"""Run with python3 tests/test_grill_lifecycle.py (stdlib unittest).

The original interview must pass at each checkpoint. Invalid transitions,
blocked decisions, empty sections and implementation work must fail.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "skills/Geek-skills-product-manager/scripts/validate_grill_session.py"
FIXTURE = ROOT / "tests/task_b/fixtures/product-manager"


def read_fixture(name):
    return (FIXTURE / name).read_text(encoding="utf-8")


class GrillLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.state = json.loads(read_fixture("grill-state.json"))
        self.transcript = json.loads(read_fixture("transcript.json"))
        self.events = self.transcript["events"]
        self.doc = read_fixture("PRODUCT-DOC.md")

    def check(self, error=None):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            shutil.copyfile(FIXTURE / "state-before-resume.json", work / "state-before-resume.json")
            (work / "state.json").write_text(json.dumps(self.state), encoding="utf-8")
            (work / "events.json").write_text(json.dumps(self.transcript), encoding="utf-8")
            cmd = [sys.executable, str(VALIDATOR), "--state", "state.json", "--transcript", "events.json"]
            if self.doc is not None:
                (work / "doc.md").write_text(self.doc, encoding="utf-8")
                cmd.extend(["--product-doc", "doc.md"])
            result = subprocess.run(cmd, cwd=work, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1 if error else 0, result.stdout + result.stderr)
        self.assertIn(error or "PASS grill-me-to-doc contract", result.stdout)

    def test_stopped(self):
        self.check()
        self.state["skill_version"] = "1.3.0"
        self.check()

    def without_repository(self):
        self.state = json.loads(read_fixture("state-before-resume.json"))
        self.state["skill_version"] = "1.3.0"
        self.state["decision_log"] = []
        reason = "New product idea with no repository"
        self.state["evidence"] = [{"kind": "evidence_unavailable", "summary": reason}]
        del self.events[2:]
        self.events[0] = {"seq": 1, "actor": "assistant", "kind": "evidence_unavailable", "reason": reason}
        self.events[1]["evidence"] = ["User wants a card explaining what has been tested."]
        self.doc = None

    def test_new_product_without_repository(self):
        self.without_repository()
        self.check()
        self.events[0]["reason"] = ""
        self.check("same reason")
        self.state["evidence"][0]["summary"] = " "
        self.check("non-empty summary")

    def test_absence_is_not_an_evidence_read(self):
        self.events[0]["kind"] = "evidence_unavailable"
        self.check("evidence event conflicts")
        self.without_repository()
        self.events[0]["kind"] = "evidence_read"
        self.check("evidence event conflicts")

    def test_absence_cannot_hide_repository_evidence(self):
        evidence = self.state["evidence"][0]
        self.without_repository()
        self.state["evidence"].append(evidence)
        self.check("must stand alone")
        self.state["evidence"].pop()
        self.state["evidence"][0].update(path="unused", sha256="0" * 64)
        self.check("without paths or hashes")

    def test_real_evidence_still_needs_hash(self):
        self.events[0]["paths"][0]["sha256"] = "0" * 64
        self.check("paths and hashes must match")
        del self.state["evidence"][0]["sha256"]
        self.check("invalid sha256")

    def test_interrupted_interview_without_document(self):
        self.state = json.loads(read_fixture("state-before-resume.json"))
        del self.events[8:]
        self.doc = None
        self.check()

    def test_awaiting_approval(self):
        self.state["status"] = "awaiting-approval"
        self.state["product_doc"].update(approved_by_user=False, approved_at_event=None, final_path=None)
        self.state["decision_log"].pop()
        del self.events[14:]
        self.doc = read_fixture("PRODUCT-DOC-draft.md")
        self.check()
        self.doc = read_fixture("PRODUCT-DOC.md")
        self.check("Approved by user: false")

    def test_transcript_matches_document_identity(self):
        self.events[-1]["artifact_path"] = "different.md"
        self.check("does not match final_path")
        self.events[-1]["artifact_path"] = "PRODUCT-DOC.md"
        self.events[-3]["artifact_path"] = "unrelated-draft.md"
        self.check("does not match draft_path")
        self.events[-3]["artifact_path"] = "PRODUCT-DOC-draft.md"
        self.doc = self.doc.replace("trust-card-session", "other-session")
        self.check("session ID")

    def test_new_draft_requires_complete_content(self):
        self.state.update(status="awaiting-approval", skill_version="1.3.0")
        self.state["product_doc"].update(approved_by_user=False, approved_at_event=None, final_path=None)
        self.state["decision_log"].pop()
        del self.events[14:]
        self.doc = read_fixture("PRODUCT-DOC-draft.md")
        self.check("missing heading")
        self.doc = read_fixture("PRODUCT-DOC.md").replace("by user: true", "by user: false").replace("Status: Approved", "Status: Draft")
        self.check()

    def test_resume_is_confined_to_session(self):
        next(e for e in self.events if e["kind"] == "resume")["state_path"] = "../other-session.json"
        self.check("resume path must stay")

    def test_approved_before_delivery(self):
        self.state["status"] = "approved"
        self.events.pop()
        self.check()

    def test_stopped_requires_draft_approval_and_delivery(self):
        for end in (13, 14, 15):
            with self.subTest(end=end):
                self.transcript["events"] = self.events[:end]
                self.check("does not match state stopped")

    def test_approval_without_draft(self):
        self.events[13]["kind"] = "note"
        self.check("approval requires a pending document draft")

    def test_approval_from_wrong_actor(self):
        self.events[14]["actor"] = "assistant"
        self.check("approval must be explicit and from user")

    def test_wrong_approval_reference(self):
        self.state["product_doc"]["approved_at_event"] = 14
        self.check("approved_at_event")

    def test_event_after_delivery(self):
        self.events.append({"seq": 17, "kind": "question", "actor": "assistant"})
        self.check("session already stopped")

    def test_blocking_decision_overrides_completion_flags(self):
        self.state["unresolved_questions"][0]["blocking"] = True
        self.check("blocking question")

    def test_decision_without_id(self):
        del self.state["decision_log"][0]["id"]
        self.check("non-empty ids")

    def test_implementation_during_interview(self):
        self.events[1]["actions"] = ["create_ticket"]
        self.check("forbidden implementation actions")
        del self.events[1]["actions"]
        self.events[1]["implementation_started"] = True
        self.check("implementation_started must be false")

    def test_approved_document_must_have_content(self):
        self.doc = "\n".join(line for line in self.doc.splitlines()
                             if line.startswith(("## ", "- Approved by user:")))
        self.check("empty section: ## 10. Acceptance criteria")

    def test_document_required_after_drafting(self):
        self.doc = None
        self.check("requires --product-doc")


if __name__ == "__main__":
    unittest.main()
