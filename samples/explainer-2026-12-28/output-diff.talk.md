<!-- Talk file of the narrated explainer for output-diff.md (next to this file): ledger entries l2p-gitleaks-pr-title, l2p-render-short-patches, l2p-blog-xml-parser-patch. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-28/output-diff.md --talk samples/explainer-2026-12-28/output-diff.talk.md -->
<!-- Thumbnail: "CI green" / "It never ran the patch" -->
Title: Dependabot Alerts: Green CI Is Not Enough, Diff the Build
Job: en-2026-12-28-output-diff-explainer
Lang: en
Narrator: Nghiep | @host
Hook: Two dependency patches passed CI in my repository. On one of them, CI never ran the code that changed. So I compared
  the output: 84 of 84 build files identical, and 1,320 video frames at SSIM 0.99997.
Bullets:
- What a green check ran, and what it skipped
- Hash two builds in Python, and read the one line that changed
- SSIM on video frames, and why the mean is not enough
- An npm override that also moved two other packages
- Three css-what alerts left open on 17 December, and why
SummaryVI: Hai bản vá thư viện đều qua CI, nhưng với một bản, CI không hề chạy phần code đã đổi. Tôi so sánh đầu ra trước và sau:
  84 trên 84 file giống hệt, 1.320 khung hình video có SSIM 0,99997. Video có code Python để so hai bản build, cách đọc SSIM,
  một override của npm chạm tới thêm hai gói khác, và lý do ba cảnh báo css-what được để mở hôm 17/12.
Links:
- The blog patch: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/94
- The renderer patch: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/92
- The CI gate: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/91
- Why the three css-what alerts stay open: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/93
Sources:
- npm docs, overrides: https://docs.npmjs.com/cli/v10/configuring-npm/package-json
- node-semver, caret ranges: https://github.com/npm/node-semver
- Wang et al. 2004, the SSIM paper: https://www.cns.nyu.edu/pub/eero/wang03-reprint.pdf

## Green on code that never ran
Short: CI was green, but it never ran the patch | Four green checks on a dependency patch, and none of them installed the packages that changed. | Bốn bước kiểm tra đều xanh, nhưng không bước nào cài các gói vừa đổi.
[points 17 December, two patches | Blog: 84 of 84 output files identical | Video renderer: SSIM 0.99997 over 1,320 frames | CI: green on both | source pull requests 92 and 94]
Host: Two dependency patches went into my repository on the same morning.
Host: Both had green checks. I could have merged them and moved on.
Host: But on one of them, CI never ran the code that changed.
Host: So the real check was a different one. I compared the output.
Host: For the blog, 84 of 84 build files were identical.
Host: For the video renderer, 1,320 frames, with an SSIM of 0.99997.
[points What this video shows | What a green check really ran | Two builds, hashed and compared | Frames compared with SSIM | An override that reached further | Three css-what alerts left open]
Host: I'll show you how both checks work, in small Python scripts.
Host: And I'll show you two things that the pull request text does not say.
Host: One of them is an override that reached further than planned.

## What the gate checks
[flow The gate of pull request 91 | validate + gitleaks -> ci-result: both must pass -> my merge tool]
Host: First, the gate. I had merged it two minutes before the first patch.
Host: A gitleaks job scans the whole history for secrets.
Host: Checked locally, it found no leaks in 151 commits.
Host: Then a job called ci-result fails unless validate and gitleaks both pass.
Host: A check for the pull request title came with it.
[output ci_checks.txt 1-7 hl 7-7 | ci_checks.txt: the checks of pull request 92]
Host: Here are the checks of the renderer patch. Four checks, four passes.
Host: Now look at the last line. 305 passed, 1 skipped.
Host: On my own machine, 306 tests passed. Which one is missing?
[output ci_checks.txt 8-15 hl 14-15 | What the validate job runs, and the test it skips]
Host: The validate job installs Python packages. It runs the Python tests.
Host: It runs a validator, and some Java samples from my posts.
Host: It never installs the npm packages of the renderer.
Host: And the one test that calls the render script skips itself without them.
Host: Even when it runs, it only writes the subtitles. It never draws a frame.
Host: So for this patch, green meant: nothing else broke.
Host: It did not mean: the new renderer works.
Host: That is not a bug in the gate. The gate was built for posts and secrets.
Host: But I have to know what green means, before I trust it.

