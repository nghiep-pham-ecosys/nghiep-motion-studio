"""Excerpt of tools/ship/_shiplib.py in ecosys pull request 171 (commit 37470d3), lines 68 and 76-78, unchanged. Not meant to run alone."""


class VerdictArgumentParser(argparse.ArgumentParser):
    def error(self, message: str):  # type: ignore[override]
        print(f"VERDICT: ERROR ?#?: usage error: {message}", file=sys.stdout, flush=True)
        super().error(message)
