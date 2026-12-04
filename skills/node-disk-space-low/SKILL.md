---
name: node-disk-space-low
description: Triage the Prometheus alert NodeDiskSpaceLow (filesystem below 15% free). Use when NodeDiskSpaceLow fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# NodeDiskSpaceLow

**Meaning:** A writable filesystem on the host has less than 15% free space for 10+ minutes.

**Severity:** warning. Not urgent yet; fix within the working day.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
node_filesystem_avail_bytes{instance="<instance>", mountpoint="<mountpoint>"} / node_filesystem_size_bytes * 100
predict_linear(node_filesystem_avail_bytes{instance="<instance>", mountpoint="<mountpoint>"}[6h], 24*3600) < 0   # full within 24h?
```

## 2. Read-only diagnosis

```bash
df -hT <mountpoint>
df -i <mountpoint>                     # inodes can run out too
sudo du -xh --max-depth=2 <mountpoint> 2>/dev/null | sort -rh | head -20
sudo journalctl --disk-usage
docker system df 2>/dev/null           # images, volumes, build cache
sudo lsof +L1 2>/dev/null | head       # deleted files still held open
```

## 3. Read the result

- **/var/log or journal is large** → log rotation is missing or too generous.
- **/var/lib/docker is large** → old images, stopped containers or build cache.
- **lsof +L1 shows big files** → a process still holds deleted files; space returns only after it restarts.
- **a data directory grows steadily** → real growth; plan a bigger disk.

## 4. Propose a fix (ask before running)

- Journal: `sudo journalctl --vacuum-size=500M` (low risk).
- Docker: `docker image prune -a --filter "until=168h"` (medium risk: removes unused images older than 7 days).
- Logs: add or fix a logrotate rule rather than deleting files by hand.
- Real growth: extend the volume; there is nothing to clean.

## 5. Escalate when

- The filesystem holds a database data directory.
- predict_linear says it will be full in less than 4 hours.

## Report format

```text
Alert: NodeDiskSpaceLow on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
