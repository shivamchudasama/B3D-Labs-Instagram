# Kumiko Shivling: Instagram post (DRAFT, awaiting approval)

Status: **not posted.** Prepared 2026-12-13. The carousel and the reel each need a go-ahead before publishing.

Rebuild from `Tools/products/`: `kumiko_shivling_carousel.py`, `kumiko_shivling_reel.py <silent.mp4>` and `kumiko_shivling_music.py <out.wav>`, then `reel_kit.mux()` (photo edits live in `kumiko_shivling_photos.py`).

**Photo size:** the source photos are 640 px copies, upscaled 2-3×. Replace them with the full-size iPhone originals (same file names and framing) and rerun the scripts for a sharper result; nothing else needs changing. Run `python Tools/strip_gps.py Contents/KumikoShivling` first, because iPhone photos carry their location and this repo is public.

## 1. Carousel post (4:5, 1080×1350)

| # | File | Source | Why |
|---|------|--------|-----|
| 1 (cover) | `01_front.jpg` | IMG_0885.jpeg | The whole panel, straight on |
| 2 | `02_lattice_detail.jpg` | IMG_0890 | The lattice up close; the strongest "how is this made" shot |
| 3 | `03_from_the_right.jpg` | IMG_0888 | Depth and light |
| 4 | `04_from_the_left.jpg` | IMG_0889 | Full form at an angle, with the tripundra |
| 5 | `05_in_the_room.jpg` | IMG_0891 | Scale, on a living-room wall |

Not used: `IMG_0885.JPG` (same shot as slide 1, smaller and oversaturated).

Edits: converted from Display P3 to sRGB, light warm grade and sharpening. Slide 1: plain wall added around the panel. Slide 4: a pencil line on the wall removed. Slide 5: the panel is only about 170 px wide in the room photo, so the sharper straight-on photo of the same panel (IMG_0885) is placed over it in the same position and size. The panel's shape and colours are not altered.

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

👉 Swipe to see the lattice up close.

Har Har Mahadev 🙏

#Shivling #Kumiko #WallArt #3DPrinted #B3DLabs
```

### Hashtags

Instagram allows at most 5 per post.

- **In the caption:** `#Shivling` `#Kumiko` `#WallArt` `#3DPrinted` `#B3DLabs`
- **Swap-ins:** `#Mahadev` `#HarHarMahadev` `#PoojaRoom` `#IndianHomeDecor` `#KumikoArt` `#LuxuryHomeDecor` `#3DPrinting` `#MadeInIndia`

### Alt text (add in the app: Edit → Accessibility; the API tool can't set it on carousels)

1. A square wall panel of brown triangular lattice with a Shivling formed in blue and red patterns and three white tripundra lines, in a slim black frame on a cream wall.
2. Close-up from below of the lattice, showing three-pointed blue and red pieces inside the brown triangles.
3. The panel seen from the right, with light catching the blue and red lattice.
4. The panel seen from the left, showing the whole Shivling and its white tripundra.
5. The panel hanging on a cream living-room wall above a grey sofa.

## 2. Reel (9:16, 1080×1920, 18 s, H.264, 30 fps)

File: `KumikoShivling_reel_with_music.mp4` (12 MB) · cover: `KumikoShivling_reel_cover.jpg`

| Time | Shot | On-screen text |
|------|------|----------------|
| 0–3 s | Straight on, slow push-in | Devotion, in geometry. · Kumiko-style Shivling · B3D Labs |
| 3–6 s | Lattice close-up, pulling back | One triangle at a time · inspired by Japanese kumiko lattice |
| 6–9 s | From the right, push-in | Depth that plays with light |
| 9–12 s | From the left, pull-back | Designed & 3D printed · in-house at B3D Labs |
| 12–15 s | In the room, pull-back | A quiet presence at home |
| 15–18 s | **Standard end card** | B3D LABS · Custom 3D-printed car accessories · DM us to order yours |

Text always sits on plain wall above the panel and never covers the Shivling.

The end card matches `Standards/reel_end_card.png` (mean difference 1.07, compression noise only). Its tagline says "car accessories", which doesn't describe this product; it is unchanged because the card is a fixed standard.

### Music

`KumikoShivling_music_original.wav`: an original 18 s instrumental owned by B3D Labs, so there's no copyright risk.

- House style (warm lounge, 80 BPM, bansuri-style flute, Rhodes-style keys, soft tabla, round bass), made calmer and more meditative.
- New here: the notes of raga Malkauns on D, a raga traditionally associated with Shiva, over a tanpura-style drone, with one temple bell on the opening and one on the end card.
- 3 s bars land on every cut; the drums stop on the end card. The 2–10 kHz range is gentler than the CoinBox track's.
- Mastered to −13.6 LUFS, true peak −1.6 dB, AAC 192 kbps.

### Reel caption

```
Devotion, in geometry. 🔱
A Shivling wall panel inspired by Japanese kumiko lattice. Designed and 3D printed in-house.
DM us to order yours 📩

Har Har Mahadev 🙏

#Shivling #Kumiko #HomeDecor #3DPrinting #B3DLabs
```

## 3. Before publishing

- [ ] Approve the carousel (photos, order, caption)
- [ ] Approve the reel (video, music, caption)
- [ ] Decide on the end card's "car accessories" line for this product
- [ ] Optional: swap in full-size photos first

Timing idea: Monday is traditionally Shiva's day, so Monday 2026-12-14 suits this post.
