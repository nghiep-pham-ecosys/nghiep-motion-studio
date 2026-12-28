"""When does the context warning speak? The merged hook reads made-up Claude Code sessions.

Written for this video. Run from the root of the ecosys repository (commit d6c2d9c):  python3 late_warning.py
Python 3.12, standard library only, about half a minute. No model is called: this script writes the
transcripts, and the hook only reads them.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK = Path(".claude/hooks/context-watch.py").resolve()  # pull requests 185 and 191, not changed
LIMIT = 400_000
STARTS = range(40_000, 120_000, 4_000)  # 20 sessions of each kind: tokens in the first call

# name: (model calls after one prompt, new tokens per call)
SESSIONS = {"short questions": (2, 2_000), "a normal task": (15, 3_000), "a long task": (60, 3_000)}

READ, WRITE, OUTPUT = 0.20, 5.00, 20.00  # Claude Opus 5.5, dollars per million tokens, read on 2026-12-28
START, SUMMARY = 60_000, 5_000  # tokens in the first call, and tokens that one compaction writes


def record(context, new):
    """One reply in the transcript: only 3 tokens are plain input, the rest is cache."""
    usage = {"input_tokens": 3, "cache_creation_input_tokens": new, "cache_read_input_tokens": context - new - 3}
    message = {"role": "assistant", "usage": usage}
    return json.dumps({"type": "assistant", "isSidechain": False, "message": message}) + "\n"


def hook_speaks(transcript, state):
    """Run the real hook the way Claude Code does: JSON on stdin, a message on stdout or nothing."""
    event = json.dumps({"session_id": "example", "transcript_path": str(transcript)})
    env = {"PATH": os.environ["PATH"], "CONTEXT_WATCH_STATE_DIR": str(state)}
    done = subprocess.run([sys.executable, HOOK], input=event, env=env, capture_output=True, text=True, check=True)
    return bool(done.stdout)


def first_warning(start, calls, new, every_call):
    """The context at the first warning, and how many calls were already over the limit."""
    with tempfile.TemporaryDirectory() as folder:
        transcript = Path(folder) / "session.jsonl"
        context, over = start, 0
        while True:
            for _ in range(calls):  # one prompt: the model calls tools until the task is done
                with transcript.open("a") as file:
                    file.write(record(context, new))
                over += context >= LIMIT
                if every_call and context > LIMIT - 10_000 and hook_speaks(transcript, folder):
                    return context, over
                context += new
            if not every_call and hook_speaks(transcript, folder):  # the next prompt
                return context - new, over


def session_cost(calls, new, limit):
    """Dollars for reading the context again and again, with a compaction at the limit."""
    context, read, dollars, compactions = START, 0, 0.0, 0
    for _ in range(calls):
        if limit and context >= limit:
            dollars += (context * READ + SUMMARY * OUTPUT + (START + SUMMARY) * WRITE) / 1e6
            read, compactions, context = read + context, compactions + 1, START + SUMMARY
        read += context
        dollars += (context * READ + new * WRITE) / 1e6
        context += new
    return read, compactions, dollars


if __name__ == "__main__":
    print("limit 400,000, 20 sessions of each kind: where does the warning come?")
    for title, every_call in (("hook at each prompt", False), ("hook after each call", True)):
        print(f"{title:<24}{'earliest':>12}{'latest':>12}{'calls over, at most':>22}")
        for name, (calls, new) in SESSIONS.items():
            warned = [first_warning(start, calls, new, every_call) for start in STARTS]
            contexts, over = zip(*warned)
            print(f"  {name:<22}{min(contexts):>12,}{max(contexts):>12,}{max(over):>22}")
    print()
    print(f"{'300 calls':<18}{'tokens read':>14}{'compactions':>14}{'dollars':>10}")
    for name, limit in (("no limit", None), ("limit 400,000", 400_000), ("limit 150,000", 150_000)):
        read, compactions, dollars = session_cost(300, 3_000, limit)
        print(f"{name:<18}{read:>14,}{compactions:>14}{dollars:>10.2f}")
