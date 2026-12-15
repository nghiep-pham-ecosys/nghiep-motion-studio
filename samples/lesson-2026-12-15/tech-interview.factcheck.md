# Fact check: English for engineers: technical interview (DevOps): one template, and every tool pinned

Reviewed-by: Nghiep Pham (approved 2026-12-15 after the narration fix of #102; every claim re-checked against its source by an independent agent the same day)
Date: 2026-12-15
Narration: d1fdd90cce1b

DRAFT for Nghiep's review (written by the lane on 2026-12-15 for the Thursday 17/12 lesson): nothing below is ticked,
so the gate's fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.
What the video states as fact: the meaning of each word (the Vietnamese gloss on screen), the IELTS test format it
uses, and what the public repository tmpl-project does (README, tests and commits at fe7607c, the head of `main` and
tag v0.1.0). The narration hash is the one `motion-studio lesson` builds from `tech-interview.lesson.md`; a changed
lesson or builder makes it stale (the gate prints the new one). The lane checked every claim below on 2026-12-15: the
tmpl-project clone at fe7607c (`README.md`, `copier.yml`, `tests/`), `git show fe7607c` and `git show 995aef0`, the
tags and the org's repository list with `gh api`, Wiktionary, git-scm.com, docs.github.com, the IAM User Guide and
ielts.org, fetched that day.

Corrected from the study book (section 17/12, EN morning), please read these first:

- The book says a secret force-committed under `node_modules` still fails the history scan. It does not: the default
  gitleaks rules skip `node_modules` in every scan mode, and the template's own test leaves it out for that reason
  (`tests/test_render.py`, lines 76-80). The lesson says "virtual environment", a folder the test does cover. "The
  history scan has no allowlist" became "adds no allowlist". The tmpl-project README has the same wrong sentence.
- The book says the template has no release tag. Tag v0.1.0 was made on 2026-12-14, so that line was dropped. The
  limit is now only "no real repository uses the template yet" (no repository of the org or the workspace has a
  `.copier-answers.yml` on 2026-12-15). Check it again before the video goes public on 17/12.
- "Every new repository starts from one template" became "I built one template for every new repository", because no
  repository has been created from it yet.
- "That pinning gave me my first bug" became "Being strict has a cost": 995aef0 is an earlier fix.
- Fixed on 2026-12-15 after a re-check: the story "uv puts a star in its checksum file, so the install failed in every
  CI job" is not supported. The per-archive `.sha256` file the script fetched for uv uses two spaces, and no CI run ever
  failed. The script (b) and the model answer now say only what the code shows: checksum files come in two formats
  (two spaces, or a star before the file name), the first script looked only for two spaces, and now it compares the
  fields, with a new offline test for both formats. The script is 207 words (the builder's word count).

Changed from the study book: the section has the words (a), the script (b), five interview questions (c) and a quiz
(d). The lesson format needs one model answer, IELTS Speaking and IELTS Writing Task 2, so:

- The script (b) was cut from about 260 to about 210 words (207 after the fix above): the Copier name and version, the
  fake curl, the synthetic archives and the version tags of the update test were dropped; "uv" became "one tool".
- The model answer is question 2 of (c), shortened so each sentence fits one subtitle cue. The follow-up is the book's
  "Why pin actions by SHA and not by version tag?" with its answer. Questions 1, 3, 4 (AWS) and 5 (AI) are not in the
  video; the words "temporary credentials" and "a trust policy" in (a) come from question 4.
- NEW TEXT, NOT in the study book: the IELTS Speaking sample (Part 1, the Part 2 cue card "something you made that
  saves you time" and its answer, which tells the template story in plain words, Part 3, the phrases) and the Writing
  Task 2 essay (standard procedures or freedom at work) with its band 7 notes. Please read them as new text.
- Not in the video: the quiz, the schedule, the voice-mode prompt and the listening items.

Listening item for the day (from the study book, not in the video; checked 2026-12-15): BBC Learning English, 6 Minute
English "Could vaccines cure cancer?" (the title is in the official RSS feed), MP3
http://open.live.bbc.co.uk/mediaselector/6/redir/version/2.0/mediaset/audio-nondrm-download-rss-low/proto/http/vpid/p0pldlfg.mp3
(HTTP 200 after redirects, audio/mpeg, 3,269,931 bytes). Podcast: Practical AI 380, https://practicalai.show/380
(HTTP 200).

Source names below: "README", "copier.yml" and "tests/..." are files of
https://github.com/nghiep-pham-ecosys/tmpl-project at fe7607c.

- [x] a template: a model or file that others are made from ("khuôn mẫu") - source: https://en.wiktionary.org/wiki/template ("A generic model or pattern from which other objects are based or derived"; "(computing) A file or document serving as a basis for others")
- [x] to render: here, to create the files of a new repository from the template ("sinh ra"); example "Copier renders the template into a new folder." - source: README ("Render the latest release tag ... into the folder") and https://en.wiktionary.org/wiki/render (computer graphics: "To transform (a model) into a display on the screen or other media"); the template sense is from the README
- [x] to pin (a version): to fix a dependency to one exact version ("ghim phiên bản"); example "Every action is pinned by its full commit SHA." - source: https://docs.github.com/en/actions/reference/security/secure-use ("Pin actions to a full-length commit SHA") and README ("CI uses only GitHub-owned actions pinned by SHA")
- [x] a checksum: a number computed from a file and used to check it for errors ("mã kiểm tổng"); example "Each archive must match its pinned checksum." - source: https://en.wiktionary.org/wiki/checksum ("A number, derived by applying a suitable algorithm to some data, used to check whether errors have occurred in transmission, storage or data entry") and README ("checks each one against a pinned sha256")
- [x] to drift apart: to move slowly away from each other ("lệch dần nhau"), used here for versions that stop matching - source: https://en.wiktionary.org/wiki/drift_apart (the idiom is about people: "To lose contact, to lose one's friendship or closeness"; the example uses it for versions) and tests/test_repo.py ("action pins, tool pins and the Copier version stay in step")
- [x] an allowlist: a list of things that are let through ("danh sách bỏ qua"); example "The history scan adds no allowlist." - source: https://en.wiktionary.org/wiki/allowlist ("Synonym of whitelist") and README (the history scan "uses the default rules with no allowlist"; the default rules have one of their own, see the corrections above)
- [x] to force-commit: to commit a file that git ignores, with `git add -f` ("ép commit"); example "The scan caught a force-committed secret." - source: tests/test_render.py, test_force_committed_secret_fails_history_scan (`git add -f`, then the history scan must fail)
- [x] a three-way merge: combining two changed versions with the help of their common original ("gộp ba chiều"); example "The update does a three-way merge with local edits." - source: https://git-scm.com/docs/git-merge-file ("Run a three-way file merge"; "Suppose <base> is the original, and both <current> and <other> are modifications of <base>") and README ("the template changes, merged three-way with local edits")
- [x] temporary credentials: short-term security credentials ("thông tin đăng nhập tạm thời"); example "The job gets temporary credentials, not a stored key." - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html ("Temporary security credentials are short-term"; "You do not have to distribute or embed long-term AWS security credentials with an application")
- [x] a trust policy: the policy of an IAM role that says who may assume it ("chính sách tin cậy"); example "The trust policy limits the role to one repository." - source: https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html ("A JSON policy document in which you define the principals that you trust to assume the role") and https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-idp_oidc.html ("you can limit the role to a specific GitHub organization, repository, or branch")
- [x] IELTS Speaking Part 2: one minute to prepare, then about two minutes of speaking (the video says "You have one minute to prepare. You can make notes.") - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking ("You have one minute to prepare your talk, and the examiner will give you a pencil and paper to make notes"; "keep talking for 2 minutes")
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes (the sample has 251 words, counted on 2026-12-15; the video does not state the count) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("You need to write at least 250 words in about 40 minutes")
- [x] The writing criteria named on screen (task response, coherence, lexical resource, grammar) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("Task achievement/response", "Coherence and cohesion", "Lexical resource", "Grammatical range and accuracy")
- [x] One template for every new repository in the workspace - source: README ("The starter for every new repo in the nghiep-pham-ecosys org")
- [x] You answer nine questions - source: README, "Questions" (9 rows: project_name, description, area, visibility, status, content_licence, python, copyright_holder, copyright_year; "org ... is fixed and not asked")
- [x] The new repository already has secret scanning, a title check (for pull requests), licences and pinned tools - source: README, "What a generated repo gets" (gitleaks, pr-title.yml, LICENSE and LICENSE-content, .mise.toml)
- [x] Every GitHub action is pinned by its full commit SHA - source: tests/test_repo.py, test_actions_are_github_owned_and_sha_pinned (40 hex characters) and README
- [x] Every tool archive must match a pinned checksum, and that checksum must also be in the release's own checksum file - source: README ("checks each one against a pinned sha256 and the release checksum file") and scripts/install-tools ("The pinned hash must appear in the release checksum file and match the download")
- [x] The versions live in four files, and a test fails if they differ - source: README ("tool versions the same in .mise.toml, template/.mise.toml, scripts/install-tools and the generated CI") and tests/test_repo.py; gitleaks and actionlint are in all four, just is in three and uv in two
- [x] "Being strict has a cost": checksum files come in two formats, two spaces or a star before the file name; the first script looked only for two spaces - source: the script before fe7607c (`git show fe7607c^:scripts/install-tools`, line 78: `grep -qx "${sha}  ${archive}"`), scripts/install-tools (`listed()`, lines 38-41: the awk test that accepts "<sha>  <file>" and "<sha> *<file>") and tests/test_install_tools.py (test_accepts_binary_and_text_mode_checksum_lines, test_accepts_text_mode_uv_line, test_rejects_a_pin_missing_from_the_checksum_file); the commit message of fe7607c is not used as a source
- [x] Now the script compares the fields, and a new test runs it offline with both formats; the model answer adds that the test rejects a missing pin - source: scripts/install-tools (`listed()`, lines 38-41: the awk test that accepts "<sha>  <file>" and "<sha> *<file>") and tests/test_install_tools.py (test_accepts_binary_and_text_mode_checksum_lines, test_accepts_text_mode_uv_line, test_rejects_a_pin_missing_from_the_checksum_file)
- [x] One scan reads the working folder but skips the virtual environment; the other reads the full history without that exception, so a secret committed there by force still fails the check - source: template/.gitleaks-worktree.toml (skips `.venv/`) and tests/test_render.py, test_worktree_scan_skips_only_ignored_paths and test_force_committed_secret_fails_history_scan (`.venv/lib/leak.txt` is in both)
- [x] The update test: a repository with a local edit, a changed template, then the update; the change arrives, the local edit stays, no conflicts - source: README and tests/test_update.py
- [x] The limit: no real repository uses the template yet, and the update path is proven only in tests - source: `gh api` (org repositories, code search for .copier-answers.yml: none) and the workspace folders, checked 2026-12-15; tests/test_update.py uses scratch copies
- [x] Model answer: an action tag can move and a full commit SHA cannot; tools come from release archives - source: https://docs.github.com/en/actions/reference/security/secure-use ("a tag can be moved or deleted if a bad actor gains access to the repository storing the action") and README
- [x] Trade-off: updates are manual, one version bump can touch four files and a checksum, so versions are bumped together in one pull request - source: tests/test_repo.py (the four files and the SHA256 pins) and the study book section (c), question 2; the last part is the author's practice
- [x] Follow-up answer: a tag can be moved to different code after a review, a full commit SHA can't, and the cost is manual updates - source: https://docs.github.com/en/actions/reference/security/secure-use and the study book section (c), the sample follow-up
- [x] The Part 2 answer is NEW TEXT that tells the template story in plain words: nine short questions, one template, tests, one of which updates a test project and keeps local edits, not used for a real project yet - source: README and tests/test_update.py; read as new text
- [x] The Part 1 and Part 3 answers, the band 7 phrases, the essay and its notes are NEW TEXT with no facts to check (general opinions and examples) - source: none; read as new text
