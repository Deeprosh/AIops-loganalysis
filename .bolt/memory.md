# Project memory

## Product intent & audience

- Two developer/educational GitHub repositories:
  - **AIops-loganalysis**: AIOps log analysis — detects anomalies in logs via a predictive/proactive approach; uses Isolation Forest as the ML algorithm, plus a simple threshold-based baseline script.
  - **AIagent-creation**: intentionally empty for now (README only); future AI agent work planned.
- Audience: developers/practitioners following setup docs to run the scripts themselves.

## Brand personality & voice

- Technical, instructional, clear documentation style with step-by-step README instructions.

## Visual design & UX direction

- No UI; deliverable is CLI scripts and Markdown docs. Prioritize readable, copy-pasteable README commands.

## Decisions, constraints & rationale

- Repo structure (local folders):
  - `AIops-loganalysis/`: `system_logs.txt` (50 sample log entries with an injected CPU/memory/latency incident), `simple_log_analysis.py` (fixed thresholds: CPU 70%, memory 80%, latency 300ms), `aiops_log_analysis.py` (Isolation Forest with anomaly scores), `README.md`.
  - `AIagent-creation/`: `README.md` only.
- README must document: cloning, creating a Python virtual environment (`python3 -m venv venv` + activation), creating the three files inside it, installing dependencies, and running `python3 simple_log_analysis.py` and `python3 aiops_log_analysis.py`, plus threshold customization.
- Assistant cannot publish to GitHub — user must create repos on GitHub and upload; READMEs include clone commands.
- Verified by running scripts: rule-based script caught the 8 incident entries; Isolation Forest flagged the 5 most anomalous entries, matching the incident.
- Sandbox lacks `venv` package, so scripts were verified directly without a venv.

## Open questions & assumptions

- Actual GitHub publishing is pending on the user's side.
- AIagent-creation scope/content undefined — expected to be filled in later.