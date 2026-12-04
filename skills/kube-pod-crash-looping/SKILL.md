---
name: kube-pod-crash-looping
description: Triage the Prometheus alert KubePodCrashLooping (container restarting repeatedly). Use when KubePodCrashLooping fires or the user pastes it from Alertmanager, Grafana, Slack or Telegram. Read-only diagnosis first; any change needs explicit human approval.
---

# KubePodCrashLooping

**Meaning:** A container in the pod has been in CrashLoopBackOff for 10+ minutes; it starts, exits, and Kubernetes keeps restarting it with growing delays.

**Severity:** warning. The service may be partly or fully down depending on replicas.

## Rules for the agent

- Run only the read-only commands below until the cause is clear. Never delete, restart, scale or edit anything without the human saying yes to that exact command.
- Run commands on the host/cluster from the alert labels (`instance`, `namespace`, `pod`, `mountpoint`). If you have no access, print the commands for the human instead.
- Do not paste secrets, tokens or full environment dumps into the report.

## 1. Confirm the alert is real

```promql
increase(kube_pod_container_status_restarts_total{namespace="<namespace>", pod="<pod>"}[15m])
kube_pod_container_status_last_terminated_reason{namespace="<namespace>", pod="<pod>"}
```

## 2. Read-only diagnosis

```bash
kubectl -n <namespace> get pod <pod> -o wide
kubectl -n <namespace> describe pod <pod> | sed -n "/State:/,/Events:/p;/Events:/,$p"
kubectl -n <namespace> logs <pod> -c <container> --previous --tail=100
kubectl -n <namespace> get events --sort-by=.lastTimestamp | tail -20
kubectl -n <namespace> rollout history deploy/<deployment>
```

## 3. Read the result

- **Last State reason OOMKilled** → memory limit too low or a leak.
- **exit code 1 and an error in --previous logs** → application error, often bad config or a missing secret/env var.
- **liveness probe failed in events** → probe too strict or the app starts slowly.
- **started right after a new rollout** → the new image or config is broken.

## 4. Propose a fix (ask before running)

- Broken rollout: `kubectl -n <namespace> rollout undo deploy/<deployment>` (medium risk, ask first).
- OOMKilled: raise `resources.limits.memory` in the manifest, via Git, not kubectl edit.
- Probe: increase `initialDelaySeconds`/`failureThreshold` or add a startupProbe.

## 5. Escalate when

- All replicas are crash-looping (full outage).
- The pod belongs to kube-system or a database operator.

## Report format

```text
Alert: KubePodCrashLooping on <instance/object>
Status: real | false positive | resolved on its own
Cause: <one sentence, with the evidence line>
Proposed fix: <exact command(s)>, risk: low|medium|high
Needs human: yes/no, why
```
