import os
import random
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from PIL import Image, ImageDraw, ImageFont

USER = "burgerman222"

# Pink Spotify-Clock Palette
BG_PINK = (32, 8, 22)         # Deep dark rose background
BOX_PINK = (56, 16, 40)       # Soft berry card fill
HOT_PINK = (255, 77, 166)     # Vibrant Spotify-style pink accent
NEON_PINK = (255, 133, 193)   # Bright pink equalizer highlight
TEXT_WHITE = (255, 242, 248)  # Song title
TEXT_SUB = (255, 179, 217)    # Artist name

# Fetch current / recent track from ListenBrainz
BASE = "https://" + "api." + "listenbrainz.org" + "/1/user/" + USER
now_data = requests.get(BASE + "/playing-now", timeout=10).json().get("payload", {}).get("listens", [])

if now_data:
    meta = now_data[0].get("track_metadata", {})
    is_playing = True
else:
    recent_data = requests.get(BASE + "/listens?count=1", timeout=10).json().get("payload", {}).get("listens", [])
    meta = recent_data[0].get("track_metadata", {}) if recent_data else {}
    is_playing = False

title = meta.get("track_name", "No Track")
artist = meta.get("artist_name", "Apple Music")

# Current Dublin time
now_dublin = datetime.now(ZoneInfo("Europe/Dublin"))
time_str = now_dublin.strftime("%H:%M")

# Crisp 3x5 pixel digits for large readable clock
DIGITS = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    ":": ["0", "1", "0", "1", "0"],
}

def draw_big_clock(draw, x, y, text, color, blink_colon=True):
    cx = x
    for ch in text:
        glyph = DIGITS.get(ch, [])
        if ch == ":" and not blink_colon:
            cx += 4
            continue
        for row_idx, row in enumerate(glyph):
            for col_idx, bit in enumerate(row):
                if bit == "1":
                    # 2x2 pixel blocks for bold Spotify clock look
                    draw.rectangle(
                        [cx + col_idx * 2, y + row_idx * 2, cx + col_idx * 2 + 1, y + row_idx * 2 + 1],
                        fill=color,
                    )
        cx += (len(glyph[0]) * 2 + 2) if glyph else 4

font = ImageFont.load_default()
title_scroll = f"  {title}   •   "
artist_scroll = f"  {artist}   •   "

title_w = int(font.getlength(title_scroll))
artist_w = int(font.getlength(artist_scroll))
loop_w = max(title_w, artist_w, 64)

random.seed(42)
frames = []
num_frames = 48  # Smooth 4.8-second loop at 10 fps

for f in range(num_frames):
    img = Image.new("RGB", (64, 64), BG_PINK)
    draw = ImageDraw.Draw(img)

    # Outer pink frame & top header card
    draw.rectangle([0, 0, 63, 63], outline=HOT_PINK, width=1)
    draw.rectangle([2, 2, 61, 22], fill=BOX_PINK)

    # 1. Animated pink equalizer bars (left side of top box)
    bar_x_positions = [5, 9, 13, 17]
    for idx, bx in enumerate(bar_x_positions):
        if is_playing:
            bar_h = random.randint(4, 15)
        else:
            bar_h = [6, 10, 8, 5][idx]
        draw.rectangle([bx, 19 - bar_h, bx + 2, 19], fill=HOT_PINK)
        draw.rectangle([bx, 19 - bar_h, bx + 2, 19 - bar_h + 1], fill=NEON_PINK)

    # 2. Big pixel digital clock (right side of top box)
    blink = (f % 10) < 5
    draw_big_clock(draw, 25, 7, time_str, TEXT_WHITE, blink_colon=blink)

    # Pink divider bar
    draw.line([(3, 25), (60, 25)], fill=HOT_PINK, width=1)

    # 3. Smooth horizontal scrolling song title (middle)
    offset_t = int((f / num_frames) * title_w)
    draw.text((3 - offset_t, 30), title_scroll * 3, fill=TEXT_WHITE, font=font)

    # Subtle divider
    draw.line([(6, 44), (57, 44)], fill=BOX_PINK, width=1)

    # 4. Smooth horizontal scrolling artist name (bottom)
    offset_a = int((f / num_frames) * artist_w)
    draw.text((3 - offset_a, 48), artist_scroll * 3, fill=TEXT_SUB, font=font)

    # Re-draw clean 1px border so scrolling text never bleeds over edge
    draw.rectangle([0, 0, 63, 63], outline=HOT_PINK, width=1)
    frames.append(img)

os.makedirs("docs", exist_ok=True)
frames[0].save(
    "docs/nowplaying.gif",
    save_all=True,
    append_images=frames[1:],
    duration=100,
    loop=0,
)
