import json, shutil, subprocess
from pathlib import Path
from urllib.parse import quote
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parent
OUT = BASE / "_site"
ALLOWED = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}

def added_dates():
    log = subprocess.run(
        ["git", "-c", "core.quotepath=off", "log", "--no-renames", "--diff-filter=A",
         "--name-only", "--format=@%ct", "--", "verloren_img"],
        cwd=BASE, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    dates, stamp = {}, 0
    for line in log.splitlines():
        if line.startswith("@"):
            stamp = int(line[1:])
        elif line:
            dates.setdefault(line, stamp)
    return dates

shutil.rmtree(OUT, ignore_errors=True)
(OUT / "thumbs").mkdir(parents=True)
for name in ("index.html", "script.js", "style.css"):
    shutil.copy(BASE / name, OUT)
shutil.copytree(BASE / "verloren_img", OUT / "verloren_img")

dates = added_dates()
files = [p for p in (BASE / "verloren_img").iterdir()
         if p.is_file() and p.suffix.lower() in ALLOWED]
files.sort(key=lambda p: (-dates.get("verloren_img/" + p.name, 0), p.name))

photos = []
for p in files:
    src = "verloren_img/" + quote(p.name)
    thumb = src
    try:
        with Image.open(p) as im:
            im = ImageOps.exif_transpose(im).convert("RGBA")
            im.thumbnail((600, 600))
            im.save(OUT / "thumbs" / (p.name + ".webp"), "WEBP", quality=75)
        thumb = "thumbs/" + quote(p.name + ".webp")
    except Exception as e:
        print(f"Без превью: {p.name}: {e}")
    photos.append({"name": p.name, "src": src, "thumb": thumb})

(OUT / "photos.js").write_text(
    "window.PHOTOS = " + json.dumps(photos, ensure_ascii=False) + ";\n", encoding="utf-8")
print(f"Фото: {len(photos)}")
