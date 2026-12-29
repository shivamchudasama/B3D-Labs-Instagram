# Double Shot 5-in-1: Instagram post (carousel POSTED, reel not yet)

Status: **carousel posted** on 2026-12-29 (19:47 IST) through the API, with the caption below, from commit `9c07fea`: https://www.instagram.com/p/DhiRUAlmlxU/

**Reel:** the user posts it from the Instagram app with a song of their choice: `DoubleShot_reel_no_music.mp4`, cover `DoubleShot_reel_cover.jpg`, caption `REEL_CAPTION.txt`. Add its link here once it is up.

**Body colour: black (asked for by the user on 2026-12-28).** The toy was photographed and filmed with a cream body; the body is recoloured to black in every slide, the cover and the reel. The dial knob, the 9, the dot and the dial marks stay cream, and all coloured parts are as photographed. The cream version is in commit `e3da20d`; `BODY = "cream"` in `double_shot_carousel.py` builds it again.

Rebuild from `Tools/products/`: `double_shot_carousel.py`, `double_shot_reel.py <silent.mp4>` (`--cover` for the cover) and `double_shot_music.py <out.wav>`; the black body comes from `double_shot_black.py`. Then `reel_kit.mux()` (with music) or `reel_kit.compress()` (without).

**The raw video clips are not in the repo.** The repo is public, some clips have voice-like sound in the background, and IMG_2995 shows a child's hand. They stay on the PC in `Contents/Double_Shot_5-in-1/`; the reel script needs them there. The finished reel uses none of the clips' sound, and nothing from IMG_2995.

## 1. Carousel post (4:5, 1080×1350)

| # | File | Source | Why |
|---|------|--------|-----|
| 1 (cover) | `01_in_hand.jpg` | IMG_2990 | In the palm: shows the size at once, with every colour in view |
| 2 | `02_five_fidgets.jpg` | IMG_3006 | Labels the five moving parts; the tray is out, so all five can be seen |
| 3 | `03_on_the_table.jpg` | IMG_2998 | Front view on warm wood |
| 4 | `04_tray_out.jpg` | IMG_3005 | From the side with the tray pulled out |
| 5 | `05_the_pour.jpg` | IMG_3004 | Close-up of the handle, the "coffee" and the cup |
| 6 | `06_dial_lever_fan.jpg` | IMG_2991 | Close-up of the dial, lever and fan |
| 7 | `07_spotlight.jpg` | IMG_3001 | Dark, dramatic closing shot |

Left out: IMG_2988 and 2989 (near copies of slide 1), IMG_2999 (softer copy of slide 3), IMG_3002 and 3003 (near copies of slide 7), IMG_3007, 3008 and 3009 (near copies of slide 2; 3008 has buildings behind). IMG_2987 is the reel cover.

Edits:

- **Colour:** Display P3 to sRGB; the blue cast of open shade removed, so the red, maroon and green match across all slides.
- **Black body:** matched to a real part: the dial plate is black filament in the same light and reflects about 6 % as much as the cream beside it. The photographed shading, layer lines and edge highlights are kept.
- **Light:** toy brightened, background calmed and set a little lighter than for the cream version, so the black body stands out.
- **Clean-up:** dust, a smudge and a nail hole in the bench removed; white pots behind the bench darkened.
- **Not altered:** the toy's shape, its other parts and the printed layer lines.

### Caption (also in `CAROUSEL_CAPTION.txt`)

```
POV: your desk just got its own espresso machine. ☕

Meet Double Shot, a palm-sized 3D printed fidget toy with five satisfying moves:

1️⃣ Turn the dial
2️⃣ Pull the lever
3️⃣ Twist the handle
4️⃣ Slide the tray
5️⃣ Spin the fan

3D printed in-house at B3D Labs.

All the ritual of a good coffee, without the third cup. For long calls, busy hands and anyone who runs on espresso. It makes a lovely New Year gift too. 🎁

💬 Which one would you reach for first, 1 to 5?
📤 Send this to the friend who can't start the day without coffee
📩 DM us to order yours

#FidgetToys #CoffeeLovers #DeskSetup #3DPrinting #B3DLabs
```

### Hashtags

Instagram allows at most 5 per post.

- **Carousel:** `#FidgetToys` `#CoffeeLovers` `#DeskSetup` `#3DPrinting` `#B3DLabs`
- **Reel:** `#FidgetToys` `#OddlySatisfying` `#CoffeeLovers` `#3DPrinted` `#B3DLabs`
- **Swap-ins:** `#Espresso` `#CoffeeTime` `#DeskToy` `#GiftIdeas` `#MadeInIndia` `#SmallBusinessIndia`

### Alt text (add in the app: Edit → Accessibility; the API tool can't set it on carousels)

1. A palm-sized 3D-printed espresso machine in black, with red, green and orange parts, with a yellow cup on its tray, held in a hand in front of plants.
2. The same toy with five labels: turn the dial, pull the lever, twist the handle, slide the tray, spin the fan.
3. Front view of the toy on a warm wooden bench, with its black body, red lever and cream dial knob.
4. Side view with the green tray pulled out, carrying the cup and the orange filter holder.
5. Close-up of the red handle, the orange filter holder and brown coffee pouring into a yellow cup.
6. Close-up of the cream dial, the red lever and the green fan on the side.
7. The toy under a spotlight on dark wood, with a black background.

