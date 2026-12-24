# Fact check: Dependabot Alerts: Green CI Is Not Enough, Diff the Build

Reviewed-by: Nghiep Pham (approved 2026-12-24, the opinion lines included; independent agents checked the script against its sources the same day, and the errors they found were fixed first)
Re-checked: 2026-12-24 independent agents (every claim and the narration), then Claude Code (the claims reworded in pull request 150, against the repository at 134e4ef)
Date: 2026-12-28
Narration: 28b7f553531e

Draft of 2026-12-22. The claims were ticked on 2026-12-24, after the approval.
Corrected on 2026-12-24 after a fact check against the sources; evidence dated 2026-12-24 below comes from it.

Source: the study lesson output-diff.md, built from the merged work `l2p-gitleaks-pr-title`, `l2p-render-short-patches`
and `l2p-blog-xml-parser-patch` (lab-to-prod pull requests 91, 92 and 94, all merged on 2026-12-17 local time). The
lab-to-prod post of 2026-12-28 ("84 of 84 files identical") used the same work. The video is narrated by the cloned voice
of the author.

Read on 2026-12-22: `gh pr view` and `gh pr checks` for 91, 92 and 94, `gh pr diff 94`, the validate log of run
49934648849 (pull request 92), `gh issue view 93`, and the lockfiles and workflows at 134e4ef and ce2a0e0 in a clone of
lab-to-prod. Runs: `build_diff.py`, `frame_check.py` and `why_blocked.py` (each output equals its .expected file).

Read these first:

- New, and in no post or pull request text: that CI did not install or run the renderer on pull request 92 (one test
  skipped), and that the semver override also reached two Babel packages that ask for ^6.3.1. Both were found on
  2026-12-22 by reading the repository. The video says "further than planned" and no longer "a mistake of mine".
- The skipped test only writes subtitles (`--srt-only`). No test, in CI or locally, started Remotion. Only the Short
  that was rendered again did.
- Nothing shows that the Babel change broke anything, and the frames do not prove that it is safe: a render loads Babel
  but does not appear to use it. The video says that this part was not tested.
- The alert story is dated 17 December. Newer alerts for other packages
  may exist by the publish date. The video does not mention them and gives no count for today.
- "I" and "my" in the video cover work that was done with a coding agent.
- `build_diff.py` and `frame_check.py` use made-up folders and frames, and the video says so. The real check of the blog
  and the real SSIM run were done on the author's machine; only their numbers are in the pull request text, and the
  video does not show those runs.
- The pull request does not say which tool computed SSIM. `frame_check.py` uses a simple form (8 x 8 blocks, no
  overlap); the video says "small windows". The two sets of scores are not on one scale, so the video compares no
  number of the real check with a number of the script.
- "npm can scope an override to one version or one parent" is from the npm docs; it was not tried, and the video says so.

