import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter


def _lerp(a, b, t):
    return int(a + (b - a) * t)


def _gradient_bg(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    c1 = (11, 22, 42)     # azul profundo
    c2 = (14, 116, 144)   # cian oscuro
    c3 = (16, 185, 129)   # esmeralda suave
    for y in range(size):
        ty = y / max(1, size - 1)
        for x in range(size):
            tx = x / max(1, size - 1)
            t = min(1.0, 0.55 * ty + 0.45 * tx)
            if t < 0.55:
                k = t / 0.55
                r = _lerp(c1[0], c2[0], k)
                g = _lerp(c1[1], c2[1], k)
                b = _lerp(c1[2], c2[2], k)
            else:
                k = (t - 0.55) / 0.45
                r = _lerp(c2[0], c3[0], k)
                g = _lerp(c2[1], c3[1], k)
                b = _lerp(c2[2], c3[2], k)
            px[x, y] = (r, g, b, 255)
    return img


def _rounded_mask(size: int, radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return mask


def _draw_frame(size: int) -> Image.Image:
    base = _gradient_bg(size)
    radius = max(4, int(size * 0.22))
    mask = _rounded_mask(size, radius)

    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(base, (0, 0), mask)

    # Sombra interna / brillo superior
    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle(
        [max(1, size // 32), max(1, size // 32), size - max(2, size // 32), size // 2],
        radius=max(3, radius // 2),
        fill=(255, 255, 255, 28),
    )
    canvas = Image.alpha_composite(canvas, overlay)

    d = ImageDraw.Draw(canvas)

    # Borde sutil
    border_w = max(1, size // 28)
    d.rounded_rectangle(
        [border_w // 2, border_w // 2, size - border_w // 2 - 1, size - border_w // 2 - 1],
        radius=radius,
        outline=(186, 230, 253, 190),
        width=border_w,
    )

    # Disco / plato central
    cx, cy = size * 0.5, size * 0.52
    r_outer = size * 0.31
    d.ellipse(
        [cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer],
        fill=(9, 15, 28, 220),
        outline=(125, 211, 252, 255),
        width=max(2, size // 20),
    )

    # Pistas del disco
    for ratio, alpha in [(0.74, 90), (0.50, 120)]:
        rr = r_outer * ratio
        d.ellipse(
            [cx - rr, cy - rr, cx + rr, cy + rr],
            outline=(224, 242, 254, alpha),
            width=max(1, size // 48),
        )

    # Centro verde de rescate
    r_core = size * 0.095
    d.ellipse(
        [cx - r_core, cy - r_core, cx + r_core, cy + r_core],
        fill=(52, 211, 153, 255),
        outline=(240, 253, 250, 255),
        width=max(1, size // 40),
    )

    # Flecha/check superior derecha (rescate activo)
    if size >= 24:
        badge_r = size * 0.145
        bx, by = size * 0.76, size * 0.24
        d.ellipse(
            [bx - badge_r, by - badge_r, bx + badge_r, by + badge_r],
            fill=(16, 185, 129, 255),
            outline=(11, 22, 42, 255),
            width=max(1, size // 32),
        )
        p1 = (bx - badge_r * 0.42, by + badge_r * 0.02)
        p2 = (bx - badge_r * 0.08, by + badge_r * 0.38)
        p3 = (bx + badge_r * 0.48, by - badge_r * 0.34)
        d.line([p1, p2, p3], fill=(255, 255, 255, 255), width=max(2, size // 28))

    # Suavizado ligero para tamaños grandes
    if size >= 128:
        glow = canvas.filter(ImageFilter.GaussianBlur(radius=0.35))
        canvas = Image.alpha_composite(glow, canvas)

    return canvas


def main():
    sizes = [256, 128, 64, 48, 32, 24, 16]
    frames = [_draw_frame(s) for s in sizes]
    out = Path(__file__).resolve().parent / "diskrescue.ico"
    frames[-1].save(
        out,
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=frames[:-1],
    )
    print(f"Generado: {out}")


if __name__ == "__main__":
    main()