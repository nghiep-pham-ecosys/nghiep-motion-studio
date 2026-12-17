# Fact check: Year-End Review English: What You Shipped and Learned

Reviewed-by:
Date: 2026-12-25
Narration: 81cbd27b8e54

Draft by the lane on 2026-12-17. Nothing is ticked, so the gate stops until a person checks each claim, ticks it and writes a
name after `Reviewed-by:`. The facts are copied from three project videos of the week: explainer-2026-12-25 (the drum), -21 (the check) and -24 (the late
job). The lane opened process-sim-lab pull request 35 and lab-to-prod pull requests 33 and 41 again on 2026-12-17.

Every page below was opened on 2026-12-17. A path `samples/explainer-...` or `samples/specialty-...` of 21 to 25 December is on
the branches of the other two lanes until they are merged.

Read these first:

- The review, the manager and Example Co are made up; the projects are real. The lesson says both. No salary, no employer.
- Please confirm as your own plans: "I want to print both numbers" (the drum) and "I want to count a full month before I call it
  done" (both are in the project videos as opinions), and the half day after one month in the follow-up (NEW).
- NEW TEXT to read as such: the model answer, the follow-up, all IELTS answers (also "I write one line whenever I finish
  something", from the work ledger) and the essay.
- The drum is an example with illustrative inputs, and the library is a study project, not a design tool.

- [ ] to ship: "làm xong và đưa ra dùng"; example "Pick one thing that you shipped." - source: https://en.wiktionary.org/wiki/ship ("To release (a product, not necessarily physical) to vendors or customers; to launch")
- [ ] a highlight: "điểm nổi bật"; example "My highlight is a small change from November." - source: https://en.wiktionary.org/wiki/highlight ("An especially significant or interesting detail or event or period of time")
- [ ] looking back: "nhìn lại"; example "Looking back, I stopped measuring too early." - source: https://en.wiktionary.org/wiki/look_back ("To think of (past events) in retrospect (in hindsight)")
- [ ] in hindsight: "giờ nghĩ lại mới thấy"; example "In hindsight, I asked only half of the question." - source: https://en.wiktionary.org/wiki/in_hindsight ("Denoting coming to an understanding of the full nature of an event after it has already occurred")
- [ ] to turn out: "hoá ra"; example "The drum turned out to be too small." - source: https://en.wiktionary.org/wiki/turn_out ("To end up; to result")
- [ ] to fall short: "chưa đạt"; example "The fix fell short on eleven mornings." - source: https://en.wiktionary.org/wiki/fall_short ("To be less satisfactory than expected; to be inadequate or insufficient")
- [ ] to take credit for: "nhận công về"; example "Take credit for your own part." - source: https://en.wiktionary.org/wiki/take_credit ("To accept or acknowledge approval, praise, recognition for something")
- [ ] room for improvement: "chỗ còn làm tốt hơn được"; example "There is room for improvement in my tests." - source: https://en.wiktionary.org/wiki/room ("Opportunity or scope (for something, or to do something)")
- [ ] to carry over: "chuyển sang (kỳ sau)"; example "One task will carry over into January." - source: https://en.wiktionary.org/wiki/carry_over ("To transfer (something) to a later point in time")
- [ ] to set a goal: "đặt mục tiêu"; example "Set a goal that you can check." - source: https://en.wiktionary.org/wiki/goal ("A result that one is attempting to achieve")
- [ ] The library can write the size of a drum into its result file; merged in November - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/35 (merged 2026-11-25, "now carries a `sizing` block per unit")
- [ ] For the gas the drum is 21 cm wide (20.6) - source: samples/explainer-2026-12-25/drum_demo.expected:3
- [ ] The liquid would fill it in 58 seconds; 5 minutes of liquid in the lower half need 45 cm - source: samples/explainer-2026-12-25/drum_demo.expected:10-11
- [ ] The tests were green; the liquid was not checked - source: samples/explainer-2026-12-25/flash-drum.md ("Its 10 tests for this unit pass"; "the liquid hold-up is not checked")
- [ ] Model answer: the check on the content plan, none of the 66 planned posts passed - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/41
- [ ] Model answer: the late job, a fix that worked three mornings in a row, and one month later 11 of 26 mornings late - source: samples/explainer-2026-12-24/mornings.expected:2 and :7
- [ ] Part 2: twice the gas needs a drum about 1.4 times as wide - source: samples/explainer-2026-12-25/drum_demo.expected:5 (29.1 / 20.6 = 1.41)
- [ ] Part 2: a pizza with twice the area is not twice as wide - source: geometry: the width grows with the square root of the area, 1.41 times
- [ ] Listening item: the chapters from "End of Year Reviews Focus on Two Things" (02:05) to "Concisely Capture Impact" (05:33 to 06:49); 15 min in all - source: https://dev.to/goobar-podcast/how-to-prepare-for-yearly-performance-reviews-as-a-software-engineer and https://www.youtube.com/watch?v=IpFT6gW1w8E (both opened 2026-12-17)
- [ ] IELTS Speaking Part 2: one minute to prepare, then up to 2 minutes of speaking (the sample takes about 1 minute, and the Vietnamese line on screen says so) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [ ] IELTS Writing Task 2: at least 250 words in about 40 minutes; the sample has 256 words; the criteria named on screen - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- [ ] "This sample aims at band 7" is an aim; no examiner graded it. The other IELTS answers and the essay hold general opinions and no facts to check - source: none, new text
