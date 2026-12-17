"""What one LLM API call costs, then a chat of 10 turns. Written for this video; Python 3.12, stdlib only.

Run:  python one_call.py
Prices come from prices.json. Part 1 uses the usage numbers of an example in the Claude docs. Part 2 is an example
with made-up sizes: 100 tokens per question, 300 per answer, no thinking, no prompt cache.
"""
import json
from pathlib import Path

PRICES = json.loads(Path(__file__).with_name("prices.json").read_text())["usd_per_million_tokens"]


def cost(model, input_tokens, output_tokens):
    p = PRICES[model]
    return input_tokens * p["input"] / 1_000_000, output_tokens * p["output"] / 1_000_000


# Part 1: one call. The thinking tokens are already inside output_tokens.
usage = {"input_tokens": 25, "output_tokens": 348, "thinking_tokens": 312}
i, o = cost("claude-opus-5-5", usage["input_tokens"], usage["output_tokens"])
_, t = cost("claude-opus-5-5", 0, usage["thinking_tokens"])
print(f"one call: input ${i:.5f} + output ${o:.5f} = ${i + o:.5f}")
print(f"  inside the output: {usage['thinking_tokens']} thinking, {usage['output_tokens'] - usage['thinking_tokens']} other")
print(f"  wrong, thinking added twice: ${i + o + t:.5f}")

# Part 2: a chat. Every turn sends the whole history again.
QUESTION, ANSWER, history, total_in, total_out = 100, 300, 0, 0, 0
for turn in range(1, 11):
    sent = history + QUESTION
    total_in, total_out = total_in + sent, total_out + ANSWER
    history = sent + ANSWER
    if turn in (1, 10):
        print(f"turn {turn}: {sent} tokens in, {ANSWER} out")
i, o = cost("claude-sonnet-5-5", total_in, total_out)
print(f"10 turns: {total_in} in, {total_out} out: input ${i:.3f} + output ${o:.3f} = ${i + o:.3f}")
print(f"1,000 such chats a day: ${1000 * (i + o):.0f}")
