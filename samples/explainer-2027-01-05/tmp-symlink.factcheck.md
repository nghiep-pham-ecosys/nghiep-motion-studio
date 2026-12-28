# Fact check: Python Path.resolve(): The Symlink My /tmp Check Missed

Reviewed-by:
Date: 2027-01-05
Narration: f624d0e6c801
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit 2b76acb; it made the corrections itself)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent checked every line and
ran the script again the same day, and corrected the text. The opinion lines wait for Nghiep.

Source: the study lesson tmp-symlink.md, built from the merged work `nms-tmp-guard-upload-count` (nghiep-motion-studio pull request 126, merged
2026-12-19). The lab-to-prod post of 2027-01-01 ("The symlink that walked past /tmp") uses the same work.

Runs on 2026-12-28 at commit e48be01, Python 3.12.3: `wipe_test.py` (its output equals wipe_test.expected) and
`tests.test_guard.NotUnderTmp` (7 tests, OK).

How it is new: no earlier video used this pull request. The post stops at the merged check. The video tests that check against an emptied folder,
finds a path that it misses, and shows a check that catches it.

Read these first:

- NEW, and in no post, pull request or test: the hole in the merged check, and `wipe_test.py`. The library was not changed and no issue was
  opened from here. If the guard is repaired before 2027-01-05, the video is still right about pull request 126, but wipe_test.py then
  needs commit e48be01 to give the same output.
- The second hole was found by a coding agent on 2026-12-28, while this script was written. The narration only says that it is there, not who found
  it. "I emptied a test folder" in the description means the run of wipe_test.py, which a coding agent made for this video.
- "The venv that I lost in December would pass this guard" is about the path of the venv and the first commit, which was never merged alone. The
  inputs of that render were in /tmp too, and the first commit would have refused those. The review comment itself
  is not on GitHub. The commit "fix: address review on the upload count and tmp guard" is.
- The folders are stand-ins. The script empties its own folder, never the real /tmp.
- "A disk is full, so you move a big venv" is an invented example of how such a link is made. Python's documentation says that a venv is not
  meant to be moved, only made again. The link at the old place keeps its old path working.

- [x] Code cards: wipe_test.py lines 19-20, 31-43, 46-47 and 77-85, shown unchanged - source: wipe_test.py:19
- [x] Code cards: guard_excerpt.py lines 3-6 and 13-19 equal guard.py lines 82-84 at cab16d3 and lines 98-103 at 527a865 - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/126/commits (compared by script)
- [x] Output cards: wipe_test.expected lines 1-8 equal a fresh run - source: wipe_test.expected:1
- [x] Wrong answers out of 6: text 3, resolved 2, merged 1, every step 0 - source: wipe_test.expected:8
- [x] The column "merged" calls the merged code itself - source: wipe_test.py:28 (`guard.under_tmp`)
- [x] resolve() follows symlinks and gives the final path - source: https://docs.python.org/3/library/pathlib.html ("Make the path absolute, resolving any symlinks")
- [x] On 1 December Linux restarted after an out-of-memory stop, and /tmp was emptied in the middle of a render of several hours, with its venv and inputs - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/skills/lessons/guards.md ("a WSL out-of-memory restart wiped `/tmp` in the middle of a multi-hour render, with its venv and inputs"; seen 2026-12-01) and docs/spec.md in this repository ("Not under /tmp")
- [x] On the author's machine a rule empties /tmp at boot - source: /usr/lib/tmpfiles.d/tmp.conf on the machine (`D /tmp 1777 root root 30d`), the unit systemd-tmpfiles-setup.service (`--create --remove --boot`) and https://www.freedesktop.org/software/systemd/man/latest/tmpfiles.d.html ("the contents of the directory will be removed when --remove is used")
- [x] A long job refuses inputs, venvs and output folders under /tmp - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/126 ("refuse input and work-dir paths under /tmp or $TMPDIR (exit 3)") and docs/spec.md ("any input, venv or output folder")
- [x] The text check blocks the neighbour tmp-old and misses the two paths that start in home - source: wipe_test.expected:4-6
- [x] is_relative_to compares folders and does not open the disk - source: https://docs.python.org/3/library/pathlib.html ("This method is string-based; it neither accesses the filesystem nor treats '..' segments specially")
- [x] A venv has its own packages, and on Linux its Python is usually a link to the system's Python - source: https://docs.python.org/3/library/venv.html ("a copy or symlink of the Python executable"; the command uses symlinks except on Windows) and wipe_test.expected:3 (a real venv)
- [x] The first commit resolved the path and asked once; the merged code asks for the path as written and resolved - source: guard_excerpt.py:4-6 and guard_excerpt.py:14-19
- [x] The review found the venv case before the merge - source: https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/126/commits (second commit, 9dafe02, "fix: address review on the upload count and tmp guard"; merged afterwards)
- [x] A test covers a link in both directions, and it is green - source: tests/test_guard.py (`test_links_are_checked_as_written_and_resolved`), run on 2026-12-28
- [x] The merged check misses home/venv/bin/python when home/venv is a link into tmp - source: wipe_test.expected:5
- [x] With the real /tmp, the guard lets the job start - source: run on 2026-12-28, not stored: a link in the home folder to a venv under /tmp; `under_tmp` gives False and `check_not_tmp` does not refuse
- [x] The walk: parts on a list, the target of a link goes on the list, stop after 40 links - source: wipe_test.py:31-43
- [x] By hand: home, home/venv (link), tmp, tmp/venv, tmp/venv/bin, python (link), /usr/bin/python3; the links from python to python3 and inside /usr/bin are left out - source: `places` run on 2026-12-28 on the paths of wipe_test.py
- [x] A path that goes into tmp and out again is stopped by the walk, and the file would survive - source: wipe_test.py:31-47 (`..` goes back one folder after tmp was reported)
- [x] The script asks first, then empties the folder, then looks which paths exist - source: wipe_test.py:77-85
- [x] For an upload folder the end of the path counts - source: https://owasp.org/www-community/attacks/Path_Traversal ("aims to access files and directories that are stored outside the web root"); that resolve() is the right start there is the reasoning of the writer
- [x] Limits: a link can change after the check, and the walk sees symlinks only - source: wipe_test.py:31-43
- [ ] Opinion of the author: if you write a guard, do the damage once in a copy, and compare what is gone with what the guard said; the limit is that this only works where the damage is cheap to stage, and for a payment or a big database he would start with a small model - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: for a render that takes hours, he can live with a check that is too strict - source: the author; new for this video. Waiting for Nghiep
