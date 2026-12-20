from pathlib import Path
from PIL import Image, ImageDraw


def main():
    sizes = [256, 128, 64, 48, 32, 16]
    frames = []
    for s in sizes:
        img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        pad = max(2, s // 14)
        r = max(4, s // 6)
        d.rounded_rectangle([pad, pad, s - pad, s - pad], radius=r, fill=(18, 28, 45, 255))
        c_pad = s // 4
        d.ellipse([c_pad, c_pad, s - c_pad, s - c_pad], outline=(56, 189, 248, 255), width=max(2, s // 14))
        inner = s // 2 - max(2, s // 10)
        d.ellipse([inner, inner, s - inner, s - inner], fill=(34, 197, 94, 255))
        frames.append(img)

    out = Path(__file__).resolve().parent / "diskrescue.ico"
    frames[0].save(out, format="ICO", sizes=[(s, s) for s in sizes], append_images=frames[1:])
    print(f"Generado: {out}")


if __name__ == "__main__":
    main()