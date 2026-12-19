import os
import textwrap
import requests
from PIL import Image, ImageDraw, ImageFont

USER = os.environ["LISTENBRAINZ_USER"]

# Pink color palette (RGB)
BG_PINK = (38, 12, 28)        # Deep plum-pink background
PANEL_PINK = (64, 20, 48)     # Soft rose inner box
ACCENT_PINK = (255, 105, 180) # Hot pink header & border
TEXT_WHITE = (255, 240, 248)  # Crisp pinkish-white song title
TEXT_SUB = (255, 182, 213)    # Pastel pink artist name

# Check live playing first, fallback to latest listen
now_url = f"https://listenbrainz.org{USER}/playing-now"
now_data = requests.get(now_url, timeout=10).json().get("payload", {}).get("listens", [])

if now_data:
    meta = now_data[0].get("track_metadata", {})
    is_playing = True
else:
    recent_url = f"https://listenbrainz.org{USER}/listens?count=1"
    recent_data = requests.get(recent_url, timeout=10).json().get("payload", {}).get("listens", [])
    meta = recent_data[0].get("track_metadata", {}) if recent_data else {}
    is_playing = False

title = meta.get("track_name", "No Track")
artist = meta.get("artist_name", "Apple Music")

# Create 64x64 canvas
img = Image.new("RGB", (64, 64), BG_PINK)
draw = ImageDraw.Draw(img)

# Outer pink border & top status bar
draw.rectangle([0, 0, 63, 63], outline=ACCENT_PINK, width=1)
draw.rectangle([1, 1, 62, 10], fill=ACCENT_PINK)

font = ImageFont.load_default()
status = "PLAYING" if is_playing else "RECENT"
draw.text((4, 0), status, fill=(255, 255, 255), font=font)

# Cute pixel music note in top-right corner
note_pixels = [(56, 3), (57, 3), (58, 3), (56, 4), (56, 5), (56, 6), (55, 6), (55, 7), (56, 7)]
for px, py in note_pixels:
    draw.point((px, py), fill=(255, 255, 255))

# Track title (up to 2 wrapped lines)
title_lines = textwrap.wrap(title, width=10)[:2]
y = 14
for line in title_lines:
    draw.text((3, y), line, fill=TEXT_WHITE, font=font)
    y += 10

# Pink divider line
draw.line([(4, 37), (59, 37)], fill=ACCENT_PINK, width=1)

# Artist name (up to 2 wrapped lines)
artist_lines = textwrap.wrap(artist, width=10)[:2]
y = 41
for line in artist_lines:
    draw.text((3, y), line, fill=TEXT_SUB, font=font)
    y += 10

os.makedirs("docs", exist_ok=True)
img.save("docs/nowplaying.png")
