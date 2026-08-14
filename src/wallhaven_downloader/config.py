import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

USERNAME = os.getenv("WALLHAVEN_USERNAME")
API_KEY = os.getenv("WALLHAVEN_API_KEY")

if not USERNAME or not API_KEY:
    raise RuntimeError("Missing WALLHAVEN_USERNAME or WALLHAVEN_API_KEY in .env")

BASE_URL = "https://wallhaven.cc/api/v1"
DOWNLOAD_DIR = Path("~/Pictures/Wallpapers").expanduser()

REQUEST_INTERVAL = 60 / 45

HEADERS = {
    "X-API-Key": API_KEY,
    "User-Agent": "wallhaven-collection-downloader/1.0",
}
