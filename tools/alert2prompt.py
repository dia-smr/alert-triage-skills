#!/usr/bin/env python3
"""Turn an Alertmanager webhook payload (stdin) into a ready prompt for a coding agent.

Usage: curl -s localhost:9093/api/v2/alerts | ... or
       python3 tools/alert2prompt.py < examples/alertmanager-webhook.json
Accepts the webhook format ({"alerts": [...]}) or a plain list of alerts (API v2).
"""
import json, sys

SKILLS = {
    "NodeDown": "node-down", "NodeDiskSpaceLow": "node-disk-space-low",
    "NodeDiskSpaceCritical": "node-disk-space-critical", "NodeMemoryLow": "node-memory-low",
    "NodeMemoryCritical": "node-memory-critical", "NodeCpuHigh": "node-cpu-high",
    "KubePodCrashLooping": "kube-pod-crash-looping", "KubeApiCertExpiresSoon": "kube-api-cert-expires-soon",
    "BlackboxProbeFailed": "blackbox-probe-failed", "BlackboxSslExpiresSoon": "blackbox-ssl-expires-soon",
}
KEYS = ("instance", "namespace", "pod", "container", "mountpoint", "job", "severity")
RANK = {"critical": 0, "warning": 1}

def main() -> int:
    data = json.load(sys.stdin)
    alerts = data.get("alerts", []) if isinstance(data, dict) else data
    firing = [a for a in alerts if a.get("status", "firing") in ("firing", "active")
              or (isinstance(a.get("status"), dict) and a["status"].get("state") == "active")]
    if not firing:
        print("No firing alerts.")
        return 0
    firing.sort(key=lambda a: (RANK.get(a.get("labels", {}).get("severity"), 9), a.get("startsAt", "")))
    print("Use the alert-triage skill. Firing alerts, most urgent first:\n")
    for i, a in enumerate(firing, 1):
        lab, ann = a.get("labels", {}), a.get("annotations", {})
        name = lab.get("alertname", "?")
        skill = ann.get("agent_skill") or SKILLS.get(name, "alert-triage (generic loop)")
        ctx = ", ".join(f"{k}={lab[k]}" for k in KEYS if k in lab)
        print(f"{i}. {name} [{ctx}] since {a.get('startsAt', '?')}")
        if ann.get("summary"):
            print(f"   summary: {ann['summary']}")
        print(f"   skill: {skill}")
    print("\nDiagnose read-only first. Ask me before any command that changes the system. "
          "Reply with the report format from the skill for each alert.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
