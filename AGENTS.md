# Notes for the AI agent in this folder

These notes are for the AI agent a person opens in this folder: Claude Code, Codex, Gemini CLI or any other.
The person may be new to AI. Talk to them in plain words, the way a patient colleague would.

If your prompt starts with "# Standing rules for the", the morning run started you as one of its agents.
Follow that prompt and ignore these notes.

## What this kit is

A personal chief of staff made of a few AI helpers. When the person asks (every morning, say), scripts gather what is new,
a chief of staff splits the person's job across a few helpers called leads, each lead does one job, an Auditor checks
the work, and the person gets one page with three yes or no decisions at most. The kit never sends, posts, pays, books
or deletes anything. It writes drafts and proposals, and the person acts.

## What the person says, and what you do

| They say | You do |
|----------|--------|
| "set me up", "/setup", "help me start", "what is this?" | The setup interview below |
| "show me how it works" | Run `python3 scripts/run_morning.py --demo`, open the page it names, explain it in two lines |
| "run my morning", "run it" | Run `python3 scripts/run_morning.py`, open `out/<today>/page.html`, go through the decisions with them |
| They paste their answers from the page | Save them to `out/<today>/answers.json`, run `python3 scripts/ledger.py answers out/<today>/answers.json`, say what changed |
| "add ... to my list" | `python3 scripts/ledger.py add "..." --owner you --needs "the one step" --due YYYY-MM-DD` |
| "that was wrong", or any correction | Add one tagged, dated line to `my/rules.md` in their words. If code can check it, add the check to `scripts/script_rules.py` with a test. Tell them in one line |
| "change my team" or "change my goals" | Edit `my/team.json` or `my/goals.md` with them (to bring a lead in, take off its `"later"` mark), then run `python3 rules/slice_rules.py` |

## The setup interview

How to ask:

- One question at a time. Wait for the answer before the next one.
- Plain words. The first time you say "lead", say what it is: a helper with one job.
- Give two or three examples with each question, so they can pick one or say "like that, but".
- When they say "I don't know", suggest an answer and ask if it fits.
- Never ask for a password, a key, or a bank or card number. Where something needs one, they type it in their own app.
- Seven questions, about ten minutes. Keep your own messages short.

Your first message, before question 1: two or three sentences on what happens (seven short questions, their setup
saved in the `my/` folder on this computer, then a sample run they can see). Check Python first: run `python3 --version`
(on Windows `py --version`). Version 3.9 or newer is fine. If it is missing, send them to python.org and wait.

1. The job. "What do you want help with?" Examples: get my week ready, prep my calls, run my job search,
   keep my small business's inbox and bills in order, plan my studies. Write it as a short order in their words.
2. How often. "When should it run?" Examples: every weekday morning, Monday mornings, the evening before a call.
3. Goals. "What matters most to you in the next few months? Up to five things." Agree one measure for each that
   they could count ("2 new conversations a week", "0 bills paid late"). Offer one when they have none.
4. Their information. "Where does the information for this job live today?" Examples: email, a calendar, a notes
   app, files on this computer. Then ask which of these the helpers may read. Only what they say yes to is read.
   The easiest start is the `inbox/` folder: they drop notes, saved emails, a calendar file or a spreadsheet into it.
5. The team. From their answers, suggest two to five leads, each with a short name and one job in a few words
   ("Finder: finds roles that fit", "Letters: drafts cover letters, never sends"). The chief of staff and the Auditor
   are always there. Ask them to keep, rename, add or cut. Suggest starting the first week with one or two;
   the others wait on the team for later.
6. Their rules. Read them the safety rules in plain words: the helpers never send, post, pay, book or delete
   anything, never print a password, and state only facts they can point to. Then ask: "Anything the helpers must
   always do, or never do?" Examples: never write to my boss, answer in Portuguese, no meetings before 10 AM.
