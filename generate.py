import base64
import hashlib
import os
from io import BytesIO
import requests
from PIL import Image, ImageDraw, ImageFont

LISTEN_USER = "burgerman222"
DIVOOM_EMAIL = os.environ["DIVOOM_EMAIL"].strip()
DIVOOM_PASSWORD = os.environ["DIVOOM_PASSWORD"].strip()

# Pink color palette (RGB)
BG_PINK = (32, 8, 22)        # Deep dark rose background
HOT_PINK = (255, 77, 166)     # Vibrant pink border
TEXT_PINK = (255, 214, 235)   # Crisp light-pink scrolling text

# 1. Fetch current / recent track from ListenBrainz
LB_BASE = "https://" + "api." + "listenbrainz.org" + "/1/user/" + LISTEN_USER
now_data = requests.get(LB_BASE + "/playing-now", timeout=10).json().get("payload", {}).get("listens", [])

if now_data:
    meta = now_data[0].get("track_metadata", {})
else:
    recent_data = requests.get(LB_BASE + "/listens?count=1", timeout=10).json().get("payload", {}).get("listens", [])
    meta = recent_data[0].get("track_metadata", {}) if recent_data else {}

title = meta.get("track_name", "No Track")
artist = meta.get("artist_name", "Apple Music")
ticker = f"{title} - {artist}   •   "

# 2. Render 64x64 1-line scrolling pink GIF in memory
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

gif_buf = BytesIO()
frames[0].save(
    gif_buf,
    format="GIF",
    save_all=True,
    append_images=frames[1:],
    duration=90,
    loop=0,
)
gif_b64 = base64.b64encode(gif_buf.getvalue()).decode("ascii")

# 3. Log into Divoom Cloud & find your Pixoo-64
DIV_HOST = "https://" + "appin." + "divoom-gz.com"
headers = {"User-Agent": "Aurabox/3.1.10 (iPad; iOS 14.8; Scale/2.00)"}
pw_md5 = hashlib.md5(DIVOOM_PASSWORD.encode("utf-8")).hexdigest()

login_resp = requests.post(
    DIV_HOST + "/User/UserLogin",
    json={"Email": DIVOOM_EMAIL, "Password": pw_md5},
    headers=headers,
    timeout=15,
).json()

if login_resp.get("ReturnCode") != 0:
    raise RuntimeError(f"Divoom login failed: {login_resp.get('ReturnMessage')}")

user_id = login_resp["UserId"]
token = login_resp["Token"]

dev_resp = requests.post(
    DIV_HOST + "/Device/ReturnSameLANDevice",
    json={"UserId": user_id, "Token": token},
    headers=headers,
    timeout=15,
).json()

devices = dev_resp.get("DeviceList", [])
if not devices:
    raise RuntimeError("No Divoom devices found on your account!")

# Pick Pixoo-64 if multiple Divoom devices (like Ditoo + Pixoo) are linked
target = next((d for d in devices if "pixoo" in d.get("DeviceName", "").lower()), devices[0])
device_id = target["DeviceId"]
print(f"Pushing to {target.get('DeviceName')} (ID: {device_id}) -> {title} - {artist}")

# 4. Push the animated GIF directly to your Pixoo-64 via Divoom Cloud
push_resp = requests.post(
    DIV_HOST + "/Device/SendImage",
    json={
        "UserId": user_id,
        "Token": token,
        "DeviceId": device_id,
        "LcdId": 0,
        "PicData": gif_b64,
    },
    headers=headers,
    timeout=20,
).json()

print("Divoom Cloud push response:", push_resp)
if push_resp.get("ReturnCode") != 0:
    raise RuntimeError(f"Push failed: {push_resp}")
