import json
import re
from collections import Counter
from pathlib import Path

LOG_PATH = Path("/app/access.log")
REPORT_PATH = Path("/app/report.json")
REQUEST_RE = re.compile(r'"[A-Z]+\s+(\S+)\s+HTTP/[^"\s]+"')


def main() -> None:
    path_counts: Counter[str] = Counter()
    client_ips: set[str] = set()
    total_requests = 0

    for line_number, raw_line in enumerate(
        LOG_PATH.read_text(encoding="utf-8").splitlines(), start=1
    ):
        line = raw_line.strip()
        if not line:
            continue

        fields = line.split()
        if not fields:
            continue

        match = REQUEST_RE.search(line)
        if match is None:
            raise ValueError(f"malformed request on line {line_number}")

        total_requests += 1
        client_ips.add(fields[0])
        path_counts[match.group(1)] += 1

    if not path_counts:
        raise ValueError("/app/access.log contains no request records")

    highest_count = max(path_counts.values())
    top_path = min(
        path for path, count in path_counts.items() if count == highest_count
    )

    report = {
        "total_requests": total_requests,
        "unique_ips": len(client_ips),
        "top_path": top_path,
    }
    REPORT_PATH.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