- [x] Both patches were merged on the morning of 17 December, and the gate two minutes before the first one: 91 at 23:45:04 UTC on 16 December, 92 at 23:47:10 UTC, 94 at 02:17:45 UTC on 17 December (UTC+7: 06:45, 06:47 and 09:17 on 17 December) - source: `gh pr view 91`, `92`, `94` (mergedAt)
- [x] Pull request 91: a gitleaks job over the full history; checked locally, no leaks in 151 commits (the count is from the local run in the pull request body; the CI gitleaks log of run 49934329613 says the same: 151 commits scanned, no leaks found); ci-result fails unless validate and gitleaks pass; a pr-title check came with it - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/91 ("gitleaks finds no leaks in 151 commits") and .github/workflows/validate.yml at 134e4ef (`needs: [validate, gitleaks]`)
- [x] On screen, the last box of the gate is "my merge tool", not GitHub: the branch rule requires only validate; the merge tool also waits for ci-result and pr-title - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/91 ("The branch rule still requires validate only"; the ruleset read on 2026-12-24 says the same) and CLAUDE.md:131-132 at 134e4ef
- [x] The four checks of pull request 92 passed: ci-result, gitleaks, pr-title, validate - source: ci_checks.txt:1-5 (`gh pr checks 92`)
- [x] The validate job of pull request 92 logged "305 passed, 1 skipped" - source: ci_checks.txt:7 (run 49934648849, job validate)
- [x] On the author's machine 306 tests passed, the Short SRT test included - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/92 ("306 tests pass, the Short SRT test included")
- [x] The validate job installs Python packages and runs pytest, tools/validate.py and the Java samples; it does not install the renderer's npm packages - source: ci_checks.txt:9-12 (.github/workflows/validate.yml at 134e4ef, lines 25-35)
- [x] The one test that calls the render script skips itself when the npm packages are missing; it is the only skip marker in the tests, so it is the skipped one. Even when it runs, it only writes the subtitles and never draws a frame - source: ci_checks.txt:13-15 (tests/test_render.py at 134e4ef, lines 56-62: `render.mjs ... --srt-only`; render/short/render.mjs:54 exits before `npx remotion render`; read again on 2026-12-24)
- [x] No other workflow runs on a pull request that changes only render/short (blog.yml and publish.yml filter by path; pr-title only reads the title) - source: .github/workflows/*.yml at 134e4ef
- [x] Pull request 94: fast-xml-parser 5.12.0 to 5.12.1 with two helper packages; 10 lines added, 10 removed; one medium Dependabot alert - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/94 (files: +10 -10) and pr94_lock.diff
- [x] In the blog, fast-xml-parser comes in through @astrojs/rss 4.0.19 - source: why_blocked.expected:3 (lock_excerpt.json, blog/package-lock.json at ce2a0e0)
- [x] By hand, @astrojs/rss is the package that writes the feed - source: https://docs.astro.build/en/recipes/rss/ (the recipe "Add an RSS feed" sets up @astrojs/rss to generate the feed; opened 2026-12-22)
- [x] The CI run of pull request 94 built the blog, and the build passed - source: `gh pr checks 94` (`build pass`)
- [x] Built locally on node 24 before and after: 42 pages, all 84 output files identical - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/94 ("the site builds 42 pages before and after the change, and all 84 output files are identical")
- [x] build_diff.py on made-up folders: 84 of 84; one apostrophe in the feed: 83 of 84 and the line; a time stamp: 42 of 84 - source: build_diff.expected:1-12
- [x] My blog build gave the same bytes twice ("so the check was cheap") - source: the 84 of 84 result above (a build that changed bytes on its own could not give it)
- [x] Pull request 92: six alerts (1 critical, 3 high, 2 medium); Remotion 4.0.543 to 4.0.550; an override sets semver ^7.8.6 because Remotion pins an old semver - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/92 and render/short/package.json at 134e4ef
- [x] A published Short rendered again: 1,320 frames, SSIM mean 0.99997, lowest 0.9998; the pull request does not say which pixels moved - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/92 ("SSIM mean 0.99997, lowest 0.9998")
- [x] 1,320 frames are 44 seconds at 30 frames per second - source: render/short/src/Root.tsx (`export const FPS = 30`)
- [x] By hand, SSIM compares light, contrast and structure in small windows and takes the mean; 1 means the same picture - source: https://www.cns.nyu.edu/pub/eero/wang03-reprint.pdf (Wang et al. 2004: SSIM "compares local patterns of pixel intensities that have been normalized for luminance and contrast"; the paper reports MSSIM, the mean over local windows; opened 2026-12-22)
- [x] frame_check.py on made-up frames: the same pixels 1; other rounding at the edges 0.99990; the bar 2 px lower for one second: mean 0.99780, lowest 0.9031, 30 frames below 0.999 - source: frame_check.expected:1-6
- [x] The override installs semver 7.8.6 for every package; the three Remotion packages ask for exactly 7.5.3; @babel/core 7.29.20 and @babel/helper-compilation-targets 7.29.17 ask for ^6.3.1; css-loader asks ^7.6.3 - source: why_blocked.expected:10-17 (render/short/package-lock.json at 134e4ef; before the patch the lockfile held a separate semver 6.3.2 for both Babel packages, at 134e4ef^)
- [x] The override was meant for the Remotion packages; the Babel change is not in the pull request text and was found five days later (17 to 22 December) - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/92 (the override is explained by Remotion's old semver pin; no word on Babel) and output-diff.md, step 8
- [x] A render loads Babel but does not seem to use it, so the frames do not test the Babel change - source: output-diff.md, step 8 (scratch install of the lockfile at 134e4ef, node 22, 2026-12-24: the Remotion CLI loads @babel/core, which calls semver.satisfies once at load, without an error; Babel's use is in studio-server dist/helpers/svg-to-jsx.js; read in the code, not traced during a render)
- [x] By hand, an override with a bare package name applies whatever version the dependencies ask for; npm also allows a key with a version or a parent - source: https://docs.npmjs.com/cli/v10/configuring-npm/package-json ("no matter what version your dependencies rely on"; "The key of an override can also include a version")
- [x] By hand, a caret range does not allow a new major version: ^7.0.0 does not allow 8.1.0 - source: https://github.com/npm/node-semver ("Allows changes that do not modify the left-most non-zero element")
- [x] Blog: css-what 7.0.0; the fix is 8.1.0; svgo 4.1.0 and css-select 6.0.0 ask for ^7.0.0; astro 7.4.11 asks for svgo ^4.1.0 - source: why_blocked.expected:4-8 and https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/94 ("Their patch is 8.1.0")
- [x] svgo 4.1.0 was the newest version on 17 December - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/93 ("the newest svgo (4.1.0) still asks for css-what ^7"); npm registry read on 2026-12-24: 4.1.0 (2026-08-24) is still the latest and still asks for css-what ^7.0.0
- [x] The decision of 17 December: the three css-what alerts stay open until svgo moves, because the fix would need a forced major version - source: https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/93 (alerts 5, 6 and 7 still open on 2026-12-24; read them again just before publishing)
- [x] Opinion of the author: for a dependency patch, compare the output before and after, not only the tests; green says the tests pass and no secret leaked, the output diff says readers see the same thing - source: the lab-to-prod post of 2026-12-28 (content/2026-W53/2026-12-28-cloud-p7/post.md, status approved)
- [x] Opinion of the author: an open alert with a reason is better than a closed alert with a guess - source: the author; it follows the decision of issue 93. Opinion: approved by Nghiep on 2026-12-24
- [x] Opinion of the author: first check what CI really ran ("Mine never started the new renderer" is a fact, see the skipped test above) - source: the author; it follows from the claims on ci_checks.txt above. Opinion: approved by Nghiep on 2026-12-24
- [x] The limits: a reproducible build is needed; the same output does not prove that the fix works; a mean can hide a bad second; an output check only covers the code that the output needs; one repository, two patches - source: output-diff.md, "Edge cases"
