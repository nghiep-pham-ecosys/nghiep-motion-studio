<!-- Talk file of the narrated specialty explainer for the study lesson rag-debug.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-22/rag-debug.md --talk samples/specialty-2026-12-22/rag-debug.talk.md -->
Title: Debug a RAG chatbot: 6 checks for a wrong answer
Job: en-2026-12-22-rag-debug-explainer
Lang: en
Narrator: Nghiep | @host
Hook: To debug a RAG chatbot that gives a wrong answer, walk the pipeline in 6 checks and stop at the first one that
  fails. In a small script, the same wrong port, 443, has two different causes.
Bullets:
- A wrong answer that is not a hallucination: the index held an old page
- The 6 checks, in order, and how to look at each one
- A Python script that breaks one step at a time, with its output
- A real search of mine where the fix was right and still not enough
- What to log, and what the 6 checks can't tell you
SummaryVI: Chatbot RAG trả lời sai thì nhìn vào đâu trước? Video đi qua 6 bước kiểm tra theo thứ tự và dừng ở bước đầu
  tiên bị hỏng. Có script Python làm hỏng từng bước một, và một ca thật của mình, đoạn đúng từ hạng 14 lên hạng 4 nhưng
  chỉ gửi 3 đoạn nên model vẫn không thấy.
Sources:
- OWASP, vector and embedding weaknesses (LLM08): https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/
- The course module behind the real search: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/tree/main/en/modules/04-rag

## It said port 443
Short: The chatbot was wrong. It did not make it up. | The bot repeated an old page that was still in the index, so a bigger model gives the same answer. | Bot nhắc lại trang cũ còn trong kho tìm kiếm, đổi model to hơn vẫn sai như vậy.
[points A wrong answer (a made-up example) | Question: which port is for the VPN? | The bot: port 443 | The IT page today: port 8443]
Host: You ask the help desk bot: which port is for the VPN?
Host: The bot says: port 443.
Host: You open the IT page, and it says 8443. The page changed last week.
Host: Is that a hallucination?
Host: No. The bot repeated exactly what it was given.
Host: The search index still had the old page.
[flow The old copy | IT page changes to 8443 -> index still says 443 -> model reads 443 -> bot says 443]
Host: A bigger model would read the same old page.
Host: And it would give you the same wrong port.
Host: The help desk is made up, but the pattern is easy to build by accident.
Host: So before you blame the model, find the step that broke.
Host: Here are 6 checks, in this order.
Host: First on a toy script, then on a real search of mine.
Host: In the real one, my fix was right, and it was still not enough.

