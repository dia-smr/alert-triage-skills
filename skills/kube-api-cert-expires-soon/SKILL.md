---
name: kube-api-cert-expires-soon
description: Triage the Prometheus alert KubeApiCertExpiresSoon (API server client certificate expires in under 7 days). Use when KubeApiCertExpiresSoon fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# KubeApiCertExpiresSoon

**Meaning:** A client certificate used against kube-apiserver expires in less than 7 days.

**Severity:** warning. Plan the rotation now; when it expires, kubectl and controllers lose access.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
histogram_quantile(0.01, sum by (job, le) (rate(apiserver_client_certificate_expiration_seconds_bucket[5m]))) / 86400   # days left
```

## 2. Read-only diagnosis

```bash
sudo kubeadm certs check-expiration 2>/dev/null    # kubeadm clusters
sudo openssl x509 -noout -enddate -in /etc/kubernetes/pki/apiserver.crt
for f in /etc/kubernetes/*.conf; do echo $f; sudo grep client-certificate-data $f | awk "{print \$2}" | base64 -d | openssl x509 -noout -enddate; done
sudo openssl x509 -noout -enddate -in /var/lib/kubelet/pki/kubelet-client-current.pem
```

## 3. Read the result

- **kubeadm shows certs expiring** → the yearly kubeadm cert rotation did not happen (no upgrade in a year).
- **only kubelet client cert** → kubelet rotation (`rotateCertificates`) is off or broken.
- **a service account outside the cluster** → an external tool uses a long-lived client cert.

## 4. Propose a fix (ask before running)

- kubeadm: `sudo kubeadm certs renew all` on each control-plane node, then restart static pods (medium risk; one node at a time).
- Kubelet: enable `rotateCertificates: true` and approve pending CSRs.
- Managed clusters (EKS/GKE/AKS/Yandex): rotation is done by the provider; check the provider console.

## 5. Escalate when

- Less than 24 hours left.
- The cluster has a single control-plane node.

## Report format

```text
Alert: KubeApiCertExpiresSoon on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
