import os
import requests
from PIL import Image, ImageDraw, ImageFont

USER = "burgerman222"

# Pink color palette (RGB)
BG_PINK = (32, 8, 22)        # Deep dark rose background
HOT_PINK = (255, 77, 166)     # Vibrant pink border
TEXT_PINK = (255, 214, 235)   # Crisp light-pink scrolling text

# Fetch current / recent track from ListenBrainz
BASE = "https://" + "api." + "listenbrainz.org" + "/1/user/" + USER
now_data = requests.get(BASE + "/playing-now", timeout=10).json().get("payload", {}).get("listens", [])

if now_data:
    meta = now_data[0].get("track_metadata", {})
else:
    recent_data = requests.get(BASE + "/listens?count=1", timeout=10).json().get("payload", {}).get("listens", [])
    meta = recent_data[0].get("track_metadata", {}) if recent_data else {}

title = meta.get("track_name", "No Track")
artist = meta.get("artist_name", "Apple Music")
ticker = f"{title} - {artist}   •   "

font = ImageFont.load_default()
text_w = max(int(font.getlength(ticker)), 64)
frames = []
num_frames = 40

for f in range(num_frames):
    img = Image.new("RGB", (64, 64), BG_PINK)
    draw = ImageDraw.Draw(img)

    offset = int((f / num_frames) * text_w)
    draw.text((2 - offset, 27), ticker * 3, fill=TEXT_PINK, font=font)

    # Clean 1px hot-pink top & bottom border around the 1-line strip
    draw.line([(0, 23), (63, 23)], fill=HOT_PINK, width=1)
    draw.line([(0, 39), (63, 39)], fill=HOT_PINK, width=1)
    frames.append(img)

os.makedirs("docs", exist_ok=True)
frames[0].save(
    "docs/nowplaying.gif",
    save_all=True,
    append_images=frames[1:],
    duration=90,
    loop=0,
)
