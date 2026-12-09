<!-- Talk file of the narrated explainer for the lab-to-prod post 2026-12-10-cloud-p4 (the copy next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-10/2026-12-10-cloud-p4 --talk samples/explainer-2026-12-10/cloud-p4.talk.md -->
Title: Lab to Prod: tested against a fake, then the live record
Job: en-2026-12-10-cloud-p4-explainer
Lang: en
Narrator: Nghiep | host.png

## Intro
[image image.png | The post of the day]
Host: Hello, and welcome to Lab to Prod.
Host: Today I open one post, and the work behind it.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: The post is called: tested against a fake, then the live record.
Host: It is part 4 of my Cloud and DevOps notes.
Host: The card is a table with three rows.
Host: 3 tests, with a fake HTTP client.
Host: Live, 2 of 2 PDF posts were published.
Host: And 0 of 2 first comments were accepted.
Host: The headline: a fake client cannot see this.
[points Today | Two ways to post on LinkedIn | The document path in three calls | The tests and the fake client | What the pull request left open | The live record and the lesson]
Host: Here is the plan.
Host: First, the two ways my pipeline posts to LinkedIn.
Host: Then the new document path, in three calls.
Host: Then the tests, and the fake client they ran against.
Host: Then what the pull request said was still unverified.
Host: And at the end, what the live record showed.

## Two paths
[points The setup | A GitHub workflow posts to LinkedIn | Image posts: the older v2 ugcPosts flow | For one week: multi-page PDF posts | A second path on the versioned rest API | source post.md]
Host: My pipeline posts to LinkedIn from a GitHub workflow.
Host: Image posts use the older v2 ugcPosts flow.
Host: For one week's experiment, I wanted multi-page PDF posts.
Host: Readers can page through a PDF, like a small deck.
Host: So I added a second path, on LinkedIn's versioned rest API.
[code linkedin.py 3-13 | linkedin.py: two paths, one module]
Host: Here is the top of the publisher module.
Host: The post folder decides which path runs.
Host: No linkedin.pdf in the folder: the image path, unchanged.
Host: A linkedin.pdf in the folder: the document path.
Host: The docstring names the three calls, and the limits.
Host: A PDF can have at most 100 MB and 300 pages.
[code linkedin.py 15-18 hl 15-16 | linkedin.py: what the docstring already said]
Host: The next lines are the honest part of the docstring.
Host: Not verified live.
Host: The docs allow a person as the owner of a document.
Host: But they have no official example of a document post by a person.
Host: So the module names a way back.
Host: If LinkedIn refuses it, remove linkedin.pdf.
Host: Then the image path runs again.
Host: It also says what this is not. A document post is not a carousel.
Host: Organic carousels are not supported by the API.

## Three calls
[flow The document path | initializeUpload -> PUT the bytes -> rest/posts -> first comment]
Host: The document path is three calls, then the comment.
Host: First, initialize the upload, with my person URN as the owner.
Host: Second, put the PDF bytes to the upload URL it returns.
Host: Third, create the post, with the document URN in the content.
Host: And after the post, the blog link goes in as the first comment.
[code linkedin.py 77-87 hl 79-80 | linkedin.py: upload the document]
Host: Here are the first two calls in code.
Host: Before anything else, the size check.
Host: A PDF over 100 MB fails here, before any call is made.
Host: Both rest calls carry two headers.
Host: LinkedIn-Version, in the form year and month.
Host: And X-Restli-Protocol-Version, 2.0.0.
[code linkedin.py 89-99 hl 94-95 | linkedin.py: the post that carries it]
Host: Then the post itself.
Host: The author, the text, public visibility, the main feed.
Host: And the content: the media id is the document URN from the first call.
Host: The post id comes back in a response header.
Host: The code reads it in lower case, then in mixed case, then from the body.
Host: The version lives in one constant, so one line bumps it.
[code linkedin.py 34-36 | linkedin.py: the version and the size limit]
Host: Here it is: 202610, in the form year and month.
Host: And the size limit, 100 times 1024 times 1024 bytes.

## The tests
[points The tests | 3 new tests | All against a fake HTTP client | No call ever reaches LinkedIn | source work.yaml and test_publish.py]
Host: The pull request came with 3 new tests.
Host: All three run against a fake HTTP client.
Host: No call ever reaches LinkedIn.
Host: That is normal. You do not want a test to post on your profile.
[code test_publish.py 31-36 | test_publish.py: the fake client]
Host: Here is the fake.
Host: It records every call, and answers like the real platforms do.
Host: At least, that is the plan.
[code test_publish.py 48-56 hl 55-56 | test_publish.py: what the fake answers]
Host: For the document upload, it returns an upload URL and a document URN.
Host: For the post, it returns 201 and a post id.
Host: And look at the last two lines.
Host: Any call to a comments URL gets 201. Always.
Host: The fake cannot refuse a comment, unless a test tells it to fail.
[code test_publish.py 212-217 | test_publish.py: the calls in order]
Host: The first test checks the calls, in order.
Host: Initialize the upload, put the bytes, create the post.
Host: Then the comment, on the new post.
[code test_publish.py 232-233 hl 233 | test_publish.py: what it records]
Host: At the end, it reads the publish record.
Host: The comment is true, and the media is a document.
Host: Of course it is true. The fake said yes.
[points The other two tests | describe names the path, with no call | A PDF too large fails before any call | source test_publish.py]
Host: The other two tests are smaller.
Host: One checks that a dry run names the path, without any call.
Host: The other makes the size limit tiny, and checks that no call is made.
[code test_publish.py 245-250 hl 247 | test_publish.py: too large, no call]
Host: Here it is.
Host: The test sets the limit to 4 bytes, so the toy PDF is too large.
Host: The run returns 1, a failure.
Host: And not one URL in the recorded calls goes to LinkedIn.
Host: This is the kind of thing a fake proves well.
Host: What my code does, before anything leaves the machine.
Host: All three passed. The pull request merged.

## What was left open
[points The pull request: not verified live | Person-authored document posts: no official example | The LinkedIn-Version value | The first comment on a rest/posts post | source post.md]
Host: Here is the part I am glad I wrote.
Host: The pull request had a section called: not verified.
Host: It listed what the fake left open.
Host: First, a document post written by a person, not a company page.
Host: The documentation has no official example of that.
Host: Second, the version value.
Host: And third, the first comment on a post made through rest/posts.
Host: All three were unverified live.
Host: The fake could pass every test, and still say nothing about them.

## The live record
[points The live record | 30 November: a document post, live | 1 December: a document post, live | First comment: refused, both times | Image posts before and after: comment went through | source post.md]
Host: Then the publish record answered.
Host: On 30 November and 1 December, the two document posts went out.
Host: So a person can post a document. That item is now checked.
Host: But on both, the first comment with the blog link was refused.
Host: On the image posts before and after them, it went through.
[points Live document posts | Published: 2 of 2 | First comments accepted: 0 of 2 | Image posts before and after: comment accepted | source post.md]
Host: 2 of 2 published. 0 of 2 first comments.
Host: That third item on the list was the one that failed.
Host: And because the list existed, I knew where to look.

## When the comment fails
[code linkedin.py 20-24 hl 23-24 | linkedin.py: best effort, from the start]
Host: The docstring had already said it.
Host: Tokens last 60 days, and the author signs in again when the warning fires.
Host: And the first comment is best effort.
Host: A refusal is recorded as comment false, and the author adds the link by hand.
Host: So the module expected that a comment might be refused one day.
[code linkedin.py 112-123 hl 121-122 | linkedin.py: the comment is best effort]
Host: What did the publisher do when the comment was refused?
Host: It did the right thing, and that was by design.
Host: The comment is in a try block.
Host: If it fails, the publisher records comment false.
Host: It prints a note: the post is live, add the blog link by hand.
Host: It never fails the channel for the comment, because the post itself is live.
[code test_publish.py 195-198 | test_publish.py: a refusal keeps the post]
Host: And that path did have a test.
Host: Here the fake is told to fail every comments call.
Host: The run still succeeds, and the record says comment false.
Host: So the failure was handled. The code was ready for it.
[points What I know and what I don't | Known: document posts work for a person | Known: the first comment is refused on them | Not known: the cause | source post.md]
Host: Do I know why the comment was refused? No.
Host: I do not know the cause yet, and the post says so.
Host: The publisher records the refusal and moves on.
Host: The post itself is live, and I add the blog link by hand, as the note says.

## The lesson
[points The lesson | Write down what is unverified when you ship | Read the first live results against that list | A fake answers what you told it to answer]
Host: So what is the lesson?
Host: When a path ships tested only against a fake, write down what is unverified.
Host: Then read the first live results against that list.
Host: A fake answers what you told it to answer.
Host: It can prove that your code makes the right calls, in the right order.
Host: It cannot prove what the real service will accept.
Host: The list costs a few lines in a pull request.
Host: And it tells you where to look on the first live day.

## Recap
[points Recap | Document posts: initializeUpload then PUT then rest/posts | 3 tests passed with a fake HTTP client | The pull request listed 3 items not verified live | Live: 2 of 2 posts and 0 of 2 first comments | The cause is still unknown]
Host: Let's recap.
Host: A LinkedIn document post is three calls: initialize, upload, post.
Host: The publisher passed 3 tests, all with a fake HTTP client.
Host: The pull request listed what the fake could not prove.
Host: Live, 2 of 2 document posts went out, and 0 of 2 first comments.
Host: The cause is still unknown. The list told me where to look.
Host: And tell me: when you ship against mocks, how do you track what needs a live check?
Host: Thanks for watching Lab to Prod. See you next time.
