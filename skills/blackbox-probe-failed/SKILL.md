---
name: blackbox-probe-failed
description: Triage the Prometheus alert BlackboxProbeFailed (external HTTP/TCP probe failing). Use when BlackboxProbeFailed fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# BlackboxProbeFailed

**Meaning:** The blackbox_exporter probe against the target has failed for 3+ minutes (`probe_success == 0`).

**Severity:** critical. Users probably cannot reach the site or endpoint.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
probe_success{instance="<target>"}
probe_http_status_code{instance="<target>"}
probe_dns_lookup_time_seconds{instance="<target>"}
```

## 2. Read-only diagnosis

```bash
dig +short <hostname>
curl -sS -o /dev/null -w "%{http_code} %{time_total}s\n" --max-time 10 https://<hostname>/
curl -vI --max-time 10 https://<hostname>/ 2>&1 | grep -E "SSL|HTTP/|expire"
# from the blackbox_exporter host, to rule out its own network:
curl -s "http://<blackbox-host>:9115/probe?target=<url>&module=http_2xx&debug=true" | tail -30
```

## 3. Read the result

- **DNS returns nothing or a wrong IP** → DNS record or registrar problem.
- **HTTP 5xx** → the application or reverse proxy is failing; check its logs.
- **TLS error** → certificate expired or wrong chain.
- **works from your shell, fails from blackbox host** → network or firewall between the probe and the site.

## 4. Propose a fix (ask before running)

- 5xx after a deploy: roll back (ask first).
- Proxy down: `sudo systemctl status nginx` / logs, restart only after confirming config test `nginx -t` passes.
- TLS: see blackbox-ssl-expires-soon skill.

## 5. Escalate when

- Customer-facing site down for more than 5 minutes.
- DNS problem (changes propagate slowly, needs the domain owner).

## Report format

```text
Alert: BlackboxProbeFailed on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
