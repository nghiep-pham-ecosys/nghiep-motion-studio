"""Six checks for a wrong RAG answer, run in order. The first check that fails names the step to fix.

Run: python3 rag_checks.py   (standard library only; no model is called, the answers are typed by hand)

The help desk, its pages and every case are made up.
"""
SOURCE = {  # the pages as they are today
    "vpn-port": "The VPN uses port 8443.",
    "vpn-setup": "Install the VPN client, then sign in with your badge number.",
    "vpn-trouble": "If the VPN does not connect, restart the client.",
    "printer-port": "The printer uses port 9100.",
    "guest-wifi": "Guests get a wifi code at the front desk.",
}
STALE = {**SOURCE, "vpn-port": "The VPN uses port 443."}  # an old index

STEPS = ["", "question is clear", "page is in the index, current copy", "found in the top k", "kept after ranking",
         "in the final prompt", "answer uses and cites it"]


def search(index, question, k):
    asked = set(question.lower().strip("?").split())
    score = {page: len(asked & set(text.lower().strip(".").split())) for page, text in index.items()}
    return sorted((page for page in index if score[page]), key=lambda page: -score[page])[:k]


def answer_trace(case):
    """What a pipeline should log: the pages found, the pages kept and the prompt."""
    found = search(case["index"], case["question"], case["k"])
    kept = found[:case["keep"]]
    prompt = "\n".join(case["index"][page] for page in kept)[:case["max_chars"]]
    return found, kept, prompt


def first_failure(case):
    found, kept, prompt = answer_trace(case)
    page, index = case["right_page"], case["index"]
    cited = case["cites"] == page
    checks = [
        case["clear"],                  # 1 a person decides
        index.get(page) == SOURCE[page],  # 2 index against source
        page in found,                  # 3 the top k
        page in kept,                   # 4 its rank and the cut
        SOURCE[page] in prompt,         # 5 the final prompt
        cited and case["fact"] in case["answer"],  # 6
    ]
    return next((n for n, ok in enumerate(checks, 1) if not ok), 0)


GOOD = dict(question="Which port is for the VPN?", right_page="vpn-port", fact="8443", clear=True, index=SOURCE,
            k=3, keep=2, max_chars=200, answer="Port 8443.", cites="vpn-port")
WITHOUT_PAGE = {page: text for page, text in SOURCE.items() if page != "vpn-port"}
CASES = {
    "all good": {},
    "vague question": dict(question="Which port?", clear=False, answer="Port 9100.", cites="printer-port"),
    "old copy in the index": dict(index=STALE, answer="Port 443."),
    "page never indexed": dict(index=WITHOUT_PAGE, answer="I can't answer."),
    "other words": dict(question="I can not connect. What number do I need?", answer="Restart the client.", cites="vpn-trouble"),
    "cut too early": dict(question="How do I install the VPN client, and on which port?", keep=1, answer="Install the client.",
                          cites="vpn-setup"),
    "prompt too long": dict(max_chars=20, answer="I can't answer."),
    "model ignored it": dict(answer="Usually port 443."),
}

if __name__ == "__main__":
    print(f"{'case':<23}{'the bot said':<21}first check that fails")
    for name, change in CASES.items():
        case = {**GOOD, **change}
        n = first_failure(case)
        print(f"{name:<23}{case['answer']:<21}{f'{n} {STEPS[n]}' if n else 'none'}")
