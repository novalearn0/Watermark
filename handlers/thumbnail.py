"""
handlers/thumbnail.py
/setthumb  /delthumb  /viewthumb
The saved thumbnail is applied to every video the bot sends back.
"""
from pyrogram import Client, filters
from pyrogram.types import Message

from database.db import db


def _extract_photo(message: Message):
    """Find an image in the message itself or in the message it replies to."""
    for m in (message, message.reply_to_message):
        if not m:
            continue
        if m.photo:
            return m.photo.file_id
        if m.document and (m.document.mime_type or "").startswith("image/"):
            return m.document.file_id
    return None


@Client.on_message(filters.command("setthumb") & filters.private)
async def cmd_setthumb(client: Client, message: Message):
    file_id = _extract_photo(message)
    if not file_id:
        await message.reply(
            "🖼️ **Set Thumbnail**\n\n"
            "Ek photo bhejo caption `/setthumb` ke saath,\n"
            "ya kisi photo par **reply** karke `/setthumb` likho.\n\n"
            "Ye thumbnail aapke saare videos par lagega.\n"
            "Hatane ke liye: /delthumb"
        )
        return
    await db.set_setting(message.from_user.id, "thumbnail_file_id", file_id)
    await message.reply_photo(
        file_id,
        caption="✅ **Thumbnail set!** Ab se har video par ye thumbnail lagega.\n\nHatane ke liye /delthumb",
    )


@Client.on_message(filters.command("delthumb") & filters.private)
async def cmd_delthumb(client: Client, message: Message):
    settings = await db.get_settings(message.from_user.id)
    if not settings.get("thumbnail_file_id"):
        await message.reply("ℹ️ Aapka koi thumbnail set nahi hai.")
        return
    await db.set_setting(message.from_user.id, "thumbnail_file_id", None)
    await message.reply("🗑️ **Thumbnail removed!** Ab videos ka default thumbnail aayega.")


@Client.on_message(filters.command("viewthumb") & filters.private)
async def cmd_viewthumb(client: Client, message: Message):
    settings = await db.get_settings(message.from_user.id)
    fid = settings.get("thumbnail_file_id")
    if not fid:
        await message.reply("ℹ️ Koi thumbnail set nahi hai. /setthumb se set karo.")
        return
    await message.reply_photo(fid, caption="🖼️ Aapka current thumbnail")