## Ten lines in a lockfile
[code pr94_lock.diff 2-14 hl 6-11 | Pull request 94: one hunk of the lockfile]
Host: The blog patch is the small one.
Host: One package, fast-xml-parser, goes from 5.12.0 to 5.12.1.
Host: Two helper packages move with it.
Host: In the lockfile, that is 10 lines out and 10 lines in.
Host: It closed one medium Dependabot alert.
[output why_blocked.expected 1-3 hl 3-3 | why_blocked.py: who uses the parser? The lockfile says]
Host: Which part of the blog uses this parser?
Host: The lockfile has the answer. It comes in through the RSS package.
Host: That is the package that writes my feed.
Host: So the question is not "do the tests pass?".
Host: The question is: does the feed come out the same?
Host: This run of CI did build the blog, and the build passed.
Host: A build that passes can still write a different file.

## Hash both builds
Short: 84 of 84 files identical | Build before and after a dependency patch, hash every file, and read the one line that changed. | Build trước và sau bản vá, băm từng file, rồi đọc đúng dòng đã đổi.
[code build_diff.py 18-27 hl 19-20 | build_diff.py: hash every file, then compare]
Host: So I built the blog twice, before and after, and compared every file.
Host: Here is the same idea in a few lines of Python.
Host: For each folder, take every file, and hash its bytes.
Host: Then compare the two lists. Same name, same hash: identical.
Host: Different hash: changed. And a name on one side only: missing or new.
Host: For the first changed file, it prints the line that changed.
[output build_diff.expected 1-7 hl 2-2 | build_diff.py on made-up folders]
Host: These folders are made up, 42 pages and 84 files, like my blog.
Host: A patch that changed nothing: 84 of 84 identical.
Host: That is the answer that I got on the real blog.
Host: Now a patch that writes an apostrophe in a different way, in the feed.
Host: 83 of 84 identical. And you see the line.
Host: Is that a problem? For a feed reader, maybe not.
Host: But now it is a decision that I make, not a surprise for a reader.
[output build_diff.expected 8-12 hl 9-9 | No patch at all, and half the files changed]
Host: And here is the trap. No patch at all.
Host: But the build writes the time into every page.
Host: 42 of 84 identical. The diff is useless.
Host: So before you compare outputs, make your build give the same bytes twice.
Host: My blog did that, so the check was cheap.

## Frames are not files
[points Pull request 92, the video renderer | Six alerts: 1 critical, 3 high, 2 medium | Remotion 4.0.543 to 4.0.550 | An override: semver ^7.8.6 | A Short rendered again: 1,320 frames | source pull request 92]
Host: The renderer patch was bigger.
Host: Six alerts, one of them critical. Remotion moves from 4.0.543 to 4.0.550.
Host: And an override forces a newer semver, because Remotion pins an old one.
Host: A video is harder to compare than a web page.
Host: Two renders of the same video may not be the same bytes.
Host: So I compared the pictures, frame by frame, with SSIM.
[points SSIM in one card | Structural similarity of two pictures | Light, contrast and structure, in small windows | 1 means the same picture | source Wang et al. 2004]
Host: SSIM compares light, contrast and structure, in small windows.
Host: Then it takes the mean. A score of 1 means the same picture.
Host: I took a Short that was already published, and rendered it again.
Host: 1,320 frames, which is 44 seconds at 30 frames per second.
Host: The mean was 0.99997. The lowest frame was 0.9998.
Host: Close, not identical. And I have not looked at which pixels moved.
[code frame_check.py 53-63 hl 55-56 | frame_check.py: mean, lowest, and how many are low]
Host: Why do I give the lowest frame, and not only the mean?
Host: This script shows why. It draws 1,320 small frames, with a moving bar.
Host: Then it compares them with three other renders.
[output frame_check.expected 1-6 hl 6-6 | frame_check.py: three made-up renders]
Host: The same pixels: exactly 1.
Host: A render that rounds the edges of the bar a bit differently: 0.99990.
Host: A new library version could make a small change like that.
Host: Now the bad one. For one second, the bar is 2 pixels lower.
Host: The mean is still 0.99780. That looks fine.
Host: But the lowest frame is 0.9031. And 30 frames are below 0.999.
Host: One second of the video is wrong, and the mean hides it.
Host: So read the mean, then the lowest frame, and then look at that frame.
Host: In my real check, the lowest was 0.9998, so no frame stood out.