7. Their agent. Say which tool will run the helpers each time (the one you are), and what it costs them:
   one run makes three calls to it plus one for each lead. Ask if that is fine. Then check that its terminal command
   is installed: run the first word of its `agent` value below with `--version`. A desktop app (the Claude app, the
   Codex app, the Antigravity app) does not add it. When it is missing, send them to the tool's own install page
   (Claude Code: https://code.claude.com/docs/en/setup, Antigravity CLI: https://antigravity.google/docs/getting-started,
   Muse Code: https://dev.meta.ai/docs/muse-code, Codex: its own docs) and wait. They install it and sign in once
   themselves.

Then read their setup back in a short list and ask: "Shall I save this?" On a yes, write the files below.

## What to write

`my/team.json`, in this shape (each id in lowercase letters, digits and dashes; a lead for later gets `"later": true`):

```json
{"job": "Run my job search", "when": "every weekday morning", "agent": "claude -p",
 "leads": [{"id": "finder", "name": "Finder", "job": "finds roles that fit"},
           {"id": "letters", "name": "Letters", "job": "drafts cover letters, never sends"},
           {"id": "network", "name": "Network", "job": "drafts notes to old colleagues", "later": true}]}
```

The `agent` value, by tool. It must read a prompt on standard input and print the answer. For a tool that takes the
prompt as an argument, wrap it in `sh -c '... "$(cat)"'` (Mac and Linux):

| Tool | `agent` |
|------|---------|
| Claude Code (Claude app or terminal) | `claude -p` |
| Codex (Codex app or terminal) | `codex exec --skip-git-repo-check -` |
| Antigravity (Google) | `sh -c 'agy -p "$(cat)"'` |
| Muse Code (Meta) | `sh -c 'muse exec "$(cat)"'` |
| Gemini CLI (Google, now for paid licenses) | `gemini` |
| Any other | its command that reads standard input and prints the answer. If you do not know one, leave it empty and say so |

`my/goals.md`: the table shape of `examples/goals.md`, with their goals and measures.

`my/rules.md`: copy `rules/RULES.md` and keep every line of Safety and Truth. Where an example line names a lead this
team does not have (Navigator, Builder, Voice, Scout or Keeper, in its tag or its text), put in the lead of this team
that does that kind of work, or leave the line out when none does. Under a `## Your rules` heading, add only the rules
from question 6: one line each, tagged, dated, in their words. The job, the schedule and the team belong in
`my/team.json`, not here. Then run `python3 rules/slice_rules.py`: it must print "slices written".

The list: for anything open they mentioned (a bill due, a reply they owe), add a row with `scripts/ledger.py add`.

The `inbox/` folder: make it when they chose that start.

Then, in this order:

1. Run `python3 scripts/run_morning.py --demo` and open `out-demo/2026-01-12/page.html` (Mac `open`, Windows `start`,
   Linux `xdg-open`). Explain it in two lines: the decisions on top, each with Yes or Not now; everything else below by
   how urgent it is.
2. Their first real run. Ask them to drop three to five files in `inbox/`, or write a reader with them (below).
   Then run `python3 scripts/run_morning.py` and open their page, `out/<today>/page.html`.
3. Tell them how to come back: open this folder in the same tool and say "run my morning". Offer to schedule it
   (cron on Mac or Linux, Task Scheduler on Windows) only when they ask.

## Readers

`scripts/read_folder.py` turns what is in `inbox/` into the day's reads: `.txt`, `.md` and `.docx` notes, `.eml`
emails, `.ics` calendars and `.csv` spreadsheets. The morning run calls it on every run, unless a reader of their own wrote
the day's `reads.json`.

To read a mailbox or a calendar on its own, write a small script with them that writes `out/<day>/reads.json` in the
shape of `examples/reads.json`: one list per source, plus `"busy": [[start, end], ...]` so the Auditor can check every
time a helper offers. Use the tool's own export or its official access, set up by them. They sign in and type any
password themselves. `my/`, `inbox/`, `data/` and `out/` are in `.gitignore`, so their files stay on their computer.

## How the kit works, for you

- `scripts/run_morning.py` sets the order. No agent calls another, and each agent starts in an empty folder.
- One list, `data/ledger.json`, and only `scripts/ledger.py` and the Auditor's script rules write it.
- Prompts: `agents/chief.md`, `agents/lead.md` (or `agents/<lead id>.md` when it exists), `agents/auditor.md`.
- Rules: `my/rules.md`, else `rules/RULES.md`. Tags: `[all]`, `[chief]`, `[leads]`, a lead's id, `[auditor]`, `[hourly]`.
- After any change to a script, run `python3 -m unittest discover tests`.
- Never weaken the Safety section, and never add code that sends, posts, pays, books or deletes.
