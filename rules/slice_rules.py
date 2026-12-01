#!/usr/bin/env python3
"""One rules file, each agent handed only its slice. No AI here.

The rules file holds every rule (my/rules.md once the setup wrote it, else rules/RULES.md). A rule line starts with
the agents it applies to in square brackets:
  - [chief, voice] Offer a time only after a script cleared it.
  - [leads] Do only the task the chief of staff gave you.   ([leads] reaches every lead on your team)
  - [all] Never send anything.
  - A line with no tag goes to every agent until someone sorts it.

  python3 rules/slice_rules.py            writes rules/slices/<name>.md for every agent and for the hourly run
  python3 rules/slice_rules.py chief      prints the chief's slice

The hourly run is a script, not an agent; its rules are tagged `hourly` and it gets a slice the same way.
Tests: python3 -m unittest discover tests
"""
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import setup_files  # noqa: E402

RULE = re.compile(r"^- (?:\[([^\]]*)\]\s*)?(.+)$")


def parse(text):
    """Every rule under the first '## ' heading as (section, tags, rule). Tags None means the line has no tag yet."""
    out, section = [], None
    for raw in text.splitlines():
        if raw.startswith("## "):
            section = raw[3:].strip()
            continue
        m = RULE.match(raw.strip())
        if section is None or not m:
            continue
        tags = None if m.group(1) is None else {t.strip().lower() for t in m.group(1).split(",") if t.strip()}
        out.append((section, tags, m.group(2).strip()))
    return out


def unknown_tags(text, known):
    """Tags that name no agent: a misspelled tag would silently hide a rule from the agent it was meant for."""
    return sorted({t for _, tags, _ in parse(text) for t in (tags or ()) if t not in known})


def applies(tags, agent, leads):
    return tags is None or "all" in tags or agent in tags or ("leads" in tags and agent in leads)


def slice_for(text, agent, leads=()):
    """The rules for one agent: its own, the ones for all (and for all leads, when it is one), and every untagged line."""
    lines, last = [f"# Standing rules for the {agent} agent", "",
                   "These are orders, not suggestions. When two seem to clash, the more careful one wins.", ""], None
    for section, tags, rule in parse(text):
        if not applies(tags, agent, leads):
            continue
        if section != last:
            lines += ["", f"## {section}", ""] if last else [f"## {section}", ""]
            last = section
        lines.append(f"- {rule}" + ("" if tags is not None else " (not sorted yet: applies to every agent)"))
    return "\n".join(lines) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    team = setup_files.team()
    leads, known = setup_files.lead_ids(team), setup_files.tags(team)
    text = setup_files.rules_file().read_text()
    bad = unknown_tags(text, known)
    if bad:
        print("unknown tag(s) in the rules file: " + ", ".join(bad) + ". Fix the tag, or add that lead to your team.")
        return 1
    names = [x for x in known if x not in ("all", "leads")]
    if argv:
        if argv[0] not in names:
            print(f"no agent '{argv[0]}'. Names: {', '.join(names)}")
            return 1
        print(slice_for(text, argv[0], leads), end="")
        return 0
    out = HERE / "slices"
    out.mkdir(exist_ok=True)
    counts = []
    for a in names:
        s = slice_for(text, a, leads)
        (out / f"{a}.md").write_text(s)
        counts.append(f"{a} {sum(1 for x in s.splitlines() if x.startswith('- '))}")
    print("slices written: " + ", ".join(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
