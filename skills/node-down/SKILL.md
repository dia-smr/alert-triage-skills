---
name: node-down
description: Triage the Prometheus alert NodeDown (node-exporter target unreachable). Use when NodeDown fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# NodeDown

**Meaning:** Prometheus has failed to scrape node-exporter on the instance for 3+ minutes (`up == 0`). The host may be down, the network may be broken, or only the exporter died.

**Severity:** critical. A whole host is invisible to monitoring; every other alert for it is now blind.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
up{job=~"node.*", instance="<instance>"}
changes(up{instance="<instance>"}[1h])   # flapping?
```

## 2. Read-only diagnosis

```bash
ping -c 3 <host>                      # is the machine alive at all?
nc -zv <host> 9100                    # is the exporter port open?
curl -s --max-time 5 http://<host>:9100/metrics | head -5
# on the host, if you can log in:
systemctl status node_exporter --no-pager
journalctl -u node_exporter --since "30 min ago" --no-pager | tail -50
uptime; last -x reboot | head -3      # did it just reboot?
```

## 3. Read the result

- **ping fails, SSH fails** → the host or its network is down; check the hypervisor/cloud console.
- **ping ok, port 9100 closed** → exporter stopped or a firewall rule changed.
- **port open, curl times out** → exporter hung or the host is overloaded (check load and memory).
- **everything works from your shell** → Prometheus side problem: DNS, service discovery or network policy between Prometheus and the host.

## 4. Propose a fix (ask before running)

- Exporter stopped: `sudo systemctl restart node_exporter` (low risk).
- Firewall: re-open TCP 9100 for the Prometheus server only, not for the internet.
- Host down: power-cycle from the provider console (medium risk, ask the owner of the workload first).

## 5. Escalate when

- The host runs a database or other stateful service and does not answer on SSH.
- More than one host went down at the same minute (network or provider incident).

## Report format

```text
Alert: NodeDown on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
