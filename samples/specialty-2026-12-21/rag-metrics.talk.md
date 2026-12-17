<!-- Talk file of the narrated specialty explainer for the study lesson rag-metrics.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-21/rag-metrics.md --talk samples/specialty-2026-12-21/rag-metrics.talk.md -->
Title: Recall@k, Precision@k and MRR for RAG, worked by hand
Job: en-2026-12-21-rag-metrics-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Recall@k, Precision@k and MRR for RAG can disagree about the same search. My fix moved the right chunk from rank 14
  to rank 4: recall@3 stayed at 0, and recall@5 went from 0 to 1.
Bullets:
- A real search fix, and three numbers that disagree about it
- Recall@k, Precision@k and reciprocal rank, worked by hand on two short lists
- A short Python script, and the output it printed
- Why 0.71 and 0.33 can describe the same three questions
- My choice for RAG, and what it costs
SummaryVI: Recall@k, Precision@k và MRR có thể nói khác nhau về cùng một bộ tìm kiếm. Mình sửa một chỗ, đoạn đúng từ
  hạng 14 lên hạng 4. Recall@3 vẫn bằng 0, còn recall@5 từ 0 lên 1. Video tính tay từng chỉ số, chạy code Python, và
  giải thích vì sao nên chọn k bằng số đoạn bạn thật sự gửi cho model.
Sources:
- Introduction to Information Retrieval, precision and recall: https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-unranked-retrieval-sets-1.html
- Introduction to Information Retrieval, ranked results: https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-ranked-retrieval-results-1.html
- Mean reciprocal rank: https://en.wikipedia.org/wiki/Mean_reciprocal_rank
- The course module behind the real run: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/tree/main/en/modules/04-rag

## From rank 14 to rank 4
Short: Rank 14 to rank 4. Is the search fixed? | One metric says nothing changed, another says it is perfect, and both are right. | Từ hạng 14 lên hạng 4: một chỉ số nói chưa đổi gì, một chỉ số nói hoàn hảo.
[chart Rank of the right chunk (lower is better) | max 28 | Before the fix = 14 (14 of 28) | After the fix = 4 (4 of 28)]
Host: My search put the right chunk at rank 14, out of 28.
Host: I changed one thing, and it moved up to rank 4.
Host: So is the search fixed?
[chart After the fix, three metrics | max 1 | Recall at 3 = 0 (0.00) | Recall at 5 = 1 (1.00) | Reciprocal rank = 0.25 (0.25) | note Before the fix: 0.00, 0.00 and 0.07]
Host: Recall at 3 says: nothing changed. It was zero, and it is still zero.
Host: Recall at 5 says: perfect. It went from zero to one.
Host: And the reciprocal rank says: a bit better, from 0.07 to 0.25.
Host: Same search, same fix, three different stories.
Host: All three are correct. They answer different questions.
[output handbook_run.txt 1-8 hl 1-1, 5-5 | The real run: BM25 on a handbook in Vietnamese]
Host: This is the real run. It comes from a course module that I wrote.
Host: Line 1 is before the fix, and line 5 is after it.
[points What I changed | A made-up handbook: 7 pages, cut into 28 chunks | The question: how often to calibrate a pH meter | Only the page title says "calibrate" | The fix: copy the title and section name into each chunk | Still not rank 1: "how often" is not "frequency"]
Host: The handbook is made up. It has 7 pages, cut into 28 chunks.
Host: The question asks how often to calibrate a pH meter.
Host: The right chunk never says "calibrate". Only the page title does.
Host: So the fix was to copy the title and the section name into each chunk.
Host: It is still not rank 1. The question says "how often".
Host: The handbook says "frequency", and BM25 matches words, not meaning.
Host: Today I work out each metric by hand, then in Python.
Host: And at the end I tell you which one I trust for RAG, and why.

