import requests

USER = "burgerman222"

BASE = "https://" + "api." + "listenbrainz.org" + "/1/user/" + USER
now_data = requests.get(BASE + "/playing-now", timeout=10).json().get("payload", {}).get("listens", [])

if now_data:
    meta = now_data[0].get("track_metadata", {})
else:
    recent_data = requests.get(BASE + "/listens?count=1", timeout=10).json().get("payload", {}).get("listens", [])
    meta = recent_data[0].get("track_metadata", {}) if recent_data else {}

title = meta.get("track_name", "No Track")
artist = meta.get("artist_name", "Apple Music")

# Write plain text directly so Pixoo displays ONLY "Song - Artist"
with open("nowplaying.json", "w", encoding="utf-8") as f:
    f.write(f"{title} - {artist}")
