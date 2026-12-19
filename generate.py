import os
import requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

USER = os.environ["LISTENBRAINZ_USER"]

# Pink color palette (RGB)
BG_PINK = (38, 12, 28)        # Deep plum-pink background
CARD_PINK = (64, 20, 48)      # Soft rose card
ACCENT_PINK = (255, 105, 180) # Hot pink border & badge
TEXT_WHITE = (255, 240, 248)  # Crisp pinkish-white text
TEXT_SUB = (255, 182, 213)    # Pastel pink artist text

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
release_mbid = meta.get("mbid_mapping", {}).get("release_mbid", "")
art_url = f"https://coverartarchive.org{release_mbid}/front-250" if release_mbid else ""

# Create 64x64 canvas
img = Image.new("RGB", (64, 64), BG_PINK)
draw = ImageDraw.Draw(img)

# Pink border & header bar
draw.rectangle([0, 0, 63, 63], outline=ACCENT_PINK, width=1)
draw.rectangle([1, 1, 62, 9], fill=ACCENT_PINK)

font = ImageFont.load_default()
status = "PLAYING" if is_playing else "RECENT"
draw.text((4, 0), status, fill=(255, 255, 255), font=font)

# Album art (32x32 centered via Cover Art Archive)
art_box = (16, 12, 48, 44)
art_loaded = False
if art_url:
    try:
        art_resp = requests.get(art_url, timeout=10)
        if art_resp.status_code == 200:
            art = Image.open(BytesIO(art_resp.content)).convert("RGB").resize((32, 32), Image.Resampling.LANCZOS)
            img.paste(art, (16, 12))
            art_loaded = True
    except Exception:
        pass

if not art_loaded:
    draw.rectangle(art_box, fill=CARD_PINK, outline=ACCENT_PINK)

# Track title & artist (trimmed to fit 64px width)
draw.text((3, 45), title[:10], fill=TEXT_WHITE, font=font)
draw.text((3, 54), artist[:10], fill=TEXT_SUB, font=font)

os.makedirs("docs", exist_ok=True)
img.save("docs/nowplaying.png")
