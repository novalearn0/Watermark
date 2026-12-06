"""
services/thumb_service.py
Download a user's custom thumbnail and convert it to a Telegram-compatible
JPEG (max 320x320, < 200 KB).
"""
import os
from typing import Optional

from PIL import Image
from pyrogram import Client

from config import TEMP_DIR
from utils.logger import bot_logger as log

os.makedirs(TEMP_DIR, exist_ok=True)

_thumb_cache: dict[str, str] = {}   # file_id -> local jpeg path


def _convert(src: str, dest: str):
    img = Image.open(src).convert("RGB")
    img.thumbnail((320, 320))
    quality = 90
    while True:
        img.save(dest, "JPEG", quality=quality, optimize=True)
        if os.path.getsize(dest) <= 190 * 1024 or quality <= 30:
            break
        quality -= 10


async def get_thumbnail_path(client: Client, file_id: Optional[str]) -> Optional[str]:
    """Return local path of the processed thumbnail, or None."""
    if not file_id:
        return None
    cached = _thumb_cache.get(file_id)
    if cached and os.path.exists(cached):
        return cached
    try:
        raw = os.path.join(TEMP_DIR, f"thumbraw_{file_id[:20]}")
        path = await client.download_media(file_id, file_name=raw)
        if not path:
            return None
        dest = os.path.join(TEMP_DIR, f"thumb_{file_id[:20]}.jpg")
        _convert(path, dest)
        try:
            os.remove(path)
        except Exception:
            pass
        _thumb_cache[file_id] = dest
        return dest
    except Exception as ex:
        log.error(f"get_thumbnail_path: {ex}")
        return None
