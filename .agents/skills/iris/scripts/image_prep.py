"""Local image preparation tool for Iris (background removal, 2.5D sticker border, shadow)."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def _require_pillow():
    try:
        from PIL import Image, ImageChops, ImageFilter

        return Image, ImageChops, ImageFilter
    except ImportError as exc:
        raise RuntimeError("Pillow is required. Install it with: python -m pip install Pillow") from exc


def _remove_bg_rembg(img):
    from rembg import remove  # type: ignore

    return remove(img)


def _remove_bg_chroma_fallback(img, tolerance: int = 36):
    """Strip uniform border-colored backgrounds when rembg is unavailable."""
    Image, _, _ = _require_pillow()
    rgba = img.convert("RGBA")
    width, height = rgba.size
    pixels = rgba.load()

    corners = [
        pixels[0, 0][:3],
        pixels[width - 1, 0][:3],
        pixels[0, height - 1][:3],
        pixels[width - 1, height - 1][:3],
    ]
    avg_bg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))

    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            dist = math.sqrt((r - avg_bg[0]) ** 2 + (g - avg_bg[1]) ** 2 + (b - avg_bg[2]) ** 2)
            if dist <= tolerance:
                pixels[x, y] = (r, g, b, 0)
            elif dist <= tolerance * 1.4:
                fade = int(a * ((dist - tolerance) / (tolerance * 0.4)))
                pixels[x, y] = (r, g, b, max(0, min(255, fade)))
    return rgba


def _trim_transparent(img, padding: int = 8):
    bbox = img.getbbox()
    if not bbox:
        return img
    left, top, right, bottom = bbox
    left = max(0, left - padding)
    top = max(0, top - padding)
    right = min(img.width, right + padding)
    bottom = min(img.height, bottom + padding)
    return img.crop((left, top, right, bottom))


def _add_sticker_outline(img, thickness: int, border_color: tuple[int, int, int] = (255, 255, 255)):
    """Create a smooth rounded paper-cutout outline around an RGBA image."""
    Image, _, ImageFilter = _require_pillow()
    if thickness <= 0:
        return img

    pad = thickness + 6
    canvas = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    canvas.paste(img, (pad, pad), img)

    alpha = canvas.split()[3]
    # Blur + threshold produces smoother circular edges than raw square MaxFilter
    kernel_size = max(3, thickness * 2 + 1)
    if kernel_size % 2 == 0:
        kernel_size += 1
    expanded = alpha.filter(ImageFilter.MaxFilter(kernel_size))
    smoothed = expanded.filter(ImageFilter.GaussianBlur(radius=max(1.0, thickness * 0.25)))
    clean_mask = smoothed.point(lambda p: 255 if p > 110 else 0)

    border_layer = Image.new("RGBA", canvas.size, (*border_color, 255))
    border_layer.putalpha(clean_mask)
    return Image.alpha_composite(border_layer, canvas)


def _add_drop_shadow(img, offset: tuple[int, int] = (8, 12), blur_radius: int = 12, opacity: float = 0.35):
    Image, _, ImageFilter = _require_pillow()
    extra = blur_radius * 2 + max(abs(offset[0]), abs(offset[1])) + 4
    canvas = Image.new("RGBA", (img.width + extra * 2, img.height + extra * 2), (0, 0, 0, 0))

    alpha = img.split()[3]
    shadow_alpha = alpha.point(lambda p: int(p * opacity))
    shadow = Image.new("RGBA", img.size, (15, 23, 42, 255))
    shadow.putalpha(shadow_alpha)

    shadow_canvas = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow_canvas.paste(shadow, (extra + offset[0], extra + offset[1]), shadow)
    shadow_canvas = shadow_canvas.filter(ImageFilter.GaussianBlur(radius=blur_radius))

    fg_canvas = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    fg_canvas.paste(img, (extra, extra), img)
    return Image.alpha_composite(shadow_canvas, fg_canvas)


def _resize_max(img, max_size: int):
    Image, _, _ = _require_pillow()
    if max_size <= 0:
        return img
    longest = max(img.width, img.height)
    if longest <= max_size:
        return img
    scale = max_size / float(longest)
    new_size = (max(1, int(round(img.width * scale))), max(1, int(round(img.height * scale))))
    return img.resize(new_size, Image.Resampling.LANCZOS)


def main() -> None:
    Image, _, _ = _require_pillow()
    parser = argparse.ArgumentParser(description="Prepare cutout/sticker images for Iris Remotion.")
    parser.add_argument("--in", dest="src", required=True, help="Input image path.")
    parser.add_argument("--out", required=True, help="Output PNG path.")
    parser.add_argument("--remove-bg", action="store_true", help="Remove image background.")
    parser.add_argument(
        "--sticker-outline",
        type=int,
        default=0,
        help="Add white paper-cutout border thickness in px (e.g., 10).",
    )
    parser.add_argument("--shadow", action="store_true", help="Add soft drop shadow.")
    parser.add_argument("--max-size", type=int, default=1200, help="Resize longest edge without upscaling.")
    parser.add_argument("--trim", action="store_true", default=True, help="Trim excess transparent padding.")
    args = parser.parse_args()

    src_path = Path(args.src)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(src_path).convert("RGBA")
    bg_method = "none"
    if args.remove_bg:
        try:
            img = _remove_bg_rembg(img)
            bg_method = "rembg"
        except Exception:
            img = _remove_bg_chroma_fallback(img)
            bg_method = "chroma-fallback"

    if args.trim:
        img = _trim_transparent(img, padding=6)
    img = _resize_max(img, args.max_size)

    if args.sticker_outline > 0:
        img = _add_sticker_outline(img, args.sticker_outline)
    if args.shadow:
        img = _add_drop_shadow(img)
    if args.trim:
        img = _trim_transparent(img, padding=8)

    img.save(out_path, format="PNG", optimize=True)
    print(
        json.dumps(
            {
                "input": str(src_path),
                "output": str(out_path),
                "width": img.width,
                "height": img.height,
                "bgMethod": bg_method,
                "stickerOutlinePx": args.sticker_outline,
                "shadow": args.shadow,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
