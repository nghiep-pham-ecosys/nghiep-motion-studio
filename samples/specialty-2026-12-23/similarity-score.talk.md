<!-- Talk file of the narrated specialty explainer for the study lesson similarity-score.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-23/similarity-score.md --talk samples/specialty-2026-12-23/similarity-score.talk.md -->
Title: Cosine similarity vs dot product: why 0.86 is not 86%
Job: en-2026-12-23-similarity-score-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Cosine similarity vs dot product, and why a score of 0.86 is not 86%. In a small test, two collections had the same
  median score, 0.86, and the first hit was right 100% of the time in one and 69% in the other.
Bullets:
- A vector search that mixed two models, with no error message
- Dot product and cosine on paper: the same vectors, two winners
- The same score, 0.86, with two very different hit rates
- A small manifest that stops the search before it goes wrong
- How to turn a score into a percentage you can show
SummaryVI: Điểm 0,86 là độ giống nhau giữa hai vector, không phải 86% chắc đúng. Mình thử trên dữ liệu giả lập, hai kho
  cùng điểm trung vị 0,86 nhưng kết quả đầu đúng 100% ở kho này và 69% ở kho kia. Video so cosine với tích vô hướng, và
  chỉ ra lỗi dùng lẫn hai model mà chương trình không báo gì.
Sources:
- scikit-learn, cosine similarity: https://scikit-learn.org/stable/modules/metrics.html
- FAISS wiki, metric types and distances: https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances
- Sentence Transformers, pretrained models: https://sbert.net/docs/sentence_transformer/pretrained_models.html
- scikit-learn, probability calibration: https://scikit-learn.org/stable/modules/calibration.html

## No error, one answer in five gone
Short: No crash, and 1 in 5 answers was gone | The index came from one model and the questions from another, and the shapes still matched. | Kho dùng một model, câu hỏi dùng model khác, kích thước vẫn khớp nên không báo lỗi.
[chart Recall at 5: is the right passage in the top 5? | max 1 | Index and questions: one model = 1 (1.00) | Questions from another model = 0.79 (0.79)]
Host: The search index came from one model.
Host: The questions came from another one. Nothing crashed.
Host: And about one answer in five was gone.
[output score_check.expected 4-6 | score_check.py, test 2]
Host: This is the output of a small script, with random data.
Host: With one model, every question finds its passage. Recall is 1.00.
Host: With model 2 for the questions, recall falls to 0.79.
Host: Look at the shape. Both times it is 300 by 64.
Host: So every size check passes. The sizes fit, but the vectors don't belong together.
[flow A quiet failure | index from model 1 -> model is upgraded -> questions from model 2 -> same size, no error -> worse answers]
Host: How can that happen? Very easily.
Host: The index was built months ago. Then somebody upgrades the model.
Host: The new version also gives 64 numbers, so the code keeps running.
Host: Nobody sees an error. The answers just get worse.
[points One more number in that table | Right model: median top score 0.86 | A search page shows it as "86% sure" | Is that true?]
Host: And there is one more number in that table: the score.
Host: With the right model, the median top score is 0.86.
Host: Some search pages would show that as 86% sure.
Host: That is wrong, and I'll show you why with a second test.
Host: But first, where does such a score come from?

