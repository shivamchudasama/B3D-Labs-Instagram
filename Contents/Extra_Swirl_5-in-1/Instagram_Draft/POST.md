# Extra Swirl 5-in-1: Instagram post (POSTED)

Status: **carousel posted** on 2026-12-27 through the API, with the caption below, from commit `3eb9a87`: https://www.instagram.com/p/DhdQm5rl0-W/

**Reel posted** by the user from the Instagram app on 2026-12-27 (22:01 IST), with `ExtraSwirl_reel_no_music.mp4`, the reel caption below and audio they added in the app: https://www.instagram.com/reel/DhdWy9jBblS/. The audio matches neither of the two library tracks tested here (see Song).

Rebuild from `Tools/products/`: `extra_swirl_carousel.py`, `extra_swirl_reel.py <silent.mp4>` (`--cover` for the cover) and `extra_swirl_music.py <out.wav>`, then `reel_kit.mux()`.

**The raw video clips are not in the repo.** The repo is public, most clips have people talking in the background, and IMG_2964 shows a small child's hands. They stay on the PC in `Contents/Extra_Swirl_5-in-1/`; the reel script needs them there. The finished reel uses none of the clips' sound.

## 1. Carousel post (4:5, 1080×1350)

| # | File | Source | Why |
|---|------|--------|-----|
| 1 (cover) | `01_in_hand.jpg` | IMG_2966 | In the palm: shows the size at once, with every colour in view |
| 2 | `02_five_fidgets.jpg` | IMG_2967 | Labels the five moving parts, which photos alone don't explain |
| 3 | `03_on_the_desk.jpg` | IMG_2978 | Front view on warm wood |
| 4 | `04_dial_lever_fan.jpg` | IMG_2968 | Close-up of the dial, lever and fan |
| 5 | `05_swirl_and_tray.jpg` | IMG_2978 (closer crop) | Close-up of the swirl and tray |
| 6 | `06_spotlight.jpg` | IMG_2982 | Dark, dramatic closing shot |

Left out: IMG_2965 (same view as slide 1, with a building behind), IMG_2979 and 2981 (black and white hides the colours), IMG_2980 (out of focus), IMG_2983 (near copy of slide 6).

Edits:

- **Colour:** Display P3 to sRGB; casts removed so the cream, maroon and green match across all slides (blue skylight had turned the maroon purple and the green teal).
- **Light:** toy brightened, background darkened and calmed so the toy stands out.
- **Clean-up:** scuffs on the side panel, dust and marks on the wood, and a white drip on the backrest removed; a pale pot behind the toy darkened.
- **Not altered:** the toy's shape, parts and printed layer lines, including the small seam on the lever ball.

### Caption

```
POV: your desk just got its own ice cream machine. 🍦

Meet Extra Swirl, a palm-sized 3D printed fidget toy with five satisfying moves:

1️⃣ Turn the dial
2️⃣ Pull the lever
3️⃣ Twist the swirl
4️⃣ Slide the tray
5️⃣ Spin the fan

Designed and 3D printed in-house at B3D Labs.

For long calls, busy hands and anyone who clicks their pen through every meeting. It makes a lovely New Year gift too. 🎁

💬 Which one would you reach for first, 1 to 5?
📤 Send this to the friend who can't sit still
📩 DM us to order yours

#FidgetToys #DeskSetup #3DPrinting #GiftIdeas #B3DLabs
```

### Hashtags

Instagram allows at most 5 per post.

- **Carousel:** `#FidgetToys` `#DeskSetup` `#3DPrinting` `#GiftIdeas` `#B3DLabs`
- **Reel:** `#FidgetToys` `#OddlySatisfying` `#DeskToy` `#3DPrinted` `#B3DLabs`
- **Swap-ins:** `#DeskAccessories` `#SatisfyingVideos` `#SoftServe` `#IceCreamLover` `#MadeInIndia` `#SmallBusinessIndia`

### Alt text (add in the app: Edit → Accessibility; the API tool can't set it on carousels)

1. A palm-sized 3D-printed soft-serve machine in cream, maroon and green, with a yellow swirl in a green cup, held in a hand in front of plants.
2. The same toy with five labels: turn the dial, pull the lever, twist the swirl, slide the tray, spin the fan.
3. Front view of the toy on a warm wooden seat, with its orange lever and maroon ball.
4. Close-up of the round dial with three coloured dots, the lever and the green fan on the side.
5. Close-up of the yellow swirl in its green cup on the slatted green tray.
6. The toy under a spotlight on dark wood, with a black background.

## 2. Reel (9:16, 1080×1920, 23 s, H.264, 30 fps)

