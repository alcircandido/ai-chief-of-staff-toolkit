#!/usr/bin/env python3
"""The morning run: scripts set the order. Each agent is started here, in its turn, and no agent calls another.

  1. scripts read first, no AI               your readers write out/DAY/reads.json (mail, calendars, bills, drafts)
  2. the rules file is sliced                each agent gets only its rules
  3. the chief of staff splits the job       one agent call: one task for each lead
  4. the five leads work at once             one agent call per lead, all started at the same time
  5. the chief of staff makes the plan       one agent call: the plan, the top 3, proposed changes to the list
  6. the Auditor, part 1: the script rules   plain code: rules 1 to 8, and the one writer of the list
  7. the Auditor, part 2: a short AI look    one agent call: it holds a decision that is not right
  8. the page is built                       three tiers, three decisions at most
  9. the page test and self-check            rule 9, then the run looks for its own faults

  python3 scripts/run_morning.py --demo                 the job "Get my week ready" on the sample files in examples/, with no AI and no accounts
  AGENT_CMD="your-agent-cli --print" python3 scripts/run_morning.py --job "Get my week ready"
  AGENT_CMD="your-agent-cli --print" python3 scripts/run_morning.py --leads voice      start with one lead

AGENT_CMD is any command that reads a prompt on standard input and prints the agent's answer (JSON) on standard output.
Without --demo, step 1 is yours: put your readers before this script and have them write out/DAY/reads.json.
"""
import argparse, datetime, json, os, shlex, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "rules"))
import build_page, ledger as L, script_rules, selfcheck, slice_rules  # noqa: E402

ONE_JOB = {"navigator": "sets priorities", "builder": "builds and tests", "voice": "drafts my messages",
           "scout": "does the research", "keeper": "money and contracts"}
LEADS = tuple(slice_rules.LEADS)
DEMO_DAY = "2026-01-12"
DAY_JOB = "Get my day ready"


def ask_agent(name, prompt_file, rules_text, payload, timeout=900, fill=None):
    """Start one agent: its rules, its prompt, its input. Returns the JSON it printed.

    Only the part of the prompt file below its first '---' line is sent; the part above is the note for you."""
    cmd = os.environ.get("AGENT_CMD")
    if not cmd:
        raise SystemExit("AGENT_CMD is not set. Use --demo to run on the sample files, or set AGENT_CMD to your agent command.")
    body = Path(prompt_file).read_text().split("\n---\n", 1)[-1]
    for key, value in (fill or {}).items():
        body = body.replace("{" + key + "}", value)
    prompt = f"{rules_text}\n\n{body}\n\n## Your input\n\n```json\n{json.dumps(payload, indent=1)}\n```\n"
    r = subprocess.run(shlex.split(cmd), input=prompt, capture_output=True, text=True, timeout=timeout)
    text = r.stdout
    if r.returncode != 0 or "{" not in text:
        raise RuntimeError(f"the {name} agent returned no JSON (exit {r.returncode})")
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def active_leads(split, chosen=LEADS):
    """The leads that got a task for this job, in the team's order. A lead the chief left out is not started."""
    tasks = split.get("tasks") or {}
    return [x for x in chosen if str(tasks.get(x) or "").strip()]


def last_report(out_root, day, lead):
    """The lead's own report from the last run before today, so it can tell what is new. Empty on the first run."""
    days = sorted(p.name for p in Path(out_root).iterdir() if p.is_dir() and p.name < day and (p / f"reports/{lead}.json").exists())
    return json.loads((Path(out_root) / days[-1] / f"reports/{lead}.json").read_text()) if days else {}


def apply_auditor(proposal, look):
    """The Auditor's AI look holds or passes; a script applies it. Returns the held decisions as (id, why).

    A held decision leaves the Decide part of the page. Its row stays on the list and on the page, in its tier."""
    held = [(h.get("id"), h.get("why", "")) for h in look.get("hold", []) if h.get("id")]
    ids = {i for i, _ in held}
    proposal["decisions"] = [d for d in proposal.get("decisions", []) if d.get("id") not in ids]
    return held


