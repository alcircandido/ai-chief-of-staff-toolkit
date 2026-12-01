#!/usr/bin/env python3
"""Where your setup lives. No AI here.

The setup interview (AGENTS.md) writes your own files into my/. Until it has, and always for the demo,
the run uses the example files: the team from the picture and its week job.

  my/team.json    the job, how often, your agent command, and your leads (each with a name and one job;
                  a lead marked "later": true is on the team but does not run until you take that mark off)
  my/goals.md     five goals at most, one measure each
  my/rules.md     your rules file; the kit's rules/RULES.md until you have one

my/ is in .gitignore: your setup stays on your computer.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MY, EX = ROOT / "my", ROOT / "examples"
FIXED = ("chief", "auditor")            # always on the team
GROUPS = ("all", "leads", "hourly")     # tags that are not one agent


def pick(name, demo=False, example=None):
    """my/NAME when you have one, else the example file."""
    if not demo and (MY / name).exists():
        return MY / name
    return example or EX / name


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")


def team(demo=False, path=None):
    """The job and the leads. Each lead has an id (used for files and rule tags), a name and one job.
    "leads" are the ones that run; "later" are on the team but wait until the person brings them in."""
    raw = json.loads(Path(path or pick("team.json", demo)).read_text())
    out, seen = {"leads": [], "later": []}, set(FIXED + GROUPS)
    for x in raw.get("leads", []):
        lid = slug(x.get("id") or x.get("name"))
        if lid and lid not in seen:
            seen.add(lid)
            out["later" if x.get("later") else "leads"].append(
                {"id": lid, "name": (x.get("name") or lid).strip(), "job": (x.get("job") or "").strip()})
    return {"job": raw.get("job") or "Get my day ready", "when": raw.get("when", ""), "agent": raw.get("agent", ""), **out}


def tags(t):
    """Every name a rule may be tagged with for this team, the leads for later included."""
    return FIXED + lead_ids(t) + GROUPS


def lead_ids(t):
    return tuple(x["id"] for x in t["leads"] + t.get("later", []))


def rules_file(demo=False):
    return pick("rules.md", demo, ROOT / "rules/RULES.md")


def goals_file(demo=False):
    return pick("goals.md", demo)