## One list, three questions
Short: Precision, recall, reciprocal rank in 50 seconds | Three questions you can ask about one list of search results. | Ba câu hỏi cho cùng một danh sách kết quả tìm kiếm.
[flow What we measure | question -> search -> top k results -> the model reads them]
Host: A search returns a list, with the best result first.
Host: The letter k is how many results you look at, from the top.
[points Three questions about the top k | Precision: how much of this list is useful? | Recall: how much of what exists did we find? | Reciprocal rank: how far down is the first useful result? | source Introduction to Information Retrieval, and the MRR article]
Host: Precision asks: how much of this list is useful?
Host: Take the relevant results in the top k, and divide by k.
Host: Recall asks: how much of what exists did we find?
Host: The top is the same. But you divide by all the relevant passages there are.
Host: So for recall, you must know how many relevant passages exist.
Host: Reciprocal rank asks: how far down is the first useful result?
Host: It is 1 divided by that rank. Rank 1 gives 1, and rank 2 gives a half.
Host: If there is no useful result at all, it is zero.
[points MRR: three questions | Question 1, first hit at rank 2: 0.5 | Question 2, first hit at rank 1: 1 | Question 3, no hit at all: 0 | Mean: 1.5 divided by 3 = 0.50]
Host: Average it over many questions, and you get MRR, the mean reciprocal rank.
Host: Say the first hit is at rank 2, then at rank 1, and then nowhere.
Host: That gives one half, one, and zero. The mean is 0.50.
Host: MRR ignores everything after the first hit. Remember that for later.

## Two lists, by hand
Short: Which search would you ship for RAG? | List A finds all three passages, list B puts one on top, and the metrics pick different winners. | Danh sách A tìm đủ ba đoạn, danh sách B có đoạn đúng ở hạng 1: chỉ số chọn hai bên khác nhau.
[points One question, 3 relevant passages exist | List A: no, YES, YES, no, YES | List B: YES, no, no, no, no]
Host: Here is a made-up example, small enough to do in your head.
Host: For this question, 3 relevant passages exist in the collection.
Host: List A has a miss first, then two hits, a miss, and a hit.
Host: List B has a hit at the top, and then nothing useful.
Host: Pause here if you want to work it out yourself.
[points List A: no, YES, YES, no, YES | Precision at 5: 3 of 5 = 0.60 | Recall at 5: 3 of 3 = 1.00 | Reciprocal rank: first hit at rank 2 = 0.50]
Host: List A first. Precision: 3 of the 5 results are relevant, so 0.60.
Host: Recall: it found 3 of 3, so that is a full 1.
Host: Reciprocal rank: the first hit is at rank 2, so one half.
[points List B: YES, no, no, no, no | Precision at 5: 1 of 5 = 0.20 | Recall at 5: 1 of 3 = 0.33 | Reciprocal rank: first hit at rank 1 = 1.00]
Host: Now list B. Precision: 1 of 5, so 0.20.
Host: Recall: it found 1 of 3, so 0.33.
Host: And the reciprocal rank is 1, because the first result is a hit.
Host: So MRR would pick list B. Recall would pick list A.
Host: Which one is better? That depends on who reads the list.
[points Who reads the list? | A person in a search box: often stops at the first good link | A RAG model: reads every passage you send]
Host: A person in a search box often stops at the first good link.
Host: For that person, list B is fine.
Host: A RAG model is different. It reads every passage you send.
Host: And it can only ground its answer in those passages.

## The same thing in Python
Short: Recall@k is one line of Python | The whole difference between precision and recall is the number you divide by. | Precision và recall chỉ khác nhau ở số mà bạn chia.
[code retrieval_metrics.py 10-19 | retrieval_metrics.py: three small functions]
Host: The code is short. Each result is a true or a false.
Host: Recall sums the hits in the top k, and divides by relevant.
Host: Precision has the same sum, but it divides by k.
Host: That is the whole difference between the two.
Host: The last one, reciprocal_rank, stops at the first hit.
Host: And if there is no hit, it returns zero.
[output retrieval_metrics.expected 1-7 | What the script printed]
Host: I ran it, and this is the output.
Host: List A and list B match the numbers we did by hand.
Host: Below them is my handbook, before and after the fix.
Host: There is only one right chunk for that question.
Host: So recall is a yes or no question here. Is the chunk in the top k?
Host: At rank 4, it misses the top 3, and it makes the top 5.
[points Which k? | The app sends 3 chunks: the fix changed nothing | The app sends 5 chunks: the fix is everything | Set k to the number of chunks you send]
Host: If my app sends 3 chunks, the model still never sees the answer.
Host: If it sends 5 chunks, the model gets it.
Host: The search is the same in both cases. Only the cut is different.
Host: So the k in your report is not a free choice.
Host: Set it to the number of chunks that you really send.

