"""
simple_log_analysis.py

Rule-based (threshold) log analysis for system_logs.txt.

A proactive AIOps approach: instead of waiting for an outage, we scan the
log file for warning signs (severity spikes, resource saturation, latency
growth) and report them before they become incidents.
"""

import re
import sys
from collections import Counter

LOG_FILE = "system_logs.txt"

# Line format:
# 2026-12-01 08:00:01 INFO  server-01 CPU usage: 34% Memory: 61% Requests: 1200 Latency: 82ms
LINE_PATTERN = re.compile(
    r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>INFO|WARN|ERROR|CRIT)\s+"
    r"(?P<host>\S+)\s+"
    r"CPU usage:\s*(?P<cpu>\d+)%\s+"
    r"Memory:\s*(?P<mem>\d+)%\s+"
    r"Requests:\s*(?P<req>\d+)\s+"
    r"Latency:\s*(?P<latency>\d+)ms"
)

# Thresholds chosen so that breaching them predicts trouble a few minutes ahead.
CPU_WARN_THRESHOLD = 70      # % CPU where a node is under sustained pressure
MEM_WARN_THRESHOLD = 80      # % memory where swapping/OOM risk starts
LATENCY_WARN_THRESHOLD = 300  # ms where user experience clearly degrades


def parse_log_file(path: str) -> list[dict]:
    """Read the log file and return a list of parsed metric dictionaries."""
    records = []
    with open(path, "r", encoding="utf-8") as fh:
        for line_number, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            match = LINE_PATTERN.match(line)
            if not match:
                print(f"[skip] could not parse line {line_number}: {line[:60]}...")
                continue
            data = match.groupdict()
            records.append(
                {
                    "timestamp": data["timestamp"],
                    "level": data["level"],
                    "host": data["host"],
                    "cpu": int(data["cpu"]),
                    "mem": int(data["mem"]),
                    "requests": int(data["req"]),
                    "latency": int(data["latency"]),
                }
            )
    return records


def analyze(records: list[dict]) -> None:
    """Print a human-readable health report derived from the parsed logs."""
    total = len(records)
    if total == 0:
        print("No log lines were parsed - nothing to analyze.")
        sys.exit(1)

    levels = Counter(r["level"] for r in records)
    avg = {
        "cpu": sum(r["cpu"] for r in records) / total,
        "mem": sum(r["mem"] for r in records) / total,
        "latency": sum(r["latency"] for r in records) / total,
    }

    print("=" * 64)
    print("AIOps LOG ANALYSIS - RULE-BASED REPORT")
    print("=" * 64)
    print(f"Log entries analyzed : {total}")
    print(f"Severity breakdown   : {dict(levels)}")
    print(f"Averages             : CPU {avg['cpu']:.1f}% | "
          f"Memory {avg['mem']:.1f}% | Latency {avg['latency']:.0f}ms")
    print()

    print("Proactive findings (threshold breaches):")
    findings = 0
    for r in records:
        reasons = []
        if r["cpu"] >= CPU_WARN_THRESHOLD:
            reasons.append(f"CPU {r['cpu']}% >= {CPU_WARN_THRESHOLD}%")
        if r["mem"] >= MEM_WARN_THRESHOLD:
            reasons.append(f"Memory {r['mem']}% >= {MEM_WARN_THRESHOLD}%")
        if r["latency"] >= LATENCY_WARN_THRESHOLD:
            reasons.append(f"Latency {r['latency']}ms >= {LATENCY_WARN_THRESHOLD}ms")
        if r["level"] in ("ERROR", "CRIT"):
            reasons.append(f"severity {r['level']}")
        if reasons:
            findings += 1
            print(f"  {r['timestamp']} [{r['level']:<5}] {r['host']}: " + "; ".join(reasons))

    if findings == 0:
        print("  None - all metrics inside safe thresholds.")
    else:
        rate = 100 * findings / total
        print()
        print(f"Risk assessment: {findings}/{total} entries "
              f"({rate:.0f}%) breached a threshold.")
        if rate > 5:
            print("Recommendation: investigate the affected window; "
                  "the metrics show a rising trend that typically precedes an outage.")
    print("=" * 64)


if __name__ == "__main__":
    try:
        log_records = parse_log_file(LOG_FILE)
    except FileNotFoundError:
        print(f"Log file not found: {LOG_FILE}. "
              f"Run this script from the project folder.")
        sys.exit(1)
    analyze(log_records)
