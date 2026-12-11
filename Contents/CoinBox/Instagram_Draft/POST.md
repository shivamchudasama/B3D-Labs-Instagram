# CoinBox: Instagram post (POSTED)

Status: **posted.** The carousel was posted from the Instagram app on 2026-12-11 (https://www.instagram.com/p/Dgz-uRZHyN0/). The first reel (with the dusty IMG_2336 shot) was posted from the app and then deleted. The revision-4 reel was published by Claude through the API on 2026-12-11 (https://www.instagram.com/reel/Dg0Y_TMhGrq/), served from this repo (now public) at commit `fff3594`, with the same caption as the first reel.

Rebuild everything with `python Tools/products/coinbox_black_sources.py` (the in-car edits), then `coinbox_carousel.py`, `coinbox_reel.py <out.mp4>` and `coinbox_music.py <out.wav>` (see `Tools/`).

**Revision 2 (2026-12-11):** the white/grey prototype with the grainy lid is no longer shown. IMG_2334 and IMG_2339 are dropped. In the in-car shots (IMG_2335, 2336, 2337 and the 2338 collage) the prototype was recoloured to the real all-black box, and the closed lid got the real smooth matte finish with the embossed logo taken from IMG_2829. The edited sources are generated into `Contents/CoinBox/Edited/` (git-ignored) by `coinbox_black_sources.py`.

**Revision 3:** the closed in-car shot (IMG_2335, with the transplanted logo) is no longer used in the reel or the carousel, because the logo didn't look right. The carousel is now 4 slides.

**Revision 4 (2026-12-12):** IMG_2336 is no longer used in the reel: even after the edit it showed dust, scratches, crumbs and glare on the console. The reel's second shot is now a closer pan over the clean IMG_2337 edit.

## 1. Carousel post (4:5, 1080×1350)

| # | File | Source | Why |
|---|------|--------|-----|
| 1 (cover) | `01_fitted_in_console.jpg` | IMG_2337 → edited | The black box open in its console slot: the "made to fit" proof |
| 2 | `02_with_coins.jpg` | IMG_2827 | In use, with everyday Indian coins |
| 3 | `03_open_studio.jpg` | IMG_2828 | Open, studio |
| 4 | `04_closed_lid.jpg` | IMG_2829 | Closed, embossed lid, studio |

Left out: IMG_2334 and IMG_2339 (white prototype), IMG_2335 (closed in-car shot; logo didn't look right), IMG_2336 (same view as IMG_2337, with wiring, dust and crumbs), IMG_2338 (collage), IMG_2816 / 2817 / 2820 (unedited originals of the studio shots).

Edits: prototype recoloured to black filament in the in-car shot (slide 1), cropped to 4:5, Gemini ✦ watermarks removed, studio backdrops evened to a clean white and extended (slides 2–4), light warm grade and sharpening.

**Caveat:** recolouring keeps the prototype's shapes. Inside the box (slide 1) the slot layout is the prototype's, which may differ slightly from the production box (compare slide 3).

### Caption

```
Loose change, finally sorted. 🪙

A custom coin box made for the hidden slot in your Kia's centre console, designed and 3D printed in-house at B3D Labs.

▫️ Drops right into the console's own slot
▫️ Round slots keep coins stacked and sorted
▫️ Change for parking and valet tips, always within reach
▫️ Closed, it blends in. Open, everything is in its place
▫️ Matte black finish with an embossed logo lid

Want one for your car? DM us 📩

👉 Swipe to see it in the car and up close.

#KiaSorento #CarAccessories #CarInterior #3DPrinted #B3DLabs

Independent product. Not affiliated with or endorsed by Kia.
```

### Hashtags

Instagram allows **at most 5 hashtags per post**, so the caption keeps a focused set (same approach as KeyCase):

- **Main five (in the caption):** `#KiaSorento` `#CarAccessories` `#CarInterior` `#3DPrinted` `#B3DLabs`
- **Swap-ins (use in the reel or future posts):** `#CarOrganiser` `#CarOrganizer` `#KiaIndia` `#KiaOwners` `#CarAccessoriesIndia` `#CarMods` `#3DPrinting` `#MadeInIndia` `#CustomMade` `#SmallBusiness`

Add 2–3 search keywords in the caption text too, such as "Kia coin holder", "car coin organiser" and "3D printed". Instagram search indexes caption keywords.

### Alt text (Advanced settings → Accessibility)

1. A black 3D-printed coin box with its lid open, fitted into a narrow slot in a glossy black car centre console next to the parking-brake buttons.
2. The black coin box with its lid open, coins stacked in its round slots and loose Indian coins scattered beside it on a white surface.
3. The black coin box open on a white background, showing four round coin slots.
4. The black coin box closed, with an embossed logo on its lid, on a white background.

## 2. Reel (9:16, 1080×1920, 18 s, H.264, 30 fps)

File: `CoinBox_reel_with_music.mp4` (6.5 MB) · silent copy: `CoinBox_reel_silent.mp4` · suggested cover: `CoinBox_reel_cover.jpg`

| Time | Shot | On-screen text |
|------|------|----------------|
| 0–3 s | Open in the console slot, slow push-in | Loose change, sorted. · Custom coin box · B3D Labs |
| 3–6 s | Open in the slot, closer pan down the box towards the buttons (IMG_2337, edited) | Made for its own slot · drops right into the console |
| 6–9 s | With coins (studio) | No more rattling change |
| 9–12 s | Open (studio) | Designed & 3D printed · in-house, one by one |
| 12–15 s | Closed lid, pull-back | Slim. Precise. Made to fit. |
| 15–18 s | **Standard end card** | B3D LABS · Custom 3D-printed car accessories · DM us to order yours |

Every cut lands on a bar line of the music (3 s bars).

The end card is the brand standard (`Standards/reel_end_card.png`, drawn by `Tools/reel_kit.py`). Checked against the KeyCase reel: identical apart from video-compression noise.

### Music

`CoinBox_music_original.wav`: an original 18 s instrumental composed for this reel and owned by B3D Labs, so there's no copyright risk, and it works if the reel is published through the API.

- Same approved house style as KeyCase: warm downtempo lounge, 80 BPM, bansuri-style flute with meend glides, Rhodes-style keys, soft tabla, round bass, shaker. No distortion, soft high end.
- New for CoinBox: G major with a raga Yaman touch, a new chord progression and melody, plus a soft santoor-like shimmer on the opening and the end card (a quiet nod to coins).
- Timed to the edit: 3 s bars, the groove enters on the first cut (3 s) and the drums stop on the end card (15 s).
- Mastered to −13.7 LUFS integrated (Instagram's level is −14), AAC 192 kbps.

You can still swap in a trending sound in the app using `CoinBox_reel_silent.mp4`. Licensed tracks have to be picked in Instagram's audio library.

### Reel caption

```
Loose change, B3D Labs style 🪙
A custom coin box for the hidden slot in your Kia's console. Designed and 3D printed in-house.
DM us to order yours 📩

#KiaSorento #CarOrganiser #CarInterior #3DPrinting #B3DLabs

Independent product. Not affiliated with or endorsed by Kia.
```

## 3. Before publishing

- [ ] Confirm the car model: the caption says **Kia Sorento**, carried over from the KeyCase post. Change it if this console belongs to a different Kia
- [ ] Check the in-car edits (slide 1 and the reel's first 6 s) look true to the real box
- [x] Approve photo order, caption and reel
- [ ] Keep the "not affiliated" line (recommended, since slide 4 shows the Kia logo)
