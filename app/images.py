"""Upload processing: validate, auto-crop, resize and save as light WebP files."""
import os
import uuid

from flask import current_app
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = 60_000_000  # reject decompression bombs


def _variant(name: str) -> str:
    stem, _, ext = name.rpartition(".")
    return f"{stem}_s.{ext}"


def img_url(name: str, small: bool = False) -> str:
    """Public URL for a stored image name (uploads, or bundled 'img/...' files)."""
    from flask import url_for

    rel = name if name.startswith("img/") else f"uploads/{name}"
    if small and rel.endswith(".webp") and "_s." not in rel:
        if os.path.exists(os.path.join(current_app.static_folder, _variant(rel))):
            rel = _variant(rel)
    return url_for("static", filename=rel)


def process_upload(file_storage, target=(1080, 1080), thumb=(540, 540), quality=82):
    """Validate + center-crop to `target`, save WebP (+ thumbnail).

    Returns (stored_name, too_small). Raises ValueError for non-images.
    """
    try:
        img = Image.open(file_storage.stream)
        img.load()
    except Exception as exc:  # corrupt, not an image, too large ...
        raise ValueError("That file is not a valid image (use JPG, PNG, WEBP or GIF).") from exc
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[3])
        img = bg
    else:
        img = img.convert("RGB")
    too_small = img.width < target[0] or img.height < target[1]
    folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(folder, exist_ok=True)
    name = f"{uuid.uuid4().hex}.webp"
    ImageOps.fit(img, target, Image.LANCZOS).save(
        os.path.join(folder, name), "WEBP", quality=quality, method=4
    )
    if thumb:
        ImageOps.fit(img, thumb, Image.LANCZOS).save(
            os.path.join(folder, _variant(name)), "WEBP", quality=quality - 6, method=4
        )
    return name, too_small


def delete_image(name):
    if not name or name.startswith("img/"):  # never delete bundled site images
        return
    folder = current_app.config["UPLOAD_FOLDER"]
    for fn in {name, _variant(name)} if "." in name else {name}:
        path = os.path.join(folder, os.path.basename(fn))
        if os.path.isfile(path):
            os.remove(path)
