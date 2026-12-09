# Fact check: Lab to Prod: tested against a fake, then the live record

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-09; claims checked against sources by Claude Code)
Date: 2026-12-10
Narration: fb8347bdfc0f

Source: the lab-to-prod post 2026-12-10-cloud-p4 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-10-cloud-p4/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-09; narrated by the owner's clone): nothing is ticked, so
the gate's fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.
The post folder is the lab-to-prod copy at 1b1711f (x.md left out); linkedin.py and test_publish.py are
publish/linkedin.py and tests/test_publish.py of lab-to-prod at the merge commit of PR #48 (42b357e);
publish/linkedin.py on main is unchanged since. The lines marked "by hand" hold a claim the number guard cannot
see (no number, or a number matched to a line with another meaning).

Checked by the lane on 2026-12-09: the publish record `published.json` on the lab-to-prod branch publish-state
(9742b16) has linkedin `media: document`, `comment: false` for 2026-11-30 and 2026-12-01, and `comment: true` for
the image posts 2026-11-20 to 2026-11-27 and 2026-12-02; PR #48 has three new test functions in tests/test_publish.py
(test_linkedin_pdf_goes_through_documents_and_posts_api, test_linkedin_describe_names_the_path,
test_linkedin_document_too_large_fails_before_any_call) and its body lists "Not verified" items: person-authored
document posts, the LinkedIn-Version value and the first comment on a rest/posts post. Some guard sources point at a
line with the same number in another sense ("201" for the post is test_publish.py line 54, not 45; "2.0.0" is
linkedin.py line 14 and post.md line 35); the values hold.

