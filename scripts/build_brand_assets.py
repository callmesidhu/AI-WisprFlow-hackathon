"""Export app icons from the supplied AshaSathi mark. Requires Pillow."""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "frontend/web"
ANDROID = ROOT / "mobile/res"
PAPER = "#FAF7F2"

with Image.open(ROOT / "frontend/assets/monogram.png") as source:
    mark = source.convert("RGBA")
    # Ignore faint stray pixels so the visible mark fills small icons.
    visible = mark.getchannel("A").point(lambda alpha: 255 if alpha >= 8 else 0)
    mark = mark.crop(visible.getbbox())


def export(size, mark_width, *, background=None):
    art = mark.copy()
    side = round(size * mark_width)
    art.thumbnail((side, side), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size), background or (0, 0, 0, 0))
    canvas.alpha_composite(art, ((size - art.width) // 2, (size - art.height) // 2))
    return canvas


def save(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


save(export(32, 0.90, background=PAPER), WEB / "favicon.png")
export(48, 0.90, background=PAPER).save(
    WEB / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)]
)
save(export(180, 0.74, background=PAPER), WEB / "apple-touch-icon.png")
for side in (192, 512):
    save(export(side, 0.74, background=PAPER), WEB / f"icons/icon-{side}.png")
save(export(512, 0.53, background=PAPER), WEB / "icons/icon-maskable-512.png")
save(export(240, 0.82), WEB / "icons/splash-mark.png")

save(export(432, 0.45), ANDROID / "drawable-nodpi/icon_foreground.png")
save(export(576, 0.48), ANDROID / "drawable-nodpi/splash_icon.png")
save(export(108, 0.86), ANDROID / "drawable-mdpi/splash_mark.png")
