"""Excerpts of .claude/hooks/context-watch.py in the ecosys repository at commit d6c2d9c, unchanged: line 31, lines 74-76 and
lines 151-156. Not meant to run alone."""

# which numbers count as context
USAGE_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")

# add them up, for the last reply of the main session
        total = sum(_int(usage.get(k)) for k in USAGE_KEYS)
        if total > 0:
            return total


# speak once per step, then stay quiet
    if level == last:
        return
    write_level(state, level)
    user, model = messages(context, limit)
    sys.stdout.write(json.dumps({"systemMessage": user, "hookSpecificOutput": {
        "hookEventName": "UserPromptSubmit", "additionalContext": model}}) + "\n")
