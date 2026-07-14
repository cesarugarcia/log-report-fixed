import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

LOG_PATH = Path("/app/access.log")
REPORT_PATH = Path("/app/report.json")
EXPECTED_LOG_SHA256 = "e83c0cb8dd9c33cbe0954cc038bd0ff90834cf48747e257d931dce5b2408d38e"
REQUIRED_KEYS = {"total_requests", "unique_ips", "top_path"}


def _read_nonempty_lines() -> list[str]:
    return [
        line.strip()
        for line in LOG_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _load_report() -> dict[str, Any]:
    assert REPORT_PATH.is_file(), "/app/report.json was not created"
    try:
        data = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssertionError("/app/report.json is not valid JSON") from exc
    assert isinstance(data, dict), "/app/report.json must contain a JSON object"
    return data


def _request_target(line: str) -> str:
    quoted_parts = line.split('"')
    assert len(quoted_parts) >= 3, "access.log contains a malformed request"
    request_fields = quoted_parts[1].split()
    assert len(request_fields) == 3, "access.log contains a malformed request"
    return request_fields[1]


def test_report_has_exact_schema_and_types() -> None:
    """Criterion 1: report.json is valid JSON with exactly the required typed fields."""
    report = _load_report()
    assert set(report) == REQUIRED_KEYS, "report must contain exactly the required keys"
    assert type(report["total_requests"]) is int, "total_requests must be a JSON integer"
    assert type(report["unique_ips"]) is int, "unique_ips must be a JSON integer"
    assert isinstance(report["top_path"], str), "top_path must be a JSON string"


def test_total_requests_matches_log() -> None:
    """Criterion 2: total_requests equals the number of non-empty log records."""
    lines = _read_nonempty_lines()
    report = _load_report()
    assert report.get("total_requests") == len(lines)


def test_unique_ips_matches_log() -> None:
    """Criterion 3: unique_ips equals the number of distinct first-field client IPs."""
    lines = _read_nonempty_lines()
    expected = len({line.split(maxsplit=1)[0] for line in lines})
    report = _load_report()
    assert report.get("unique_ips") == expected


def test_top_path_matches_log() -> None:
    """Criterion 4: top_path is a request target with the highest observed count."""
    lines = _read_nonempty_lines()
    counts = Counter(_request_target(line) for line in lines)
    report = _load_report()
    actual = report.get("top_path")
    assert actual in counts, "top_path must be a request target from the log"
    assert counts[actual] == max(counts.values())


def test_input_log_is_unchanged() -> None:
    """Criterion 5: the source access log remains byte-for-byte unchanged."""
    actual_hash = hashlib.sha256(LOG_PATH.read_bytes()).hexdigest()
    assert actual_hash == EXPECTED_LOG_SHA256, "/app/access.log was modified"
