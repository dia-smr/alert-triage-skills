"""Consistency checks: every rule points to an existing skill, every skill has valid frontmatter,
generated files are up to date, and skills contain no write commands outside the 'Propose a fix' section."""
import json, pathlib, re, subprocess, sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
WRITE = re.compile(r"\b(rm -rf|kubectl (delete|scale|edit|apply)|systemctl (restart|stop)|docker (rm|image prune|system prune)|kill -9|truncate)\b")

def frontmatter(p):
    text = p.read_text()
    assert text.startswith("---\n"), p
    fm = yaml.safe_load(text.split("---\n")[1])
    return fm, text

def test_skill_frontmatter():
    dirs = [d for d in SKILLS.iterdir() if d.is_dir()]
    assert len(dirs) >= 11
    for d in dirs:
        fm, _ = frontmatter(d / "SKILL.md")
        assert fm["name"] == d.name
        assert 40 < len(fm["description"]) <= 1024
        assert re.fullmatch(r"[a-z0-9-]+", fm["name"])

def test_rules_link_to_skills():
    n = 0
    for f in (ROOT / "rules").glob("*.yml"):
        for g in yaml.safe_load(f.read_text())["groups"]:
            for r in g["rules"]:
                ann = r["annotations"]
                assert (SKILLS / ann["agent_skill"] / "SKILL.md").exists(), r["alert"]
                assert ann["runbook_url"].endswith(f"/skills/{ann['agent_skill']}/SKILL.md")
                assert r["labels"]["severity"] in ("warning", "critical")
                n += 1
    assert n == 10

def test_router_lists_every_alert():
    _, router = frontmatter(SKILLS / "alert-triage" / "SKILL.md")
    for a in yaml.safe_load((ROOT / "tools/alerts.yml").read_text())["alerts"]:
        assert f"| {a['alert']} | {a['skill']} |" in router

def test_diagnosis_is_read_only():
    for p in SKILLS.glob("*/SKILL.md"):
        text = p.read_text()
        diag = text.split("## 2. Read-only diagnosis")[-1].split("## 3.")[0] if "## 2." in text else ""
        assert not WRITE.search(diag), f"write command in diagnosis of {p.parent.name}"

def test_generated_files_up_to_date(tmp_path):
    before = {p: p.read_text() for p in list(SKILLS.glob("*/SKILL.md")) + list((ROOT / "rules").glob("*.yml"))}
    subprocess.run([sys.executable, str(ROOT / "tools/gen_skills.py")], check=True, capture_output=True)
    subprocess.run([sys.executable, str(ROOT / "tools/build_rules.py")], check=True, capture_output=True)
    for p, t in before.items():
        assert p.read_text() == t, f"{p} is stale: run tools/gen_skills.py and tools/build_rules.py"

def test_alert2prompt_example():
    out = subprocess.run([sys.executable, str(ROOT / "tools/alert2prompt.py")],
                         stdin=open(ROOT / "examples/alertmanager-webhook.json"),
                         capture_output=True, text=True, check=True).stdout
    assert out.index("BlackboxProbeFailed") < out.index("NodeDiskSpaceLow")
    assert "skill: kube-pod-crash-looping" in out
