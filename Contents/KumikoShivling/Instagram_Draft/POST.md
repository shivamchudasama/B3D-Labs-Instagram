# Kumiko Shivling: Instagram post (POSTED) and pull-back reel (DRAFT, section 4)

Status: **posted** on 2026-12-13 through the API, with the captions below, from this repo at commit `f544917`.

- Carousel: https://www.instagram.com/p/Dg3Z5wmJQrJ/
- Reel: https://www.instagram.com/reel/Dg3Z65zhkqr/

Rebuild from `Tools/products/`: `kumiko_shivling_carousel.py`, `kumiko_shivling_reel.py <silent.mp4>` and `kumiko_shivling_music.py <out.wav>`, then `reel_kit.mux()` (photo edits live in `kumiko_shivling_photos.py`).

**Photo size:** the source photos are 640 px copies, upscaled 2-3×. Replace them with the full-size iPhone originals (same file names and framing) and rerun the scripts for a sharper result; nothing else needs changing. Run `python Tools/strip_gps.py Contents/KumikoShivling` first, because iPhone photos carry their location and this repo is public.

**Revision 2 (2026-12-13):** the lattice close-up (IMG_0890) was removed from the carousel and the reel at the user's request. The carousel is now 4 slides and the reel 15 s, with the music rearranged to fit.

## 1. Carousel post (4:5, 1080×1350)

| # | File | Source | Why |
|---|------|--------|-----|
| 1 (cover) | `01_front.jpg` | IMG_0885.jpeg | The whole panel, straight on |
| 2 | `02_from_the_right.jpg` | IMG_0888 | Depth and light |
| 3 | `03_from_the_left.jpg` | IMG_0889 | Full form at an angle, with the tripundra |
| 4 | `04_in_the_room.jpg` | IMG_0891 | Scale, on a living-room wall |

Not used: IMG_0890 (close-up, removed in revision 2) and `IMG_0885.JPG` (same shot as slide 1, smaller and oversaturated).

Edits: converted from Display P3 to sRGB, light warm grade and sharpening. Slide 1: plain wall added around the panel. Slide 3: a pencil line on the wall removed. Slide 4: the panel is only about 170 px wide in the room photo, so the sharper straight-on photo of the same panel (IMG_0885) is placed over it in the same position and size. The panel's shape and colours are not altered.

### Caption

```
Devotion, in geometry. 🔱

A Shivling wall panel inspired by kumiko, the Japanese art of fine lattice work. Designed and 3D printed in-house at B3D Labs.

▫️ One sacred form, drawn with hundreds of small triangles
▫️ Blue and red patterns set within an open brown lattice
▫️ The tripundra picked out in white
▫️ Light and shadow shift through it as you move
▫️ Finished with a slim black frame

For your pooja room, your living room, or someone you hold dear. DM us 📩

👉 Swipe to see it from every side.

Har Har Mahadev 🙏

#Shivling #Kumiko #WallArt #3DPrinted #B3DLabs
```

### Hashtags

Instagram allows at most 5 per post.

- **In the caption:** `#Shivling` `#Kumiko` `#WallArt` `#3DPrinted` `#B3DLabs`
- **Swap-ins:** `#Mahadev` `#HarHarMahadev` `#PoojaRoom` `#IndianHomeDecor` `#KumikoArt` `#LuxuryHomeDecor` `#3DPrinting` `#MadeInIndia`

### Alt text (add in the app: Edit → Accessibility; the API tool can't set it on carousels)

1. A square wall panel of brown triangular lattice with a Shivling formed in blue and red patterns and three white tripundra lines, in a slim black frame on a cream wall.
2. The panel seen from the right, with light catching the blue and red lattice.
3. The panel seen from the left, showing the whole Shivling and its white tripundra.
4. The panel hanging on a cream living-room wall above a grey sofa.

## 2. Reel (9:16, 1080×1920, 15 s, H.264, 30 fps)

File: `KumikoShivling_reel_with_music.mp4` (10 MB) · cover: `KumikoShivling_reel_cover.jpg`

| Time | Shot | On-screen text |
|------|------|----------------|
| 0–3 s | Straight on, slow push-in | Devotion, in geometry. · Kumiko-style Shivling · B3D Labs |
| 3–6 s | From the right, push-in | Depth that plays with light · inspired by Japanese kumiko lattice |
| 6–9 s | From the left, pull-back | Designed & 3D printed · in-house at B3D Labs |
| 9–12 s | In the room, pull-back | A quiet presence at home |
| 12–15 s | **Standard end card** | B3D LABS · Custom 3D-printed car accessories · DM us to order yours |

