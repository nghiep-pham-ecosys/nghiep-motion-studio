#!/usr/bin/env python3
"""Run two versions of the lane-brief-guard hook on seven made-up briefs, in a throwaway repo (offline).

Usage: python3 try_hook.py FIRST_HOOKS_DIR MERGED_HOOKS_DIR
FIRST:  .claude/hooks of nghiep-pham-ecosys/ecosys at 539ef4b (first commit of pull request 157)
MERGED: .claude/hooks of the same repo at 86d2451 (the merge commit)
The hook only reads the brief. No agent is started, and no test command is run.
"""
import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

CHECKED = "Checked: git log --oneline -20 and grep, not done yet"
JUST = "Test: `env -C {wt} just test`"
CLEAR = "add a --dry-run flag to tools/clean.py"
# (what is special, branch type, goal, Test line, Checked line)
BRIEFS = [
    ("no Test line", "docs", CLEAR, None, None),
    ("just ci: no such recipe", "fix", CLEAR, "Test: `env -C {wt} just ci`", CHECKED),
    ("npm run lint: no such script", "fix", CLEAR, "Test: `npm --prefix {wt} run lint`", CHECKED),
    ("a fix without a Checked line", "fix", CLEAR, JUST, None),
    ("a command that no file names", "fix", CLEAR, "Test: `env -C {wt} python3 tools/smoke.py`", CHECKED),
    ("a good brief", "fix", CLEAR, JUST, CHECKED),
    ("the goal says: make it better", "fix", "make it better", JUST, CHECKED),
]


def make_repo(root: Path) -> Path:
    repo = root / "projects" / "acme-lab"
    (repo / ".git").mkdir(parents=True)
    (root / "repos.yaml").write_text("org: example-org\nrepos:\n  - { name: acme-lab, path: projects/acme-lab, "
                                     "visibility: public, area: lab, default_branch: main }\n")
    (repo / "justfile").write_text("test:\n    python3 -m unittest\n\nlint:\n    ruff check .\n")
    (repo / "README.md").write_text("# acme-lab\n\nRun the tests with `just test`.\n")
    (repo / "package.json").write_text('{"scripts": {"build": "node build.js"}}\n')
    return repo


def brief(kind: str, goal: str, test, checked, wt: Path) -> str:
    lines = ["Task: acme-lab#7: a made-up task", f"Goal: {goal}", f"Worktree: {wt} · Branch: {kind}/7-example"]
    lines += [line.format(wt=wt) for line in (test, checked) if line]
    return "\n".join(lines + ["Ending: commit, do NOT push"])


def run(hooks: Path, root: Path, prompt: str):
    payload = {"hook_event_name": "PreToolUse", "tool_name": "Agent", "cwd": str(root),
               "tool_input": {"subagent_type": "lane", "prompt": prompt}}
    done = subprocess.run([sys.executable, str(hooks / "lane-brief-guard.py")], input=json.dumps(payload), text=True,
                          capture_output=True, env={"CLAUDE_PROJECT_DIR": str(root), "HOME": str(root),
                                                    "PATH": "/usr/bin:/bin"})
    verdict = {2: "BLOCK", 0: "warn" if done.stderr else "pass"}.get(done.returncode, f"exit {done.returncode}")
    return verdict, done.returncode, done.stderr.replace(str(root) + "/projects/", "")


def main() -> None:
    first, merged = (Path(p).resolve() for p in sys.argv[1:3])
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        repo = make_repo(root)
        print(f"{'seven made-up briefs':34}{'first':8}merged")
        notes = []
        for n, (what, *fields) in enumerate(BRIEFS, 1):
            prompt = brief(*fields, wt=repo)
            old, new = run(first, root, prompt), run(merged, root, prompt)
            print(f"{n}  {what:31}{old[0]:8}{new[0]}")
            notes.append(new)
        for n in (2, 5):
            _, code, text = notes[n - 1]
            print(f"\nbrief {n}, merged version, exit code {code}:")
            print(textwrap.fill(text.split(" (lessons:")[0].strip(), 62, break_long_words=False, break_on_hyphens=False))


if __name__ == "__main__":
    main()
