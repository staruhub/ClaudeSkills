#!/usr/bin/env python3
"""
Citation Verifier — Check report citations against source pool.

Usage:
    python verify_citations.py report.md sources.json [--output results.json]

Checks:
1. At least one inline citation, and every [n] has a reference entry
2. Every reference URL exists in the source pool (not invented)
3. No dangling references (in list but never cited)
4. Citation numbering is sequential with no gaps
5. Source concentration check (no single source > 25%)

Only registered HTTP(S) resources pass URL checks. References without
URLs require manual review. No network requests are made.
"""

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


def normalize_url(url: str) -> str:
    """Preserve resource identity. An empty result cannot enter the pool."""
    try:
        parsed = urlsplit(url.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            return ""
    except ValueError:
        return ""

    # Keep raw values, case, ordering and repeated keys. Even "ref" and
    # "source" can identify different revisions or underlying records.
    query = []
    for field in parsed.query.split("&"):
        key = field.partition("=")[0].lower()
        if not key.startswith("utm_") and key not in {"fbclid", "gclid"}:
            query.append(field)
    # Ordinary anchors point into one document. Hash routes can select another.
    fragment = parsed.fragment if parsed.fragment.startswith(("/", "!")) else ""
    return urlunsplit((
        parsed.scheme, parsed.netloc.lower(), parsed.path or "/", "&".join(query), fragment
    ))


def extract_inline_citations(report_text: str) -> dict:
    """Extract all [n] citations from report body (before References section)."""
    # Split at References section
    ref_split = re.split(
        r"^##\s*(?:参考文献|References)", report_text, flags=re.MULTILINE
    )
    body = ref_split[0] if ref_split else report_text

    # Find all [n] patterns
    citations = {}
    for match in re.finditer(r"\[(\d+)\]", body):
        num = int(match.group(1))
        line_start = body.rfind("\n", 0, match.start()) + 1
        line_end = body.find("\n", match.end())
        if line_end == -1:
            line_end = len(body)
        context = body[line_start:line_end].strip()
        if num not in citations:
            citations[num] = {"count": 0, "contexts": []}
        citations[num]["count"] += 1
        if len(citations[num]["contexts"]) < 3:  # Keep up to 3 examples
            citations[num]["contexts"].append(context[:120])

    return citations


def extract_references(report_text: str) -> dict:
    """Extract reference entries from the References section."""
    ref_match = re.search(
        r"^##\s*(?:参考文献|References)\s*\n(.*)",
        report_text,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not ref_match:
        return {}

    ref_section = ref_match.group(1)
    references = {}

    for match in re.finditer(
        r"\[(\d+)\]\s*(.*?)(?=\n\[|\n##|\Z)", ref_section, flags=re.DOTALL
    ):
        num = int(match.group(1))
        # Separate adjacent Markdown links before scanning their targets.
        entry = match.group(2).replace(")[", ") [")

        # Check all links, including additional links under a repeated number.
        urls = references.setdefault(num, [])
        for raw in re.findall(r'https?://[^\s<>"]+', entry, flags=re.IGNORECASE):
            url = raw.rstrip(".,;。，；")
            # Strip Markdown link delimiters without losing balanced URL parentheses.
            excess = url.count(")") - url.count("(")
            if excess > 0:
                url = url[:max(len(url.rstrip(")")), len(url) - excess)]
            urls.append(url)

    return references


def verify(report_path: str, sources_path: str) -> dict:
    """Run all citation verification checks."""
    report_text = Path(report_path).read_text(encoding="utf-8")
    sources = json.loads(Path(sources_path).read_text(encoding="utf-8"))

    inline = extract_inline_citations(report_text)
    refs = extract_references(report_text)
    pool = {normalize_url(source["url"]) for source in sources if source.get("url")}
    pool.discard("")

    issues = []
    warnings = []

    # Check 1: Every inline [n] has a reference entry
    if not inline:
        issues.append({
            "type": "NO_CITATIONS",
            "severity": "critical",
            "message": "No numbered inline citations were found",
            "fix": "Cite the supporting sources with [n] in the draft body",
        })
    for num in sorted(inline.keys()):
        if num not in refs:
            issues.append({
                "type": "MISSING_REFERENCE",
                "severity": "critical",
                "citation": num,
                "message": f"[{num}] cited in text but no reference entry found",
                "fix": f"Add reference entry for [{num}] or remove citation",
            })

    # Check 2: Every HTTP(S) link must identify an approved resource.
    for num, urls in sorted(refs.items()):
        for url in urls:
            if normalize_url(url) not in pool:
                issues.append({
                    "type": "INVENTED_URL",
                    "severity": "critical",
                    "citation": num,
                    "url": url,
                    "message": f"[{num}] URL does not match an approved source",
                    "fix": "Check the full path and query against the source registry",
                })
        if not urls:
            warnings.append({
                "type": "MISSING_URL",
                "severity": "warning",
                "citation": num,
                "message": f"[{num}] reference has no URL",
                "fix": "Add an approved URL or manually verify the offline source against the registry",
            })

    # Check 3: Dangling references (in list but never cited)
    for num in sorted(refs.keys()):
        if num not in inline:
            warnings.append({
                "type": "DANGLING_REFERENCE",
                "severity": "warning",
                "citation": num,
                "message": f"[{num}] in reference list but never cited in text",
                "fix": "Either cite it in text or remove from references",
            })

    # Check 4: Sequential numbering
    if inline or refs:
        all_nums = sorted(set(list(inline.keys()) + list(refs.keys())))
        if all_nums:
            if any(number != i for i, number in enumerate(all_nums, 1)):
                issues.append({
                    "type": "NUMBERING_GAP",
                    "severity": "minor",
                    "message": "Citation numbers must be sequential starting at 1",
                    "fix": "Renumber citations sequentially",
                })

    # Check 5: Source concentration
    if inline:
        total_citations = sum(c["count"] for c in inline.values())
        for num, data in inline.items():
            share = data["count"] / max(total_citations, 1)
            if share > 0.25:
                warnings.append({
                    "type": "SOURCE_CONCENTRATION",
                    "severity": "warning",
                    "citation": num,
                    "message": f"[{num}] accounts for {share:.0%} of all citations (>{25}% threshold)",
                    "fix": "Diversify sources — find alternative references for some claims",
                })

    # Summary
    total_citations = sum(c["count"] for c in inline.values())
    unique_sources = len(refs)
    critical_count = len([i for i in issues if i["severity"] == "critical"])

    return {
        "summary": {
            "total_inline_citations": total_citations,
            "unique_citation_numbers": len(inline),
            "reference_entries": unique_sources,
            "critical_issues": critical_count,
            "issue_count": len(issues),
            "warnings": len(warnings),
            "verdict": "PASS" if not issues else "FAIL",
        },
        "issues": issues,
        "warnings": warnings,
        "citation_coverage": {
            "inline_numbers": sorted(inline.keys()),
            "reference_numbers": sorted(refs.keys()),
        },
    }


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    report_path = sys.argv[1]
    sources_path = sys.argv[2]
    output_path = None

    if len(sys.argv) > 4 and sys.argv[3] == "--output":
        output_path = sys.argv[4]

    results = verify(report_path, sources_path)

    output = json.dumps(results, indent=2, ensure_ascii=False)
    if output_path:
        Path(output_path).write_text(output, encoding="utf-8")
        print(f"Results written to {output_path}")
    else:
        print(output)

    # Fail closed on every structural issue; warnings remain non-fatal.
    if results["summary"]["verdict"] == "FAIL":
        sys.exit(1)


if __name__ == "__main__":
    main()
