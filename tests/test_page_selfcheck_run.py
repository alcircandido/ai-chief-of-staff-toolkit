import json, os, shlex, shutil, sys, tempfile, unittest, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "rules"))
import build_page, ledger as L, read_folder, run_morning, script_rules as S, selfcheck as C, setup_files as F, slice_rules as R

DAY = "2026-01-12"  # a Monday


def rows():
    out = []
    L.add(out, "Idea <b>one</b>", needs="Decide", day=DAY)
    L.add(out, "Later date", needs="Do it", due="2026-02-01", day=DAY)
    L.add(out, "Sooner date", needs="Do it", due="2026-01-14", day=DAY)
    L.add(out, "Blocks the talk", needs="Say yes or no", goal="speaking", blocks=True, day=DAY)
    L.add(out, "Second blocker", needs="Say yes or no", goal="money", blocks=True, day=DAY)
    L.add(out, "Agent work", owner="agent", day=DAY)
    return out


class PageTest(unittest.TestCase):
    def test_three_decisions_at_most_top_tier_first(self):
        r = rows()
        asks = [{"id": x["id"], "question": x["title"] + "?"} for x in reversed(L.open_rows(r, DAY, "you"))]
        page = build_page.build(r, {"decisions": asks}, DAY)
        cards = page.split('<div class="card" data-id="')[1:]
        self.assertEqual([c.split('"')[0] for c in cards], ["blocks-the-talk", "second-blocker", "sooner-date"])
        self.assertEqual(S.page_test(page, r, DAY), [])  # the two that did not make the top 3 are still on the page

    def test_can_wait_is_folded_on_weekdays_and_open_on_friday(self):
        r = rows()
        monday, friday = build_page.build(r, {}, DAY), build_page.build(r, {}, "2026-01-16")
        self.assertIn("<details><summary>3. Can wait: 1 item(s), listed in full on Friday</summary>", monday)
        self.assertIn("<h2>3. Can wait</h2>", friday)
        self.assertNotIn("<details>", friday)
        self.assertLess(monday.index("1. Blocks a goal"), monday.index("2. Has a date"))
        self.assertLess(monday.index("Sooner date"), monday.index("Later date"))

    def test_text_is_escaped_and_agent_rows_stay_off(self):
        page = build_page.build(rows(), {"headline": "A <script> day"}, DAY)
        self.assertIn("Idea &lt;b&gt;one&lt;/b&gt;", page)
        self.assertIn("A &lt;script&gt; day", page)
        self.assertNotIn("Agent work", page)

    def test_ideas_only_on_friday(self):
        ask = {"ideas": ["one", "two", "three", "four"]}
        self.assertNotIn("New ideas", build_page.build(rows(), ask, DAY))
        friday = build_page.build(rows(), ask, "2026-01-16")
        self.assertIn("<li>three</li>", friday)
        self.assertNotIn("<li>four</li>", friday)


