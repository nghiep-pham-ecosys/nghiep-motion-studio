# Fact check: Code Review Comments in English: Clear, Not Rude

Reviewed-by:
Date: 2027-01-06
Narration: d96cb92dc545
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit 964d5a4; the narration is unchanged)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent checked every line
the same day. The opinion lines wait for Nghiep.

Every page below was opened on 2026-12-28.

Read these first:

- The rule about the three token fields is real, and the merged hook of ecosys pull request 185 adds all three. The team, the change, the mistake in it and the
  review are made up. Nobody made this mistake in that pull request. The opening says that the team and the review are made up.
- "Three" against "two hundred thousand" is the toy example of the lab-to-prod post of 2027-01-06 (3 and 212,003), not a measurement.
- This is a short lesson without the IELTS parts. The gate window is 9-15 minutes. The builder plans about 757 seconds.
- Not repeated from earlier word lists: the lists of all 27 earlier lessons were compared on 2026-12-28, 2027-01-05 included. "Fair point" and "to push back"
  (2026-12-30) are close in topic, and are not used here.
- Written for this lesson, with no earlier source: the dialogue, the model answer and the follow-up.

- [x] a nit: "lỗi vặt, góp ý nhỏ"; example "This is just a nit, but the name is a bit long." - source: https://en.wiktionary.org/wiki/nit ("A minor shortcoming; the object of a nitpick") and https://google.github.io/eng-practices/review/reviewer/comments.html ("Nit: This is a minor thing")
- [x] a must: "điều bắt buộc"; example "The test is a must before we merge." - source: https://en.wiktionary.org/wiki/must ("Something that is mandatory, required or recommended")
- [x] to overlook: "bỏ sót, không để ý thấy"; example "I think we overlooked two fields." - source: https://en.wiktionary.org/wiki/overlook ("To fail to notice")
- [x] as far as I can tell: "theo những gì tôi thấy"; example "As far as I can tell, nobody calls this function." - source: https://en.wiktionary.org/wiki/as_far_as_one_can_tell ("Alternative form of to one's knowledge") and https://en.wiktionary.org/wiki/to_one's_knowledge ("To the extent of one's limited knowledge of the facts")
- [x] to hard-code: "viết cứng giá trị vào mã"; example "The limit is hard-coded in line ten." - source: https://en.wiktionary.org/wiki/hard_code ("To build absolute and unchangeable values into a program such that they can only be changed by modifying the source code")
- [x] to address a comment: "xử lý một góp ý"; example "I've addressed all your comments." - source: https://en.wiktionary.org/wiki/address ("To direct attention towards a problem or obstacle, in an attempt to resolve it")
- [x] a follow-up: "phần làm tiếp sau đó"; example "Let's do the new name in a follow-up." - source: https://www.oxfordlearnersdictionaries.com/definition/english/follow-up_3 (the noun: "an action or a thing that continues or adds to something that was done earlier")
- [x] to be up to you: "tuỳ bạn quyết định"; example "You can keep it or change it. It's up to you." - source: https://en.wiktionary.org/wiki/up_to ("the option or decision of")
- [x] One field leaves out what is in the cache, and the docs add up three fields - source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching ("total_input_tokens = cache_read_input_tokens + cache_creation_input_tokens + input_tokens")
- [x] A warning that reads only that field stays silent - source: the same page ("`input_tokens` is typically much smaller than your total input when using caching effectively")
- [x] Say what you saw and why it matters, write about the code and not about the person, and mark what is required - source: https://google.github.io/eng-practices/review/reviewer/comments.html ("making comments about the code and never making comments about the developer"; "Explain Why"; "Label comment severity")
- [x] Listening item: LeeAnn Renninger, "The secret to giving great feedback", 4:48 long; English and Vietnamese are among the subtitle languages; from "The Way We Work" - source: https://www.ted.com/talks/leeann_renninger_the_secret_to_giving_great_feedback (read in the page data)
- [x] The listening item is about feedback in four steps - source: the transcript on the same page ("there's a four-part formula that you can use to say any difficult message well")
- [ ] Opinion of the author: "This is wrong" helps nobody, even when it is right; say what you saw, why it matters, and whether it must be fixed - source: the author; new for this lesson, close to the Google guide above. Waiting for Nghiep
- [ ] Opinion of the author: when the author of the change does not agree, say how sure you are, name your source, and offer a test, then decide together - source: the author; new for this lesson. Waiting for Nghiep
