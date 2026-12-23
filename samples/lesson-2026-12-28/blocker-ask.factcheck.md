# Fact check: Report a Blocker in English: Ask for Help at Standup

Reviewed-by:
Date: 2026-12-28
Narration: 628a9b94e0b5

Draft of 2026-12-22. No claim is ticked until a person has checked it and written a name after `Reviewed-by:`.
The facts are copied from the project video of the same day (explainer-2026-12-28). Pull request 94, issue 93 and the
lockfile at ce2a0e0 were read again on 2026-12-22.

Every page below was opened on 2026-12-22.

Read these first:

- The alerts, the versions, the 84 files and the Babel finding are real. The standup, the team, Example Co and the
  promise "two weeks ago I said I would close all four" are made up, and the lesson says so in (c).
- "I'll revisit it next Monday" is an example of the advice, not a plan that exists. Nobody checks svgo on 4 January
  because of this lesson.
- The follow-up answer says, in the author's voice, that his override went further than planned. That was found on
  2026-12-22 (see explainer-2026-12-28, output-diff.factcheck.md). It needs his yes, together with the project video.
- Written for this lesson, with no earlier source: the dialogue, the standup, the follow-up, all IELTS answers and the
  essay.
- Monday standup angle: the lesson of 2026-12-21 was about a check that blocks a plan (good news that sounds bad). This
  one is about a blocker that you cannot fix and a decision that you need. The phrase lists do not overlap.

- [ ] upstream: "phía trên chuỗi phụ thuộc (gói hoặc nhóm mình dựa vào)"; example "The fix has to come from upstream." - source: https://en.wiktionary.org/wiki/upstream ("(open-source software) The original developers or maintainers of software")
- [ ] to depend on: "phụ thuộc vào"; example "Our blog depends on that package." - source: https://en.wiktionary.org/wiki/depend ("To be contingent or conditioned; to have something as a necessary condition")
- [ ] out of my hands: "ngoài tầm tay tôi"; example "The release is out of my hands." - source: https://en.wiktionary.org/wiki/out_of_one%27s_hands ("Out of one's control")
- [ ] to unblock: "gỡ chặn"; example "One decision would unblock me." - source: https://en.wiktionary.org/wiki/unblock ("To remove or clear a block or obstruction from"; "To free or make available")
- [ ] an ask: "một đề nghị cụ thể"; example "I have one ask for the team." - source: https://en.wiktionary.org/wiki/ask (noun: "An act or instance of asking")
- [ ] a judgment call: "việc phải tự cân nhắc, không có đáp án chắc"; example "Waiting or forcing it is a judgment call." - source: https://en.wiktionary.org/wiki/judgment_call ("Any decision or other determination based on subjective criteria")
- [ ] to weigh (A against B): "cân nhắc (A so với B)"; example "We need to weigh the risk against the wait." - source: https://en.wiktionary.org/wiki/weigh ("To determine the intrinsic value or merit of an object, to evaluate")
- [ ] to sign off on: "chính thức đồng ý"; example "Can someone sign off on waiting?" - source: https://en.wiktionary.org/wiki/sign_off ("(followed by "on") to give one's official approval to something")
- [ ] in the meantime: "trong lúc chờ"; example "In the meantime, the alerts stay open." - source: https://en.wiktionary.org/wiki/in_the_meantime ("Meanwhile")
- [ ] to revisit: "xem lại sau"; example "Let's revisit it next Monday." - source: https://en.wiktionary.org/wiki/revisit ("To reconsider or reexperience something")
- [ ] The blog had four Dependabot alerts: one for fast-xml-parser, closed on 17 December, and three medium css-what alerts that stay open - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/93 and https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/94 ("This clears one medium Dependabot alert"; "The three css-what alerts stay open")
- [ ] The fix is css-what 8.1.0 ("version eight"); svgo accepts only ^7 ("version seven"); svgo 4.1.0 was the newest release - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/93 ("The patch is 8.1.0, and the newest svgo (4.1.0) still asks for css-what ^7")
- [ ] By hand, "a package we use": the blog depends on svgo through astro 7.4.11 - source: samples/explainer-2026-12-28/why_blocked.expected:7-8
- [ ] The two options: wait until svgo moves, or force version eight (an npm override) and test again - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/93 ("it would need a forced major version. They stay open until svgo moves")
- [ ] The whole site was checked before and after the patch: all 84 files the same - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/94 ("all 84 output files are identical")
- [ ] Follow-up: on the video renderer an override was used; it was meant for one package (Remotion's pinned semver) and also gave two other packages (Babel) a new major version; nothing broke and the output matched - source: samples/explainer-2026-12-28/why_blocked.expected:10-17 and https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/92 (306 tests, SSIM mean 0.99997)
- [ ] "Last week I found" (said on 28 December): found on 22 December - source: samples/explainer-2026-12-28/output-diff.md, step 8
- [ ] Part 2 tells the same blocker in plain words ("three weak spots", "another package refused it", "I wrote down why") - source: the same sources as above
- [ ] Listening item: Heidi Grant, "How to ask for help -- and get a 'yes'" (TED Salon Brightline Initiative, recorded 2019-06-06, 11:43 long); her four rules run from 4:16 ("say the words 'I need your help'") to about 9:00 (follow up afterward) - source: https://www.ted.com/talks/heidi_grant_how_to_ask_for_help_and_get_a_yes/transcript (opened 2026-12-22; duration 703 s and subtitles in 29 languages, Vietnamese included, in the page data)
- [ ] Opinion of the author: when there is no date for the fix, give the date of the next check - source: the approved opinion of the lesson of 2026-12-24 ("Promise when people will hear from you, not that it will never happen again"), applied to a blocker. Check that it still fits
- [ ] Opinion of the author: a blocker update ends with one specific ask, made to a person - source: the approved follow-up of the lesson of 2026-12-25 ("Ask for one small thing"); the listening item says the same (be specific). Opinion: needs Nghiep's yes in the batch for this wording
- [ ] IELTS Speaking Part 2: one minute to prepare, then up to 2 minutes of speaking (the sample takes about 1 minute, and the Vietnamese line on screen says so) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- [ ] IELTS Writing Task 2: at least 250 words in about 40 minutes; the sample has 260 words; the criteria named on screen - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("at least 250 words in about 40 minutes")
- [ ] "This sample aims at band 7" is an aim; no examiner graded it. The other IELTS answers and the essay hold general opinions and no facts to check - source: none, new text
