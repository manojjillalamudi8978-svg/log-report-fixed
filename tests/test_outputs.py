import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")

REQUIRED_TYPES = {
    "total_requests": int,
    "unique_ips": int,
    "top_path": str,
}


def _expected():
    """Recompute ground truth directly from the log fixture (independent
    of the agent's/oracle's code) so this is a real outcome check."""
    paths, ips, total = Counter(), set(), 0
    for line in LOG_PATH.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        total += 1
        ips.add(line.split()[0])
        m = re.search(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ', line)
        if m:
            paths[m.group(1)] += 1
    top_count = paths.most_common(1)[0][1]
    tied_top_paths = {p for p, c in paths.items() if c == top_count}
    return total, len(ips), tied_top_paths


def _load_report():
    assert REPORT_PATH.exists(), "no /app/report.json found"
    try:
        data = json.loads(REPORT_PATH.read_text())
    except json.JSONDecodeError as e:
        raise AssertionError(f"/app/report.json is not valid JSON: {e}")
    assert isinstance(data, dict), "/app/report.json must contain a JSON object"
    return data


def test_criterion_1_report_shape():
    """instruction.md criterion 1: report.json exists, is valid JSON,
    and has exactly the required keys with the required types."""
    data = _load_report()
    missing = REQUIRED_TYPES.keys() - data.keys()
    assert not missing, f"report.json missing required keys: {missing}"
    for key, expected_type in REQUIRED_TYPES.items():
        assert isinstance(data[key], expected_type), (
            f"{key} must be {expected_type.__name__}, got {type(data[key]).__name__}"
        )


def test_criterion_2_total_requests():
    """instruction.md criterion 2: total_requests matches the number of
    non-empty lines in access.log."""
    data = _load_report()
    expected_total, _, _ = _expected()
    assert data["total_requests"] == expected_total, (
        f"total_requests={data['total_requests']!r}, expected {expected_total}"
    )


def test_criterion_3_unique_ips():
    """instruction.md criterion 3: unique_ips matches the number of
    distinct client IPs in access.log."""
    data = _load_report()
    _, expected_unique_ips, _ = _expected()
    assert data["unique_ips"] == expected_unique_ips, (
        f"unique_ips={data['unique_ips']!r}, expected {expected_unique_ips}"
    )


def test_criterion_4_top_path():
    """instruction.md criterion 4: top_path matches (or ties for) the most
    frequent request path in access.log."""
    data = _load_report()
    _, _, expected_top_paths = _expected()
    assert data["top_path"] in expected_top_paths, (
        f"top_path={data['top_path']!r}, expected one of {sorted(expected_top_paths)}"
    )
