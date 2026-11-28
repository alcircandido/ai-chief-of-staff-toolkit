# AI chief of staff tool kit

Working templates for a personal AI chief of staff: a chief of staff that splits the job, five leads that work at once
with one job each, an Auditor that checks the work, and one page where you decide. Nothing is sent without your Yes.

![Animated chart. A new job comes in: Get my week ready. The chief of staff splits it across five leads: Builder builds and tests, Navigator sets priorities, Voice drafts my messages, Scout does the research, Keeper handles money and contracts. They work at once, the Auditor checks the work, I say Yes, and the week is ready.](docs/one-man-team.gif)

[The same picture as a still image](docs/one-man-team.png)

This is the skeleton, with every personal detail taken out. It runs as it is on sample files (no AI, no accounts),
so you can see the whole flow first and then put your own readers and your own agent behind it.

## The picture

```mermaid
flowchart TB
  learns["<b>What it learns</b><br/>each correction you make becomes<br/>a rule and a test, for every agent"]
  reads["<b>Scripts read first, no AI</b><br/>mail, calendars, bills, drafts"]
  job(["<b>A job comes in</b><br/>Get my week ready"])
  chief["<b>Chief of staff</b><br/>splits the job: one task for each lead.<br/>The five leads work at once."]
  subgraph L[" "]
    keeper["<b>Keeper</b><br/>money and contracts"]
    scout["<b>Scout</b><br/>does the research"]
    voice["<b>Voice</b><br/>drafts my messages,<br/>never sends"]
    navigator["<b>Navigator</b><br/>sets priorities"]
    builder["<b>Builder</b><br/>builds and tests"]
  end
  playbooks["<b>Shared playbooks</b><br/>one voice, one look,<br/>one way to prep, one way to check"]
  plan["<b>Chief of staff, second pass</b><br/>reads the 5 reports against your goals,<br/>makes the plan, picks the top 3"]
  auditor["<b>Auditor</b><br/>checks the work: 9 script rules, no AI,<br/>then a short AI look at the 3 decisions and the drafts"]
  ledger[("<b>One list</b><br/>every open item,<br/>one script writes it")]
  you(["<b>You decide</b><br/>one page: Yes or Not now"])
  hourly["<b>Every hour, a script</b><br/>carries out what you said Yes to,<br/>turns each invite into a hold"]

  job --> chief
  reads --> chief
  learns -. "better plans" .-> chief
  chief --> builder & navigator & voice & scout & keeper --> plan
  playbooks -.- L
  plan --> auditor --> you
  auditor -- "the one writer" --> ledger
  you -- "your Yes" --> hourly
```

The demo runs the job in the picture:

1. A job comes in: "Get my week ready".
2. The chief of staff splits it: one task for each lead.
3. The five leads work at once. Navigator sets the priorities, Scout researches each meeting, Voice sets up the calls,
   Builder builds the prep pages, Keeper checks the bills due.
4. The chief of staff reads the five reports against your goals, makes the plan and picks the top 3.
5. The Auditor checks the work.
6. You say Yes or Not now, and the week is ready.

Four ideas hold it together:

1. **Scripts set the order.** A script starts each agent in its turn. No agent calls another, so you can always say which step produced what.
2. **Script first, AI for judgment.** Reading mail, comparing dates, writing the list and testing the page are plain code. AI is kept for reading, planning and drafting.
3. **One list, one writer.** Every open item lives in one file. Agents propose changes; one script writes them.
4. **Every correction becomes a rule and a test.** You say it once. It lands in the rules file, each agent gets its slice, and where code can check it, code does.

## Start in an afternoon

You need Python 3.9 or newer. Nothing to install.

1. **See it run (5 minutes).**
   ```
   python3 scripts/run_morning.py --demo
   python3 -m unittest discover tests
   ```
   The demo runs the job "Get my week ready" on the files in `examples/` and writes `out-demo/2026-01-12/page.html`. Open it.
   Read what the Auditor's script rules caught in the sample: an answered item asked again, a wrong weekday, a second row
   for the same matter, a call time that was not free.
2. **Write your goals (20 minutes).** Edit `examples/goals.md` into your own: five goals at most, one measure each.
3. **Start your list (20 minutes).** `python3 scripts/ledger.py add "..." --owner you --needs "the one step" --due 2026-01-16`. Then `python3 scripts/ledger.py brief`.
4. **Write your rules (30 minutes).** Edit `rules/RULES.md`. Keep the Safety section. Run `python3 rules/slice_rules.py` to see each agent's slice.
5. **Start with one lead (45 minutes).** `agents/lead.md` works as it is for all five: the run gives each lead its name,
   its one job and its task. Copy it to `agents/voice.md` only when Voice needs more: its sources, two examples you approved,
   the playbook it reads. Start with Voice alone: add `--leads voice` to the run.
