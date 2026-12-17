"""One question, two values of max_tokens, against the mock client of claude-for-everyone-vi (no API call, no key).

Run from the root of that repository (commit 1cf954f):  CLAUDE_MOCK=1 uv run python tight_cap.py
The token counts are the mock's, not a real model's. The rule it copies: thinking and text share max_tokens.
"""
import sys

sys.path.insert(0, "shared/py")
from claude_vi import ClaudeVi, estimate_cost_usd  # noqa: E402

client = ClaudeVi()
for cap in (1024, 10):
    msg = client.ask("Why measure the cost?", max_tokens=cap, output_config={"effort": "high"})
    text = "".join(b.text for b in msg.content if b.type == "text")
    thinking = msg.usage.output_tokens_details.thinking_tokens
    print(f"max_tokens={cap}: stop_reason={msg.stop_reason}, {msg.usage.output_tokens} output tokens")
    print(f"    thinking {thinking}, answer {'EMPTY' if not text.strip() else 'ok'}, ${estimate_cost_usd(msg):.8f}")
