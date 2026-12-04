---
name: node-memory-low
description: Triage the Prometheus alert NodeMemoryLow (available memory below 10%). Use when NodeMemoryLow fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# NodeMemoryLow

**Meaning:** MemAvailable has been below 10% of total memory for 10+ minutes.

**Severity:** warning. Watch it; fix before it turns into NodeMemoryCritical and the OOM killer.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
node_memory_MemAvailable_bytes{instance="<instance>"} / node_memory_MemTotal_bytes * 100
rate(node_vmstat_pgmajfault{instance="<instance>"}[5m])   # heavy paging?
```

## 2. Read-only diagnosis

```bash
free -h
ps aux --sort=-rss | head -15
systemd-cgtop -m -n 1 2>/dev/null | head -15
docker stats --no-stream 2>/dev/null | sort -k4 -h -r | head
sudo dmesg -T | grep -i -E "oom|killed process" | tail
```

## 3. Read the result

- **one process grows over hours** → likely a memory leak.
- **JVM or database uses a fixed large share** → by design; check its heap/buffer settings against host RAM.
- **many containers without limits** → no memory limits set, they compete.

## 4. Propose a fix (ask before running)

- Leak: restart the leaking service in a quiet window (medium risk), open a bug with the RSS graph.
- Set memory limits for containers/systemd units (`MemoryMax=`).
- Add RAM or move a workload if usage is legitimately high.

## 5. Escalate when

- The top process is a database.
- Swap usage is growing fast.

## Report format

```text
Alert: NodeMemoryLow on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
