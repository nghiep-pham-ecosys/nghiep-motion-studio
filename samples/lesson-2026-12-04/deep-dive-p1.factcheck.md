# Fact check: English for engineers: Three process models, each tested against a closed-form answer

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-03)
Date: 2026-12-04
Narration: 53ce2f36012a

DRAFT for Nghiep's review: nothing below is ticked yet, so the gate's fact-check fails until a person checks each
claim, ticks it and writes their name after `Reviewed-by:`. What the video states as fact: the meaning of each word
(the Vietnamese gloss on screen), the IELTS test format it uses, and the story's numbers from the author's own post.
The narration hash is the one `motion-studio lesson` builds from `deep-dive-p1.lesson.md`; a changed lesson or
builder makes it stale (the gate prints the new one).

Changed from the study book: the mock round's "Tell me about yourself" answer is left out (it is about the author's
own career); the lesson format has one question and one follow-up, so the video uses "How do you know your tests
would actually catch a bug?" and, as the follow-up, the STAR answer "a time a test passed but the code was wrong".
The quiz (f) and the voice-mode prompt are not part of the video. The Anki word "idealised" is left out to keep the
video under 30 minutes (11 words). The word example for "closed form" no longer reads the formula aloud. Long
sentences were split so each fits one subtitle cue. The essay gained five short sentences (one of them the concrete
example the study book suggests for band 8): the study-book essay had about 210 words, under the 250 minimum.

- [x] closed form: a formula that gives the exact answer ("công thức tính ra đáp số chính xác") - source: https://en.wikipedia.org/wiki/Closed-form_expression
- [x] exact answer: the precise answer, worked out by hand here ("đáp số chính xác (tính tay)") - source: https://dictionary.cambridge.org/dictionary/english/exact
- [x] property test: a test that checks a general property, not one value ("test kiểm một tính chất chung") - source: https://hypothesis.readthedocs.io/ (property-based testing)
- [x] to plant a bug: to put a bug in on purpose ("cố ý cài một lỗi") - source: https://dictionary.cambridge.org/dictionary/english/plant (to put something secretly)
- [x] mutation testing: changing the code on purpose to see whether the tests notice ("kiểm thử đột biến") - source: https://en.wikipedia.org/wiki/Mutation_testing
- [x] to conserve: to keep a quantity unchanged, here moles ("bảo toàn") - source: https://dictionary.cambridge.org/dictionary/english/conserve
- [x] to cancel out: to remove each other's effect ("triệt tiêu nhau") - source: https://dictionary.cambridge.org/dictionary/english/cancel-out
- [x] symmetric: the same on both sides ("đối xứng") - source: https://dictionary.cambridge.org/dictionary/english/symmetric
- [x] edge case: a case at the limit of the inputs ("trường hợp biên") - source: https://en.wikipedia.org/wiki/Edge_case
- [x] true by construction: true because of how it was built, so checking it proves nothing ("đúng theo cách dựng, nên không kiểm gì") - source: the post "Three process models, each tested against a closed-form answer" (the mole balance of the flash model)
- [x] an oracle: a source of the right answer for a test ("nguồn đáp án đúng để so") - source: https://en.wikipedia.org/wiki/Test_oracle
- [x] IELTS Speaking Part 2: one minute to prepare with a cue card, then up to two minutes of speaking - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [x] IELTS Writing Task 2: an essay of at least 250 words in about 40 minutes (the sample has 260 words) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [x] The story's numbers (five planted bugs in three models; after the reactor swap every property test still passed; X = 5/6 for the stirred tank; the unequal flash case moved from 0.2 to 0.375 and failed, the equal case still passed; two more bugs caught by one test each, both edge cases) are the author's own results - source: samples/explainer-2026-12-03/2026-12-05-deep-dive-p1/post.md and closed_form_mutations.expected