## The average that hides two failures
Short: 0.71 or 0.33? Same search, same results | Put all passages in one pot and the score looks fine, while two of three users got nothing. | Gộp hết các đoạn thì điểm trông ổn, trong khi hai trên ba người hỏi không được gì.
[output retrieval_metrics.expected 9-14 | Three made-up questions]
Host: One question is only an anecdote. You need a test set.
Host: And there is a trap in the average. Look at these three questions.
Host: Question one has 5 relevant passages, and the search found all 5.
Host: Questions two and three have one each, and the search missed both.
[chart Recall at 5 over the same three questions | max 1 | All passages in one pot = 0.71 (0.71) | Average per question = 0.33 (0.33)]
Host: Put all passages in one pot, and you get 5 of 7. That is 0.71.
Host: Score each question first, then average, and you get 0.33.
Host: Two of the three users got nothing.
Host: The 0.71 hides that, because one easy question has most of the passages.
Host: So score each question on its own, then take the average.
[points Two more traps | One relevant passage: precision at 5 can't pass 0.20 | 10 relevant passages: recall at 5 stops at 0.50 | Write the counts next to the score]
Host: Two more traps before you compare scores.
Host: With one relevant passage, precision at 5 can never pass 0.20.
Host: Even a perfect search gets 0.20. So don't panic when you see it.
Host: And with 10 relevant passages, recall at 5 stops at 0.50.
Host: That's why I write the counts next to the score, like 3 of 3.

## A small test set of your own
Short: A small RAG test set of your own | Real questions, the right passages marked by hand, and one script that you run after every change. | Câu hỏi thật, đoạn đúng đánh dấu bằng tay, và một script chạy lại sau mỗi lần sửa.
[points A small test set | Write down questions that people really ask | Mark every passage that answers each one | Add a few questions with no answer, and score them apart | Run the script after each change]
Host: So how do you get these numbers for your own search?
Host: Write down questions that people really ask, in their own words.
Host: Not questions that you copy from the document. Those are too easy.
Host: For each one, read the collection, and mark every passage that answers it.
Host: This is the slow part, and it matters most.
Host: If you forget to mark a passage, a good result counts as a miss.
Host: Add a few questions that have no answer in your collection.
Host: Recall makes no sense there, because you would divide by zero.
Host: So score them apart. The right result is: I don't know.
Host: Then run the script after each change, and compare question by question.
Host: The average tells you if it is better. The list tells you for whom.

## What I take from this
Short: My pick for RAG: recall first | For RAG I look at recall first, with k set to the chunks I send. | Với RAG, mình xem recall trước, với k bằng số đoạn gửi cho model.
[points My choice for RAG | I would ship list A | Recall at k first, with k = the chunks I send | The limit: 2 useless passages go along | Next: same recall, better order]
Host: Here is my own opinion.
Host: For RAG, I would ship list A.
Host: It gives the model all 3 passages. List B gives it one.
Host: If the answer needs the other two, no prompt can bring them back.
Host: So I look at recall first, with k set to the chunks I send.
Host: There is a limit. List A also sends 2 useless passages.
Host: They take up space, and they can distract the model.
Host: So the next step is to keep the recall, and improve the order.
Host: For a search box, I would choose differently. There, MRR fits better.
Host: So please don't copy my choice. Ask who reads your list, and how far down.

## Check yourself
Short: Recall at 10 and precision at 10: try it | 4 relevant passages exist, and 3 of them are in the top 10. | Có 4 đoạn liên quan, 3 đoạn nằm trong top 10: recall và precision là bao nhiêu?
[points Question | 4 relevant passages exist | 3 of them are in the top 10 | Recall at 10? Precision at 10?]
Host: One question for you. For some query, 4 relevant passages exist.
Host: Your search has 3 of them in the top 10. What are recall and precision?
[points Answer | Recall at 10: 3 of 4 = 0.75 | Precision at 10: 3 of 10 = 0.30]
Host: Recall is 3 of 4, so 0.75.
Host: Precision is 3 of 10, so 0.30.
[points A second question | The app sends 4 chunks to the model | Which k goes into the report?]
Host: And one more. Your app sends 4 chunks to the model.
Host: A colleague reports recall at 10. What is wrong with that?
Host: It counts passages that the model never gets. So report recall at 4.
[points Keep these | Precision divides by k | Recall divides by everything that is relevant | MRR looks at the first hit only | Score each question, then average]
Host: Keep this: precision divides by k.
Host: Recall divides by everything that is relevant.
Host: MRR looks at the first hit only.
Host: And my fix? At rank 4, it works if I send 5 chunks, and not if I send 3.
Host: The script and the fact check are linked in the description.
Host: The voice you heard is my own voice, cloned by a local AI model.