class SelfCheckTest(unittest.TestCase):
    def folder(self, d, r, page=True):
        f = Path(d) / DAY
        (f / "reports").mkdir(parents=True)
        for name in ("reads.json", "split.json", "chief.json", "auditor.json"):
            (f / name).write_text("{}")
        (f / "checked.json").write_text(json.dumps({"proposal": {"decisions": []}}))
        (f / "reports/voice.json").write_text(json.dumps({"read": {"mail": 3}}))
        if page:
            (f / "page.html").write_text(build_page.build(r, {}, DAY))
        return f

    def test_a_clean_run_has_no_faults(self):
        with tempfile.TemporaryDirectory() as d:
            r = rows()
            s = C.run_checks(C.Run(self.folder(d, r), DAY, r, ("voice",)))
            self.assertEqual((s["faults"], s["lines"]), (0, []))

    def test_a_missing_page_is_fixed_by_script(self):
        with tempfile.TemporaryDirectory() as d:
            r = rows()
            f = self.folder(d, r, page=False)
            s = C.run_checks(C.Run(f, DAY, r, ("voice",)))
            self.assertEqual((s["faults"], s["fixed"], s["filed"]), (1, 1, 0))
            self.assertEqual(S.page_test((f / "page.html").read_text(), r, DAY), [])

    def test_a_page_that_lost_an_item_is_rebuilt(self):
        with tempfile.TemporaryDirectory() as d:
            r = rows()
            f = self.folder(d, r)
            (f / "page.html").write_text((f / "page.html").read_text().replace('data-id="sooner-date"', ""))
            s = C.run_checks(C.Run(f, DAY, r, ("voice",)))
            self.assertEqual((s["faults"], s["fixed"]), (1, 1))

    def test_a_fault_no_script_can_fix_becomes_one_row_once(self):
        with tempfile.TemporaryDirectory() as d:
            r = rows()
            f = self.folder(d, r)
            (f / "reports/voice.json").write_text(json.dumps({"read": {"mail": 0}}))
            (f / "run.log").write_text("step 3\nTraceback (most recent call last):\n")
            saved = []
            first = C.run_checks(C.Run(f, DAY, r, ("voice",)), save=saved.append)
            again = C.run_checks(C.Run(f, DAY, r, ("voice",)), save=saved.append)
            self.assertEqual((first["faults"], first["filed"], again["filed"]), (2, 2, 0))
            self.assertEqual(len(saved), 1)
            filed = [x for x in r if x["id"].startswith("fault-")]
            self.assertEqual(len(filed), 2)
            self.assertTrue(all(x["owner"] == "agent" for x in filed))
            self.assertEqual(S.page_test(build_page.build(r, {}, DAY), r, DAY), [])

    def test_when_the_list_cannot_be_written_you_get_one_plain_line(self):
        with tempfile.TemporaryDirectory() as d:
            r = rows()
            f = self.folder(d, r)
            (f / "chief.json").write_text("{ not json")

            def broken(_):
                raise OSError("disk full")

            s = C.run_checks(C.Run(f, DAY, r, ("voice",)), save=broken)
            self.assertEqual((s["filed"], len(s["lines"])), (0, 1))

    def test_a_problem_on_the_list_is_said_not_filed(self):
        with tempfile.TemporaryDirectory() as d:
            r = rows()
            L.add(r, "Past its date", needs="Pay it", due="2026-01-02", day="2026-01-01")
            s = C.run_checks(C.Run(self.folder(d, r), DAY, r, ("voice",)))
            self.assertEqual((s["filed"], s["lines"]), (0, ["List row past-its-date: past due since 2026-01-02."]))


F.MY = ROOT / "tests/no-setup-here"  # the tests never read your own setup in my/, so they pass before and after it
EXAMPLE = F.team(demo=True)
LEADS = tuple(x["id"] for x in EXAMPLE["leads"])


class RulesFileTest(unittest.TestCase):
    TEXT = "# title\n- [chief] before any section: ignored\n## Safety\n- [all] Never send.\n- [voice] Drafts only.\n" \
           "- [chief, auditor] Short lines.\n- [leads] One task each.\n## Newer\n- Not tagged yet.\n"

    def test_each_agent_gets_only_its_slice(self):
        chief, voice = R.slice_for(self.TEXT, "chief", LEADS), R.slice_for(self.TEXT, "voice", LEADS)
        self.assertIn("- Never send.", chief)
        self.assertIn("- Short lines.", chief)
        self.assertNotIn("Drafts only", chief)
        self.assertIn("- Drafts only.", voice)
        self.assertNotIn("Short lines", voice)
        self.assertNotIn("before any section", chief)
        self.assertIn("- One task each.", voice)  # [leads] reaches every lead
        self.assertNotIn("One task each", chief)  # and no one else

    def test_an_untagged_rule_reaches_every_agent(self):
        for agent in ("chief", "auditor", "hourly") + LEADS:
            self.assertIn("- Not tagged yet. (not sorted yet: applies to every agent)", R.slice_for(self.TEXT, agent, LEADS))

    def test_a_misspelled_tag_is_caught(self):
        known = F.tags(EXAMPLE)
        self.assertEqual(R.unknown_tags("## A\n- [cheif, voice] x\n", known), ["cheif"])
        self.assertEqual(R.unknown_tags("## A\n- [desk, hourly, leads] x\n", known), ["desk"])

    def test_the_rules_file_in_this_kit_is_sound(self):
        text = (ROOT / "rules/RULES.md").read_text()
        self.assertEqual(R.unknown_tags(text, F.tags(EXAMPLE)), [])
        for agent in ("chief", "auditor", "hourly") + LEADS:
            self.assertGreaterEqual(R.slice_for(text, agent, LEADS).count("\n- "), 5)
        safety = R.slice_for(text, "bills", ("bills",))  # a lead the example team does not have still gets Safety
        self.assertIn("Never send, post, pay, book or delete anything.", safety)


