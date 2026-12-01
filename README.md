# AI chief of staff tool kit

Working templates for a personal AI chief of staff: a chief of staff that splits the job, five leads that work at once
with one job each, an Auditor that checks the work, and one page where you decide. Nothing is sent without your Yes.

![Animated chart. A new job comes in: Get my week ready. The chief of staff splits it across five leads: Builder builds and tests, Navigator sets priorities, Voice drafts my messages, Scout does the research, Keeper handles money and contracts. They work at once, the Auditor checks the work, I say Yes, and the week is ready.](docs/one-man-team.gif)

[The same picture as a still image](docs/one-man-team.png)

This is the skeleton, with every personal detail taken out. It runs as it is on sample files (no AI, no accounts),
so you can see the whole flow first and then put your own readers and your own agent behind it.

## Start here

If you are new, start with the [getting-started guide](GETTING-STARTED.md). It shows what the demo prints and the page
it builds before you run anything, then takes you from the demo to your own setup in one afternoon.

Or run it now (Python 3.9 or newer, nothing to install), then open `out-demo/2026-01-12/page.html`:

```
python3 scripts/run_morning.py --demo
```

## How it works

Four ideas hold it together:

1. **Scripts set the order.** A script starts each agent in its turn. No agent calls another, so you can always say which step produced what.
2. **Script first, AI for judgment.** Reading mail, comparing dates, writing the list and testing the page are plain code. AI is kept for reading, planning and drafting.
3. **One list, one writer.** Every open item lives in one file. Agents propose changes; one script writes them.
4. **Every correction becomes a rule and a test.** You say it once. It lands in the rules file, each agent gets its slice, and where code can check it, code does.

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
| `agents/` | The prompt templates: the chief of staff, one lead template for all five leads, the Auditor. See the table below. |
| `playbooks/` | How a shared skill is written, a template, and three starters: one voice, one look, one way to prep a call. |
| `examples/` | Sample goals, reads, the chief's split, five lead reports for the week job, a chief proposal with planted mistakes, the Auditor's look, a starting list. |
| `tests/` | 42 tests. Every script rule has at least one. |
| `docs/` | The picture at the top, as a GIF and as a still, and the page the demo builds. |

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
