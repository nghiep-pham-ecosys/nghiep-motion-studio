"""An excerpt of .claude/hooks/_guardlib.py in nghiep-pham-ecosys/ecosys at 86d2451, lines 2237-2247, unchanged."""

    payload = read_payload()
    try:
        reason, notes = check(payload)
    except Exception as exc:  # noqa: BLE001 - fail open on a hook bug
        sys.stderr.write(f"{name}: guard error ({type(exc).__name__}: {exc}); allowing the call, fix the hook\n")
        sys.exit(0)
    if reason:
        block(f"{name}: {reason}")
    if notes:
        warn(name, " | ".join(notes))
    sys.exit(0)
