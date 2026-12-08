# AIOps Log Analysis

Proactive, machine-learning driven analysis of system logs. Instead of reacting
after an outage, this project detects **anomalies inside log files** using a
predictive / proactive approach so that problems can be caught early.

Two analysis styles are included:

| Script | Approach | How it works |
|---|---|---|
| `simple_log_analysis.py` | Rule-based thresholds | Flags entries where CPU, memory, latency or severity breach fixed limits |
| `aiops_log_analysis.py` | Machine learning (**Isolation Forest**) | Learns the system's normal behavior from all metrics and flags entries that deviate from that baseline |

The Isolation Forest works by randomly splitting the feature space (CPU,
memory, request rate, latency, severity) and measuring how easily each log
entry can be isolated. Normal entries sit in dense regions and take many
splits to isolate; anomalous entries are isolated in fewer splits, so the
model surfaces them with an anomaly score - catching subtle issues that
static thresholds miss.

## Repository contents

```
AIops-loganalysis/
├── README.md                  # this file
├── system_logs.txt            # sample log file (CPU, memory, requests, latency)
├── simple_log_analysis.py     # rule-based threshold analysis
└── aiops_log_analysis.py      # Isolation Forest based anomaly detection
```

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/AIops-loganalysis.git
cd AIops-loganalysis
```

### 2. Create a Python virtual environment

A virtual environment keeps this project's packages isolated from your system
Python. Create and activate it for your platform:

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

Once activated, your prompt shows `(venv)`.

### 3. Install dependencies

The rule-based script needs only the Python standard library. The machine
learning script needs scikit-learn and numpy:

```bash
pip install scikit-learn numpy
```

### 4. Create the three project files inside the virtual environment

With `(venv)` active, make sure these three files sit in the project folder
(they are already in this repository):

- `system_logs.txt` - the log data to analyze
- `simple_log_analysis.py` - rule-based analyzer
- `aiops_log_analysis.py` - Isolation Forest analyzer

If you are starting from scratch, create empty files for them:

```bash
touch system_logs.txt simple_log_analysis.py aiops_log_analysis.py
```

then paste in the contents from this repository, or add your own log lines to
`system_logs.txt` in this format:

```
2026-12-01 08:00:01 INFO  server-01 CPU usage: 34% Memory: 61% Requests: 1200 Latency: 82ms
```

### 5. Run the scripts

Run the rule-based analysis:

```bash
python3 simple_log_analysis.py
```

Run the machine learning (Isolation Forest) analysis:

```bash
python3 aiops_log_analysis.py
```

Both scripts print a report: totals, averages, and the flagged entries with
timestamps plus the reason each entry was flagged (threshold breach or
anomaly score).

### 6. Deactivate the virtual environment when finished

```bash
deactivate
```

## Customizing

- **Your own logs** - replace `system_logs.txt` with your log export; keep the
  same line format so the parser can read it.
- **Thresholds** - edit `CPU_WARN_THRESHOLD`, `MEM_WARN_THRESHOLD` and
  `LATENCY_WARN_THRESHOLD` at the top of `simple_log_analysis.py`.
- **Sensitivity** - adjust `CONTAMINATION` in `aiops_log_analysis.py`
  (the expected fraction of anomalous entries; higher values flag more
  entries as anomalies).

## Roadmap

- Add log parsing for more formats (JSON, syslog)
- Trend forecasting to predict breaches before they happen
- Alerting integration (email / Slack / webhook)