## The override reached further
[output why_blocked.expected 10-17 hl 12-13 | why_blocked.py: who asks for semver, after the override]
Host: Now the thing that I found while making this video.
Host: The override says: semver, version 7.8.6 or newer, everywhere.
Host: It was meant for the Remotion packages. They ask for exactly 7.5.3.
Host: But this script reads the lockfile, and checks every package that asks for semver.
Host: Two Babel packages ask for version 6.
Host: The override gave them version 7, a new major version.
Host: That is not in my pull request text. It was found five days later.
Host: Did anything break? The new frames matched the old ones closely.
Host: But a render only loads Babel. From the code, it does not seem to use it.
Host: So I can't say that this part was tested.
Host: An output check only covers the code that the output needs.
[points A better order | Read who asks for the package first | npm can scope an override to a version or a parent | Then compare the output again | source npm docs, overrides]
Host: So read the list first, and write the override after that.
Host: npm can scope an override to one version or one parent package.
Host: That was not tried here. It is a note for the next patch.

## Three css-what alerts left open
Short: The fix exists, and I can't install it | The fix is css-what 8.1.0, but svgo asks for ^7. One small range blocks a security update. | Bản sửa là css-what 8.1.0, nhưng svgo chỉ nhận ^7.
[output why_blocked.expected 4-8 hl 5-6 | why_blocked.py: who asks for css-what in the blog]
Host: On 17 December, the blog also had three alerts for a package called css-what.
Host: Their fix is version 8.1.0. And I could not install it.
Host: Two packages ask for css-what with a caret, version 7.
Host: A caret allows new minor versions. It does not allow a new major.
Host: And svgo 4.1.0 was already the newest that day. Astro asks for it.
[flow The chain | astro 7.4.11 -> svgo ^4.1.0 -> css-what ^7.0.0 -> the fix 8.1.0 is not allowed]
Host: An override could force it, like on the renderer.
Host: But that would be a forced major version, on purpose this time.
Host: So the issue says it: these three stay open until svgo moves.
Host: An open alert with a reason is better than a closed alert with a guess.

## My rule, and where it stops
Short: Diff the output, not only the tests | Green says the tests pass. The output diff says users see the same thing. | Xanh chỉ nói test qua; so đầu ra mới nói người dùng thấy giống hệt.
[points My view | Green says: the tests pass | The output diff says: users see the same thing | Check what CI really ran | source my lab-to-prod post of 28 December]
Host: Here is my rule. For a dependency patch, compare the output before and after.
Host: Not only the tests.
Host: Green says the tests pass, and no secret leaked.
Host: The output diff says the readers will see the same thing.
Host: And first, check what CI ran. Mine never started the new renderer.
[points Where the rule stops | Identical files need a reproducible build | Same output does not prove the fix works | A mean can hide a bad second | One repository, two patches]
Host: The rule has limits.
Host: It needs a build that gives the same bytes twice.
Host: It does not tell you that the security fix works. Only that nothing visible changed.
Host: For video, a score is a summary. Look at the worst frame.
Host: And this is one repository, and two patches.

## Diff your own
[points Try it on your next update | Build before, build after | Hash every file, compare | Read the first changed line]
Host: Try it on your next dependency update.
Host: Build before, build after, and compare every file.
Host: The script and the fact check are linked in the description.
Host: What does your CI really run on a dependency patch?