class DemoRunTest(unittest.TestCase):
    def test_the_demo_run_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            lines = []
            res = run_morning.run(DAY, d, demo=True, ledger_path=Path(d) / "ledger.json", log=lines.append)
            page = res["page"].read_text()
            self.assertEqual(sorted({f["rule"] for f in res["findings"]}), [1, 2, 3, 4, 6, 7, 8])
            self.assertEqual(page.count('<div class="card"'), 3)
            self.assertIn("Say yes to the panel on Thu Jan 22?", page)
            self.assertIn("The job: Get my week ready.", page)
            self.assertIn("Builder marks the outline final", page)
            self.assertIn("Times offered: Thu Jan 15 at 12:30</p>", page)  # the time that was not free is gone
            self.assertEqual(sorted(p.name for p in (res["folder"] / "reports").iterdir()),
                             ["builder.json", "keeper.json", "navigator.json", "scout.json", "voice.json"])
            self.assertEqual(res["held"], [])
            self.assertEqual(res["missing"], [])
            self.assertEqual((res["selfcheck"]["faults"], res["selfcheck"]["lines"]), (0, []))
            self.assertEqual(len(lines), 9 + len(res["findings"]))
            again = run_morning.run(DAY, d, demo=True, ledger_path=Path(d) / "ledger.json", log=lines.append)
            self.assertEqual(again["page"].read_text(), page)  # the same input gives the same page


