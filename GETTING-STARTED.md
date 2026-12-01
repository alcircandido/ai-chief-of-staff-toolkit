# Getting started

You can watch the whole kit work in 5 minutes, on a made-up week, before you set anything up.
The demo needs no AI account and sends nothing, and your files stay on your computer.
If you like what you see, one afternoon makes it yours.

## What you will see

The demo runs the job from the picture, "Get my week ready", on sample files: four emails, four meetings,
two bills, two drafts and an open list of seven items. Your terminal shows each step of the run:

```
1. scripts read first, no AI: 12 items from 4 sources
2. rules sliced: 25 rules, each agent gets only its own
3. the chief of staff splits the job "Get my week ready": one task each for Navigator, Builder, Voice, Scout, Keeper
4. 5 leads work at once: Navigator 0 for you, Builder 0 for you, Voice 2 for you, Scout 0 for you, Keeper 1 for you
5. the chief of staff makes the plan: 6 decisions, 3 changes to the list
6. the Auditor, part 1, the script rules: 8 finding(s), 3 decision(s) pass
   rule 6: 1 weekday(s) did not match the date and were recomputed
   rule 3: 'Pay the insurance bill' is already on the list as insurance-bill: no second row
   rule 8: close 'old-row-99': the list holds no such row, dropped
   rule 4: call-time: 1 offered time(s) are not free on your calendar
   rule 1: invoice-january was answered on 2026-01-11: not asked again
   rule 2: gym-plan was asked on 3 mornings with no answer: it rests until Friday 2026-01-16
   rule 8: decision on 'tax-folder': the list holds no such row, dropped
   rule 7: 1 heads-up line(s) were said on an earlier day: dropped
7. the Auditor, part 2, a short AI look: 3 decision(s) read, 0 held
8. the page: out-demo/2026-01-12/page.html
9. page test: every item that needs you is on the page; self-check: 0 fault(s), 0 fixed by script, 0 filed as a row
```

The sample plan from the chief of staff has eight planted mistakes, and the Auditor's script rules catch all of them
with plain code before anything reaches you. Then the run builds the one page where you decide:

![The page the demo builds: three decisions with Yes and Not now buttons, then the items with a date, a heads-up, the plan for the week and the answers box](docs/demo-page.png)

## What you need

Python 3.9 or newer. To check, type `python3 --version` in a terminal; if it is missing, get it at python.org.
The kit is tested on a Mac, and the commands here are written for a Mac or Linux terminal.
On Windows, type `py` where this guide says `python3`.

The demo needs nothing else: no install, no account, no key. To run it for real later, you also need an AI agent
you can start from the terminal (step 4 of the afternoon).

## See it run (5 minutes)

### 1. Get the kit

On this page, press the green Code button, then Download ZIP, and unzip it.
Or, with git: `git clone https://github.com/alcircandido/ai-chief-of-staff-toolkit.git`

### 2. Open a terminal in that folder

On a Mac, open Terminal, type `cd ` with a space after it, drag the folder onto the window and press Return.

### 3. Run the demo

```
python3 scripts/run_morning.py --demo
```

### 4. Open the page it built

On a Mac, type `open out-demo/2026-01-12/page.html`. Tap a few Yes and Not now buttons and watch the answers box
at the bottom fill in.

### 5. Run the tests if you like

`python3 -m unittest discover tests` runs all 42 in under a second.

The demo starts from the same sample files every time, so run it as often as you want.

## Make it yours (one afternoon)

The first three steps use no AI at all, so you shape the system before your first agent call.

### 1. Write your goals (20 minutes)

Edit `examples/goals.md` into your own, with five goals at most and one measure each.
The run reads this file every morning and ranks everything by it.

### 2. Start your list (20 minutes)

Add what is open for you right now, one line each, then read the list back:

```
python3 scripts/ledger.py add "Send the January invoice" --owner you --needs "Press Send on the draft" --due 2026-01-16 --goal money
python3 scripts/ledger.py brief
```

The list lives in `data/ledger.json`, and only this script writes to it.

### 3. Write your rules (30 minutes)

Edit `rules/RULES.md` and keep its Safety section as it is. Tag each line with the agents it is for,
then run `python3 rules/slice_rules.py` to see what each agent gets.

### 4. Try your agent on the sample week (30 minutes)

`AGENT_CMD` is any command that reads a prompt on standard input and prints JSON.
With Claude Code installed, for example, it is `claude -p`. Copy the sample mail and calendar into today's folder
and start with one lead, Voice:

```
mkdir -p out/$(date +%F)
cp examples/reads.json out/$(date +%F)/reads.json
AGENT_CMD="claude -p" python3 scripts/run_morning.py --job "Get my week ready" --leads voice
```

With one lead, a run makes 4 agent calls: the chief splits the job, Voice works, the chief plans and the Auditor looks.
With all five leads it makes 8. To test the wiring for free, set `AGENT_CMD="python3 tests/fake_agent.py"`,
a stand-in that answers from the sample files.

### 5. Write your reader (45 minutes)

A reader is a small script that runs before the morning run and writes `out/DAY/reads.json` from your own mail,
calendar, bills or anything else you follow. Keep the shape of `examples/reads.json`, one list per source.
Add a `busy` list of your busy times, in the shape of `examples/busy.json`, so the Auditor can check every time
an agent offers. Your agent can write the reader with you.

### 6. Schedule it

One run each morning: the reader first, then `run_morning.py`.

When Voice needs more than the shared template, copy `agents/lead.md` to `agents/voice.md` and add its sources,
two drafts you approved and the playbook it reads (`playbooks/voice.md`). The run uses the copy when it finds one.

## Your first week

Keep to one lead for a week of mornings. After that, drop `--leads voice` and all five work at once.

Each morning, open `out/DAY/page.html` and tap your answers. Copy the answers box into a file, for example
`answers.json`, and run `python3 scripts/ledger.py answers answers.json`. A Yes marks the row approved,
and a Not now puts it to sleep for a week.

When it gets something wrong, leave the output alone and add a line to `rules/RULES.md`. If code can check it,
add the check to `scripts/script_rules.py` with a test. Once a week, `python3 scripts/ledger.py verify` names
the rows nobody has re-read against the real source.

## What it never does

Every agent gets the Safety rules on every run: never send, post, pay, book or delete. Voice and Keeper write drafts,
and you press Send. The kit has no code that sends anything over the network. Carrying out what you approved is
an hourly script you write yourself, and it does only the step each row names.

## Cost, data and code

The demo costs nothing. A real run costs whatever your agent charges for 4 calls with one lead, or 8 with all five.
Any agent works if you can start it from a terminal and it reads a prompt on standard input and prints JSON.

The list stays in `data/` and each day's run in `out/`, both on your computer and both left out of git
by `.gitignore`. What leaves your computer is the prompt your agent command sends to its AI provider.

The demo needs no code from you. To plug in your own mail and calendar you write one small script, the reader
in step 5, and your agent can write it with you from `examples/reads.json`.
