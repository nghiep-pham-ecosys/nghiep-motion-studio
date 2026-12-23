# nghiep-motion-studio: rules for Claude Code

Public repository. Read `docs/spec.md` first.

- No paid API or paid service. If one is needed, state the estimated monthly cost and stop for Nghiep's yes.
- Nothing is published from this repo. Videos reach YouTube only after Nghiep reviews them (via lab-to-prod).
- Characters and art are original. Never copy characters, images or music from other channels.
- No material from any employer or client of the author. No personal data.
- Rendered output (mp4, wav, frames) stays out of git; CI fails on tracked files over 2 MB.
- No AI label in videos (decided 2026-12-23): no "AI voice" / "Made with AI" chip, no spoken AI line, no AI wording in
  descriptions, playlist descriptions or comment tags, and `synthetic_media: false` on every upload item. YouTube
  Help answer 14328491 needs no disclosure for one's own cloned voice or non-realistic animation; AI-generated music
  would need it (none is made here). Rule and source: "No AI label" in `docs/voices.md`.
- Commits and PR titles: `feat|fix|chore|refactor|docs|test|ci: description`, body `Refs nghiep-motion-studio#<n>`.
