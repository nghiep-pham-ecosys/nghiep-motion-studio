# Fact check: Debug a RAG chatbot: 6 checks for a wrong answer

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-22
Narration: 7408b47e1c0c

Source: the study lesson rag-debug.md.
Check each claim against its source, then tick it.

Note from the draft (2026-12-17; narrated by the owner's clone): nothing is ticked, so the gate's
fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. Lines marked "by
hand" hold a claim that the number guard cannot see.

How it is new: no earlier sample walks a RAG pipeline step by step. The BM25 video of 2026-11-27 showed one fix; here the
full search of the same module is traced, and the fix turns out to be not enough.

Read these first:

- The help desk, its 5 pages and all answers in rag_checks.py are made up, and no model is called. The card and the voice
  say so.
- handbook_trace.py was run on 2026-12-17 in a fresh clone of claude-for-everyone-vi at 1cf954f, with `uv run` and no API
  key. "The top 3 chunks go to the model" is how that module calls its search (`k=3` in 04_search_result.py). No model was
  asked the pH question, so "would never see the answer" is about the prompt, not about a real reply.
- Opinion of the author: "Before you change the model, find the rank of the right passage", and "log three things for every
  answer". The post of 2026-11-27 says the first half too ("measure the rank of the right chunk").

- [x] By hand, the six checks and their order - source: rag-debug.md (a method, not a standard)
- [x] By hand, a later step can't repair an earlier one: what was not found can't be ranked, sent or cited - source: rag_checks.py:26 (each step reads only the output of the step before it)
- [x] The example: the bot says 443, the page says 8443, and the index held the old page - source: rag_checks.py:8 and rag_checks.py:14 (made up)
- [x] Code cards: rag_checks.py lines 7-14 and 38-46, shown unchanged - source: rag_checks.py:7
- [x] Output card: rag_checks.expected lines 1-9 equal a fresh run; after the good first row, seven cases break one step each; "443" fails check 2 in one row and check 6 in another - source: rag_checks.expected:1
- [x] "I can't answer" fails check 2 (never indexed) and check 5 (the prompt is cut after 20 characters, inside the port number) - source: rag_checks.expected:5 and rag_checks.expected:8 (the cut prompt is "The VPN uses port 84")
- [x] By hand, "I can not connect. What number do I need?" shares no word with the port page: check 3 - source: rag_checks.expected:6 and the pages in rag_checks.py:7
- [x] By hand, "How do I install the VPN client, and on which port?" puts the setup page first and the port page second, and that case keeps one page: check 4 - source: rag_checks.expected:7 and rag_checks.py (keep=1)
- [x] The real search: 7 pages, 28 chunks, top 3 to the model - source: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/tree/main/en/modules/04-rag (README and python/04_search_result.py)
- [x] Output card: handbook_trace.expected lines 1-4 equal a fresh run: 22 candidates and rank 14 before the fix, rank 4 after it, not in the top 3 both times - source: handbook_trace.expected:1
- [x] By hand, the chunk never names the meter, its page title does - source: modules/04-rag/data/so_tay/01_hieu_chuan_ph.md in the same repository
- [x] With 5 kept chunks the right one gets through - source: handbook_trace.expected:4 (rank 4)
- [x] By hand, the fixes per check (ask back; index again and compare; titles, synonyms, larger k; keep more or rerank; shorter passages; prompt or model) - source: rag-debug.md (the author's list; synonyms and reranking were not tested here)
- [x] By hand, put access rights in a filter before the search; a sentence in the prompt is not access control - source: https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/ ("permission-aware vector and embedding stores"); the second half is the author's reading
- [x] By hand, an old price: look at check 2 first, and go on if the copy is current - source: rag_checks.expected:4 and rag_checks.expected:9 (checks 2 and 6 can give the same wrong answer)
- [x] By hand, the limits: you must know the right page, and one trace says nothing about how often the bot is wrong - source: rag-debug.md (reasoning)
