# Getting started

You do not need to know AI or code for this. You open this folder in an AI agent you already have (Claude Code,
Codex, Gemini CLI or another) and say "set me up". It asks you seven short questions, one at a time, writes your setup
and shows you a sample run. It takes about twenty minutes, and it never sends anything for you.

Never used GitHub? [Set it up](#set-it-up-about-20-minutes) starts from the download, with a picture of each step.

## What you will see

The sample run does the job from the picture, "Get my week ready", with five leads (helpers with one job each),
on made-up files: four emails, four meetings, two bills, two drafts and an open list of seven items. Your own job
and team come from your answers: "prep my calls" with two leads, "keep my studio's invoices in order" with three,
or anything else. Your terminal shows each step of the run:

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

- An AI agent that works in a folder on your computer: Claude Code (Anthropic), Codex (OpenAI), Antigravity
  (Google), Muse Code (Meta), or any other. Each has its own plans, and Antigravity has a free tier.
- No GitHub account.
- Python 3.9 or newer. Your agent checks it for you and tells you what to do if it is missing.

The kit is tested on a Mac. On Windows, your agent types `py` where this guide says `python3`.

## Set it up (about 20 minutes)

![Start in 5 steps: 1 download the kit with the green Code button and Download ZIP, 2 unzip it, 3 open the folder in your AI agent (Claude Code, Codex, Antigravity, Muse Code or another), 4 type set me up and answer seven questions, 5 see your first page](docs/start-in-5-steps.png)

### 1. Get the kit

At the top of the [kit's page](https://github.com/alcircandido/ai-chief-of-staff-toolkit), click the green
**Code** button, then **Download ZIP**, without signing in.

Unzip it: on a Mac, double-click the file in your Downloads folder; on Windows, right-click it and choose
**Extract All**. You get a folder called `ai-chief-of-staff-toolkit-main`. Move it to Documents.

If you use git: `git clone https://github.com/alcircandido/ai-chief-of-staff-toolkit.git`

### 2. Open the folder in your agent

| Your agent | How to open the kit folder in it |
|------------|----------------------------------|
| Claude Code (Anthropic) | In the [Claude desktop app](https://claude.com/download), click **Code**, choose **Local** under the message box, then **Open folder…** |
| Codex (OpenAI) | In the Codex app, open a folder and pick the kit folder |
| Antigravity (Google) | In the [Antigravity app](https://antigravity.google), click **New Project** (the folder with a plus), **Add Folder**, then **Create** |
| Muse Code (Meta) | In a terminal, install it from [its page](https://dev.meta.ai/docs/muse-code), open the kit folder and type `muse` |
| Any other | Open the kit folder in it |

Then type `set me up` and press Enter. If the questions do not start, type `Read AGENTS.md and set me up`.
In Claude Code and Gemini CLI, `/setup` works too.

In a terminal (on a Mac: type `cd ` with a space after it, drag the folder onto the window and press Return), start
your agent with `claude`, `codex`, `agy`, `muse` or `gemini` and say the same.

When your agent asks before it runs a command or saves a file, say yes: the setup writes only inside this folder.

### 3. Answer the questions

What you want help with, how often, up to five goals, where your information lives, your team, your rules,
and the agent that runs it. Answer in your own words. "I don't know" is a fine answer: it suggests one and asks
if it fits. It reads your setup back to you before it saves anything.

Your setup goes in the `my/` folder: your job and team, your goals, and your rules on top of the safety rules.

### 4. See the sample, then your first run

It runs the sample and opens the page. Then you drop three to five files in the `inbox/` folder, and it runs
your first morning with the one or two leads you start with.

Your own runs call your agent's terminal command, which a desktop app does not add. The setup checks for it
and, when it is missing, shows you its install page. You install it and sign in once.

## Each time after that

Drop what is new in `inbox/` and take out what is done. Then open the folder in the same agent and say "run my morning".

| File | What it is | How to get it |
|------|------------|---------------|
| `.eml` | an email | In Gmail, open it, then the three dots, Download message. In Apple Mail, drag it into the folder. |
| `.ics` | your calendar | In Google Calendar, Settings, Import & export, Export. It saves a zip: unzip it and drop the `.ics` in. |
| `.csv` | a spreadsheet, like your invoices | In Google Sheets, File, Download, `.csv`. In Excel, Save As, CSV. |
| `.txt`, `.md`, `.docx` | notes, lists, Word documents | Save or drop them in as they are. |

On your page, tap Yes or Not now on each decision, copy the answers box at the bottom and paste it to your agent.
It updates your list: a Yes is approved, and a Not now comes back in a week.

When it gets something wrong, tell your agent in plain words. It becomes a rule, and the helpers follow it from
the next run. To add a lead you kept for later, or change your goals, say so.

To have it read your mail or calendar directly, ask your agent to write a reader with you. You sign in yourself.

## What it never does

Every agent gets the safety rules on every run: never send, post, pay, book or delete. The helpers write drafts and
proposals, and you press Send. The kit has no code that sends anything over the network.

## Cost and your data

The sample run costs nothing. A real run makes three calls to your agent, plus one for each lead: five calls with two
leads. On a subscription they count toward its limits; on pay as you go they are billed.

Your setup (`my/`), your files (`inbox/`), your list (`data/`) and each day's run (`out/`) stay on your computer and out
of git. What leaves your computer is the prompt your agent sends to its AI provider on each call.

## For people who write code

- `python3 scripts/run_morning.py --demo` runs the sample with no agent and no account.
- The agent command is `"agent"` in `my/team.json`, or `AGENT_CMD` when it is set: any command that reads a prompt on
  standard input and prints JSON. Claude Code is `claude -p`, Codex is `codex exec --skip-git-repo-check -`, and Gemini
  CLI is `gemini`. `python3 tests/fake_agent.py` is a free stand-in that answers from the sample files.
- Each agent starts in an empty folder, so it sees only its prompt and not `AGENTS.md`.
- `python3 -m unittest discover tests` runs all 47 tests in under a second.