## Walk the pipeline
Short: 6 checks for a wrong RAG answer | Start at the question, walk to the citation, and stop at the first check that fails. | Đi từ câu hỏi tới trích dẫn, dừng ở bước đầu tiên bị hỏng.
[flow From index to answer | index -> top k -> kept -> prompt -> answer]
Host: Your question goes in, and the fact moves through these boxes.
Host: The index, the top k, the passages you keep, the prompt, the answer.
Host: Each box can lose the fact that you need.
[points The first three checks | 1. Is the question clear? | 2. Is the page in the index, and is the copy current? | 3. Was it found in the top k?]
Host: Check 1. Is the question clear?
Host: Show it to a colleague. If there are two readings, it is not clear.
Host: Check 2. Is the page in the index, and is that copy current?
Host: Don't guess. Compare the text in the index with the source page.
Host: To the search, an old copy looks as good as a new one.
Host: Check 3. Was the page found?
Host: Search, and look in the top k for the page that you know is right.
[points The last three checks | 4. Was it ranked high enough to be kept? | 5. Did it reach the final prompt? | 6. Did the model use it, and cite it?]
Host: Check 4. Was it ranked high enough to be kept?
Host: Note its rank, and how many passages you keep.
Host: Check 5. Did it reach the final prompt?
Host: Print the whole prompt, and look for the passage with your own eyes.
Host: Check 6. Did the model use it, and cite it correctly?
Host: Open the citation, and read if it really supports the sentence.
[points Why the order matters | Not found: can't be ranked | Not kept: can't be in the prompt | Not in the prompt: can't be used | So stop at the first check that fails]
Host: Why this order? Because a later step can't repair an earlier one.
Host: A page that was not found can't be ranked, sent or cited.
Host: So you stop at the first check that fails, and you fix that one.

## Break it on purpose
Short: Same wrong answer, two different causes | "Port 443" comes once from an old index and once from the model itself. | "Cổng 443" một lần do kho cũ, một lần do chính model.
[points A toy help desk in Python | 5 pages and a simple word search | A cut, and a prompt with a size limit | No model: the answers are typed by hand | Seven cases break one step each]
Host: This small script is a toy pipeline. It breaks one step at a time.
Host: It has 5 pages, a simple word search, a cut, and a prompt.
Host: It calls no model. The answers are typed by hand.
[code rag_checks.py 7-14 | rag_checks.py: the pages, and the old index]
Host: These are the pages as they are today. The VPN page says 8443.
Host: And STALE is the old index. One line is different: port 443.
Host: Nothing in the code complains about that. It is only text.
[code rag_checks.py 38-46 | rag_checks.py: the 6 checks]
Host: Here are the checks. Each one is a line that is true or false.
Host: The line with SOURCE and index compares the page with its source.
Host: The last line returns the number of the first check that fails.
[output rag_checks.expected 1-9 | After the first row, one broken step each]
Host: It printed this. After the first row, each one breaks one step.
Host: The old copy in the index gives port 443, and check 2 fails.
Host: Now look at the last row. The bot also says port 443.
Host: But there, check 6 fails. The right page was in the prompt.
Host: The model ignored it, and answered from memory.
Host: Almost the same answer, with two completely different fixes.
[points Two cases in the middle | "I can not connect. What number do I need?": check 3 | "How do I install the VPN client, and on which port?": check 4]
Host: Two more rows are worth a look.
Host: In one, the user asks: I can't connect, what number do I need?
Host: The port page has none of those words, so the search never finds it.
Host: That is check 3. Other words, same meaning.
Host: In the next one, the user asks two things at once.
Host: How do I install the client, and on which port?
Host: The setup page matches more words, so it comes first.
Host: The port page is second, but this pipeline keeps only one page.
Host: So half of the question has no source. That is check 4.
## The bot that refuses
Short: "I can't answer" can be a bug, or the right answer | If a page has the fact, one step lost it; if no page has it, the bot is right. | "Tôi không trả lời được" có thể là lỗi, cũng có thể là câu trả lời đúng.
[points "I can't answer", twice | The page was never indexed: check 2 | The prompt was cut after 20 characters: check 5]
Host: The other strange answer is: I can't answer.
Host: In the table it appears twice, again with two causes.
Host: Once, the page was never indexed.
Host: Once, the prompt was cut after 20 characters, inside the port number.
Host: The passage was found, and kept, and still the fact was gone.
Host: So the text of the answer doesn't tell you the cause. The trace does.
[points Is the refusal right? | No page has the answer: the bot is right | A page has the answer: one step lost it | The same six checks tell you which]
Host: And sometimes "I can't answer" is the right answer.
Host: If no page has the fact, the bot should refuse.
Host: So first ask: is there a page that answers this question?
Host: If yes, the refusal is a bug, and you walk the same checks.
Host: If no, write the missing page. No search can find what doesn't exist.

## A fix that was not enough
Short: My fix was right, and the model still saw nothing | From rank 14 to rank 4 is better, but the app sends only the top 3. | Từ hạng 14 lên hạng 4 là tốt hơn, nhưng app chỉ gửi 3 đoạn đầu.
[points A real search of mine | A made-up lab handbook: 7 pages, 28 chunks | Question: how often to calibrate the pH meter | The top 3 chunks go to the model]
Host: Now the real one. It comes from a course module that I wrote.
Host: The handbook is made up, but the search code is real.
Host: 7 pages, 28 chunks, and the top 3 chunks go to the model.
Host: The question: how often must I calibrate the pH meter?
[output handbook_trace.expected 1-4 | handbook_trace.py: before and after my fix]
Host: Line 2 is the first run. The search has 22 candidates.
Host: The right chunk is one of them. So it was found, and check 3 passes.
Host: But it is at rank 14, and only 3 are sent. Check 4 fails.
Host: The reason: the chunk never names the meter. Its page title does.
Host: So I copied the title into each chunk. Line 4 is the new run.
Host: Now it is at rank 4. Much better, and still not sent.
Host: With a cut at 3, the model would never see the answer.
Host: It would say: I can't answer. Or worse, it would guess.
Host: If you looked only at the bot, you would say: the fix did nothing.
Host: The trace shows that it did a lot, and that one step is left.
Host: That's the difference between guessing and looking.
[points What is left to do | Keep 5 chunks instead of 3 | Or rerank, so the right chunk moves up | Then run the same trace again]
Host: The fix is now small. Keep 5 chunks, and it gets through. Or add a step that reranks.
Host: Then run the same trace again, and look at the same numbers.

## Each check has its own fix
Short: RAG bug found. Now what do you change? | Each of the 6 checks points to its own fix, and only the last one is about the model. | Mỗi bước hỏng có cách sửa riêng, chỉ bước cuối mới liên quan tới model.
[points Checks 1 to 3: what to change | 1. Question: ask the user back | 2. Index: index again, and compare on a schedule | 3. Search: titles in the chunks, synonyms, a larger k]
Host: Each check points to its own fix.
Host: If the question is not clear, let the bot ask back.
Host: If the index is old, index the page again.
Host: And compare the index with the source on a schedule.
Host: Look for old copies too. One page can be in the index twice.
Host: If the search misses, put titles in the chunks, or add synonyms.
[points Checks 4 to 6: what to change | 4. Cut: keep more passages, or rerank | 5. Prompt: shorter passages, or a higher limit | 6. Model: change the prompt or the model]
Host: If the cut is too early, keep more passages, or rerank them.
Host: If the prompt is too long, use shorter passages.
Host: Only check 6 is about the model. It's one of 6, and it comes last.
Host: It is tempting to start there, because a prompt is easy to edit.
[points Access is not a prompt | Filter by user rights before the search | "Don't reveal this" is not access control | source OWASP LLM08 and rag-debug.md]
Host: One warning about access rights. Put them in a filter before the search.
Host: "Don't reveal this" in a prompt is not access control.
Host: At that point, the passage is already in front of the model.

## What I would log
Short: Log these 3 things for every RAG answer | The passages found, the passages kept, and the final prompt: with these you can replay a wrong answer. | Ghi lại đoạn tìm được, đoạn giữ lại và prompt cuối: đủ để dò lại một câu trả lời sai.
[points Log three things | The passages found, with their rank | The passages kept | The final prompt]
Host: So here is what I take from this.
Host: Before you change the model, find the rank of the right passage.
Host: And log three things for every answer.
Host: The passages that were found, the ones you kept, and the final prompt.
Host: With those three, you can replay a wrong answer a week later.
Host: Without them, you can only guess which step broke.
[points The limit | You must know which page is right | It explains one wrong answer | It doesn't say how often the bot is wrong | For that: a test set, and recall at k]
Host: There is a limit. You must know which page is the right one.
Host: And the checks explain one wrong answer, not how often it happens.
Host: For that, you need a test set, and a metric like recall at k.
[points Your turn | The bot gives last year's price | The source page has the new price | Which check comes first?]
Host: Last question, for you. The bot gives last year's price.
Host: The source page has the new one. Which check do you look at first?
Host: Look at check 2 first. The index may hold an old copy.
Host: If the copy is current, keep walking, down to check 6.
Host: Both scripts and the fact check are linked in the description.
Host: The voice you heard is my own voice, cloned by a local AI model.
