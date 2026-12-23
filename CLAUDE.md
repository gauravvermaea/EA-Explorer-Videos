# EA Explorer Videos: for Claude

This repository holds the finished videos as files, for people who cannot reach YouTube (CC BY 4.0). Everything about
how the work is done, and where it stands, is in the code repository, cloned beside this one as `EA-Enterpise`
(GitHub gauravvermaea/EA-Explorer): read its `CLAUDE.md`, `claude/continuity.md` and `docs/handover.md` first.

## How videos get here

- They are made in the code repository's `videos/` folder (ignored by git there, never checked in): `videos\make-all.ps1`
  films the How do I pages and the stories on the screens (`-Kind how-do-i`, `-Only <names>`); command-line How do I
  pages get no video (owner, 15 Dec 2026).
- They are copied into `videos/` here (the same folders: `how-do-i/<page>/`, `Demos/<name>/`, `Guides/`, `EA-Explorere-At-Work/`) and
  pushed one at a time by `push-videos.ps1` (files of 100 MB or more are refused by GitHub). `work\prepare-19.5.ps1 -Videos`
  in the code repository does both; since 23 Dec 2026 `videos\make-videos.ps1` makes what is left, copies it here (a video of
  95 MB or more made smaller first) and pushes it.
- `push-videos.ps1`, `make-page.py` and `index.html` are this folder's own and stay out of git (`.gitignore`).

## YouTube

- The owner uploads to YouTube himself, at his own pace, and keeps every video's title, description and link in
  `videos\EA Explorer YouTube videos.xlsx` in the code repository; `eax site build` puts each linked video on its page.
- The YouTube OAuth client and token stay in the code repository's `work/` and are never shown.
- Release 20 is the whole YouTube set-up (channel, playlists, every video uploaded, the role-wise demos).

## Rules

The owner (Gaurav Verma) runs git and uploads; Claude writes files and scripts. No password or token in any file.
