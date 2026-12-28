"""Six ways to end a shell line, in three shells. Which exit status tells the truth about the merge?

Written for this video. Offline, Python 3.12 and bash 5.2 on Linux:  python3 last_word.py HOOKS_DIR
HOOKS_DIR is .claude/hooks of nghiep-pham-ecosys/ecosys at 37470d3, the last commit of pull request 171.
`merge` is a stand-in: a shell function that prints one line and returns a status. The hook only reads text.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SHELLS = {"bash": ["bash"], "bash -e": ["bash", "-e"], "pipefail": ["bash", "-eo", "pipefail"]}
WANT = "grep -q 'VERDICT: MERGED'"
ENDINGS = [
    "merge > log; cat log",
    "merge | tee log",
    "merge > log && cat log",
    "merge > log; rc=$?; cat log; exit $rc",
    f"merge > log; cat log; {WANT} log",
    f"merge > log || true; cat log; {WANT} log",
]
# what the stand-in prints, its exit status, and whether something was merged
MOODS = {
    "merged": ("VERDICT: MERGED acme/demo#12", 0, True),
    "refused": ("VERDICT: REFUSED acme/demo#12", 1, False),
    "typo": ("", 2, False),
    "dry run": ("VERDICT: DRY-RUN acme/demo#12", 0, False),
}


def run(line, shell, folder, body):
    """Run one line as a script file, as a CI step does. Gives the exit status and what was printed."""
    (folder / "log").unlink(missing_ok=True)
    (folder / "step.sh").write_text(f"merge() {{ {body}; }}\n{line}\n")
    done = subprocess.run([*SHELLS[shell], "step.sh"], cwd=folder, capture_output=True, text=True)
    return done.returncode, done.stdout


def score(line, shell, folder):
    """For which moods is the exit status wrong? And can you read the refusal?"""
    wrong, shown = [], False
    for mood, (text, status, merged) in MOODS.items():
        code, out = run(line, shell, folder, f"printf '%s' '{text}'; return {status}")
        if (code == 0) != merged:
            wrong.append(mood)
        shown |= "REFUSED" in out
    return wrong, shown


def hook(line, hooks):
    """What does the shell hook of the repository say to this line? The line is not run."""
    command = line.replace("merge ", "tools/ship/merge 12 ", 1)
    payload = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": "/", "tool_input": {"command": command}}
    done = subprocess.run([sys.executable, str(hooks / "shell-guard.py")], input=json.dumps(payload), text=True,
                          capture_output=True, env={"PATH": "/usr/bin:/bin", "HOME": "/"})
    return {0: "allows it", 2: "blocks it"}[done.returncode]


def table(title, lines, cell):
    print(f"{title:<48}" + "".join(f"{shell:>9}" for shell in SHELLS))
    for n, line in enumerate(lines, 1):
        short = line.replace(WANT, "grep MERGED")
        print(f"{n} {short:<46}" + "".join(f"{cell(line, shell):>9}" for shell in SHELLS))


def main():
    hooks = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        table("wrong answers in 4 tries", ENDINGS, lambda line, shell: len(score(line, shell, folder)[0]))
        print()
        table("can you read the refusal?", ENDINGS, lambda line, shell: "yes" if score(line, shell, folder)[1] else "no")

        print("\nline 1 in plain bash is wrong for: " + ", ".join(score(ENDINGS[0], "bash", folder)[0]))
        print("line 4 in plain bash is wrong for: " + ", ".join(score(ENDINGS[3], "bash", folder)[0]))

        print("\nthe hook of pull request 171")
        for n, line in enumerate(ENDINGS, 1):
            print(f"{n} {line.replace(WANT, 'grep MERGED'):<46}{hook(line, hooks):>11}")

        print("\nit merged, then a long log follows: merge | grep MERGED")
        for shell in SHELLS:
            code, _ = run(f"merge | {WANT}", shell, folder, "echo 'VERDICT: MERGED'; seq 100000")
            print(f"{shell:<9}exits {code}")

        print("\nthe log of yesterday says MERGED, and today is refused")
        for arrow in (">", ">>"):
            line = f"merge {arrow} log || true; {WANT} log"
            old = "echo 'VERDICT: MERGED acme/demo#11' > log; "
            code, _ = run(old + line, "bash", folder, "echo 'VERDICT: REFUSED acme/demo#12'; return 1")
            print(f"merge {arrow:<3}log  exits {code}, the hook {hook(line, hooks)}")

        print()
        first = "merge | tee log; exit ${PIPESTATUS[0]}"
        table("the pipe, but ask the first command", [first], lambda line, shell: len(score(line, shell, folder)[0]))
        table("can you read the refusal?", [first], lambda line, shell: "yes" if score(line, shell, folder)[1] else "no")


if __name__ == "__main__":
    main()
