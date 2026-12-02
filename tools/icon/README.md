# App icon

The ChipDeck icon is drawn in code so every platform comes from one source.

- `concepts.py` writes each concept as SVG on a 1024 canvas that stands for
  Android's 108dp adaptive-icon layer: `<name>.svg` (background + art,
  cropped to the visible middle 72dp) and `<name>-fg.svg` (art only, full
  canvas). Keep the art inside the safe circle (radius 313 around the
  centre). Concepts: `a-chip`, `b-cassette`, `c-pixel-play` (in use).
- `render.js` rasterises one concept into:
  - `app/windows/runner/resources/app_icon.ico` (16-256 px; 32 px and
    smaller zoom in so the art stays legible),
  - `app/android/app/src/main/res/mipmap-*/ic_launcher*.png` (legacy icon,
    plus background, foreground and monochrome adaptive layers used by
    `mipmap-anydpi-v26/ic_launcher.xml`),
  - `app/assets/icon/chipdeck-512.png` (in-app header logo, README) and the
    SVG sources next to it.

Regenerate (needs Node with Playwright + Chromium, and Python with Pillow):

```
python3 tools/icon/concepts.py /tmp/chipdeck-icons
node tools/icon/render.js /tmp/chipdeck-icons c-pixel-play app
```

The Android notification icon (`drawable/ic_stat_chipdeck.xml`) is a
hand-written vector of the same triangle; update it if the art changes.
