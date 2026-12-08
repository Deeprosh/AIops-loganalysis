"""
aiops_log_analysis.py

Machine-learning based log analysis using Isolation Forest.

Complements simple_log_analysis.py: instead of fixed thresholds, an
Isolation Forest learns what "normal" looks like across every metric
(CPU, memory, request rate, latency) and flags the entries that deviate
from that learned baseline - catching subtle anomalies that static rules miss.

Requires: scikit-learn, numpy
    pip install scikit-learn numpy
"""

import re
import sys
import numpy as np
from sklearn.ensemble import IsolationForest

LOG_FILE = "system_logs.txt"

LINE_PATTERN = re.compile(
    r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>INFO|WARN|ERROR|CRIT)\s+"
    r"(?P<host>\S+)\s+"
    r"CPU usage:\s*(?P<cpu>\d+)%\s+"
    r"Memory:\s*(?P<mem>\d+)%\s+"
    r"Requests:\s*(?P<req>\d+)\s+"
    r"Latency:\s*(?P<latency>\d+)ms"
)

SEVERITY_SCORE = {"INFO": 0.0, "WARN": 1.0, "ERROR": 2.0, "CRIT": 3.0}

CONTAMINATION = 0.10  # expected share of anomalous entries in the log
RANDOM_STATE = 42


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


def build_feature_matrix(records: list[dict]) -> np.ndarray:
    """Turn log entries into the numeric feature matrix the model trains on."""
    features = [
        [
            r["cpu"],
            r["mem"],
            r["requests"],
            r["latency"],
            SEVERITY_SCORE.get(r["level"], 0.0),
        ]
        for r in records
    ]
    return np.asarray(features, dtype=float)


def analyze(records: list[dict]) -> None:
    """Train an Isolation Forest and print the detected anomalies."""
    if len(records) < 10:
        print("Need at least 10 log entries to train the model meaningfully.")
        sys.exit(1)

    X = build_feature_matrix(records)

    model = IsolationForest(
        n_estimators=200,
        contamination=CONTAMINATION,
        random_state=RANDOM_STATE,
    )
    # -1 = anomaly, 1 = normal
    predictions = model.fit_predict(X)
    anomaly_scores = model.decision_function(X)  # lower => more anomalous

    anomalies = [
        (record, score)
        for record, prediction, score in zip(records, predictions, anomaly_scores)
        if prediction == -1
    ]

    print("=" * 64)
    print("AIOps LOG ANALYSIS - ISOLATION FOREST REPORT")
    print("=" * 64)
    print(f"Log entries analyzed : {len(records)}")
    print(f"Features per entry   : cpu, memory, requests, latency, severity")
    print(f"Anomalies detected   : {len(anomalies)} "
          f"({100 * len(anomalies) / len(records):.1f}% of entries)")
    print()

    if anomalies:
        print("Top anomalous entries (most deviant last):")
        for record, score in sorted(anomalies, key=lambda item: item[1]):
            print(
                f"  {record['timestamp']} [{record['level']:<5}] "
                f"CPU {record['cpu']:>3}% | Mem {record['mem']:>3}% | "
                f"Req {record['requests']:>5} | Lat {record['latency']:>5}ms "
                f"| anomaly score {score:+.4f}"
            )
        print()
        print("Recommendation: correlate these timestamps with deployments or "
              "config changes - the model learned this system's normal "
              "behavior and these entries deviate from it.")
    else:
        print("No anomalies found - all entries fit the learned baseline.")
    print("=" * 64)


if __name__ == "__main__":
    try:
        log_records = parse_log_file(LOG_FILE)
    except FileNotFoundError:
        print(f"Log file not found: {LOG_FILE}. "
              f"Run this script from the project folder.")
        sys.exit(1)
    analyze(log_records)
