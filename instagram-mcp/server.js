#!/usr/bin/env node
// Local MCP server for the Instagram API.
// Reads IG_ACCESS_TOKEN (and optional IG_API_VERSION, IG_USER_ID) from ../.env or the environment.
// Token kind picks the host: IG... (Instagram Login) -> graph.instagram.com,
// EAA... (Facebook / Unified login) -> graph.facebook.com, which needs IG_USER_ID.
// Publishing is split in two steps on purpose: create_post_draft makes an unpublished
// container, publish_container makes it live. Claude Code asks before the live step.

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const ENV_PATH = path.join(ROOT, ".env");
if (existsSync(ENV_PATH)) process.loadEnvFile(ENV_PATH);

const API_VERSION = process.env.IG_API_VERSION || "v26.0";
function token() {
  const t = (process.env.IG_ACCESS_TOKEN || "").trim().replace(/^["']|["']$/g, "");
  if (!t) throw new Error(`IG_ACCESS_TOKEN is not set. Put it in ${ENV_PATH} (see SETUP.md).`);
  return t;
}

// Facebook-issued tokens (Facebook Login for Business / Unified login) start with EAA.
const isFacebookToken = () => token().startsWith("EAA");
const base = () => `https://${isFacebookToken() ? "graph.facebook.com" : "graph.instagram.com"}/${API_VERSION}`;

async function ig(method, endpoint, params = {}) {
  const url = new URL(`${base()}/${endpoint.replace(/^\//, "")}`);
  const body = new URLSearchParams();
  const target = method === "GET" ? url.searchParams : body;
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== null && v !== "") target.set(k, String(v));
  }
  target.set("access_token", token());
  const res = await fetch(url, { method, body: method === "GET" ? undefined : body });
  const text = await res.text();
  let json;
  try { json = JSON.parse(text); } catch { json = { raw: text }; }
  if (!res.ok || json.error) {
    const e = json.error || {};
    throw new Error(`Instagram API ${res.status}: ${e.message || text} (type=${e.type ?? "?"}, code=${e.code ?? "?"}, subcode=${e.error_subcode ?? "-"})`);
  }
  return json;
}

let cachedUserId;
async function userId() {
  if (cachedUserId) return cachedUserId;
  if (process.env.IG_USER_ID) return (cachedUserId = process.env.IG_USER_ID.trim());
  if (isFacebookToken()) {
    throw new Error("This is a Facebook-issued (EAA) token, so IG_USER_ID (the Instagram account id) must be set, e.g. in .mcp.json env.");
  }
  return (cachedUserId = (await ig("GET", "me", { fields: "user_id" })).user_id);
}