## Two arrows on paper
Short: Same vectors, two different winners | Dot product picks the long vector, cosine picks the one that points the same way. | Tích vô hướng chọn vector dài, cosine chọn vector cùng hướng.
[flow From text to score | a text -> an embedding model -> a vector -> compare two vectors -> a score]
Host: An embedding model turns a text into a list of numbers.
Host: That list is a vector. You can draw a short one as an arrow.
Host: A search compares the arrow of the question with the arrow of each passage.
[points The question is [3, 4] | Passage a = [6, 8]: same direction | Passage b = [20, 0]: another direction, but long]
Host: Let's do it on paper, with only two numbers per vector.
Host: The question is 3, 4.
Host: Passage a is 6, 8. It points in exactly the same direction.
Host: Passage b is 20, 0. It points somewhere else, but it is long.
[points Dot product: multiply, then add | a: 3 x 6 + 4 x 8 = 18 + 32 = 50 | b: 3 x 20 + 4 x 0 = 60 | Winner: b]
Host: The dot product multiplies the numbers in pairs, and adds them up.
Host: For a, that is 18 plus 32, so 50.
Host: For b, it is 60. So the dot product puts b first.
Host: It wins because it is long, not because it fits better.
[points Cosine: divide by both lengths | a: 50 / (5 x 10) = 1.00 | b: 60 / (5 x 20) = 0.60 | Winner: a]
Host: Cosine takes the same result, and divides it by both lengths.
Host: Now a gets 1.00, the best possible score.
Host: And b gets 0.60. So cosine puts a first.
Host: The same vectors, and a different winner.
Host: Is the dot product wrong, then? No. Some models are trained for it.
Host: So use the metric that the docs of your model ask for.
[points When are they equal? | Normalised: every vector has length 1 | Then dot product = cosine | Normalise both sides, the index and the question | source scikit-learn docs and FAISS wiki]
Host: When do the two agree? When every vector has length 1.
Host: That is called normalised. Then the dot product is the cosine.
Host: But you have to do it on both sides, the index and the question.
Host: And you have to know if your model already does it for you.
Host: Its docs should say so. If not, measure the length of one vector.

## The same 0.86, twice
Short: 0.86 was right 100% of the time. Then 69%. | The score stayed the same, and only the collection changed. | Điểm vẫn vậy, chỉ kho tài liệu thay đổi.
[code score_check.py 48-52 | score_check.py: how the test is built]
Host: Back to the score, and to the test. This is how it's built.
Host: The passages are 300 random vectors.
Host: The questions are the same vectors with some noise added.
Host: So question 7 belongs to passage 7, and every right answer is known.
Host: A model here is only a random matrix that maps them to 64 numbers.
Host: And model_2 is model_1 with a lot of noise on top.
Host: That is not a real embedding model. But it is enough to show the trap.
[output score_check.expected 7-9 | score_check.py, test 3]
Host: Now the second test.
Host: The same model, the same kind of questions, and two collections.
Host: The first one has 300 different pages.
Host: The second one has 150 pages, and each page exists in 2 versions.
Host: Think of an old price list and a new one. Almost the same text.
[chart How often is the first hit right? | max 100 | 300 different pages = 100 (100%) | 150 pages, 2 versions = 69 (69%) | note The median top score is 0.86 in both]
Host: The median top score is 0.86 in both, equal to two decimals.
Host: With 300 different pages, the first hit is right 100% of the time.
Host: With 2 versions of each page, it is right only 69% of the time.
Host: So what does 0.86 tell you? How close two vectors are.
Host: It can't tell you that another page is just as close.
[points What a percentage would need | A value near 0.8 should be right about 80% of the time | That is called calibrated | A raw similarity makes no such promise | source scikit-learn docs, calibration]
Host: Close is not the same as right.
Host: A real percentage makes a promise.
Host: Of all results with a value near 0.8, about 80% should be right.
Host: That is called calibrated. A raw similarity makes no such promise.
Host: Cosine can even be negative. Try to show that as a percentage.

## A label on the index
Short: 4 facts that stop a silent search bug | Write down the model, the dimension, the normalisation and the metric, and compare them before every search. | Ghi model, số chiều, chuẩn hoá và cách tính điểm, rồi so lại trước mỗi lần tìm.
[code score_check.py 36-39 | score_check.py: the check]
Host: Now the first bug again, the one with two models.
Host: A test with one question can miss it. Most answers still look fine.
Host: You can't see it in the shape, so write it down.
Host: This function compares two small labels, key by key.
Host: One label is stored next to the index. The other comes from the query side.
Host: If they differ, it raises an error, and the search never starts.
[points What goes on the label | Model name and version | Dimension | Normalised or not | Metric: cosine or dot product]
Host: What goes on the label? The name and the version of the model.
Host: The dimension. Normalised, yes or no. And the metric.
[output score_check.expected 1-10 hl 10-10 | Version 2 against an index of version 1]
Host: Here the index was built with version 1, and the query uses version 2.
Host: The script stops and says: index and query differ in: model.
Host: The other three facts are equal, and it still stops. That is the point.
Host: A loud error is much better than a quiet drop in recall.
Host: And after a model upgrade, build the whole index again.

