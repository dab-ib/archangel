SEVERITY_RANK = {
    "risk": 0,
    "warning": 1,
    "info": 2,
}

REVIEW_LIST_KEYS = ("issues", "review", "result", "items")


def coerce_review_items(review_data):
    """
    Normalizes common LLM JSON wrappers to a flat list of issue-like dicts.
    """
    if isinstance(review_data, list):
        return review_data

    if isinstance(review_data, dict):
        for key in REVIEW_LIST_KEYS:
            if key in review_data and isinstance(review_data[key], list):
                return review_data[key]

        if "severity" in review_data:
            return [review_data]

        for value in review_data.values():
            if isinstance(value, list):
                return value

    return []


def normalize_issue(issue, fallback_file=None):
    """
    Fills the expected review schema and normalizes types for aggregation.
    """
    if not isinstance(issue, dict):
        return None

    severity = str(issue.get("severity", "info")).lower()
    if severity not in SEVERITY_RANK:
        severity = "info"

    line = issue.get("line")
    try:
        line = int(line) if line is not None else None
    except (TypeError, ValueError):
        line = None

    naming_score = issue.get("naming_score")
    try:
        naming_score = int(naming_score) if naming_score is not None else None
    except (TypeError, ValueError):
        naming_score = None

    return {
        "category": issue.get("category", "maintainability"),
        "severity": severity,
        "title": issue.get("title", "Untitled issue"),
        "file": issue.get("file") or fallback_file or "unknown",
        "line": line,
        "symbol_name": issue.get("symbol_name"),
        "naming_score": naming_score,
        "explanation": issue.get("explanation", ""),
        "suggested_improvement": issue.get("suggested_improvement", ""),
    }


def aggregate_review_findings(review_results, top_n=10):
    """
    Merges chunk-level review results into a single prioritized issue list.
    """
    deduped = {}

    for review_result in review_results:
        unit = review_result.get("unit", {})
        for issue in coerce_review_items(review_result.get("response")):
            normalized = normalize_issue(issue, fallback_file=unit.get("file"))
            if not normalized:
                continue

            key = _build_issue_key(normalized)
            existing = deduped.get(key)
            if existing is None or _issue_sort_key(normalized) < _issue_sort_key(existing):
                deduped[key] = normalized

    issues = sorted(deduped.values(), key=_issue_sort_key)
    if top_n is not None:
        issues = issues[:top_n]

    return {
        "issues": issues,
        "file_summaries": build_file_summaries(issues),
    }


def build_file_summaries(issues):
    summaries = []
    grouped = {}

    for issue in issues:
        grouped.setdefault(issue["file"], []).append(issue)

    for file_path in sorted(grouped):
        file_issues = sorted(grouped[file_path], key=_issue_sort_key)
        summaries.append({
            "file": file_path,
            "issue_count": len(file_issues),
            "highest_severity": file_issues[0]["severity"],
        })

    return summaries


def _build_issue_key(issue):
    return (
        issue["file"],
        issue["category"],
        _compact_text(issue["title"]),
        _compact_text(issue["symbol_name"]),
        _compact_text(issue["explanation"]),
        issue["line"],
    )


def _compact_text(value):
    if value is None:
        return ""
    return " ".join(str(value).strip().lower().split())


def _issue_sort_key(issue):
    return (
        SEVERITY_RANK.get(issue["severity"], 99),
        issue["file"],
        issue["line"] if issue["line"] is not None else 10 ** 9,
        issue["title"].lower(),
    )
