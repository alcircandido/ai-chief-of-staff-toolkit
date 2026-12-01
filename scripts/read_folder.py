#!/usr/bin/env python3
"""The no-code reader: drop files in the inbox/ folder, and this script turns them into the day's reads.json.
No AI here, and nothing leaves your computer.

  .txt or .md   notes      a note, a to-do list, a pasted email or message
  .docx         notes      a Word document (in Google Docs: File, Download, .docx)
  .eml          mail       an email saved as a file (drag it out of your mail app, or use "Download message")
  .ics          calendar   your calendar saved or exported as .ics; its times also become your busy times
  .csv          tables     a spreadsheet saved as .csv (in Google Sheets: File, Download, .csv), for example your invoices

  python3 scripts/read_folder.py                    reads inbox/ and writes out/TODAY/reads.json
  python3 scripts/read_folder.py --day 2026-01-12   another day

The morning run calls it on each run, unless a reader of your own wrote the day's reads.json. Repeating calendar events
are read once, at their first date. Tests: python3 -m unittest discover tests
"""
import argparse, csv, datetime, email, json, re, sys, zipfile
from email import policy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / "inbox"
MARK = ".from-inbox"  # beside a reads.json this script wrote, so the next run reads the folder again
TEXT_MAX, DAYS_AHEAD, ROWS_MAX = 3000, 14, 300


def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text or "")).strip()[:TEXT_MAX]


def note(p):
    day = datetime.date.fromtimestamp(p.stat().st_mtime).isoformat()
    if p.suffix.lower() == ".docx":  # a Word file is a zip; its words are in word/document.xml
        with zipfile.ZipFile(p) as z:
            text = re.sub(r"</w:p>", "\n", z.read("word/document.xml").decode("utf-8", "replace"))
    else:
        text = p.read_text(errors="replace")
    return {"file": p.name, "date": day, "text": plain(text)}


def mail(p):
    m = email.message_from_bytes(p.read_bytes(), policy=policy.default)
    body = m.get_body(preferencelist=("plain", "html"))
    try:
        when = email.utils.parsedate_to_datetime(m["date"]).date().isoformat() if m["date"] else ""
    except (TypeError, ValueError):
        when = ""
    return {"thread": str(m["message-id"] or p.name), "from": str(m["from"] or ""), "date": when,
            "subject": str(m["subject"] or ""), "text": plain(body.get_content() if body else "")}


def table(p):
    with open(p, newline="", encoding="utf-8-sig", errors="replace") as f:
        rows = [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    return {"file": p.name, "rows": [r for r in rows if any(r.values())][:ROWS_MAX]}


def ics_time(value):
    """20260113T140000Z, 20260113T140000 or 20260113, as local ISO text."""
    value = value.strip()
    if "T" not in value:
        return datetime.datetime.strptime(value[:8], "%Y%m%d").isoformat(timespec="minutes")
    t = datetime.datetime.strptime(value[:15], "%Y%m%dT%H%M%S")
    if value.endswith("Z"):
        t = t.replace(tzinfo=datetime.timezone.utc).astimezone().replace(tzinfo=None)
    return t.isoformat(timespec="minutes")


def calendar(p, day):
    text = re.sub(r"\r?\n[ \t]", "", p.read_text(errors="replace"))  # unfold long lines
    first, last = datetime.date.fromisoformat(day), datetime.date.fromisoformat(day) + datetime.timedelta(days=DAYS_AHEAD)
    out = []
    for block in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", text, flags=re.S):
        f = {}
        for line in block.splitlines():
            key, _, val = line.partition(":")
            f.setdefault(key.split(";")[0].upper(), val)
        if "DTSTART" not in f:
            continue
        start = ics_time(f["DTSTART"])
        end = ics_time(f["DTEND"]) if "DTEND" in f else start
        if first <= datetime.date.fromisoformat(start[:10]) <= last:
            out.append({"start": start, "end": end, "title": f.get("SUMMARY", "").replace("\\,", ",").strip()})
    return out


def read(folder, day):
    """Everything in the folder, by kind. Sources with nothing in them are left out."""
    reads = {"notes": [], "mail": [], "calendar": [], "tables": []}
    for p in sorted(Path(folder).iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
        kind = p.suffix.lower()
        if p.name.startswith(".") or not p.is_file():
            continue
        if kind in (".txt", ".md", ".docx"):
            reads["notes"].append(note(p))
        elif kind == ".eml":
            reads["mail"].append(mail(p))
        elif kind == ".ics":
            reads["calendar"] += calendar(p, day)
        elif kind == ".csv":
            reads["tables"].append(table(p))
    reads["calendar"].sort(key=lambda e: e["start"])
    if reads["calendar"]:
        reads["busy"] = [[e["start"], e["end"]] for e in reads["calendar"] if "T00:00" not in e["start"]]
    return {k: v for k, v in reads.items() if v}


def write(folder, target, day):
    reads = read(folder, day)
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    Path(target).write_text(json.dumps(reads, indent=1, ensure_ascii=False))
    (Path(target).parent / MARK).touch()
    return reads


def main(argv=None):
    ap = argparse.ArgumentParser(description="Turn the files in inbox/ into the day's reads.json.")
    ap.add_argument("--day", default=datetime.date.today().isoformat())
    ap.add_argument("--inbox", default=str(INBOX)); ap.add_argument("--out", default=str(ROOT / "out"))
    args = ap.parse_args(argv)
    if not Path(args.inbox).is_dir():
        print(f"No folder {args.inbox}. Make it and drop your notes, saved emails or calendar file in it.")
        return 1
    reads = write(args.inbox, Path(args.out) / args.day / "reads.json", args.day)
    print("read: " + (", ".join(f"{len(v)} {k}" for k, v in reads.items()) or "nothing yet, the folder is empty"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
