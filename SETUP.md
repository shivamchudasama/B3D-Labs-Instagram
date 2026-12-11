# Connecting b3d.labs to Claude via the Instagram API

This uses **Instagram API with Instagram Login** (host `graph.instagram.com`). You don't need a Facebook Page.
You do these steps once, in your own browser. Claude never handles your password.

## 1. Make the account Professional

Instagram app → Settings → *Account type and tools* → **Switch to professional account**, then pick **Creator** or **Business**.

## 2. Create a Meta app

1. Go to <https://developers.facebook.com/apps> → **Create app**. Log in with the Facebook account you'll manage the app from.
2. Use case: **Manage messaging & content on Instagram**, also shown as "Instagram API". App type: **Business**.
3. In the app dashboard, open **Instagram → API setup with Instagram login**.

## 3. Add yourself as a tester and generate a token

1. App roles → **Roles** → add the `b3d.labs` Instagram account as an **Instagram Tester**.
2. Accept the invite in Instagram: Settings → *Website permissions → Apps and websites → Tester invites*.
   The web version at instagram.com/accounts/manage_access works too.
3. Back in **API setup with Instagram login** → *Generate access tokens* → **Add account** → log in as b3d.labs and approve.
4. Copy the generated token. It's a **long-lived token, valid for 60 days**.

Permissions it should include:

| Permission | Used for |
|---|---|
| `instagram_business_basic` | profile, posts |
| `instagram_business_content_publish` | posting |
| `instagram_business_manage_comments` | reading, replying to and hiding comments |
| `instagram_business_manage_insights` | analytics |

While the app stays in **Development mode** and you're a tester on your own account, you don't need App Review.

## 4. Give the token to the server

Create a file named `.env` in this folder (`notepad .env`) containing:

```
IG_ACCESS_TOKEN=paste-your-IG-token-here
IG_API_VERSION=v26.0
```

Replace the placeholder with the token, on one line with no quotes, and save.

Newer Meta apps (including B3D.LABS Manager) no longer offer *API setup with Instagram login*; tokens come from
**Instagram API → API setup with Unified login → Generate access tokens → Generate token** and start with `EAA`.
The server handles both kinds: `IG…` tokens go to `graph.instagram.com`, `EAA…` tokens go to `graph.facebook.com`
using the account id `IG_USER_ID` set in `.mcp.json`. `EAA` tokens can't be renewed with `refresh_access_token`; generate a new one instead. `.env` is git-ignored, and Claude is blocked from reading it.

## 5. Restart Claude Code in this folder

Open a new session in this folder and approve the `instagram` MCP server when prompted. Then ask, for example, *"show my Instagram profile"*.

## Day-to-day notes

- **Posting is two steps.** `create_post_draft` makes an unpublished container. `publish_container` makes it live, and Claude Code asks you before every publish, reply or hide.
- **Images must be at a public https URL** (JPEG). Instagram downloads them itself, so it can't take a file from your PC. Any public host works: a GitHub repo raw URL, Cloudinary, S3, and so on.
- **Token expiry:** ask Claude to run `refresh_access_token` any time after the first 24 h and before day 60. It writes the new token to `.env`.
- **Limit:** 100 published posts per 24 h (as reported by `get_publishing_limit`). A carousel counts as one.
- **API version:** set by `IG_API_VERSION` in `.env` (default `v26.0`).
