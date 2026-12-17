# Fact check: Explain RAG to a Non-Technical Manager in English

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-22
Narration: cc8926a2fb5a

Draft of 2026-12-17. No claim is ticked until a person has checked it and written a name after `Reviewed-by:`.
The numbers are copied from the specialty video of the day before (specialty-2026-12-21, recall@k); the specialty video of the
same day (rag-debug) has the same idea, look at the search before the model.

Every page below was opened on 2026-12-17.

Read these first:

- The help bot, the manager, Example Co and the three test questions are MADE UP, as in the specialty video. The story says
  "The company and its test are made up", and the Vietnamese summary says it too.
- The picture (an assistant, a desk, five pages) is new, written for this lesson. It assumes that the app sends 5 passages.
- 0.71 is read as "seventy-one percent" and 0.33 as "thirty-three percent" in the follow-up; recall is a fraction, so this is
  allowed. (A similarity score is not a percentage: that is the topic of the specialty video of 23/12.)
- Written for this lesson, with no earlier source: the story, the model answer, the follow-up, all IELTS answers and the essay.

- [x] in plain English: "nói bằng lời dễ hiểu"; example "In plain English, the bot never saw the right page." - source: https://en.wiktionary.org/wiki/plain_English ("English that does not use any jargon or technical or scientific terminology")
- [x] jargon: "từ chuyên môn, người ngoài khó hiểu"; example "To my manager, 'recall at five' is jargon." - source: https://en.wiktionary.org/wiki/jargon ("A technical terminology unique to a particular subject")
- [x] to go over someone's head: "quá khó, nghe không hiểu"; example "My first answer went over her head." - source: https://en.wiktionary.org/wiki/go_over_someone%27s_head ("To escape someone's comprehension")
- [x] to look something up: "tra cứu"; example "The bot looks up the answer in our documents." - source: https://en.wiktionary.org/wiki/look_up ("To obtain information about something from a reference book")
- [x] to make it to: "tới được"; example "The right page never made it to the model." - source: https://en.wiktionary.org/wiki/make_it ("To succeed in doing something, for example in reaching a place")
- [x] two out of three: "hai trên ba"; example "It missed the page for two out of three questions." - source: https://en.wiktionary.org/wiki/out_of ("Taken from among; expressing a fraction of (a larger number)")
- [x] to boil down to: "tóm lại chỉ là"; example "It boils down to one question: did we find the page?" - source: https://en.wiktionary.org/wiki/boil_down ("To become reduced (to the most central elements...)")
- [x] to put it another way: "nói cách khác"; example "To put it another way, the search failed, not the writing." - source: https://en.wiktionary.org/wiki/to_put_it_another_way ("in other words")
- [x] roughly speaking: "nói đại khái"; example "Roughly speaking, recall is how much of the useful text we found." - source: https://en.wiktionary.org/wiki/roughly_speaking ("Not being totally accurate (used as a phrase to specify)")
- [x] the bottom line: "điều quan trọng nhất"; example "The bottom line is: fix the search first." - source: https://en.wiktionary.org/wiki/bottom_line ("The summary or result; the most important information")
- [x] Recall is how much of the relevant text was found - source: https://en.wikipedia.org/wiki/Precision_and_recall ("the fraction of relevant instances that were retrieved")
- [x] Recall at 5 is 0.33 as the average of three questions: all 5 relevant pages found for the first, none for the other two - source: samples/specialty-2026-12-21/retrieval_metrics.expected, the second table (Q1 5 of 5, Q2 0 of 1, Q3 0 of 1, average 0.33)
- [x] 71 %: the same three questions with all pages in one pot, 5 of 7 - source: samples/specialty-2026-12-21/retrieval_metrics.expected ("all passages in one pot: 0.71")
- [x] A bigger model can't read a page that the search did not find - source: samples/specialty-2026-12-22/rag-debug.md ("A later step cannot repair an earlier one"; "A bigger model would repeat the same wrong port")
- [x] Three questions are too few to be sure - source: samples/specialty-2026-12-21/rag-metrics.md ("One question is an anecdote") and the author's own judgement
- [x] Part 2: I wrote a small course module on this topic, with a made-up handbook and a search - source: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/tree/main/en/modules/04-rag and samples/specialty-2026-12-22/rag-debug.talk.md ("It comes from a course module that I wrote")
- [x] Listening item: the talk is about 4 min long and has English and Vietnamese subtitles - source: https://www.ted.com/talks/melissa_marshall_talk_nerdy_to_me (page data: PT04M17S, languages en and vi, opened 2026-12-17)
- [x] Opinion of the author: Fix the search first, and talk about a bigger model after that - source: the author's own view
- [x] Opinion of the author: Show a manager the number that counts each question once (33 %), not the number that counts pages (71 %) - source: the author's own view
- [x] IELTS Speaking Part 2: one minute to prepare, then up to 2 minutes of speaking (the sample takes about 1 minute, and the Vietnamese line on screen says so) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes; the sample has 256 words; the criteria named on screen - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] "This sample aims at band 7" is an aim; no examiner graded it. The other IELTS answers and the essay hold general opinions and no facts to check - source: none, new text
