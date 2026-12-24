"""Two excerpts of .claude/hooks/_lanebrief.py in nghiep-pham-ecosys/ecosys at 86d2451, lines 424-429 and 557-561, unchanged."""

    head = re.split(r"::|/", recipe, maxsplit=1)[0]
    if recipe in names or head in mods:
        return None
    listed = ", ".join(sorted(n for n in names if not n.startswith("_"))[:12])
    return (f"the Test command `{shown}` names the just recipe `{recipe}`, which {jf} does not define (recipes: "
            f"{listed or 'none'})")

            wanted = _norm(" ".join(words))
            if wanted not in _corpus([repo_root, lookup], repo_root):
                notes.append(f"the Test command `{command}` (`{wanted}`) is not in {repo_root}'s README, CI "
                             "workflows, justfile, Makefile or package.json; check that it is how the repo runs its "
                             "tests")