File to post: `ExtraSwirl_reel_no_music.mp4` with the song below · cover: `ExtraSwirl_reel_cover.jpg` · backup with the original track (an earlier 20.9 s cut at 94 BPM, built from commit `653823b`): `ExtraSwirl_reel_with_music.mp4`

| Time | Shot | Source | On-screen text |
|------|------|--------|----------------|
| 0–3.3 s | The toy in the palm, slow push-in | IMG_2966 (photo) | One tiny machine. · Five ways to fidget · B3D Labs |
| 3.3–5 s | Turning the dial | IMG_2969 | 1 · Turn the dial |
| 5–6.7 s | Pulling the lever | IMG_2970 | 2 · Pull the lever |
| 6.7–9.2 s | Twisting the swirl (half speed) | IMG_2969 | 3 · Twist the swirl |
| 9.2–10.8 s | Sliding the tray out and in | IMG_2969 | 4 · Slide the tray |
| 10.8–13.3 s | Flicking the fan | IMG_2969 | 5 · Spin the fan |
| 13.3–16.7 s | Close-up gliding from the swirl up to the dial | IMG_2978 (photo) | none |
| 16.7–20 s | Under the spotlight, slow push-in | IMG_2982 (photo) | A little joy for your desk · Designed & 3D printed in-house at B3D Labs |
| 20–23 s | **Standard end card** | | B3D LABS · Custom 3D-printed car accessories · DM us to order yours |

Clips not used: IMG_2964 (a small child's hands; worn floor), IMG_2972 and 2974 (camera still moving into place or out of focus), IMG_2973, 2975, 2976 and 2977 (walking round the toy: shaky, and out of focus or blurred in places). In IMG_2969 someone with a phone comes into the background during the lever move, so that move comes from IMG_2970.

**Revision 2 (2026-12-27):** rebuilt because the first version was shaky and blurry. Its camera followed the toy, which passed the hand's wobble on to the whole background, and it used the softest clip zoomed in, plus an opening that was out of focus.

Edits:

- **Steady:** the background stays still as filmed; only the toy and the hand under it are smoothed.
- **Sharp:** clips shown at about their own size, each frame merged with its neighbours to clear the compression noise, then sharpened. The photo shots come from the 12 MP originals.
- **Colour:** exposure and white balance set from the toy's own cream body, so the clips match; bright window light held back; light vignette.
- **Cuts:** hard cuts on the beat.

The end card's tagline says "car accessories", which doesn't describe this product; it is unchanged because the card is a fixed standard.

### Song

**Chosen by the user (2026-12-27): "Christmas Hip Hop" by tinimcmvp.** The API's library has it as "Christmas Hip Hop 5", `audio_id` 1397437341188604, an original sound of 2:10. No other version by this artist is offered. The song must never be saved in this repo or baked into the file; it is attached when posting.

How the song runs (72 BPM): loud voice intro 0–2.4 s, quiet melody 3–13 s, light drums from 13 s, three "ho ho ho"-like bursts 18–20 s, and the beat drops at 0:20, about 11 dB louder. The reel is cut to that: melody on the first cut, drums on the photo close-up, drop on the end card. The same cut also fits the song started at 0:20.

- **Through the API** the song always plays from its first second, so the drop is heard only on the end card.
- **In the app** the user can post the no-music file and choose the part from 0:20, so the full beat runs under the whole reel.

Earlier proposal, not used: "Flavor Town" by Jumbo, `audio_id` 3945133165775800 (94 BPM; its cut is in commit `653823b`).

### Backup music

`ExtraSwirl_music_original.wav`: an original 20.9 s instrumental owned by B3D Labs, so there's no copyright risk, and it works if the reel is published through the API.

- House style (bansuri-style flute, Rhodes-style keys, soft tabla, round bass, soft high end), a little livelier for a toy: D major, 94 BPM instead of 80.
- A rising santoor note marks each of the five fidgets, and soft percussion follows the moves: ticks for the dial, knocks for the lever and tray, a flutter for the fan. These are composed sounds, not recordings of the toy.
- Mastered to −14.0 LUFS, true peak −1.5 dB, AAC 192 kbps.

### Reel caption

```
Wait for the fan. 🍦

One tiny ice cream machine, five ways to fidget. Turn it, pull it, twist it, slide it, spin it.

Designed and 3D printed in-house at B3D Labs.

💬 Which move is your favourite, 1 to 5?
📤 Send this to your pen-clicking colleague
📩 DM us to order yours

#FidgetToys #OddlySatisfying #DeskToy #3DPrinted #B3DLabs
```

## 3. Before publishing

- [x] Carousel approved (2026-12-27)
- [x] Reel posted by the user (2026-12-27)
- [x] Design credit: it is B3D Labs' own design (confirmed 2026-12-27), so the captions and the reel say "designed and 3D printed in-house"
- [ ] Add the carousel alt text in the app