Text always sits on plain wall above the panel and never covers the Shivling.

The end card matches `Standards/reel_end_card.png` (mean difference 1.10, compression noise only). Its tagline says "car accessories", which doesn't describe this product; it is unchanged because the card is a fixed standard.

### Music

`KumikoShivling_music_original.wav`: an original 15 s instrumental owned by B3D Labs, so there's no copyright risk.

- House style (warm lounge, 80 BPM, bansuri-style flute, Rhodes-style keys, soft tabla, round bass), made calmer and more meditative.
- New here: the notes of raga Malkauns on D, a raga traditionally associated with Shiva, over a tanpura-style drone, with one temple bell on the opening and one on the end card.
- 3 s bars land on every cut; the drums stop on the end card. The 2–10 kHz range is gentler than the CoinBox track's.
- Mastered to −13.1 LUFS, true peak −1.5 dB, AAC 192 kbps.

### Reel caption

```
Devotion, in geometry. 🔱
A Shivling wall panel inspired by Japanese kumiko lattice. Designed and 3D printed in-house.
DM us to order yours 📩

Har Har Mahadev 🙏

#Shivling #Kumiko #HomeDecor #3DPrinting #B3DLabs
```

## 3. Checklist

- [x] Carousel and reel approved (2026-12-13)
- [ ] Add the carousel alt text in the app

## 4. Pull-back reel (9:16, 1080×1920, 12 s, H.264, 30 fps): DRAFT, not posted

File: `KumikoShivling_pullback_reel_with_music.mp4` · cover: `KumikoShivling_pullback_reel_cover.jpg` · music: `KumikoShivling_pullback_music_original.wav`

Made from the handheld 4K clip `IMG_0886.MOV`. Rebuild: `kumiko_shivling_pullback.py <silent.mp4>` and `kumiko_shivling_pullback_music.py <out.wav>`, then `reel_kit.mux()`.

| Time | Shot | On-screen text |
|------|------|----------------|
| 0–6 s | One continuous pull-back from a lattice macro to the whole panel | none (text never covers the Shivling) |
| 6–9 s | The whole panel, level and centred, above the sofa | Devotion, in geometry. · Kumiko-style Shivling · B3D Labs |
| 9–12 s | **Standard end card** | B3D LABS · Custom 3D-printed car accessories · DM us to order yours |

Edits:

- **Camera:** the panel is tracked in every frame and re-shot by a virtual camera, so the shake, tilt and uneven zoom are gone.
- **Colour:** white balance evened out from macro to wide, the phone's purple cast on the blue removed, contrast and a light vignette added.
- **Set:** the ceiling tiles and red lamps above the panel are replaced with plain wall, and the wall there is brightened. The panel itself is only re-framed and graded.
- **Sound:** the clip's own audio (near silent) is replaced by an original 12 s track in the same raga and style as the first reel; it builds with the pull-back and a temple bell marks the reveal.

### Song instead of the original track

`KumikoShivling_pullback_reel_no_music.mp4` is the same reel without sound, for adding a Shiva song. The whole panel is revealed at about 6 s, so start the song 6 s before its main line.

- **Well-known song, added in the Instagram app:** "Namo Namo" (Kedarnath) suits the slow reveal best. Others: Har Har Shambhu, Shiv Tandav Stotram, Nirvana Shatakam. Instagram's library is meant for personal, non-commercial use, and this reel promotes a product, so it could be muted. The API's music search doesn't offer these songs.
- **Shiva-themed song from the API's music search** (attach with `audio_id`; the start point can't be chosen): Mahashivay, Moin - Tapan (2093100890871303); Shivoham, Satish Raghunathan (2169052376759605); Kashi Mera Naam, Priyabrata Panigrahi (209433630380788); Namah Shivaya, Yemanjo (390965352372264). These aren't trending songs, and nobody has listened to them yet.

### Caption

```
Hundreds of small triangles. One sacred form. 🔱
Watch it come together: a Shivling wall panel inspired by Japanese kumiko lattice, designed and 3D printed in-house.
DM us to order yours 📩

Har Har Mahadev 🙏

#Shivling #Kumiko #WallArt #3DPrinted #B3DLabs
```

- [ ] Reel approved for posting
