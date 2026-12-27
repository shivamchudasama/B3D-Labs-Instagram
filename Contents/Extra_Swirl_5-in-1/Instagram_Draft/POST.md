# Extra Swirl 5-in-1: Instagram post (DRAFT)

Status: **draft, not posted.** Waiting for approval of the carousel and the reel.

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
A tiny soft-serve machine that never runs out. 🍦

Meet Extra Swirl: five fidgets in one, small enough to sit in your palm. 3D printed in-house at B3D Labs.

▫️ Turn the dial
▫️ Pull the lever
▫️ Twist the swirl
▫️ Slide the tray
▫️ Spin the fan

For the desk, the long call, or the friend who can't sit still. DM us to order yours 📩

👉 Swipe for a closer look. Which one would you reach for first?

#FidgetToy #DeskToy #3DPrinted #GiftIdeas #B3DLabs
```

### Hashtags

Instagram allows at most 5 per post.

- **In the caption:** `#FidgetToy` `#DeskToy` `#3DPrinted` `#GiftIdeas` `#B3DLabs`
- **Swap-ins:** `#DeskAccessories` `#DeskSetup` `#StressRelief` `#SoftServe` `#IceCreamLover` `#3DPrinting` `#MadeInIndia`

### Alt text (add in the app: Edit → Accessibility; the API tool can't set it on carousels)

1. A palm-sized 3D-printed soft-serve machine in cream, maroon and green, with a yellow swirl in a green cup, held in a hand in front of plants.
2. The same toy with five labels: turn the dial, pull the lever, twist the swirl, slide the tray, spin the fan.
3. Front view of the toy on a warm wooden seat, with its orange lever and maroon ball.
4. Close-up of the round dial with three coloured dots, the lever and the green fan on the side.
5. Close-up of the yellow swirl in its green cup on the slatted green tray.
6. The toy under a spotlight on dark wood, with a black background.

## 2. Reel (9:16, 1080×1920, 20.5 s, H.264, 30 fps)

File: `ExtraSwirl_reel_with_music.mp4` · cover: `ExtraSwirl_reel_cover.jpg`

| Time | Shot | Source | On-screen text |
|------|------|--------|----------------|
| 0–3.1 s | Close on the dial and lever, pulling back to the whole toy | IMG_2976 | One tiny machine. · Five ways to fidget · B3D Labs |
| 3.1–5.6 s | Turning the dial | IMG_2970 | 1 · Turn the dial |
| 5.6–7.5 s | Pulling the lever | IMG_2970 | 2 · Pull the lever |
| 7.5–9.4 s | Twisting the swirl | IMG_2970 | 3 · Twist the swirl |
| 9.4–11.9 s | Sliding the tray out and in | IMG_2970 | 4 · Slide the tray |
| 11.9–15 s | Flicking the fan | IMG_2970 | 5 · Spin the fan |
| 15–17.5 s | Moving round the toy on the wood | IMG_2973 | A little joy for your desk · 3D printed in-house at B3D Labs |
| 17.5–20.5 s | **Standard end card** | | B3D LABS · Custom 3D-printed car accessories · DM us to order yours |

Clips not used: IMG_2964 (a small child's hands; worn floor), IMG_2969 (same moves as IMG_2970, but someone with a phone is in the background), IMG_2972 and 2974 (camera still moving into place or out of focus), IMG_2975 and 2977 (similar to the shots used).

Edits:

- **Camera:** each clip is re-framed around the toy, which removes most of the hand shake (56–70% less movement on the shots measured), with a slow push-in on the action shots.
- **Colour:** white balance evened out from the toy's own cream body, so garden and wood shots match; bright window light held back; light vignette.
- **Cuts:** hard cuts on the beat between the five moves.

The end card's tagline says "car accessories", which doesn't describe this product; it is unchanged because the card is a fixed standard.

### Music

`ExtraSwirl_music_original.wav`: an original 20.5 s instrumental owned by B3D Labs, so there's no copyright risk, and it works if the reel is published through the API.

- House style (bansuri-style flute, Rhodes-style keys, soft tabla, round bass, soft high end), a little livelier for a toy: D major, 96 BPM instead of 80.
- A rising santoor note marks each of the five fidgets, and soft percussion follows the moves: ticks for the dial, knocks for the lever and tray, a flutter for the fan. These are composed sounds, not recordings of the toy.
- Mastered to −13.8 LUFS, true peak −1.5 dB, AAC 192 kbps.

### Reel caption

```
One tiny machine, five ways to fidget. 🍦
Turn it, pull it, twist it, slide it, spin it. 3D printed in-house at B3D Labs.
DM us to order yours 📩

#FidgetToy #DeskToy #Satisfying #3DPrinting #B3DLabs
```

## 3. Before publishing

- [ ] Approve the carousel (photo order, labels on slide 2, caption)
- [ ] Approve the reel (cut, music, caption)
- [ ] **Whose design is it?** The captions say "3D printed in-house", not "designed". If B3D Labs designed it, "Designed and 3D printed in-house" can go back in. If the model is someone else's, check that its licence allows selling prints, and credit the designer if it asks for that
- [ ] Add the carousel alt text in the app