class TeamTest(unittest.TestCase):
    def test_only_the_leads_with_a_task_are_started(self):
        split = {"tasks": {"voice": "Set up the calls", "scout": " ", "keeper": "Check the bills", "ghost": "x"}}
        self.assertEqual(run_morning.active_leads(split, LEADS), ["voice", "keeper"])
        self.assertEqual(run_morning.active_leads(split, ("keeper",)), ["keeper"])
        self.assertEqual(run_morning.active_leads({}, LEADS), [])

    def test_the_team_file_is_read_safely(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "team.json"
            p.write_text(json.dumps({"job": "Run my job search", "leads": [
                {"name": "Job Finder", "job": "finds roles that fit"}, {"id": "chief", "name": "Chief"},
                {"name": "job finder", "job": "twice"}, {"name": "Letters", "job": "drafts cover letters"},
                {"name": "Network", "job": "drafts notes to old colleagues", "later": True}]}))
            t = F.team(path=p)
            self.assertEqual([(x["id"], x["name"]) for x in t["leads"]], [("job-finder", "Job Finder"), ("letters", "Letters")])
            self.assertEqual([x["id"] for x in t["later"]], ["network"])  # on the team, not run yet
            self.assertEqual(t["job"], "Run my job search")
            self.assertIn("letters", F.tags(t))
            self.assertIn("network", F.tags(t))  # a rule may already name a lead for later
        self.assertEqual([x["name"] for x in EXAMPLE["leads"]], ["Navigator", "Builder", "Voice", "Scout", "Keeper"])

    def test_the_auditor_holds_and_a_script_applies_it(self):
        p = {"decisions": [{"id": "a"}, {"id": "b"}]}
        held = run_morning.apply_auditor(p, {"hold": [{"id": "b", "why": "the date does not match the report"}, {"why": "no id"}]})
        self.assertEqual((held, p["decisions"]), ([("b", "the date does not match the report")], [{"id": "a"}]))

    def test_a_run_with_an_agent_command(self):
        """Without --demo: the chief splits, only the chosen leads run, the Auditor holds one decision, and its row stays on the page."""
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / DAY).mkdir()
            reads = json.loads((ROOT / "examples/reads.json").read_text())
            reads["busy"] = json.loads((ROOT / "examples/busy.json").read_text())
            (Path(d) / DAY / "reads.json").write_text(json.dumps(reads))
            (Path(d) / "2026-01-09/reports").mkdir(parents=True)
            (Path(d) / "2026-01-09/reports/voice.json").write_text(json.dumps({"lead": "voice", "new": []}))
            shutil.copy(ROOT / "examples/ledger.json", Path(d) / "ledger.json")
            os.environ["AGENT_CMD"] = f"{shlex.quote(sys.executable)} {shlex.quote(str(ROOT / 'tests/fake_agent.py'))}"
            try:
                res = run_morning.run(DAY, d, ledger_path=Path(d) / "ledger.json", log=lambda _: None,
                                      job="Get my week ready", leads=["voice", "keeper"])
            finally:
                del os.environ["AGENT_CMD"]
            reports = {p.stem: json.loads(p.read_text()) for p in (res["folder"] / "reports").iterdir()}
            self.assertEqual(sorted(reports), ["keeper", "voice"])
            self.assertTrue(all(r["prompt_ok"] and r["job_ok"] and r["cwd_clean"] for r in reports.values()))
            self.assertEqual((reports["voice"]["saw_yesterday"], reports["keeper"]["saw_yesterday"]), (True, False))
            self.assertEqual([i for i, _ in res["held"]], ["call-time"])
            page = res["page"].read_text()
            self.assertNotIn('<div class="card" data-id="call-time"', page)
            self.assertIn('data-id="call-time"', page)
            self.assertEqual((page.count('<div class="card"'), res["missing"]), (3, []))
            self.assertEqual((res["selfcheck"]["faults"], res["selfcheck"]["lines"]), (0, []))

    def test_a_missing_agent_command_is_one_plain_line(self):
        """A desktop app does not add its terminal command: the run says so instead of a traceback."""
        with self.assertRaises(SystemExit) as e:
            run_morning.agent_command({"agent": "no-such-agent-command-xyz -p"})
        self.assertIn("'no-such-agent-command-xyz' is not installed", str(e.exception))
        self.assertEqual(run_morning.agent_command({"agent": "sh -c 'cat'"}), "sh -c 'cat'")

    @unittest.skipIf(os.name == "nt", "the sh adapter is for Mac and Linux")
    def test_a_tool_that_takes_the_prompt_as_an_argument(self):
        """Antigravity (agy -p) and Muse Code (muse exec) take the prompt as an argument: the sh adapter hands it over."""
        cmd = "sh -c 'P=\"$(cat)\"; printf \"{\\\"chars\\\": %s}\" \"${#P}\"'"
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "lead.md"
            p.write_text("note\n---\nSay hello.")
            out = run_morning.ask_agent("voice", p, "rules", {"a": 1}, cmd)
        self.assertGreater(out["chars"], len("rules Say hello."))

    def test_your_own_team_of_two_from_the_inbox_folder(self):
        """A team the setup wrote, with names the kit never saw, reading only the files dropped in a folder."""
        team = {"job": "Run my job search", "when": "every morning", "agent": "", "leads": [
            {"id": "finder", "name": "Finder", "job": "finds roles that fit"},
            {"id": "letters", "name": "Letters", "job": "drafts cover letters, never sends"}]}
        with tempfile.TemporaryDirectory() as d:
            inbox = Path(d) / "inbox"
            inbox.mkdir()
            (inbox / "roles.md").write_text("Two roles to look at: a sales lead role and a partner role.")
            shutil.copy(ROOT / "examples/ledger.json", Path(d) / "ledger.json")
            team["agent"] = f"{shlex.quote(sys.executable)} {shlex.quote(str(ROOT / 'tests/fake_agent.py'))}"
            old = read_folder.INBOX
            read_folder.INBOX = inbox
            lines = []
            try:
                res = run_morning.run(DAY, Path(d) / "out", ledger_path=Path(d) / "ledger.json", log=lines.append, team=team)
            finally:
                read_folder.INBOX = old
            reads = json.loads((res["folder"] / "reads.json").read_text())
            self.assertEqual(len(reads["notes"]), 1)
            (inbox / "noon.txt").write_text("A file dropped later the same day.")
            read_folder.INBOX = inbox
            try:  # a second run the same day reads the folder again
                run_morning.run(DAY, Path(d) / "out", ledger_path=Path(d) / "ledger.json", log=lines.append, team=team)
            finally:
                read_folder.INBOX = old
            self.assertEqual(len(json.loads((res["folder"] / "reads.json").read_text())["notes"]), 2)
            self.assertEqual(sorted(p.stem for p in (res["folder"] / "reports").iterdir()), ["finder", "letters"])
            self.assertIn('one task each for Finder, Letters', lines[2])
            self.assertIn("unknown tag(s)", lines[1])  # the example rules name leads this team does not have: said, not hidden
            self.assertEqual(res["missing"], [])


