# Changelog

## v0.1.0 (2026-12-04)
- 10 per-alert skills + `alert-triage` router skill.
- Prometheus rules with `agent_skill` and `runbook_url` annotations, checked by promtool in CI.
- `tools/alert2prompt.py`: Alertmanager payload → agent prompt, sorted by severity.
- `install.sh` for Claude Code, Codex and Cursor.