- [x] By hand: image posts use the older v2 ugcPosts flow; the document path is a second path on the versioned rest API, added for one week's experiment with multi-page PDF posts - source: post.md (linkedin section) and linkedin.py lines 5-13
- [x] By hand: the post folder decides the path (linkedin.pdf present: document post; absent: image post) - source: linkedin.py lines 3-9 and 40-43
- [x] By hand: the three calls (initializeUpload with the person URN as owner, PUT the bytes to the upload URL, POST /rest/posts with the document URN as content.media.id), then the first comment - source: linkedin.py lines 84-98 and 116-119; post.md
- [x] By hand: the size check runs before any call; both rest calls carry LinkedIn-Version (YYYYMM, 202610) and X-Restli-Protocol-Version 2.0.0 - source: linkedin.py lines 34, 78-82
- [x] By hand: the post id is read from the x-restli-id header (lower case, then mixed case, then the body) - source: linkedin.py line 99
- [x] By hand: the docstring says "NOT VERIFIED LIVE": no official example of a person-authored document post; fallback: remove linkedin.pdf and the image path runs again; a document post is not a carousel, organic carousels are not supported by the API - source: linkedin.py lines 15-18
- [x] By hand: the fake records every call and "answers like the real platforms do"; it answers 201 to any comments URL unless a test makes it fail - source: test_publish.py lines 31-40 and 55-56
- [x] By hand: the document test checks the calls in order (initializeUpload, PUT, rest/posts, comment) and that the record has comment true and media document - source: test_publish.py lines 212-217 and 232-233
- [x] By hand: the other two tests: describe() names the path with no HTTP call (a dry run, live=False); a 4-byte limit makes the toy PDF too large, the run returns 1 and no call goes to LinkedIn - source: test_publish.py lines 236-250
- [x] By hand: the pull request listed three items not verified live (person-authored document posts, the version value, the first comment on a rest/posts post) - source: post.md ("The pull request said what the fake left open"); PR #48 body, "Not verified"
- [x] By hand: "a document post written by a person, not a company page" explains "person-authored"; the documentation has no official example of it - source: linkedin.py lines 15-17; PR #48 body
- [x] By hand: on 30 November and 1 December both document posts went out (so a person can post a document); on both the first comment was refused; on the image posts before and after it went through - source: post.md; published.json on publish-state (9742b16), see above
- [x] By hand: the first comment is best effort: a refusal is recorded as comment false and the author adds the link by hand; tokens last 60 days and the author signs in again when the expiry warning fires - source: linkedin.py lines 20-24
- [x] By hand: the comment is in a try block; on failure the publisher records comment false, prints "post is live, first comment was refused ... add the blog link by hand" and never fails the channel - source: linkedin.py lines 112-123
- [x] By hand: an earlier test makes every comments call fail; the run still returns 0 and the record says comment false - source: test_publish.py lines 195-198
- [x] By hand: the cause of the refusal is not known; the post says so - source: post.md ("I do not know the cause yet")
- [x] By hand: the lesson (write down what is unverified when a path ships tested only against a fake, then read the first live results against that list) and "a fake answers what you told it to answer" - source: post.md (the lesson); the second sentence is the narrator's own wording (opinion)
- [x] By hand: the closing question ("when you ship against mocks, how do you track what needs a live check?") - source: post.md
- [x] The work behind the post: l2p-linkedin-document in lab-to-prod, merged 2026-11-18: A post folder with a linkedin.pdf becomes a LinkedIn document post: upload the file, then a post that carries it; a PDF over 100 MB fails before any call. Tested with a fake HTTP client only, not yet verified live. - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/48
- [x] Code card: linkedin.py lines 3-13, shown unchanged - source: linkedin.py:3
- [x] Code card: linkedin.py lines 15-18, shown unchanged - source: linkedin.py:15
- [x] Code card: linkedin.py lines 77-87, shown unchanged - source: linkedin.py:77
- [x] Code card: linkedin.py lines 89-99, shown unchanged - source: linkedin.py:89
- [x] Code card: linkedin.py lines 34-36, shown unchanged - source: linkedin.py:34
- [x] Code card: test_publish.py lines 31-36, shown unchanged - source: test_publish.py:31
- [x] Code card: test_publish.py lines 48-56, shown unchanged - source: test_publish.py:48
- [x] Code card: test_publish.py lines 212-217, shown unchanged - source: test_publish.py:212
- [x] Code card: test_publish.py lines 232-233, shown unchanged - source: test_publish.py:232
- [x] Code card: test_publish.py lines 245-250, shown unchanged - source: test_publish.py:245
- [x] Code card: linkedin.py lines 20-24, shown unchanged - source: linkedin.py:20
- [x] Code card: linkedin.py lines 112-123, shown unchanged - source: linkedin.py:112
- [x] Code card: test_publish.py lines 195-198, shown unchanged - source: test_publish.py:195
- [x] "It is part 4 of my Cloud and DevOps notes." (intro-5) - source: 4 at post.md:47
- [x] "3 tests, with a fake HTTP client." (intro-7) - source: 3 at post.md:11
- [x] "Live, 2 of 2 PDF posts were published." (intro-8) - source: 2 at post.md:11
- [x] "And 0 of 2 first comments were accepted." (intro-9) - source: 0 at post.md:11, 2 at post.md:11
- [x] "A PDF can have at most 100 MB and 300 pages." (two-paths-11) - source: 100 at linkedin.py:13, 300 at linkedin.py:13
- [x] "A PDF over 100 MB fails here, before any call is made." (three-calls-8) - source: 100 at work.yaml (l2p-linkedin-document):5
- [x] "And X-Restli-Protocol-Version, 2.0.0." (three-calls-11) - source: 2.0 at post.md:35
- [x] "Here it is: 202610, in the form year and month." (three-calls-18) - source: 202610 at linkedin.py:34
- [x] "And the size limit, 100 times 1024 times 1024 bytes." (three-calls-19) - source: 100 at post.md:75, 1024 at linkedin.py:36
- [x] "3 new tests" (the-tests panel) - source: 3 at post.md:11
- [x] "The pull request came with 3 new tests." (the-tests-1) - source: 3 at post.md:11
- [x] "For the post, it returns 201 and a post id." (the-tests-10) - source: 201 at test_publish.py:45
- [x] "Any call to a comments URL gets 201." (the-tests-12) - source: 201 at test_publish.py:56
- [x] "The test sets the limit to 4 bytes, so the toy PDF is too large." (the-tests-26) - source: 4 at test_publish.py:247
- [x] "The run returns 1, a failure." (the-tests-27) - source: 1 at test_publish.py:249
- [x] "30 November: a document post, live" (the-live-record panel) - source: 30 at post.md:39
- [x] "1 December: a document post, live" (the-live-record panel) - source: 1 at post.md:39
- [x] "On 30 November and 1 December, the two document posts went out." (the-live-record-2) - source: 30 at post.md:39, 1 at post.md:39
- [x] "Published: 2 of 2" (the-live-record panel) - source: 2 at post.md:11
- [x] "First comments accepted: 0 of 2" (the-live-record panel) - source: 0 at post.md:11, 2 at post.md:11
- [x] "2 of 2 published." (the-live-record-7) - source: 2 at post.md:11
- [x] "0 of 2 first comments." (the-live-record-8) - source: 0 at post.md:11, 2 at post.md:11
- [x] "Tokens last 60 days, and the author signs in again when the warning fires." (when-the-comment-fails-2) - source: 60 at linkedin.py:20
- [x] "3 tests passed with a fake HTTP client" (recap panel) - source: 3 at post.md:11
- [x] "The pull request listed 3 items not verified live" (recap panel) - source: 3 at post.md:11
- [x] "Live: 2 of 2 posts and 0 of 2 first comments" (recap panel) - source: 2 at post.md:11, 0 at post.md:11
- [x] "The publisher passed 3 tests, all with a fake HTTP client." (recap-3) - source: 3 at post.md:11
- [x] "Live, 2 of 2 document posts went out, and 0 of 2 first comments." (recap-5) - source: 2 at post.md:11, 0 at post.md:11
