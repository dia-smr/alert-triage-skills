---
name: node-disk-space-critical
description: Triage the Prometheus alert NodeDiskSpaceCritical (filesystem below 5% free). Use when NodeDiskSpaceCritical fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# NodeDiskSpaceCritical

**Meaning:** A writable filesystem has less than 5% free space for 5+ minutes.

**Severity:** critical. Act now; databases and services start failing on write when the disk is full.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
node_filesystem_avail_bytes{instance="<instance>", mountpoint="<mountpoint>"} / 1024^3   # GiB left
deriv(node_filesystem_avail_bytes{instance="<instance>", mountpoint="<mountpoint>"}[30m])   # bytes/s, negative = filling
```

## 2. Read-only diagnosis

```bash
df -hT <mountpoint>; df -i <mountpoint>
sudo du -xh --max-depth=3 <mountpoint> 2>/dev/null | sort -rh | head -25
sudo find <mountpoint> -xdev -type f -size +1G -mmin -120 -printf "%s %p\n" 2>/dev/null | sort -rn | head   # big files written in the last 2h
sudo lsof +L1 2>/dev/null | sort -k7 -rn | head
```

## 3. Read the result

- **a single file grew fast in the last hours** → runaway log, core dump or a stuck export/backup.
- **database WAL/binlog directory is huge** → replication or archiving is stuck; do not delete WAL files by hand.
- **deleted-but-open files** → restart of the holding process frees space.

## 4. Propose a fix (ask before running)

- Fastest safe space: `sudo journalctl --vacuum-size=200M`, truncate (not delete) a runaway log with `: > file.log` after the human confirms.
- Stuck WAL/binlog: fix replication/archiving first, then let the database clean up itself.
- Extend the volume if your cloud allows online resize.

## 5. Escalate when

- Database files are involved (PostgreSQL WAL, MySQL binlog, Elasticsearch data).
- Free space keeps falling after cleanup.

## Report format

```text
Alert: NodeDiskSpaceCritical on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
