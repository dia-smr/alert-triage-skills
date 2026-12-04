#!/usr/bin/env python3
"""Generate skills/<name>/SKILL.md from tools/alerts.yml (single source of truth)."""
import pathlib, yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
data = yaml.safe_load((ROOT / "tools" / "alerts.yml").read_text())
for a in data["alerts"]:
    d = ROOT / "skills" / a["skill"]
    d.mkdir(parents=True, exist_ok=True)
    out = [
        "---",
        f"name: {a['skill']}",
        f"description: Triage the Prometheus alert {a['alert']} ({a['what']}). Use when {a['alert']} fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.",
        "---",
        "",
        f"# {a['alert']}",
        "",
        f"**Meaning:** {a['meaning']}",
        "",
        f"**Severity:** {a['severity']}. {a['urgency']}",
        "",
        "## Rules for the agent",
        "",
        "- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.",
        "- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.",
        "- Do not paste secrets, tokens or full environment dumps into the report.",
        "",
        "## 1. Confirm the alert is real",
        "",
        "```promql",
        *a["promql"],
        "```",
        "",
        "## 2. Read-only diagnosis",
        "",
        "```bash",
        *a["diagnose"],
        "```",
        "",
        "## 3. Read the result",
        "",
        *[f"- **{k}** → {v}" for k, v in a["causes"].items()],
        "",
        "## 4. Propose a fix (ask before running)",
        "",
        *[f"- {x}" for x in a["fixes"]],
        "",
        "## 5. Escalate when",
        "",
        *[f"- {x}" for x in a["escalate"]],
        "",
        "## Report format",
        "",
        "```text",
        f"Alert: {a['alert']} on <instance/object>",
        "Status: real | false positive | resolved on its own",
        "Cause: <one sentence, with the evidence line>",
        "Proposed fix: <exact command(s)>, risk: low|medium|high",
        "Needs human: yes/no, why",
        "```",
        "",
    ]
    (d / "SKILL.md").write_text("\n".join(out))
print(f"generated {len(data['alerts'])} skills")
