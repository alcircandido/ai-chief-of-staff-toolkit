#!/usr/bin/env python3
"""A stand-in agent for the tests: reads a prompt on standard input and prints JSON, like a real AGENT_CMD would.

It answers from the sample files, so a test can run the whole team without AI. It also reports what it saw in the prompt,
so the test can check that each agent got the right prompt and input.
"""
import json, sys
from pathlib import Path

EX = Path(__file__).resolve().parent.parent / "examples"
prompt = sys.stdin.read()
payload = json.loads(prompt.split("## Your input\n\n```json\n", 1)[1].rsplit("\n```", 1)[0])

if payload.get("step") == "split":
    tasks = json.loads((EX / "split.json").read_text())["tasks"]
    out = {"job": payload["job"], "tasks": {k: tasks.get(k) or f"For '{payload['job']}': {job}." for k, job in payload["leads"].items()}}
elif payload.get("step") == "plan":
    out = json.loads((EX / "chief.json").read_text())
elif "You are the **Auditor**" in prompt:
    out = {"looked_at": len(payload["decisions"]), "hold": [{"id": "call-time", "why": "the new contact asked for times next week"}]}
else:
    name = payload["lead"]
    sample = EX / f"reports/{name}.json"
    out = json.loads(sample.read_text()) if sample.exists() else \
        {"lead": name, "task": payload["task"], "read": {"notes": 1}, "new": [], "needs_you": [], "done": [], "could_not_read": []}
    out["prompt_ok"] = "You are **" in prompt and "{lead}" not in prompt and "One template" not in prompt
    out["job_ok"] = payload["one_job"] in prompt
    out["saw_yesterday"] = bool(payload.get("yesterday"))
    out["cwd_clean"] = not Path("AGENTS.md").exists()
print(json.dumps(out))