def run(day, out_root, demo=False, ledger_path=None, log=print, job="", leads=LEADS):
    folder = Path(out_root) / day
    (folder / "reports").mkdir(parents=True, exist_ok=True)
    ex = ROOT / "examples"
    if demo:  # the demo starts from the sample list, so it gives the same page every time
        shutil.copy(ex / "ledger.json", ledger_path)
        shutil.copy(ex / "state.json", Path(out_root) / "state.json")
        shutil.copy(ex / "reads.json", folder / "reads.json")
    rows = L.load(ledger_path)
    state_file = Path(out_root) / "state.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    reads = json.loads((folder / "reads.json").read_text())
    log(f"1. scripts read first, no AI: {sum(len(v) for v in reads.values())} items from {len(reads)} sources")

    rules = (ROOT / "rules/RULES.md").read_text()
    log(f"2. rules sliced: {len(slice_rules.parse(rules))} rules, each agent gets only its own")

    goals = (ROOT / "examples/goals.md").read_text()
    if demo:
        split = json.loads((ex / "split.json").read_text())
    else:
        split = ask_agent("chief", ROOT / "agents/chief.md", slice_rules.slice_for(rules, "chief"),
                          {"step": "split", "job": job or DAY_JOB, "leads": {x: ONE_JOB[x] for x in leads}, "goals": goals,
                           "open_rows": L.open_rows(rows, day), "reads": {k: len(v) for k, v in reads.items()}})
    job = split.get("job") or job or DAY_JOB
    (folder / "split.json").write_text(json.dumps(split, indent=1))
    team = active_leads(split, leads)
    log(f'3. the chief of staff splits the job "{job}": one task each for ' + (", ".join(x.capitalize() for x in team) or "no lead"))

    def one(lead):
        if demo:
            return json.loads((ex / f"reports/{lead}.json").read_text())
        own = ROOT / f"agents/{lead}.md"
        return ask_agent(lead, own if own.exists() else ROOT / "agents/lead.md", slice_rules.slice_for(rules, lead),
                         {"lead": lead, "one_job": ONE_JOB[lead], "task": split["tasks"][lead], "reads": reads,
                          "yesterday": last_report(out_root, day, lead), "open_rows": L.open_rows(rows, day)},
                         fill={"lead": lead.capitalize(), "one_job": ONE_JOB[lead]})

    with ThreadPoolExecutor(max_workers=max(1, len(team))) as pool:  # the leads work at once; none waits on another
        reports = dict(zip(team, pool.map(one, team)))
    for lead in team:
        (folder / f"reports/{lead}.json").write_text(json.dumps(reports[lead], indent=1))
    log(f"4. {len(team)} lead{'s work' if len(team) != 1 else ' works'} at once: " +", ".join(f"{x.capitalize()} {len(reports[x].get('needs_you', []))} for you" for x in team))

    if demo:
        proposal = json.loads((ex / "chief.json").read_text())
    else:
        proposal = ask_agent("chief", ROOT / "agents/chief.md", slice_rules.slice_for(rules, "chief"),
                             {"step": "plan", "job": job, "goals": goals, "reports": reports, "open_rows": L.open_rows(rows, day)})
    proposal.setdefault("job", job)
    (folder / "chief.json").write_text(json.dumps(proposal, indent=1))
    log(f"5. the chief of staff makes the plan: {len(proposal.get('decisions', []))} decisions, {len(proposal.get('ledger_ops', []))} changes to the list")

    busy = json.loads((ex / "busy.json").read_text()) if demo else reads.get("busy", [])
    checked, found, state = script_rules.judge(proposal, rows, day, state, busy)
    if checked is None:
        for f in found:
            log(f"   rule {f['rule']}: {f['text']}")
        log("6. the Auditor's script rules set this proposal aside: the earlier page stays")
        return {"folder": folder, "findings": found, "page": None}
    L.save(rows, ledger_path, event={"day": day, "cmd": "run_morning"})
    state_file.write_text(json.dumps(state, indent=1))
    log(f"6. the Auditor, part 1, the script rules: {len(found)} finding(s), {len(checked['decisions'])} decision(s) pass")
    for f in found:
        log(f"   rule {f['rule']}: {f['text']}")

    if demo:
        look = json.loads((ex / "auditor.json").read_text())
    else:
        look = ask_agent("auditor", ROOT / "agents/auditor.md", slice_rules.slice_for(rules, "auditor"),
                         {"decisions": checked["decisions"], "reports": reports, "findings": found, "drafts": reads.get("drafts", [])})
    (folder / "auditor.json").write_text(json.dumps(look, indent=1))
    held = apply_auditor(checked, look)
    log(f"7. the Auditor, part 2, a short AI look: {len(checked['decisions']) + len(held)} decision(s) read, {len(held)} held")
    for rid, why in held:
        log(f"   held {rid}: {why}")
    (folder / "checked.json").write_text(json.dumps({"proposal": checked, "findings": found,
                                                     "held": [{"id": i, "why": w} for i, w in held]}, indent=1))

    page = build_page.build(rows, checked, day)
    (folder / "page.html").write_text(page)
    log(f"8. the page: {Path(out_root).name}/{day}/page.html")

    missing = script_rules.page_test(page, rows, day)
    s = selfcheck.run_checks(selfcheck.Run(folder, day, rows, tuple(team)), save=lambda r: L.save(r, ledger_path, event={"day": day, "cmd": "selfcheck"}))
    log(f"9. page test: {'every item that needs you is on the page' if not missing else 'MISSING ' + ', '.join(missing)}; "
        f"self-check: {s['faults']} fault(s), {s['fixed']} fixed by script, {s['filed']} filed as a row")
    for x in s["lines"]:
        log("   FOR YOU: " + x)
    return {"folder": folder, "findings": found, "held": held, "page": folder / "page.html", "missing": missing, "selfcheck": s}


def main(argv=None):
    ap = argparse.ArgumentParser(description="The morning run.")
    ap.add_argument("--demo", action="store_true", help="run the job 'Get my week ready' on the sample files, with no AI and no accounts")
    ap.add_argument("--job", default="", help=f"what you ask for, in your words (default: '{DAY_JOB}')")
    ap.add_argument("--leads", default=",".join(LEADS), help="the leads to start, for example 'voice' to start with one")
    ap.add_argument("--day", default=""); ap.add_argument("--out", default="")
    args = ap.parse_args(argv)
    leads = tuple(x for x in LEADS if x in {y.strip().lower() for y in args.leads.split(",")})
    if not leads:
        ap.error(f"--leads names no lead. Leads: {', '.join(LEADS)}")
    day = args.day or (DEMO_DAY if args.demo else datetime.date.today().isoformat())
    out = Path(args.out or ROOT / ("out-demo" if args.demo else "out"))
    out.mkdir(parents=True, exist_ok=True)
    run(day, out, args.demo, out / "ledger.json" if args.demo else None, job=args.job, leads=leads)
    return 0


if __name__ == "__main__":
    sys.exit(main())
