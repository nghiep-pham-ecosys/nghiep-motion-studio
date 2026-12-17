# Lesson 2026-12-22: Debug a RAG chatbot in six checks

Track: AI engineering notes, retrieval. Follows the lesson on recall@k of 2026-12-21.

The question of the lesson: **a chatbot that answers from your documents gave a wrong answer. Where do you look first?**
Not at the model. Walk the pipeline in order and stop at the first check that fails.

The help desk and its pages are made up (the VPN, the ports 443 and 8443, the printer port 9100). The handbook run is real.
Links were opened on 2026-12-17.

## Concept

The help desk bot says: "The VPN uses port 443." The IT page changed last week and says 8443. The bot did not invent
anything. It repeated the passage it was given, and the index still held the old page. A bigger model would repeat the same
wrong port.

| Check | Question | How to look |
|---|---|---|
| 1 | Is the question clear? | Show it to a colleague. Two readings: not clear. |
| 2 | Is the page in the index, and is that copy current? | Compare the text in the index with the source. |
| 3 | Was it found in the top k? | Search, and look for the page that you know is right. |
| 4 | Was it ranked high enough to be kept? | Note its rank and how many passages you keep. |
| 5 | Did it reach the final prompt? | Print the prompt and look for the passage. |
| 6 | Did the model use it and cite it? | Open the citation. Does it support the sentence? |

- The order matters. A later step cannot repair an earlier one: a passage that was not found can't be ranked, sent or cited.
- "I can't answer" gets the same six checks. Sometimes no page has the answer, and then the refusal is right. Sometimes a
  page has it, and one step lost it.
- Access rights are a filter before the search, not a sentence in the prompt. OWASP asks for "permission-aware vector and
  embedding stores". https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/

## Worked example

`rag_checks.py` is a toy pipeline in about 70 lines: 5 pages, a word-overlap search, a cut, a prompt. No model is called;
the answers are typed by hand. The first row is the good case; after it, seven
cases break one step each. This is its real output:

```text
case                   the bot said         first check that fails
all good               Port 8443.           none
vague question         Port 9100.           1 question is clear
old copy in the index  Port 443.            2 page is in the index, current copy
page never indexed     I can't answer.      2 page is in the index, current copy
other words            Restart the client.  3 found in the top k
cut too early          Install the client.  4 kept after ranking
prompt too long        I can't answer.      5 in the final prompt
model ignored it       Usually port 443.    6 answer uses and cites it
```

- "Port 443" appears twice, with two causes: check 2 (index the page again) and check 6 (prompt, model or citation).
- "I can't answer" appears twice: check 2 (the page was never indexed) and check 5 (the prompt was cut after 20 characters,
  in the middle of the port number).
- "I can not connect. What number do I need?" shares no word with the port page, so the search never finds it: check 3.
- "How do I install the VPN client, and on which port?" matches the setup page better. The port page is second, and this
  case keeps 1 page: check 4.
- So the text of the answer does not tell you the cause.

| First check that fails | What to change |
|---|---|
| 1 | Ask the user back, or rewrite the question |
| 2 | Index again, and compare the index with the source on a schedule |
| 3 | Put titles into the chunks, add synonyms or embeddings, raise k |
| 4 | Keep more passages, or rerank |
| 5 | Make the passages shorter, or the limit higher |
| 6 | Change the prompt or the model, and check the citations |

### A real one

The handbook of my course module: 7 made-up pages, 28 chunks, BM25 twice (with and without accents), 20 candidates from each
list, and the top 3 go to the model. One question about how often to calibrate a pH meter. `handbook_trace.py` printed:

```text
title copied into each chunk: no
  candidates 22, right chunk at rank 14, sent to the model: no
title copied into each chunk: yes
  candidates 24, right chunk at rank 4, sent to the model: no
```

The chunk never names the meter; its page title does. It was found both times, so check 3 passes. It fails check 4. My fix (the page title in every chunk) moved it
from rank 14 to rank 4, and with a cut at 3 the model still would not see it. The fix was right, and it was not enough.

Run it: `python3 rag_checks.py` (standard library only). `handbook_trace.py` runs inside a clone of the course repository.

## What I take from this

Before you touch the model or the prompt, find the rank of the right passage. Log three things for every answer: the
passages found, the passages kept, and the final prompt. The limit: the six checks explain one wrong answer, and only when
you know which page is right. They do not tell you how often the bot is wrong. For that you need a test set and recall@k.

## Edge cases

- The answer is right, but the citation points to another page: check 6 still fails. A reader can't verify it.
- Two pages contradict each other, and both are current: the pipeline is fine, the documents are not.
- A page is in the index twice, once old and once new: check 2 must look for old copies too, not only for the new one.
- The prompt limit cuts a passage in half: the passage is "in" the prompt, but the fact is not. Look for the fact itself.
- "Do not reveal salaries" in the prompt is not access control. The passage is already in front of the model.

## Quiz

1. The bot gives last year's price. The source page has the new price. Which check do you look at first?
   Answer: Check 2. The index may hold an old copy. If the copy is current, keep walking: check 6 can give the same
   wrong answer.
2. The right passage is at rank 4, and you keep 3. Which check fails, and what can you change?
   Answer: Check 4. Keep more passages, or improve the order.
3. The right passage is in the final prompt, and the answer is still wrong. Where do you look?
   Answer: Check 6, the model and the prompt. Everything before it worked.
4. The bot says "I can't answer". Is that a bug?
   Answer: Only when a page has the answer. If no page has it, the refusal is right.