## From a score to a percentage
Short: How often is a score over 0.9 right? | Group the results by score and count the right ones: that number you can show. | Nhóm kết quả theo điểm rồi đếm số đúng: con số đó mới đưa cho người dùng được.
[flow How to get a real percentage | questions with known answers -> group by score -> count the right ones -> show that number]
Host: What if you want to show a percentage to your users?
Host: Then you have to measure it.
Host: Take questions where you know the right passage.
Host: Group the results by score, and count the right ones in each group.
[output score_check.expected 11-16 | score_check.py, test 5]
Host: Test 5 does that, with 2 versions of each page again.
Host: Same collection, but new questions, some clear and some vague.
Host: Over 0.9, the first hit is right 82% of the time.
Host: From 0.5 to 0.6, it is right 64% of the time.
Host: That is better than the score looks.
Host: So the group tells you more than the score itself.
Host: Look at 0.7 to 0.8. It does worse than the group below it.
Host: That is noise. Each group has only about 50 questions.
Host: So don't trust a small group. Collect more questions first.
Host: And show the size of the group next to the percentage.
Host: These counts belong to this model and this collection.
Host: If one of them changes, count again.
[points Two traps | "Ignore everything under 0.80": that cut belongs to one model | A "distance" is the other way round: smaller is better]
Host: The same goes for a fixed cut, like: ignore everything under 0.80.
Host: With another model, that cut can throw away good results.
Host: Remember, with the wrong model the median was only 0.41.
Host: And if your library returns a distance, smaller is better.

## My rule
Short: A bad percentage, but a good alarm | The score can't say how sure you are, but a sudden drop tells you that something changed. | Điểm số không nói chắc bao nhiêu phần trăm, nhưng tụt đột ngột là dấu hiệu có gì đó đã đổi.
[points What I take from this | Never print "86% confident" next to a raw score | Keep the label, and fail loudly | Log the median top score as an alarm]
Host: So this is what I take from it.
Host: I would never print "confident" next to a raw score.
Host: I would keep a label next to the index, and let the search fail loudly.
Host: But I would not throw the score away. I would log the median.
Host: With the wrong model, it fell from 0.86 to 0.41.
Host: So it's a bad percentage, and a good alarm.
[points The limits | The alarm misses some problems: still 0.86 at 69% | Random data and toy models: the size of the drop is not real | A label catches a wrong model, not a weak one | Only labelled questions show that]
Host: But it stayed at 0.86 when hits fell to 69%.
Host: So this alarm can miss a problem.
Host: Two more limits. The data is random, and the models are toys.
Host: The noise was chosen by hand. So don't expect the same drop in your system.
Host: And a label catches the wrong model, not a weak one.
Host: For that, you need questions with known answers.
[points Quick check | a = [1, 0] and b = [5, 0] | Dot product? Cosine?]
Host: A quick check. One vector is 1, 0, and the other is 5, 0.
Host: What is the dot product, and what is the cosine?
Host: The dot product is 5. The cosine is 1. They point the same way.
[points One more | The new model version has the same dimension | Can you keep the old index?]
Host: And one more. You upgrade the model, and the dimension stays the same.
Host: Can you keep the old index? No. Build it again, and update the label.
Host: The same size doesn't mean the same space.
Host: That's where this video started, with one answer in five gone.
Host: The script and the fact check are linked in the description.
Host: The voice you heard is my own voice, cloned by a local AI model.
