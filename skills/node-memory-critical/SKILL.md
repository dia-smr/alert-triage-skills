---
name: node-memory-critical
description: Triage the Prometheus alert NodeMemoryCritical (available memory below 4%). Use when NodeMemoryCritical fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# NodeMemoryCritical

**Meaning:** MemAvailable has been below 4% of total memory for 5+ minutes.

**Severity:** critical. Act now; the OOM killer may kill an important process at any moment.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
node_memory_MemAvailable_bytes{instance="<instance>"} / 1024^2   # MiB left
increase(node_vmstat_oom_kill{instance="<instance>"}[1h])   # OOM kills already happened?
```

## 2. Read-only diagnosis

```bash
free -h; vmstat 1 5
ps aux --sort=-rss | head -10
sudo dmesg -T | grep -i -E "out of memory|killed process" | tail -20
journalctl -k --since "1 hour ago" --no-pager | grep -i oom | tail
```

## 3. Read the result

- **a recent deploy or cron job started just before** → the new workload does not fit.
- **dmesg already shows killed processes** → OOM killer is active; check which service died.
- **page cache is small and swap is full** → real memory exhaustion, not cache.

## 4. Propose a fix (ask before running)

- Stop or restart the top non-critical consumer (ask first, name the process and PID).
- Roll back the deploy that added the load.
- Temporary swap file only as a stopgap; it slows the host down.

## 5. Escalate when

- OOM killed a database or the main application.
- The host is unresponsive over SSH.

## Report format

```text
Alert: NodeMemoryCritical on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
