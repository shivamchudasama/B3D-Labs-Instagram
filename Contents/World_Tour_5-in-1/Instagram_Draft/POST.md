# World Tour 5-in-1: Instagram posts (carousel POSTED, reel not yet)

Status: **carousel posted** on 2026-12-31 (12:52 IST) through the API, with the caption below, from commit `a9b19f0`: https://www.instagram.com/p/DhmrfjEl0tk/

**Reel:** not posted; it needs the user's go-ahead.

Rebuild from `Tools/products/`: `world_tour_carousel.py`, `world_tour_reel.py <silent.mp4>` (`--cover` for the cover) and `world_tour_music.py <out.wav>`; then `reel_kit.mux()` (with music) or `reel_kit.compress()` (without).

**The globe's halves are lined up in the edit (asked for by the user on 2026-12-30).** The upper half turns against the lower one, and it was about 30° out of line in the photos and clips: South America sat too far west, Australia under India. `world_tour_globe.py` turns the lower half back about the globe's axis. In the photos the land is the photographed land, moved; coast that comes into view on slides 1 and 3 is taken from IMG_3033, and Madagascar's outline there is redrawn. The shot that shows the twist itself is left as filmed.

**Four moves are named, by the user's choice (2026-12-30):** spin, slide, twist, turn. What the red button and the cream knob do was not filmed, so no slide, caption or shot claims it.

**The raw video clips are not in the repo** (public, and they may carry voices from the background). They stay on the PC in `Contents/World_Tour_5-in-1/`; the reel script needs them there. The reel uses none of their sound.

## 1. Carousel post (4:5, 1080×1350)

| # | File | Source | Why |
|---|------|--------|-----|
| 1 (cover) | `01_india_in_hand.jpg` | IMG_3047 | In the palm, with India in front |
| 2 | `02_how_it_moves.jpg` | IMG_3045 | Labels the four moves |
| 3 | `03_on_the_table.jpg` | IMG_3032 | Front view on warm wood |
| 4 | `04_every_layer.jpg` | IMG_3046 | Close-up: relief and layer lines |
| 5 | `05_button_slider_knob.jpg` | IMG_3049 | Button, slider and knob from behind |
| 6 | `06_by_the_pool.jpg` | IMG_3043 | Holiday light to close |

Left out: IMG_3030, 3031, 3033, 3034, 3035 (similar views on the bench; IMG_3033 is used for the coast), IMG_3040 and 3041 (marked thumbnail), IMG_3042 and 3044 (like slide 6), IMG_3048 (like slide 1, darker).

Edits: Display P3 to sRGB, exposure and white balance matched across slides, background calmed, dust and a nail hole in the bench removed, pink sheen on the red parts turned back to red. On slide 4 the sea is laid anew where South America was moved away, with the photographed layer lines (31 Dec 2026).

### Caption (also in `CAROUSEL_CAPTION.txt`)

```
POV: you just took a world tour without leaving your desk. 🌍

Meet World Tour, a palm-sized globe made to be fidgeted with:

🌍 Spin the globe
🎚️ Slide the slider
🔄 Twist north against south
🟡 Turn the ring

Designed and 3D printed in-house at B3D Labs.

For long calls, busy hands and anyone already planning the next trip. It makes a lovely New Year gift too. 🎁

💬 Where are you off to in 2027?
📤 Send this to your travel buddy
📩 DM us to order yours

#FidgetToys #TravelLovers #DeskSetup #3DPrinting #B3DLabs
```

### Alt text (add in the app: Edit → Accessibility)

1. A palm-sized 3D-printed globe on a green stand, held in a hand in front of plants, with India in view.
2. The same globe with four labels: spin the globe, slide the slider, twist the halves, turn the ring.
3. Front view of the globe on a warm wooden bench, showing Asia, Africa and Australia.
4. Close-up of the globe showing the raised Americas and the yellow equator.
5. Close-up from behind of the red button, the red slider and the cream knob.
6. The globe on an open palm with a blurred swimming pool behind.

## 2. Reel (9:16, 1080×1920, 19.3 s, H.264, 30 fps)

File to post: `WorldTour_reel_with_music.mp4` (original track), or `WorldTour_reel_no_music.mp4` when adding a song in the app · cover: `WorldTour_reel_cover.jpg` · caption: `REEL_CAPTION.txt`

| Time | Shot | Source | On-screen text |
|------|------|--------|----------------|
| 0–2.5 s | The globe spinning, soft background | IMG_3037 | The whole world, in your palm. · World Tour · B3D Labs |
| 2.5–4.4 s | Flicking the globe | IMG_3029 (4K) | 1 · Spin the globe |
| 4.4–6.9 s | Sliding the slider down and up | IMG_3029 (4K) | 2 · Slide the slider |
| 6.9–9.4 s | Turning the upper half against the lower | IMG_3029 (4K) | 3 · Twist the halves |
| 9.4–11.3 s | Turning the ring | IMG_3029 (4K) | 4 · Turn the ring |
| 11.3–13.8 s | By the pool, slow push-in | IMG_3043 (photo) | none |
| 13.8–16.3 s | India in the palm, slow pull-back | IMG_3047 (photo) | No passport needed. · Designed & 3D printed in-house at B3D Labs |
| 16.3–19.3 s | **Standard end card** | | B3D LABS · Custom 3D-printed car accessories · DM us to order yours |

Clips not used: IMG_3028 (the halves are about 80° out of line), IMG_3036 and 3039 (marked thumbnail in full view), IMG_3038 (same as IMG_3037).

Edits:

- **Globe:** the halves are lined up in every clip except the twist. In the two spinning shots the land south of the equator is painted from `Tools/products/world_tour_south.png` (traced from the photos), following the globe's measured rotation and its motion blur.
- **Steady, nothing bent (2026-12-31):** the user found the background watery at 6–10 s. Smoothing the hand's movement had bent the bench and garden behind the toy (about 9 px in the twist shot), and merging frames had smeared them. Both are off in every clip: the garden clips are only shifted, and match the raw footage to about 0.3 px. The toy moves as the hand moved it.
- **Globe's tilt:** in the slider and ring shots the lined-up lower half follows the toy as it tips towards the camera.
- **Colour:** exposure and white balance set from the cream land; pink sheen on the red parts turned back to red.
- **Captions** sit higher than in the earlier reels, so they don't cover the red button.
- **Cuts:** hard cuts on the beat (96 BPM).

The end card's tagline says "car accessories", which doesn't describe this product; it is unchanged because the card is a fixed standard.

### Music

`WorldTour_music_original.wav`: an original instrumental owned by B3D Labs (house style, D major, 96 BPM, a santoor run on every cut), mastered to −14 LUFS. No copyright risk.

### Reel caption

```
Around the world in 19 seconds. 🌍

Spin it, slide it, twist it, turn it. No passport needed.

Designed and 3D printed in-house at B3D Labs.

💬 Where should we stop first?
📤 Send this to the friend who is always planning a trip
📩 DM us to order yours

#FidgetToys #OddlySatisfying #TravelLovers #3DPrinted #B3DLabs
```

## 3. Before publishing

- [x] Carousel approved and posted (2026-12-31)
- [ ] Reel approved, with the original track or a song added in the app
- [x] Fidgets: keep the four named moves (decided 2026-12-30)
- [x] Design credit: B3D Labs' own design (confirmed 2026-12-30)
- [ ] Add the carousel alt text in the app