class ReadFolderTest(unittest.TestCase):
    def test_notes_mail_and_calendar_become_reads(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "list.txt").write_text("Call the plumber.\nPay the phone bill by Jan 25.")
            (Path(d) / "a.eml").write_text("From: A Client <a@example.com>\nSubject: Can we meet next week?\n"
                                           "Date: Sat, 10 Jan 2026 09:00:00 -0500\nMessage-ID: <m1@example.com>\n\nAny day works.\n")
            (Path(d) / "cal.ics").write_text("BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART:20260113T140000\nDTEND:20260113T150000\n"
                                            "SUMMARY:Planning\\, team\nEND:VEVENT\nBEGIN:VEVENT\nDTSTART;VALUE=DATE:20260301\n"
                                            "SUMMARY:Too far ahead\nEND:VEVENT\nEND:VCALENDAR\n")
            (Path(d) / "invoices.csv").write_text("\ufeffClient,Amount,Due\nA Client,1200,2026-01-20\n,,\n")
            with zipfile.ZipFile(Path(d) / "plan.docx", "w") as z:
                z.writestr("word/document.xml", '<w:document><w:body><w:p><w:r><w:t>Week 3 plan</w:t></w:r></w:p></w:body></w:document>')
            (Path(d) / ".DS_Store").write_text("x")
            r = read_folder.read(d, DAY)
            self.assertEqual(sorted(n["text"] for n in r["notes"]), ["Call the plumber. Pay the phone bill by Jan 25.", "Week 3 plan"])
            self.assertEqual(r["tables"], [{"file": "invoices.csv", "rows": [{"Client": "A Client", "Amount": "1200", "Due": "2026-01-20"}]}])
            self.assertEqual((r["mail"][0]["subject"], r["mail"][0]["date"]), ("Can we meet next week?", "2026-01-10"))
            self.assertEqual(r["calendar"], [{"start": "2026-01-13T14:00", "end": "2026-01-13T15:00", "title": "Planning, team"}])
            self.assertEqual(r["busy"], [["2026-01-13T14:00", "2026-01-13T15:00"]])

    def test_an_empty_folder_reads_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(read_folder.read(d, DAY), {})


if __name__ == "__main__":
    unittest.main()
