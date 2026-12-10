# Det. Vincent favicon：直接取 assets/detective.png 的頭部（人物原生像素，40×40 格），
# 放在雨夜藍底上。輸出 favicon.svg、favicon.ico（16/32/48）、favicon-32.png、apple-touch-icon.png（180）
# 用法：python3 make_favicon.py <detective.png> <輸出資料夾>
import sys
from PIL import Image, ImageEnhance

CROP = (12, 0, 52, 40)   # 帽子、側臉、菸頭火光
N = 40
BG_TOP, BG_BOT = (44, 62, 84), (14, 20, 32)
CUT = {(0, 0), (1, 0), (0, 1), (N - 1, 0), (N - 2, 0), (N - 1, 1),
       (0, N - 1), (1, N - 1), (0, N - 2), (N - 1, N - 1), (N - 2, N - 1), (N - 1, N - 2)}


def bg_color(y):
    # 4 階色帶，維持像素感，不用平滑漸層
    t = min(3, y * 4 // N) / 3
    return tuple(round(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)) + (255,)


def build(det_path):
    det = Image.open(det_path).convert("RGBA").crop(CROP)
    # 人物在小尺寸會太暗，提亮一點
    rgb = ImageEnhance.Brightness(det.convert("RGB")).enhance(1.45)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.15)
    det = Image.merge("RGBA", (*rgb.split(), det.getchannel("A")))
    im = Image.new("RGBA", (N, N))
    for y in range(N):
        for x in range(N):
            if (x, y) in CUT:
                im.putpixel((x, y), (0, 0, 0, 0))
                continue
            p = det.getpixel((x, y))
            # 半透明格以 alpha 門檻判斷，避免糊邊
            im.putpixel((x, y), p[:3] + (255,) if p[3] >= 128 else bg_color(y))
    return im


def svg(im):
    # 同一列相同顏色的連續格合併成一個 rect，縮小檔案
    out = []
    for y in range(N):
        x = 0
        while x < N:
            p = im.getpixel((x, y))
            if p[3] == 0:
                x += 1
                continue
            x2 = x
            while x2 + 1 < N and im.getpixel((x2 + 1, y)) == p:
                x2 += 1
            out.append(f"<rect x='{x}' y='{y}' width='{x2 - x + 1}' height='1' fill='#{p[0]:02x}{p[1]:02x}{p[2]:02x}'/>")
            x = x2 + 1
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {N} {N}' "
            "shape-rendering='crispEdges'>" + "".join(out) + "</svg>\n")


if __name__ == "__main__":
    det_path, out = sys.argv[1], sys.argv[2]
    g = build(det_path)
    open(f"{out}/favicon.svg", "w").write(svg(g))
    small = lambda n: g.resize((n, n), Image.LANCZOS)
    small(32).save(f"{out}/favicon-32.png")
    small(48).save(f"{out}/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)],
                   append_images=[small(16), small(32)])
    # 180 = 40×4 + 20 外框補底色（iOS 自己裁圓角）
    a = Image.new("RGBA", (180, 180), BG_BOT + (255,))
    full = g.copy()
    for (x, y) in CUT:
        full.putpixel((x, y), bg_color(y))
    a.paste(full.resize((160, 160), Image.NEAREST), (10, 10))
    a.convert("RGB").save(f"{out}/apple-touch-icon.png")
    g.save(f"{out}/favicon-grid.png")
