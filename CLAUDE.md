# CLAUDE.md

## Routine

After a **significant change** — one that makes something in this file wrong or incomplete (files added/renamed/reorganized, a new convention adopted, git/LFS setup changed) — say which section is affected and ask:

> Would you like to modify `CLAUDE.md` accordingly?

Do not ask on turns that change nothing here (questions, inspection, small edits that fit existing conventions). Keep this file lean — only what's needed to understand the repo.

## Repository nature

Workspace for managing the **b3d.labs** Instagram handle: product photos, Instagram drafts (carousels, reels, captions), the scripts that make them, and a local MCP server for the Instagram API.

## Layout

- `Contents/` — brand assets (`B3D_Labs.svg`, `B3D_Labs_DP.*`) and one folder per product (`KeyCase`, `CoinBox`, `KumikoShivling`, `Extra_Swirl_5-in-1`, `CustomNameplate`, `ArmRestOrganiser`, `CentreConsoleOrganiser`). Each holds the original photos; products worked up for Instagram also have `Instagram_Draft/` (the ready-to-post files plus `POST.md`: captions, sources, status and links). `Edited/` folders are generated intermediates (e.g. by `coinbox_black_sources.py`) and git-ignored.
- `Standards/` — fixed brand standards, e.g. `reel_end_card.png`.
- `Tools/` — Python helpers: `reel_kit.py` (reels with the standard end card), `imgkit.py`, `music_kit.py` (instruments and mastering for original reel tracks), `strip_gps.py` (removes photo and video locations); `Tools/products/` holds per-product build scripts; `extra_swirl_reel.py` is the reference for steadying and sharpening handheld clips.
- `instagram-mcp/` — Node MCP server (`server.js`), wired up in `.mcp.json`. Run `npm install` there after cloning.
- `SETUP.md` — how to get an Instagram API token into `.env`.

## Git

- GitHub: **public** repo `shivamchudasama/B3D-Labs-Instagram` (public since 2026-12-11), branch `main`. Everything committed is visible to anyone, including unposted product photos.
- **Push after every session:** when a session changes files, finish by committing the work and pushing to `origin main`; no separate go-ahead needed. (Publishing to Instagram still needs explicit approval per post.) If a large push fails with HTTP 401 although the sign-in is valid, use `git -c http.postBuffer=104857600 push origin main`.
- **Publishing through the API:** Instagram fetches media from public URLs. Push first, then pass raw links pinned to that commit: `https://raw.githubusercontent.com/shivamchudasama/B3D-Labs-Instagram/<commit>/<path>`. The API can't delete or archive posts, or save drafts in the Instagram app; the user does those in the app.
- **Songs on reels:** the Instagram MCP's `search_audio` finds library songs (no query lists what's trending) and `create_post_draft` attaches one by `audio_id` (post a video without sound). Songs always play from their beginning, so check the opening and cut the reel to the beat; the `download_url` it returns is only for a private preview, and a song is never committed. Famous songs mostly aren't offered; for those, give the user the no-music reel, cover and caption to post from the app.
- **Raw clips with voices or children stay out of the repo:** git-ignore them for that product and say so in its `POST.md` (example: `Extra_Swirl_5-in-1`). The build scripts read them from the local folder.
- **Strip GPS before committing photos and videos:** iPhone files carry their location. Run `python Tools/strip_gps.py <folder>` on new files, then `python Tools/strip_gps.py --check Contents` must report 0 files. It covers JPEG, HEIC, MOV, MP4 and M4V.
- Media (HEIC/JPG/PNG/MP4/WAV…) is committed as **plain git blobs, not LFS**, by choice: LFS's 1 GB free quota would run out. `.gitattributes` still routes `*.stl`, `*.3mf`, `*.pdf` to LFS.
- Never commit `.env` (Instagram token), `node_modules/` or `.claude/settings.local.json`; all are git-ignored.