6. **Plug in your reader and your agent (45 minutes).** Have your own script write `out/DAY/reads.json` (mail, calendar, whatever you follow).
   Set `AGENT_CMD` to any agent command that reads a prompt on standard input and prints JSON, then run
   `python3 scripts/run_morning.py --job "Get my week ready" --leads voice`.
7. **Schedule it.** One run each morning. Later, a second one each hour that only does two things: carry out what you approved, and turn invites into holds.

Give it a week of mornings before you add the other four leads. Each time it gets something wrong, do not fix the output:
add the rule, and if code can check it, add the check and its test.

## What is in the box

| File | What it is |
|------|------------|
| `scripts/run_morning.py` | The order of the run: read, slice the rules, the chief splits the job, the leads at once, the chief's plan, the Auditor, the page, the self-check. Has a `--demo`. |
| `scripts/ledger.py` | The one list: add, brief, done, sleep, check, verify, and your answers written by script. |
| `scripts/script_rules.py` | The Auditor's first part: 9 rules in plain code that run before anything reaches you. |
| `scripts/build_page.py` | The page pattern: three decisions at most, then three tiers (blocks a goal, has a date, can wait). |
| `scripts/selfcheck.py` | The self-check pattern: the run looks for its own faults. Each one ends as a fix, a row or one plain line. |
| `rules/RULES.md` | The rules-file skeleton: one file, each line tagged with the agents it applies to. |
| `rules/slice_rules.py` | Hands each agent only its slice. An untagged rule goes to every agent until someone sorts it. |
| `agents/chief.md` | The chief of staff template: split the job across the leads, then the plan, the top 3 and proposed changes to the list. |
| `agents/lead.md` | One lead template for all five: what it is given, its one job, the JSON it returns, its limits. |
| `agents/auditor.md` | The Auditor's short AI look: it holds a decision that is not right, and never rewrites. |
| `playbooks/` | How a shared skill is written, a template, and three starters: one voice, one look, one way to prep a call. |
| `examples/` | Sample goals, reads, the chief's split, five lead reports for the week job, a chief proposal with planted mistakes, the Auditor's look, a starting list. |
| `tests/` | 42 tests. Every script rule has at least one. |
| `docs/` | The picture at the top, as a GIF and as a still. |

## The seven agents and where each starts

| # | Agent | Its one job | Start from |
|---|-------|-------------|------------|
| 1 | Chief of staff | Splits the job: one task for each lead. After the leads report: the plan, the top 3, proposed changes to the list. | `agents/chief.md` |
| 2 | Navigator | Sets priorities: ranks the open list and the new asks against your goals. | `agents/lead.md` |
| 3 | Builder | Builds and tests: prep pages, slide lists, anything made. Each one tested before it is handed over. | `agents/lead.md` |
| 4 | Voice | Drafts my messages: replies, follow-ups, call times. Writes drafts and never sends. | `agents/lead.md`, `playbooks/voice.md` |
| 5 | Scout | Does the research: who you meet, why, and what is still open. Every fact with its source. | `agents/lead.md`, `playbooks/call-prep.md` |
| 6 | Keeper | Money and contracts: bills due, invoices, renewals. Drafts only, never pays. | `agents/lead.md` |
| 7 | Auditor | Checks the work: 9 script rules on every run, then a short AI look at the 3 decisions and the drafts. | `agents/auditor.md`, `scripts/script_rules.py` |

Then you decide: Yes or Not now, on one page.

The hourly part is not an agent. A script carries out the rows you said Yes to, only the step each row names,
and turns each invite into a private hold. Its rules are tagged `hourly` in the rules file.

## Habits that keep it honest

- **The page test.** After the page is built, a script counts: every item that needs you must be on it.
- **Not now is an answer.** The row sleeps until its day and comes back by itself. It is not asked every morning.
- **Ask three times, then rest.** An ask with no answer after 3 mornings rests until Friday.
- **Friday is different.** The daily page shows the top 3. Friday shows everything, and at most 3 new ideas.
- **Re-check the list.** `python3 scripts/ledger.py verify` names the rows nobody has re-read against the live source.

## What is not here

Your readers (mail, calendar, any site you follow), your agent command and the hourly script. The first two are one step
each in `run_morning.py`. All three depend on the tools and accounts you use.

## License

MIT. See `LICENSE`.
