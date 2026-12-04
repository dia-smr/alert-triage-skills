---
name: alert-triage
description: Entry point for any Prometheus/Alertmanager alert. Use when the user pastes an alert, an Alertmanager webhook payload, or says "this alert fired". Picks the matching per-alert skill from this pack, or applies the generic read-only triage loop when no skill matches.
---

# Alert triage (router)

1. **Find the alert name.** It is `labels.alertname` in Alertmanager JSON, or the bold title in Slack/Telegram notifications. Also collect `instance`, `namespace`, `pod`, `mountpoint`, `severity`, `startsAt`.
2. **Pick the skill.** If the alert has the annotation `agent_skill`, load that skill. Otherwise match by name:

| Alert | Skill |
|---|---|
| NodeDown | node-down |
| NodeDiskSpaceLow | node-disk-space-low |
| NodeDiskSpaceCritical | node-disk-space-critical |
| NodeMemoryLow | node-memory-low |
| NodeMemoryCritical | node-memory-critical |
| NodeCpuHigh | node-cpu-high |
| KubePodCrashLooping | kube-pod-crash-looping |
| KubeApiCertExpiresSoon | kube-api-cert-expires-soon |
| BlackboxProbeFailed | blackbox-probe-failed |
| BlackboxSslExpiresSoon | blackbox-ssl-expires-soon |

3. **Several alerts at once:** triage in this order: critical before warning, then the alert that started first. NodeDown explains every other alert from the same instance, so start there.
4. **No matching skill:** use the generic loop: read the alert `expr` → query it in Prometheus for the labelled object → look at logs/events of that object for the time of `startsAt` → name the cause with evidence → propose one fix and ask before running it.
5. **Always finish** with the report format from the per-alert skill. Never run a write command (restart, delete, scale, edit, prune) without an explicit "yes" from the human for that exact command.
