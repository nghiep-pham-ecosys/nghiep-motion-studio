# Lesson 2026-12-28: Check a dependency patch by its output, not only by CI

The merged work behind this lesson: three entries of the lab-to-prod work ledger, all merged on the morning of
2026-12-17 (local time, UTC+7: 91 at 06:45, 92 at 06:47, 94 at 09:17):

- `l2p-gitleaks-pr-title`, pull request 91: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/91
- `l2p-render-short-patches`, pull request 92: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/92
- `l2p-blog-xml-parser-patch`, pull request 94: https://github.com/nghiep-pham-ecosys/lab-to-prod/pull/94

The lab-to-prod post of 2026-12-28 ("84 of 84 files identical", Cloud & DevOps part 7) used the same work. This lesson
adds what the post left out: what CI ran on each patch, how far the override of pull request 92 reached, and why three
css-what alerts were left open that day. Those parts were read from the repository on 2026-12-22 and corrected on
2026-12-24 after a fact check. Alert counts are those of 17 December.

## Concept

- A dependency patch changes code that you did not write. Tests check your code. A build output check asks a second
  question: does the user get the same thing as before?
- For a static site, the output is a folder of files. Hash every file before and after the patch and compare.
- For a video, two renders may not be the same bytes. Compare the frames instead, for example with SSIM (structural
  similarity, Wang, Bovik, Sheikh and Simoncelli, 2004: https://www.cns.nyu.edu/pub/eero/wang03-reprint.pdf). 1 means
  the same picture. The paper computes it in small windows and takes the mean.
- An npm `overrides` entry replaces a package "no matter what version your dependencies rely on", and only the root
  package.json counts. https://docs.npmjs.com/cli/v10/configuring-npm/package-json
- A caret range such as ^7.0.0 allows changes that do not modify the left-most non-zero number: 7.x, not 8.
  https://github.com/npm/node-semver

## Worked example

1. The gate (pull request 91): a gitleaks job scans the full history (151 commits, no leaks), and `ci-result` fails
   unless both `validate` and `gitleaks` pass. A `pr-title` check came with it.
   GitHub's own branch rule requires only `validate`; the merge tool of the repository waits for `ci-result` and
   `pr-title`.
2. The renderer patch (pull request 92): six Dependabot alerts in `render/short` (1 critical, 3 high, 2 medium).
   Remotion moves from 4.0.543 to 4.0.550, and an override sets semver to ^7.8.6, because Remotion pins an old semver.
   Its four checks were green: ci-result, gitleaks, pr-title and validate (`ci_checks.txt`).
3. What CI ran on it: the validate job installs Python packages and runs pytest, `tools/validate.py` and the Java
   samples. It does not install the renderer's npm packages. The one test that calls the render script is skipped when
   they are missing: the CI log says "305 passed, 1 skipped". On the author's machine 306 tests passed, that test
   included. But it calls `render.mjs` with `--srt-only`: it writes the subtitles and exits before Remotion starts. So
   no test, in CI or locally, drew a frame with the new renderer.
4. So the output check of pull request 92 was the only check that drew frames with the new renderer: a published Short
   rendered again matches the original over 1,320 frames, SSIM mean 0.99997, lowest 0.9998. At 30 frames per second
   (`render/short/src/Root.tsx`, `FPS = 30`) that is 44 seconds of video. The pull request does not say which pixels
   moved.
5. The blog patch (pull request 94): fast-xml-parser 5.12.0 to 5.12.1, with its two helper packages (fast-xml-builder
   1.3.1 to 1.3.2, xml-naming 0.3.0 to 0.3.1): 10 lines added and 10 removed in `blog/package-lock.json`
   (`pr94_lock.diff`). In the blog, fast-xml-parser comes in through `@astrojs/rss` 4.0.19, the package that writes the
   feed (`lock_excerpt.json`). Its CI run had a `build` job too, and it passed. Built locally on node 24 before and
   after: 42 pages, and all 84 output files identical.
6. `build_diff.py` does the same comparison on made-up folders (42 pages, 84 files). A patch that changes nothing: 84 of
   84 identical. A patch that escapes one apostrophe differently in the feed: 83 of 84, and the line is shown. A build
   that writes the time into every page: 42 of 84 identical with no patch at all.
7. `frame_check.py` computes SSIM on 1,320 made-up frames (48 x 32 pixels, 8 x 8 blocks). Different rounding at the edge
   of a caption bar: mean 0.99990, lowest 0.9999. The same, plus the bar 2 px lower for one second (30 frames): mean
   0.99780, lowest 0.9031, 30 frames below 0.999. The mean stays above 0.99 while one second is visibly wrong.
8. `why_blocked.py` reads the trimmed lockfiles (`lock_excerpt.json`):
   - Blog: css-what 7.0.0 is installed; its fix is 8.1.0. svgo 4.1.0 and css-select 6.0.0 both ask for ^7.0.0, so 8.1.0
     is not allowed. svgo 4.1.0 is the newest (issue 93, 17 December), and astro 7.4.11 asks for svgo ^4.1.0.
   - Renderer: the override installs semver 7.8.6 for every package. css-loader 7.1.4 asks ^7.6.3: allowed. The three
     Remotion packages ask for exactly 7.5.3, and @babel/core 7.29.20 and @babel/helper-compilation-targets 7.29.17 ask
     for ^6.3.1: not allowed. So the override also moved two Babel packages from semver 6 to 7, a new major version.
     That is not in the pull request text. It was found on 2026-12-22, while this lesson was written.
   - Did the output check cover that change? Only in part. On 2026-12-24 the lockfile of the patch was installed in a
     scratch folder: loading the Remotion CLI loads @babel/core, which calls semver once, without an error. Babel's real
     use there is a studio helper that turns SVG into JSX, and a normal render does not appear to call it. This was read
     in the code, not traced during a render.
9. On 17 December, issue 93 decided on the three css-what alerts: the fix "would need a forced major version. They stay
   open until svgo moves." https://github.com/nghiep-pham-ecosys/lab-to-prod/issues/93

## Edge cases

- Identical files need a reproducible build. A build that writes the time or a random id changes every page. Remove or
  fix those fields first, or the diff is noise.
- An identical output does not prove that the security fix works. It proves that the users see the same thing.
- A mean hides a bad second. Read the lowest frame too, and look at it.
- An override without a version in its key reaches every copy of the package. npm allows a key with a version or a
  parent, which reaches less. This was not tried here.
- An output check covers only the code that the output needs. A package that is loaded but not used is not tested.
- The scores of `frame_check.py` and of the real check are not on one scale: small made-up frames with 8 x 8 blocks
  there, a real 1080 x 1920 Short and an unnamed SSIM tool in the pull request.
- One repository, two patches. Other builds have other outputs.

## Quiz

1. CI is green on a dependency patch. What else do you want to know?
   Answer: whether CI ran the code that changed, and whether the output is the same.
2. Why is SSIM used for a video and a hash for a website?
   Answer: two renders of one video may not be the same bytes; a static site build can be.
3. svgo asks for css-what ^7.0.0. Is 8.1.0 allowed?
   Answer: no. A caret range keeps the major version.
