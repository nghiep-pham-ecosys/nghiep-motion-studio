# Lesson 2027-01-05: Is this file under /tmp? Four checks, and one of them is right every time

The merged work behind this lesson: `nms-tmp-guard-upload-count` in the lab-to-prod work ledger, pull request 126 of
nghiep-motion-studio, merged 2026-12-19. https://github.com/nghiep-pham-ecosys/nghiep-motion-studio/pull/126

The lab-to-prod post of 2027-01-01 ("The symlink that walked past /tmp") used the same work and stops at the merged check. This
lesson goes one step further. `wipe_test.py` was written for this video on 2026-12-28. It empties a stand-in folder and compares four
checks with what is really gone. The merged check gives 1 wrong answer in 6.

The links were opened on 2026-12-28.

## Concept

- **Symlink:** a small file that holds the path of another file or folder. When a program opens the link, Linux follows it.
- **Virtual environment (venv):** a folder with its own Python packages. On Linux, its `bin/python` is usually a symlink to the Python of the
  system. https://docs.python.org/3/library/venv.html
- `Path.resolve()` makes a path absolute, "resolving any symlinks". It gives the place where the walk ends, and nothing about the way there.
  https://docs.python.org/3/library/pathlib.html
- `/tmp` is not for keeping things. On the author's machine (Ubuntu in WSL) the rule `D /tmp 1777 root root 30d` in
  /usr/lib/tmpfiles.d/tmp.conf applies: at boot, systemd removes the contents of a folder with a `D` line.
  https://www.freedesktop.org/software/systemd/man/latest/tmpfiles.d.html ,
  https://www.freedesktop.org/software/systemd/man/latest/systemd-tmpfiles.html

## Worked example

### Why the check exists

On 2026-12-01 a WSL restart after an out-of-memory stop emptied /tmp in the middle of a render that takes hours. The venv and the inputs
were in there. Since pull request 126, a long job refuses to start when an input, a venv or an output folder lies under /tmp.

### Six paths, four checks

`tmp` and `home` are two new folders that stand in for /tmp and for the home folder. The script asks each check first. Then it empties
`tmp`, as a restart does, and looks which paths still exist.

| Path | Text | Resolved | Merged | Every step | After |
|---|---|---|---|---|---|
| tmp/job/scenes.json | in tmp | in tmp | in tmp | in tmp | gone |
| tmp/venv/bin/python | in tmp | - | in tmp | in tmp | gone |
| home/link.json | - | in tmp | in tmp | in tmp | gone |
| home/venv/bin/python | - | - | - | in tmp | gone |
| tmp-old/scenes.json | in tmp | - | - | - | there |
| home/job/scenes.json | - | - | - | - | there |
| wrong answers | 3 | 2 | 1 | 0 | |

1. **Text:** does the path start with the letters of the folder? It is wrong 3 times. It blocks the neighbour `tmp-old`, and it misses both paths that
   start in `home` and lead into `tmp`.
2. **Resolved:** follow the links to the end, then ask. This was the first commit of the pull request. It is wrong 2 times. The Python of a venv in
   `tmp` ends in /usr/bin, so the check sees nothing. The review before the merge found this one.
3. **Merged:** ask twice, for the path as written and for the resolved path. Wrong 1 time: `home/venv` is a link to `tmp/venv`. As
   written, the path starts in `home`. Resolved, it ends in /usr/bin. Only the middle of the way is in `tmp`.
4. **Every step:** walk along the path, one part at a time. At each link, go on from where it points. If any place on the way lies in `tmp`, the
   path needs `tmp`. Wrong 0 times here.

The merged code was also called with the real /tmp on 2026-12-28: for a link in the home folder to a venv in /tmp, `check_not_tmp` lets
the job start.

### How the walk works

A list holds the parts that are still to do. Take one part, add it to the current place, and report the place. If the place is a link,
put the parts of its target on the list and go back one folder. After 40 links the walk gives up, because a link can point to
itself.

For `home/venv/bin/python`, the walk goes: home, home/venv (a link), tmp, tmp/venv, tmp/venv/bin, tmp/venv/bin/python (a link), /usr/bin/python3.
Links inside the venv (python to python3) and inside /usr/bin are left out here.

## Edge cases

- The answers hold for the moment of the check. A link can change a second later.
- The walk sees symlinks only. A bind mount or a file that names another path (such as a config file) is invisible to it.
- `tmp/../home/x` goes through `tmp` on paper. `every_step` calls that "in tmp", although the file survives. The merged check does not.
- 6 paths are 6 cases, not a proof.
- For a different question another check is right. "May this user read a file outside the upload folder?" asks where the walk ends, and there
  `resolve()` is the right start.
- `is_relative_to` in pathlib compares path parts, so it does not fall for `tmp-old`. It does not follow links either.

## Quiz

1. A venv lies in /tmp. Why does `resolve()` say that its Python is somewhere else?
   Answer: `bin/python` is a link to the Python of the system, and `resolve()` gives only the end of the way.
2. `home/venv` is a link to `/tmp/venv`. Why does it not help to check the start and the end?
   Answer: the start is in home, and the end is in /usr/bin. Only a step in between is in /tmp.
3. How do you find out which check is right, without trusting any of them?
   Answer: empty a stand-in folder, and look which paths are gone.
