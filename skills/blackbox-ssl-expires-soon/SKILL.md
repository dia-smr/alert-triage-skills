---
name: blackbox-ssl-expires-soon
description: Triage the Prometheus alert BlackboxSslExpiresSoon (TLS certificate expires in under 14 days). Use when BlackboxSslExpiresSoon fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# BlackboxSslExpiresSoon

**Meaning:** The TLS certificate served by the target expires in less than 14 days.

**Severity:** warning. No outage yet; automatic renewal is probably broken.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
(probe_ssl_earliest_cert_expiry{instance="<target>"} - time()) / 86400   # days left
```

## 2. Read-only diagnosis

```bash
echo | openssl s_client -servername <hostname> -connect <hostname>:443 2>/dev/null | openssl x509 -noout -issuer -enddate
sudo certbot certificates 2>/dev/null
systemctl list-timers | grep -i certbot
sudo tail -50 /var/log/letsencrypt/letsencrypt.log 2>/dev/null
kubectl get certificate -A 2>/dev/null; kubectl describe certificate -n <namespace> <name> 2>/dev/null | tail -20
```

## 3. Read the result

- **certbot log shows challenge failed** → port 80 closed, DNS moved, or a redirect breaks HTTP-01.
- **no certbot timer** → renewal was never automated.
- **cert-manager Certificate not Ready** → issuer misconfigured or rate-limited by Let's Encrypt.
- **renewed file exists but site serves old cert** → web server was not reloaded after renewal.

## 4. Propose a fix (ask before running)

- Test renewal safely: `sudo certbot renew --dry-run`.
- Old cert still served: `sudo nginx -t && sudo systemctl reload nginx` (low risk).
- Add a deploy hook so the web server reloads after every renewal.

## 5. Escalate when

- Less than 3 days left.
- Paid/EV certificate that needs a purchase or the company's CA.

## Report format

```text
Alert: BlackboxSslExpiresSoon on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
