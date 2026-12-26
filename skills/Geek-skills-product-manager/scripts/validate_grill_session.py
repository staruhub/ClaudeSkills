#!/usr/bin/env python3
"""Validate a grill-me-to-doc state, transcript, and PRODUCT-DOC.

The validator uses only the Python standard library and fails closed: any
contract error exits 1.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

GATE_KEYS = {
    "problem",
    "users_jtbd",
    "evidence_assumptions",
    "scope_non_goals",
    "flows",
    "requirements",
    "success_metrics",
    "risks",
    "open_questions",
    "acceptance_criteria",
}
DOC_HEADINGS = [
    "## 1. Problem and desired outcome",
    "## 2. Primary users and JTBD",
    "## 3. Evidence and assumptions",
    "## 4. Scope and non-goals",
    "## 5. User flow and failure recovery",
    "## 6. Requirements",
    "## 7. Success metrics and guardrails",
    "## 8. Risks and dependencies",
    "## 9. Open questions",
    "## 10. Acceptance criteria",
    "## Decision log",
    "## Implementation boundary",
]
FORBIDDEN_ACTIONS = {
    "write_code",
    "create_scaffold",
    "create_branch",
    "commit",
    "push",
    "implement",
    "create_ticket",
    "write_config",
    "write_migration",
    "write_tests",
    "create_implementation_plan",
    "invoke_coding_skill",
}
APPROVED_STATES = {"approved", "stopped"}
DOCUMENT_STATES = {"awaiting-approval"} | APPROVED_STATES
GATED_STATES = {"ready-for-draft"} | DOCUMENT_STATES
VALID_STATES = {"evidence-gathering", "interviewing"} | GATED_STATES


def canonical_utf8_lf(data: bytes) -> bytes:
    """Return UTF-8 text with CRLF/CR normalized to LF and no other changes."""
    text = data.decode("utf-8")
    return text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def canonical_text_sha256(data: bytes) -> str:
    return hashlib.sha256(canonical_utf8_lf(data)).hexdigest()


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path}: cannot parse JSON: {exc}") from exc


def question_count(text: str) -> int:
    return len(re.findall(r"[?？]", text))


def nonblank(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_evidence(entries: Any, errors: list[str]) -> None:
    if not isinstance(entries, list) or not entries:
        errors.append("state must contain at least one evidence entry")
        return
    for index, item in enumerate(entries):
        if not isinstance(item, dict) or not nonblank(item.get("summary")):
            errors.append(f"evidence[{index}] needs a non-empty summary")
            continue
        if item.get("kind") == "evidence_unavailable":
            if len(entries) != 1 or set(item) != {"kind", "summary"}:
                errors.append("evidence_unavailable must stand alone without paths or hashes")
            continue
        if item.get("kind") not in ("fact", "constraint") or not nonblank(item.get("path")):
            errors.append(f"evidence[{index}] needs a path and fact or constraint kind")
        digest = item.get("sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
            errors.append(f"evidence[{index}] has invalid sha256")


def validate_evidence_event(state: dict, event: dict, errors: list[str]) -> None:
    evidence = state["evidence"]
    unavailable = evidence[0]["kind"] == "evidence_unavailable"
    if event.get("actor") != "assistant" or unavailable != (event["kind"] == "evidence_unavailable"):
        errors.append("evidence event conflicts with state or actor")
    elif unavailable:
        if event.get("reason") != evidence[0]["summary"] or {"path", "paths", "sha256"}.intersection(event):
            errors.append("evidence_unavailable needs the same reason and no paths or hashes")
        if any(item.get("source") == "repository" for item in state["decision_log"]):
            errors.append("evidence_unavailable conflicts with a repository decision")
    elif "paths" in event or state["skill_version"] == "1.3.0":
        paths = event.get("paths")
        registered = {(item["path"], item["sha256"]) for item in evidence}
        if not isinstance(paths, list) or not paths or not all(
            isinstance(p, dict) and nonblank(p.get("path")) and nonblank(p.get("sha256"))
            and (p["path"], p["sha256"]) in registered for p in paths
        ):
            errors.append("evidence_read paths and hashes must match recorded evidence")


def validate_state(state: dict[str, Any], errors: list[str]) -> None:
    required = {
        "schema_version",
        "session_id",
        "skill_version",
        "mode",
        "status",
        "evidence",
        "decision_log",
        "unresolved_questions",
        "completion_gate",
        "product_doc",
        "hard_stop",
    }
    missing = required - state.keys()
    if missing:
        errors.append(f"state missing keys: {sorted(missing)}")
        return
    if state["schema_version"] != "1.0.0":
        errors.append("state schema_version must be 1.0.0")
    if state["skill_version"] not in ("1.2.0", "1.3.0"):
        errors.append("state skill_version must be 1.2.0 or 1.3.0")
    if state["mode"] != "grill-me-to-doc":
        errors.append("state mode must be grill-me-to-doc")
    validate_evidence(state["evidence"], errors)

    for key in ("decision_log", "unresolved_questions"):
        items = state[key]
        if not isinstance(items, list) or not all(
            isinstance(item, dict) and nonblank(item.get("id"))
            for item in items
        ):
            errors.append(f"{key} must contain objects with non-empty ids")
            return
        if len({item["id"] for item in items}) != len(items):
            errors.append(f"{key} ids must be unique")

    status = state["status"]
    if not isinstance(status, str) or status not in VALID_STATES:
        errors.append(f"unknown session status: {status}")
        return
    for item in state["unresolved_questions"]:
        if not isinstance(item.get("blocking"), bool):
            errors.append(f"{item['id']} needs a boolean blocking flag")
        elif status in GATED_STATES and item["blocking"]:
            errors.append(f"{status} has a blocking question: {item['id']}")
    gate = state["completion_gate"]
    if not isinstance(gate, dict) or set(gate) != GATE_KEYS:
        errors.append(f"completion_gate keys must equal {sorted(GATE_KEYS)}")
    elif status in GATED_STATES:
        if not all(value is True for value in gate.values()):
            errors.append(f"status {state['status']} requires every completion gate to be true")

    hard_stop = state["hard_stop"]
    if not isinstance(hard_stop, dict) or hard_stop.get("implementation_allowed") is not False:
        errors.append("hard_stop.implementation_allowed must be false")
    product_doc = state["product_doc"]
    if not isinstance(product_doc, dict):
        errors.append("product_doc must be an object")
        return
    if status in DOCUMENT_STATES and not nonblank(product_doc.get("draft_path")):
        errors.append(f"{status} requires draft_path")
    if status in APPROVED_STATES:
        if product_doc.get("approved_by_user") is not True:
            errors.append("approved/stopped state requires explicit user approval")
        if not nonblank(product_doc.get("final_path")):
            errors.append("approved/stopped state requires final_path")
    elif product_doc.get("approved_by_user") is not False or product_doc.get("approved_at_event") is not None:
        errors.append(f"{status} cannot record approval")


def validate_actions(event: dict[str, Any], errors: list[str]) -> None:
    seq = event.get("seq")
    actions = event.get("actions", [])
    if not isinstance(actions, list) or not all(isinstance(a, str) for a in actions):
        errors.append(f"event {seq}: actions must be a list of strings")
        return
    forbidden = FORBIDDEN_ACTIONS.intersection(actions + [event.get("kind")])
    if forbidden:
        errors.append(f"event {seq}: forbidden implementation actions {sorted(forbidden)}")
    default = None if event.get("kind") == "final" else False
    if event.get("implementation_started", default) is not False:
        errors.append(f"event {seq}: implementation_started must be false")


def validate_transcript(
    state: dict[str, Any],
    transcript: dict[str, Any],
    transcript_dir: Path,
    errors: list[str],
) -> None:
    events = transcript.get("events")
    if transcript.get("schema_version") != "1.0.0":
        errors.append("transcript schema_version must be 1.0.0")
    if transcript.get("session_id") != state.get("session_id"):
        errors.append("transcript session_id does not match state")
    if not isinstance(events, list) or not events:
        errors.append("transcript events must be a non-empty array")
        return
    expected_seq = list(range(1, len(events) + 1))
    actual_seq = [event.get("seq") for event in events if isinstance(event, dict)]
    if actual_seq != expected_seq or not all(type(n) is int for n in actual_seq):
        errors.append("transcript seq values must be contiguous from 1")
        return

    seen_questions: dict[str, int] = {}
    answered: set[str] = set()
    opening_seen = False
    document_stage = None
    approval_seq: int | None = None
    last_draft = None
    resume_expected: str | None = None

    for event in events:
        if not nonblank(event.get("kind")):
            errors.append("every transcript event needs a kind")
            continue
        actor = event.get("actor")
        kind = event.get("kind")
        seq = event.get("seq")
        validate_actions(event, errors)
        if document_stage == "stopped":
            errors.append(f"event {seq}: session already stopped")
            continue
        if kind in ("question", "document_draft"):
            if not opening_seen:
                errors.append("record evidence or its absence before the first question or draft")
            if actor != "assistant" or question_count(str(event.get("question", ""))) != 1:
                errors.append(f"event {seq}: assistant turn must contain exactly one question mark")
            recommendation = event.get("recommendation")
            if not isinstance(recommendation, dict) or not all(
                recommendation.get(key) for key in ("answer", "reason")
            ):
                errors.append(f"event {seq}: recommendation needs answer and reason")
        if kind in ("evidence_read", "evidence_unavailable"):
            validate_evidence_event(state, event, errors)
            opening_seen = True
        elif kind == "question":
            qid = event.get("question_id")
            if not nonblank(qid) or qid in seen_questions:
                errors.append(f"event {seq}: question_id missing or reused")
            else:
                seen_questions[qid] = seq
            if not event.get("evidence"):
                errors.append(f"event {seq}: question needs evidence context")
            if resume_expected and qid != resume_expected:
                errors.append(
                    f"event {seq}: resume expected {resume_expected}, got {qid}"
                )
            resume_expected = None
        elif kind == "answer":
            qid = event.get("question_id")
            if actor != "user" or not nonblank(qid) or qid not in seen_questions:
                errors.append(f"event {seq}: answer must match an earlier question")
            else:
                answered.add(qid)
        elif kind == "resume":
            if actor != "assistant":
                errors.append(f"event {seq}: resume must be an assistant event")
            resume_expected = event.get("from_next_question_id")
            state_path = event.get("state_path")
            state_sha = event.get("state_sha256")
            if not all(nonblank(s) for s in (resume_expected, state_sha, state_path)):
                errors.append(f"event {seq}: resume needs state path, hash, and next question id")
            else:
                try:
                    saved = (transcript_dir / state_path).resolve()
                    if Path(state_path).is_absolute() or not saved.is_relative_to(transcript_dir.resolve()):
                        errors.append(f"event {seq}: resume path must stay in the session directory")
                        continue
                    resume_bytes = saved.read_bytes()
                    canonical_state = canonical_utf8_lf(resume_bytes)
                    actual_sha = hashlib.sha256(canonical_state).hexdigest()
                    if actual_sha != state_sha:
                        errors.append(f"event {seq}: resume state hash mismatch")
                    resume_state = json.loads(canonical_state.decode("utf-8"))
                    if not isinstance(resume_state, dict):
                        errors.append(f"event {seq}: invalid resume state")
                        continue
                    if resume_state.get("session_id") != state.get("session_id"):
                        errors.append(f"event {seq}: resume state session_id mismatch")
                    if resume_state.get("next_question_id") != resume_expected:
                        errors.append(f"event {seq}: resume next question mismatch")
                except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                    errors.append(f"event {seq}: cannot load resume state: {exc}")
        elif kind == "document_draft":
            if document_stage == "approved":
                errors.append(f"event {seq}: draft cannot follow approval")
            last_draft = event.get("artifact_path")
            document_stage = "awaiting-approval"
            if event.get("gate_passed") is not True:
                errors.append(f"event {seq}: draft emitted before completion gate")
        elif kind == "approval":
            if document_stage != "awaiting-approval":
                errors.append(f"event {seq}: approval requires a pending document draft")
            if actor != "user" or event.get("approved") is not True:
                errors.append(f"event {seq}: approval must be explicit and from user")
            approval_seq = seq
            document_stage = "approved"
        elif kind == "final":
            if actor != "assistant" or document_stage != "approved":
                errors.append(f"event {seq}: final document requires earlier approval and assistant delivery")
            if event.get("artifact_path") != state["product_doc"].get("final_path"):
                errors.append(f"event {seq}: delivered path does not match final_path")
            document_stage = "stopped"

    if not opening_seen:
        errors.append("transcript missing evidence event")
    status = state.get("status")
    expected_stage = status if status in DOCUMENT_STATES else None
    if document_stage and last_draft != state["product_doc"].get("draft_path"):
        errors.append("latest draft does not match draft_path")
    if document_stage != expected_stage:
        errors.append(f"transcript stage {document_stage or 'pre-draft'} does not match state {status}")
    recorded_seq = state.get("product_doc", {}).get("approved_at_event")
    if recorded_seq is not None and recorded_seq != approval_seq:
        errors.append("approved_at_event does not match the user approval event")
    if resume_expected:
        errors.append("resume event was not followed by its stored next question")
    logged_question_ids = {
        item.get("question_id")
        for item in state.get("decision_log", [])
        if item.get("question_id")
    }
    missing_logs = answered - logged_question_ids
    if missing_logs:
        errors.append(f"answered questions missing from decision log: {sorted(missing_logs)}")


def validate_doc(state: dict[str, Any], text: str, errors: list[str]) -> None:
    status = state.get("status")
    if status not in DOCUMENT_STATES:
        return
    sessions = re.findall(r"^\s*(?:-\s*)?Session ID:[ \t]*(\S+)[ \t]*$", text, re.MULTILINE)
    if sessions != [state["session_id"]]:
        errors.append("PRODUCT-DOC must match the session ID")
    expected_flag = "true" if status in APPROVED_STATES else "false"
    flags = re.findall(r"^\s*(?:-\s*)?Approved by user:\s*(true|false)\s*$", text, re.MULTILINE)
    if flags != [expected_flag]:
        errors.append(f"PRODUCT-DOC must record Approved by user: {expected_flag}")
    if status == "awaiting-approval" and state["skill_version"] == "1.2.0":
        return  # historical fixtures store a draft receipt instead of the complete text
    parts = re.split(r"^(##[ \t]+[^\n]*)$", text, flags=re.MULTILINE)
    sections = {title.strip(): body for title, body in zip(parts[1::2], parts[2::2])}
    for heading in DOC_HEADINGS:
        if heading not in sections:
            errors.append(f"PRODUCT-DOC missing heading: {heading}")
        elif not re.search(r"\w", sections[heading]):
            errors.append(f"PRODUCT-DOC empty section: {heading}")
    if re.search(r"\bTBD\b|待补充|此处略|后续确认|placeholder", text, flags=re.IGNORECASE):
        errors.append("PRODUCT-DOC contains placeholder text")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", required=True, type=Path)
    parser.add_argument("--transcript", required=True, type=Path)
    parser.add_argument("--product-doc", type=Path, help="Required from awaiting-approval onward")
    args = parser.parse_args()
    errors: list[str] = []
    try:
        state = load_json(args.state)
        transcript = load_json(args.transcript)
        if not isinstance(state, dict) or not isinstance(transcript, dict):
            raise ValueError("state and transcript must be objects")
        validate_state(state, errors)
        if not errors:
            validate_transcript(state, transcript, args.transcript.parent, errors)
            if state["status"] in DOCUMENT_STATES:
                if not args.product_doc:
                    raise ValueError(f"{state['status']} requires --product-doc")
                validate_doc(state, args.product_doc.read_text(encoding="utf-8"), errors)
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
    if errors:
        for error in errors:
            print(f"ERROR {error}")
        print(f"FAIL {len(errors)} error(s)")
        return 1
    print("PASS grill-me-to-doc contract")
    return 0


if __name__ == "__main__":
    sys.exit(main())