## 2. Reel (9:16, 1080×1920, 21.7 s, H.264, 30 fps)

File to post: `DoubleShot_reel_with_music.mp4` (original track), or `DoubleShot_reel_no_music.mp4` when adding a song in the app · cover: `DoubleShot_reel_cover.jpg` · caption: `REEL_CAPTION.txt`

| Time | Shot | Source | On-screen text |
|------|------|--------|----------------|
| 0–2.7 s | From a close-up of the filter holder back to the whole machine | IMG_2996 (4K) | One tiny espresso machine. · Five ways to fidget · B3D Labs |
| 2.7–4.7 s | Turning the dial | IMG_2993 | 1 · Turn the dial |
| 4.7–6.7 s | Pulling the lever down and up | IMG_2993 | 2 · Pull the lever |
| 6.7–8.7 s | Twisting the handle | IMG_2993 | 3 · Twist the handle |
| 8.7–11.3 s | Sliding the tray out, in and out | IMG_2994 | 4 · Slide the tray |
| 11.3–13.3 s | Flicking the fan twice | IMG_2994 | 5 · Spin the fan |
| 13.3–16 s | Turning the whole machine round | IMG_2996 (4K) | none |
| 16–18.7 s | Under the spotlight, slow push-in | IMG_3001 (photo) | All the ritual. Zero caffeine. · 3D printed in-house at B3D Labs |
| 18.7–21.7 s | **Standard end card** | | B3D LABS · Custom 3D-printed car accessories · DM us to order yours |

Clips not used: IMG_2992 (same moves as IMG_2993, further away), IMG_2995 (a child's hand), IMG_2997 (the first seconds are soft and the camera jumps back quickly), IMG_3010 and 3011 (apartment buildings behind, and the toy leaves the frame).

Edits:

- **Steady:** every shot is anchored on the room behind the toy, which moves by about 0.1 px. The toy still rocks a little when the hand plays with it, as it really did.
- **Sharp:** clips shown at about their own size; the 1080p ones are merged with their neighbouring frames to clear the compression noise.
- **Colour:** exposure and white balance set from the toy's cream body as filmed; reds that the phone showed as pink, and maroon as purple, turned back.
- **Black body:** the body is tracked through every shot and repainted as in the photos; hands, lever, dial and fan stay in front of it.
- **Soft edges (revision 2 of the black version):** the user saw jagged edges around the black body. Its outline is now taken from the filmed edge and fades as softly as it does there, without the thin pale and dark lines around it.
- **No flicker (revision 3):** the user saw flicker at 0:10 to 0:13. The gaps in the fan, the outline of the flicking finger and the softness of the edges were worked out afresh in every frame; now they are fixed for the whole shot and move with the toy. At 12.57 and 12.60 s the black had also slipped off the toy by 6 px, because the finger hid the points it is tracked by; it is now tracked on the lower end of the fan side, which no hand covers.
- **Cuts:** hard cuts on the beat (90 BPM).

The end card's tagline says "car accessories", which doesn't describe this product; it is unchanged because the card is a fixed standard.

### Music

`DoubleShot_music_original.wav`: an original 21.7 s instrumental owned by B3D Labs, so there's no copyright risk, and it works if the reel is published through the API.

- House style (bansuri-style flute, Rhodes-style keys, soft tabla, round bass, soft high end) as a small coffee bar: G major, 90 BPM, lightly swung.
- A rising santoor note marks each of the five fidgets, and soft percussion follows the moves. These are composed sounds, not recordings of the toy.
- Mastered to −14 LUFS, AAC 192 kbps.

Library songs that fit by title, if a song is preferred (found with `search_audio` on 2026-12-28; not listened to, and the reel is not cut to them): "Coffee Break" by Giulio Cercato (`audio_id` 1063338476351968), "Coffee Cart" by Fellow Travelers (904883635612704), "Coffee Shop Talk" by Fellow Travelers (1057105246775705).

### Reel caption

```
Pull a shot. Skip the caffeine. ☕

One tiny espresso machine, five ways to fidget. Turn it, pull it, twist it, slide it, spin it.

3D printed in-house at B3D Labs.

💬 Which move is your favourite, 1 to 5?
📤 Send this to the colleague who runs on coffee
📩 DM us to order yours

#FidgetToys #OddlySatisfying #CoffeeLovers #3DPrinted #B3DLabs
```

## 3. Before publishing

- [x] Carousel approved and posted (2026-12-29)
- [ ] Reel posted by the user from the app, with a song added there
- [ ] Black version confirmed as one you can print and deliver (these pictures are recoloured, not photos of a black print)
- [ ] Design credit: the captions and the reel say "3D printed in-house". If Double Shot is B3D Labs' own design, change it to "designed and 3D printed in-house"
- [ ] Add the carousel alt text in the app
