# videodecoding

A Python script that decodes a video file into an animated, colorized ASCII art playback window using **Pygame**, **OpenCV**, and **NumPy**.

## Features

- **Automatic bounding-box cropping (`find_box`)**: Samples every 20th frame to detect non-dark regions and crops out empty borders.
- **Brightness-mapped ASCII ramp**: Converts cropped grayscale frames into characters from ` .:-=+*#%@` using percentile normalization (`2nd` to `98th` percentile).
- **Quantized RGB color + glyph caching**: Quantizes RGB channels into `COLOR_LEVELS` (default `6`, up to `216` levels per channel in the cache key) and caches rendered Pygame surfaces for smoother playback.
- **Blackout suppression**: Optionally reuses the last valid frame during dark flashes (`HIDE_BLACKOUTS = True`).
- **Staggered intro reveal**: Gradually reveals ASCII cells over `INTRO` seconds using a seeded random mask.

## Requirements

- Python 3.8+
- `pygame`
- `opencv-python` (`cv2`)
- `numpy`

Install dependencies:

```bash
pip install pygame opencv-python numpy