// Never let the token reach the chat: Instagram's paging links (paging.next / previous) carry it in the URL.
function redact(text) {
  let out = text.replace(/(access_token(?:=|%3D))[^&"'\\\s]+/gi, "$1[hidden]");
  const t = (process.env.IG_ACCESS_TOKEN || "").trim().replace(/^["']|["']$/g, "");
  if (t) for (const form of new Set([t, encodeURIComponent(t)])) out = out.replaceAll(form, "[hidden]");
  return out;
}

const reply = (text) => ({ content: [{ type: "text", text: redact(text) }] });
const wrap = (fn) => async (args) => {
  try { return reply(JSON.stringify(await fn(args), null, 2)); }
  catch (err) { return { isError: true, ...reply(String(err.message || err)) }; }
};

const server = new McpServer({ name: "instagram", version: "0.1.0" });

// ---------- Read ----------

server.tool(
  "get_profile",
  "Get the connected Instagram account's profile: username, bio, follower/following/media counts.",
  {},
  wrap(async () => {
    const common = "username,name,biography,website,profile_picture_url,followers_count,follows_count,media_count";
    return isFacebookToken()
      ? ig("GET", await userId(), { fields: `id,${common}` })
      : ig("GET", "me", { fields: `user_id,account_type,${common}` });
  }),
);

server.tool(
  "list_media",
  "List the account's recent posts with caption, type, permalink, timestamp, like and comment counts.",
  {
    limit: z.number().int().min(1).max(100).default(12).describe("Posts per page"),
    after: z.string().optional().describe("Paging cursor from a previous call's paging.cursors.after"),
  },
  wrap(async ({ limit, after }) => ig("GET", `${await userId()}/media`, {
    fields: "id,caption,media_type,media_product_type,media_url,thumbnail_url,permalink,timestamp,like_count,comments_count",
    limit, after,
  })),
);

server.tool(
  "get_media",
  "Get one post by media id, including carousel children.",
  { media_id: z.string() },
  wrap(({ media_id }) => ig("GET", media_id, {
    fields: "id,caption,media_type,media_product_type,media_url,thumbnail_url,permalink,timestamp,like_count,comments_count,children{id,media_type,media_url}",
  })),
);

server.tool(
  "get_media_insights",
  "Get performance metrics for one post. Default metrics suit image/carousel posts and reels; pass `metrics` to override.",
  {
    media_id: z.string(),
    metrics: z.string().default("views,reach,likes,comments,saved,shares,total_interactions")
      .describe("Comma-separated metric names"),
  },
  wrap(({ media_id, metrics }) => ig("GET", `${media_id}/insights`, { metric: metrics })),
);

server.tool(
  "get_account_insights",
  "Get account-level metrics (reach, views, engagement, follows) over a date range.",
  {
    metrics: z.string().default("reach,views,accounts_engaged,total_interactions,follows_and_unfollows")
      .describe("Comma-separated metric names"),
    period: z.enum(["day", "week", "days_28", "lifetime"]).default("day"),
    metric_type: z.enum(["total_value", "time_series"]).default("total_value"),
    since: z.string().optional().describe("Start date, YYYY-MM-DD or unix seconds"),
    until: z.string().optional().describe("End date, YYYY-MM-DD or unix seconds"),
    breakdown: z.string().optional().describe("e.g. media_product_type, follow_type"),
  },
  wrap(async ({ metrics, period, metric_type, since, until, breakdown }) => {
    const toUnix = (d) => (d && /^\d{4}-\d{2}-\d{2}$/.test(d) ? Math.floor(Date.parse(`${d}T00:00:00Z`) / 1000) : d);
    return ig("GET", `${await userId()}/insights`, {
      metric: metrics, period, metric_type, since: toUnix(since), until: toUnix(until), breakdown,
    });
  }),
);

server.tool(
  "list_comments",
  "List comments (with replies) on a post.",
  {
    media_id: z.string(),
    limit: z.number().int().min(1).max(100).default(50),
    after: z.string().optional(),
  },
  wrap(({ media_id, limit, after }) => ig("GET", `${media_id}/comments`, {
    fields: "id,text,username,timestamp,like_count,hidden,replies{id,text,username,timestamp}",
    limit, after,
  })),
);

server.tool(
  "get_publishing_limit",
  "How many posts the account has published in the last 24 hours against its quota (quota_total in the response).",
  {},
  wrap(async () => ig("GET", `${await userId()}/content_publishing_limit`, { fields: "quota_usage,config" })),
);

// ---------- Draft (not visible on Instagram) ----------

server.tool(
  "search_audio",
  "Search Instagram's audio library for a song or original sound to attach to a Reel. Without a query it returns what is trending. " +
    "Read-only. Only audio Meta has cleared for third-party use is returned, so the choice can differ from the app. Needs an EAA (Unified/Facebook login) token.",
  {
    query: z.string().optional().describe("Song title, artist or keyword; omit for trending audio"),
    audio_type: z.enum(["music", "original_sound"]).default("music"),
  },
  wrap(async ({ query, audio_type }) => {
    if (!isFacebookToken()) throw new Error("The Audio API does not support Instagram Login (IG...) tokens.");
    const { audio = [], ...rest } = await ig("GET", "ig_audio", { audio_type, user_id: await userId(), search_query: query });
    return {
      audio: audio.map((a) => ({
        audio_id: a.audio_id, title: a.title, artist: a.display_artist ?? a.ig_username,
        seconds: a.duration_in_ms && Math.round(a.duration_in_ms / 1000), ads_eligible: a.is_ads_eligible,
        listen: a.on_platform_audio_preview_link, download_url: a.download_url,
      })),
      ...(rest.error ? { error: rest.error } : {}),
    };
  }),
);

server.tool(
  "create_post_draft",
  "Create an UNPUBLISHED media container. Nothing appears on Instagram until publish_container is called with the returned id. " +
    "Media must be at publicly reachable https URLs (JPEG for images). One image_url = single image post; 2-10 = carousel; video_url = reel.",
  {
    caption: z.string().max(2200).optional(),
    image_urls: z.array(z.string().url()).max(10).optional(),
    video_url: z.string().url().optional().describe("Public MP4/MOV URL; creates a Reel"),
    cover_url: z.string().url().optional().describe("Reel cover image URL"),
    share_to_feed: z.boolean().optional().describe("Reel: also show in the main feed grid"),
    alt_text: z.string().optional().describe("Alt text for a single image post"),
    audio_id: z.string().optional().describe("Reel: song or sound to attach, from search_audio. The start point can't be chosen and the result can't be previewed"),
    audio_volume: z.number().int().min(1).max(100).optional().describe("Reel: volume of the attached audio (default 100)"),
    video_volume: z.number().int().min(1).max(100).optional().describe("Reel: volume of the video's own sound when audio_id is set (default 100)"),
  },
  wrap(async ({ caption, image_urls = [], video_url, cover_url, share_to_feed, alt_text, audio_id, audio_volume, video_volume }) => {
    const id = await userId();
    if (audio_id && !video_url) throw new Error("audio_id works for reels (video_url) only.");
    if (video_url && image_urls.length) throw new Error("Give either image_urls or video_url, not both.");
    if (video_url) {
      const c = await ig("POST", `${id}/media`, {
        media_type: "REELS", video_url, cover_url, caption, share_to_feed,
        audio_configuration: audio_id && JSON.stringify({ audio_id, audio_volume, video_volume }),
      });
      return { container_id: c.id, kind: "reel", note: "Video is processing. Poll check_container_status until FINISHED, then publish_container." };
    }
    if (image_urls.length === 1) {
      const c = await ig("POST", `${id}/media`, { image_url: image_urls[0], caption, alt_text });
      return { container_id: c.id, kind: "image" };
    }
    if (image_urls.length >= 2) {
      const children = [];
      for (const url of image_urls) {
        children.push((await ig("POST", `${id}/media`, { image_url: url, is_carousel_item: true })).id);
      }
      const c = await ig("POST", `${id}/media`, { media_type: "CAROUSEL", children: children.join(","), caption });
      return { container_id: c.id, kind: "carousel", children };
    }
    throw new Error("Provide image_urls (1-10) or video_url.");
  }),
);

server.tool(
  "check_container_status",
  "Check whether a draft container is ready to publish (status_code FINISHED) or failed.",
  { container_id: z.string() },
  wrap(({ container_id }) => ig("GET", container_id, { fields: "status_code,status" })),
);

// ---------- Live actions (Claude Code asks before each) ----------

server.tool(
  "publish_container",
  "PUBLISH a draft container to the live Instagram account. This is public and counts against the 24h quota.",
  { container_id: z.string() },
  wrap(async ({ container_id }) => {
    const pub = await ig("POST", `${await userId()}/media_publish`, { creation_id: container_id });
    const media = await ig("GET", pub.id, { fields: "id,permalink,timestamp" });
    return { published: true, ...media };
  }),
);

server.tool(
  "reply_to_comment",
  "Post a public reply to a comment, as the account.",
  { comment_id: z.string(), message: z.string().min(1).max(2200) },
  wrap(({ comment_id, message }) => ig("POST", `${comment_id}/replies`, { message })),
);

server.tool(
  "set_comment_hidden",
  "Hide or unhide a comment on one of the account's posts.",
  { comment_id: z.string(), hidden: z.boolean() },
  wrap(({ comment_id, hidden }) => ig("POST", comment_id, { hide: hidden })),
);

// ---------- Token maintenance ----------

server.tool(
  "refresh_access_token",
  "Extend the long-lived access token by another 60 days and save it to .env. Works once the token is at least 24h old and not yet expired.",
  {},
  wrap(async () => {
    if (isFacebookToken()) {
      throw new Error("Facebook-issued (EAA) tokens can't be refreshed here. Generate a new one in the Meta dashboard (Instagram API -> API setup with Unified login -> Generate token) and put it in .env.");
    }
    const url = new URL("https://graph.instagram.com/refresh_access_token");
    url.searchParams.set("grant_type", "ig_refresh_token");
    url.searchParams.set("access_token", token());
    const res = await fetch(url);
    const json = await res.json();
    if (!res.ok || json.error) throw new Error(`Refresh failed: ${json.error?.message || res.status}`);
    const env = existsSync(ENV_PATH) ? readFileSync(ENV_PATH, "utf8") : "";
    const line = `IG_ACCESS_TOKEN=${json.access_token}`;
    writeFileSync(ENV_PATH, /^IG_ACCESS_TOKEN=.*$/m.test(env) ? env.replace(/^IG_ACCESS_TOKEN=.*$/m, line) : `${env.trimEnd()}\n${line}\n`);
    process.env.IG_ACCESS_TOKEN = json.access_token;
    const expires = new Date(Date.now() + json.expires_in * 1000).toISOString().slice(0, 10);
    return { refreshed: true, expires_on: expires, saved_to: ".env" };
  }),
);

await server.connect(new StdioServerTransport());
