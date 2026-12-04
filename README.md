# alert-triage-skills

**Agent Skills that teach Claude Code, Codex or Cursor to triage the 10 most common Prometheus alerts: read-only diagnosis first, every change only after a human says yes.**

Each alert rule in this repo carries an `agent_skill` annotation and a `runbook_url` that points to a `SKILL.md`. When an alert fires, paste it (or the Alertmanager webhook JSON) into your coding agent, and the agent follows a tested checklist instead of improvising `rm -rf` at 3 a.m.

[Русская версия ниже](#по-русски)

## Why

- Generic DevOps skill packs are broad. On-call needs something narrower: *this alert fired, what exactly do I check?*
- Agents are eager. Every skill here separates **read-only diagnosis** (safe to run) from **fixes** (proposed with a risk level, run only after approval). A test in CI fails if a write command sneaks into a diagnosis block.
- Alerts and skills come from one source file (`tools/alerts.yml`), so the rule, the runbook and the skill never drift apart.

## What's inside

| Alert | Severity | Skill |
|---|---|---|
| NodeDown | critical | [node-down](skills/node-down/SKILL.md) |
| NodeDiskSpaceLow | warning | [node-disk-space-low](skills/node-disk-space-low/SKILL.md) |
| NodeDiskSpaceCritical | critical | [node-disk-space-critical](skills/node-disk-space-critical/SKILL.md) |
| NodeMemoryLow | warning | [node-memory-low](skills/node-memory-low/SKILL.md) |
| NodeMemoryCritical | critical | [node-memory-critical](skills/node-memory-critical/SKILL.md) |
| NodeCpuHigh | warning | [node-cpu-high](skills/node-cpu-high/SKILL.md) |
| KubePodCrashLooping | warning | [kube-pod-crash-looping](skills/kube-pod-crash-looping/SKILL.md) |
| KubeApiCertExpiresSoon | warning | [kube-api-cert-expires-soon](skills/kube-api-cert-expires-soon/SKILL.md) |
| BlackboxProbeFailed | critical | [blackbox-probe-failed](skills/blackbox-probe-failed/SKILL.md) |
| BlackboxSslExpiresSoon | warning | [blackbox-ssl-expires-soon](skills/blackbox-ssl-expires-soon/SKILL.md) |

Plus [`alert-triage`](skills/alert-triage/SKILL.md), a router skill that picks the right one (or a generic loop for unknown alerts), and `rules/*.yml`, ready Prometheus rules validated with `promtool`.

Each skill has the same shape: meaning → confirm with PromQL → read-only commands → how to read the result → fixes with risk → when to escalate → a short report format.

## Quick start

```bash
git clone https://github.com/dia-smr/alert-triage-skills
cd alert-triage-skills
./install.sh claude      # ~/.claude/skills  (or: codex | cursor | project)
```

Load the rules into Prometheus (optional, but then `agent_skill` travels with every alert):

```yaml
# prometheus.yml
rule_files:
  - /etc/prometheus/rules/alert-triage/*.yml
```

Turn a live Alertmanager payload into a prompt:

```bash
python3 tools/alert2prompt.py < examples/alertmanager-webhook.json
```

```text
Use the alert-triage skill. Firing alerts, most urgent first:
1. BlackboxProbeFailed [instance=https://example.com, job=blackbox, severity=critical] ...
   skill: blackbox-probe-failed
2. NodeDiskSpaceLow [instance=web-1:9100, mountpoint=/, job=node, severity=warning] ...
   skill: node-disk-space-low
...
```

## Requirements

node-exporter (job name matching `node.*`), kube-state-metrics plus apiserver metrics for the Kubernetes rules, blackbox_exporter (job matching `blackbox.*`). Adjust the job regexes in `tools/exprs.yml` and run `python3 tools/build_rules.py`.

## Contributing

Add an alert to `tools/alerts.yml` (and its expression to `tools/exprs.yml`), run `python3 tools/gen_skills.py && python3 tools/build_rules.py && python -m pytest -q tests`. Issues with alerts you want covered next are welcome: the most requested ones go into the next release.

## Roadmap

- v0.2: Docker/cAdvisor, PostgreSQL and Nginx alerts.
- Alertmanager webhook receiver that posts the triage prompt to Slack/Telegram.

## License

MIT

---

## По-русски

**Набор Agent Skills для Claude Code, Codex и Cursor: агент разбирает 10 самых частых алертов Prometheus. Сначала только диагностика без изменений, любое исправление только после «да» от человека.**

У каждого правила в `rules/` есть аннотация `agent_skill` и `runbook_url` на соответствующий `SKILL.md`. Сработал алерт: вставляете его или JSON из Alertmanager в агента, и он идёт по проверенному чек-листу.

Что в каждом навыке: что значит алерт → проверка PromQL → команды только для чтения → как понять результат → варианты исправления с оценкой риска → когда звать человека → короткий отчёт.

Установка:

```bash
git clone https://github.com/dia-smr/alert-triage-skills
cd alert-triage-skills
./install.sh claude     # или codex | cursor | project
```

Правила для Prometheus лежат в `rules/`, проверены `promtool check rules`. Тесты: `python -m pytest -q tests`.

Нужна помощь с настройкой мониторинга (Prometheus, Alertmanager, Grafana, алерты в Telegram) под ваш проект? Пишите на [Kwork](https://kwork.ru/user/dia_smr).
