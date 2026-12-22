"""Hash every file of two build folders and compare them. Written for this video; Python 3.12, stdlib only.

lab-to-prod pull request 94 checked a dependency patch this way: the blog was built before and after the patch,
42 pages and 84 output files, and all 84 were identical. The folders below are made up, built in a temporary
folder: 42 pages (40 posts with a picture each, a home page and a 404 page) and a feed and a sitemap, 84 files in
all. They are not the real file list of the blog.

Run:  python3 build_diff.py            (three made-up patches)
      python3 build_diff.py OLD NEW    (your own two build folders)
"""
import difflib
import hashlib
import sys
import tempfile
from pathlib import Path


def digests(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


def compare(old, new):
    a, b = digests(old), digests(new)
    changed = sorted(k for k in a.keys() & b.keys() if a[k] != b[k])
    missing, added = sorted(a.keys() - b.keys()), sorted(b.keys() - a.keys())
    same = len(a.keys() & b.keys()) - len(changed)
    print(f"  {same} of {len(a)} identical, {len(changed)} changed, {len(missing)} missing, {len(added)} new")
    for name in changed[:1]:  # the first difference of the first changed file
        lines = difflib.unified_diff((old / name).read_text().splitlines(), (new / name).read_text().splitlines(), n=0)
        print(f"  first changed file: {name}")
        for line in [ln for ln in lines if ln[:1] in "-+" and ln[:3] not in ("---", "+++")][:2]:
            print("    " + line)


def build(root, title="Don't trust green", stamp=""):
    """A made-up static site: what a blog build writes, in miniature."""
    meta = f'<meta name="built" content="{stamp}">' if stamp else ""
    for n in range(1, 41):
        page = root / f"posts/{n:02d}"
        page.mkdir(parents=True)
        (page / "index.html").write_text(f"<html><head>{meta}<title>Post {n}</title></head></html>\n")
        (page / "card.svg").write_text(f'<svg><text>Post {n}</text></svg>\n')
    for name in ("index.html", "404.html"):
        (root / name).write_text(f"<html><head>{meta}<title>{name}</title></head></html>\n")
    (root / "rss.xml").write_text(f"<rss>\n<channel>\n<item>\n<title>{title}</title>\n</item>\n</channel>\n</rss>\n")
    (root / "sitemap.xml").write_text("<urlset>" + "".join(f"<url>/posts/{n:02d}/</url>" for n in range(1, 41))
                                      + "</urlset>\n")


if len(sys.argv) == 3:
    compare(Path(sys.argv[1]), Path(sys.argv[2]))
else:
    with tempfile.TemporaryDirectory() as tmp:
        before, *after = (Path(tmp) / name for name in ("before", "nothing", "feed", "stamp"))
        build(before)
        build(after[0])
        build(after[1], title="Don&apos;t trust green")
        build(after[2], stamp="2026-12-17T09:41:07Z")
        for label, folder in zip(("a patch that changed nothing", "a patch that changed how the feed escapes '",
                                  "no patch at all, but the build writes the time"), after):
            print(label)
            compare(before, folder)
