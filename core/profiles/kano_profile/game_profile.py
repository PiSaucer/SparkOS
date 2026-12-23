"""Prepare the saved learner's original Kano sprite for a LÖVE launch."""
import os
import tempfile
from pathlib import Path

from PIL import Image
from kano_avatar.logic import AvatarCreator, get_avatar_conf
from kano_profile.profile import get_avatar


def saved_sprite():
    character, items = get_avatar(sync=False)
    creator = AvatarCreator(get_avatar_conf())
    if not creator.char_select(character):
        raise ValueError("Unknown saved character")
    layer = creator.layer(character)
    with Image.open(layer.character().get_fname_overworld()) as base:
        sprite = base.convert("RGBA")
    parts = []
    for category, name in items.items():
        part = layer.item(name)
        if part and part.category().get_id() == category:
            parts.append(part)
    for part in sorted(parts, key=lambda item: item.category().get_zindex()):
        with Image.open(part.get_fname_overworld()) as image:
            sprite.paste(image.convert("RGB"), (0, 0), image.getchannel("A"))
    if sprite.size != (128, 160):
        raise ValueError("Unexpected Kano sprite size")
    return sprite


def prepare_sprite(game):
    if game not in ("kanoOverworld", "kanoPong"):
        raise ValueError("Unknown game")
    data = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share"
    path = Path(data) / "love" / game / "res/images/avatar.png"
    sprite = saved_sprite()
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        try:
            sprite.save(output, format="PNG")
            output.close()
            os.replace(output.name, path)
        finally:
            Path(output.name).unlink(missing_ok=True)
