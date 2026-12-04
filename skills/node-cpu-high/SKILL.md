---
name: node-cpu-high
description: Triage the Prometheus alert NodeCpuHigh (CPU usage above 90%). Use when NodeCpuHigh fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# NodeCpuHigh

**Meaning:** Average CPU usage across all cores has been above 90% for 15+ minutes.

**Severity:** warning. Usually not an outage; find out whether it is expected load or a runaway process.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
100 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle", instance="<instance>"}[5m])) * 100
avg by (mode) (rate(node_cpu_seconds_total{instance="<instance>"}[5m]))   # user vs system vs iowait vs steal
```

## 2. Read-only diagnosis

```bash
uptime                                  # load average vs number of cores (nproc)
top -b -n 1 -o %CPU | head -20
pidstat 1 5 2>/dev/null | sort -k8 -rn | head   # sysstat package
vmstat 1 5                              # wa = iowait, st = steal
```

## 3. Read the result

- **one process at 100% for hours** → infinite loop, stuck job or crypto-miner; check its parent and start time.
- **high iowait** → the disk is the bottleneck, not the CPU.
- **high steal** → a noisy neighbour on the hypervisor; ask the provider or move the VM.
- **many worker processes, traffic is up** → legitimate load; scale out.

## 4. Propose a fix (ask before running)

- Runaway process: stop it after the human confirms (name PID, user, command line).
- Unknown binary in /tmp or a user crontab: treat as a possible compromise, do not just kill it, escalate.
- Legitimate load: add cores or instances.

## 5. Escalate when

- Unknown process or binary (possible miner/compromise).
- CPU stays high together with rising latency for users.

## Report format

```text
Alert: NodeCpuHigh on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
