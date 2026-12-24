#!/usr/bin/env python3
"""「파크스코어 · 파크골프 초간단 스코어」 전용 3D 에메랄드·골드 아이콘 생성 스크립트
   (기존 「파크골프의 모든 것」 아이콘과 다른, '− 3 +' 골드 스코어 타일 + 화이트 골프공 + 에메랄드 배경)

산출물 (프로젝트 루트 기준):
  resources/icon.png             1024x1024  앱 아이콘 원본 (@capacitor/assets / Android Studio Image Asset)
  resources/icon-foreground.png  1024x1024  적응형 아이콘 전경(투명 배경, 엠블럼만)
  resources/icon-background.png  1024x1024  적응형 아이콘 배경(딥에메랄드 그라데이션 + 은은한 딤플)
  www/icon-512.png               512x512    PWA
  www/icon-192.png               192x192    PWA
  www/icon-maskable-512.png      512x512    Android 적응형 안전 영역(80%) 안에 축소 배치

실행: python3 scripts/make-icons.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
S = 3                       # 슈퍼샘플링 배율
BASE = 1024
W = BASE * S

FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
]
FONT_REG_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def first_existing(cands):
    for c in cands:
        if Path(c).exists():
            return c
    raise SystemExit("폰트를 찾을 수 없습니다: " + ", ".join(cands))


FONT_BOLD = first_existing(FONT_BOLD_CANDIDATES)


def lerp(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


def vgrad(w, h, top, bottom):
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        px[0, y] = lerp(top, bottom, y / max(1, h - 1))
    return img.resize((w, h))


def radial_glow(size, center, radius, color):
    """RGBA 레이어: center 에서 radius 로 부드럽게 사라지는 원형 글로우."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    steps = 40
    cx, cy = center
    for i in range(steps, 0, -1):
        r = int(radius * i / steps)
        a = int(color[3] * (1 - i / steps) ** 1.7)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(color[0], color[1], color[2], a))
    return img


def make_background(with_dimple=True):
    g = vgrad(W, W, (22, 104, 78), (6, 32, 24))  # #16684E → #062018
    img = g.convert("RGBA")
    # 좌상단 골드빛 하이라이트 + 우하단 딥 섀도
    img = Image.alpha_composite(img, radial_glow(W, (int(W * 0.18), int(W * 0.12)), int(W * 0.72), (243, 217, 122, 70)))
    img = Image.alpha_composite(img, radial_glow(W, (int(W * 0.88), int(W * 0.92)), int(W * 0.65), (2, 16, 12, 150)))
    if with_dimple:
        # 은은한 골프공 딤플 패턴(대각선)
        dot = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dot)
        step = 58 * S
        r = 7 * S
        row = 0
        y = -step
        while y < W + step:
            x = -step + (step // 2 if row % 2 else 0)
            while x < W + step:
                dd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 14))
                dd.ellipse([x - r + 2 * S, y - r + 2 * S, x + r + 2 * S, y + r + 2 * S], fill=(0, 0, 0, 14))
                x += step
            y += int(step * 0.86)
            row += 1
        img = Image.alpha_composite(img, dot)
    return img


def draw_emblem(img, scale=1.0, center=(512, 512)):
    """1024 기준 좌표의 엠블럼(골드 '− 3 +' 스코어 타일 + 화이트 골프공)을 합성."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))

    def P(x, y):
        return (int(((x - center[0]) * scale + center[0]) * S),
                int(((y - center[1]) * scale + center[1]) * S))

    def R(v):
        return int(v * scale * S)

    # ---- 타일 그림자 ----
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    (x0, y0), (x1, y1) = P(118, 372), P(906, 704)
    sd.rounded_rectangle([x0 + R(6), y0 + R(26), x1 + R(6), y1 + R(30)], radius=R(92), fill=(0, 12, 8, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(R(24)))
    layer = Image.alpha_composite(layer, sh)

    # ---- 골드 스코어 타일 (3D 베벨) ----
    tile_mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(tile_mask).rounded_rectangle([x0, y0, x1, y1], radius=R(92), fill=255)
    # 세로 금속 그라데이션(밝은 크림골드 → 골드 → 진한 골드)
    metal = vgrad(W, W, (255, 246, 205), (212, 175, 55))
    # 아래쪽을 살짝 어둡게
    dark = vgrad(W, W, (255, 255, 255), (120, 90, 20))
    metal = Image.blend(metal, dark, 0.22).convert("RGBA")
    layer.paste(metal, (0, 0), tile_mask)

    d = ImageDraw.Draw(layer)
    # 바깥 테두리(골드 딥) + 안쪽 하이라이트
    d.rounded_rectangle([x0, y0, x1, y1], radius=R(92), outline=(122, 92, 22, 255), width=R(12))
    d.rounded_rectangle([x0 + R(18), y0 + R(18), x1 - R(18), y1 - R(18)], radius=R(76), outline=(255, 250, 225, 190), width=R(5))
    # 타일 상단 광택
    gloss = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gloss)
    gd.rounded_rectangle([x0 + R(28), y0 + R(24), x1 - R(28), y0 + R(128)], radius=R(56), fill=(255, 255, 255, 95))
    gloss = gloss.filter(ImageFilter.GaussianBlur(R(10)))
    gloss.putalpha(Image.composite(gloss.getchannel("A"), Image.new("L", (W, W), 0), tile_mask))
    layer = Image.alpha_composite(layer, gloss)
    d = ImageDraw.Draw(layer)

    # ---- 왼쪽: 에메랄드 원형 '−' 버튼 ----
    def circle_btn(cx, cy, r, sign):
        cx, cy = P(cx, cy)
        r = R(r)
        # 그림자
        d.ellipse([cx - r + R(4), cy - r + R(10), cx + r + R(4), cy + r + R(12)], fill=(0, 30, 20, 90))
        # 몸체(딥에메랄드 + 하이라이트)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(11, 61, 46, 255), outline=(6, 36, 27, 255), width=R(6))
        d.ellipse([cx - r + R(17), cy - r + R(13), cx + r - R(25), cy + r - R(34)], fill=(28, 105, 79, 255))
        # 기호(밝은 크림)
        bar_w = int(r * 1.05)
        th = int(r * 0.30)
        col = (255, 250, 232, 255)
        d.rounded_rectangle([cx - bar_w // 2, cy - th // 2, cx + bar_w // 2, cy + th // 2], radius=th // 2, fill=col)
        if sign == "+":
            d.rounded_rectangle([cx - th // 2, cy - bar_w // 2, cx + th // 2, cy + bar_w // 2], radius=th // 2, fill=col)

    circle_btn(232, 538, 84, "-")
    circle_btn(792, 538, 84, "+")

    # ---- 가운데: 거대한 딥에메랄드 숫자 '3' (3D 압출 그림자) ----
    digit = "3"
    font_size = int(R(250))
    font = ImageFont.truetype(FONT_BOLD, font_size)
    # 글자 크기 측정 후 중앙 정렬
    tmp = ImageDraw.Draw(Image.new("RGBA", (W, W), (0, 0, 0, 0)))
    bbox = tmp.textbbox((0, 0), digit, font=font, stroke_width=R(10))
    tw, th_ = bbox[2] - bbox[0], bbox[3] - bbox[1]
    cx, cy = P(512, 534)
    tx = cx - tw // 2 - bbox[0]
    ty = cy - th_ // 2 - bbox[1]
    # 압출(아래쪽 어두운 복제)
    for off in range(R(20), 0, -3):
        d.text((tx + R(2), ty + off), digit, font=font, fill=(6, 38, 28, 255), stroke_width=R(10), stroke_fill=(6, 38, 28, 255))
    # 본체: 위는 밝은 초록 → 아래는 딥에메랄드 세로 그라데이션 (3D 질감)
    dmask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(dmask).text((tx, ty), digit, font=font, fill=255, stroke_width=R(10), stroke_fill=255)
    dig_grad = vgrad(W, W, (48, 144, 110), (7, 44, 33)).convert("RGBA")
    layer.paste(dig_grad, (0, 0), dmask)
    d = ImageDraw.Draw(layer)
    # 윗면 하이라이트 얇게
    d.text((tx - R(1), ty - R(3)), digit, font=font, fill=None, stroke_width=R(2), stroke_fill=(120, 200, 168, 110))

    # ---- 화이트 골프공(딤플) — 타일 오른쪽 아래 모서리에 3D로 얹기 ----
    bx, by = P(806, 690)
    br = R(112)
    # 공 그림자
    bsh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(bsh).ellipse([bx - br + R(10), by + br - R(22), bx + br + R(14), by + br + R(30)], fill=(0, 14, 10, 150))
    bsh = bsh.filter(ImageFilter.GaussianBlur(R(14)))
    layer = Image.alpha_composite(layer, bsh)
    d = ImageDraw.Draw(layer)
    # 공 몸체(입체 그라데이션: 밝은 흰색 → 살짝 푸른 회색)
    ball_mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(ball_mask).ellipse([bx - br, by - br, bx + br, by + br], fill=255)
    ball_grad = vgrad(W, W, (255, 255, 255), (198, 214, 206))
    layer.paste(ball_grad.convert("RGBA"), (0, 0), ball_mask)
    d = ImageDraw.Draw(layer)
    d.ellipse([bx - br, by - br, bx + br, by + br], outline=(140, 160, 150, 255), width=R(5))
    # 하이라이트
    d.ellipse([bx - br + R(24), by - br + R(18), bx - br + R(88), by - br + R(74)], fill=(255, 255, 255, 230))
    # 딤플(육각 격자)
    dim_r = R(9.5)
    step_x = R(36)
    step_y = R(31)
    row = 0
    y = by - br + R(6)
    while y <= by + br - R(6):
        x = bx - br + R(6) + (step_x // 2 if row % 2 else 0)
        while x <= bx + br - R(6):
            dx, dy = x - bx, y - by
            if dx * dx + dy * dy <= (br - R(18)) ** 2:
                d.ellipse([x - dim_r, y - dim_r, x + dim_r, y + dim_r], fill=(176, 196, 188, 255))
                d.ellipse([x - dim_r + R(2), y - dim_r + R(2), x + dim_r + R(2), y + dim_r + R(2)], fill=(228, 238, 233, 180))
            x += step_x
        y += step_y
        row += 1

    return Image.alpha_composite(img, layer)


def save_rgb(img, path, size):
    out = img.convert("RGB").resize((size, size), Image.LANCZOS)
    out.save(path, "PNG", optimize=True)
    print(f"  saved {path} ({size}x{size}, {path.stat().st_size:,} bytes)")


def save_rgba(img, path, size):
    out = img.resize((size, size), Image.LANCZOS)
    out.save(path, "PNG", optimize=True)
    print(f"  saved {path} ({size}x{size}, {path.stat().st_size:,} bytes)")


def main():
    res_dir = ROOT / "resources"
    www_dir = ROOT / "www"
    res_dir.mkdir(exist_ok=True)
    www_dir.mkdir(exist_ok=True)

    print("아이콘 생성 중…")
    bg = make_background(with_dimple=True)
    fg = draw_emblem(Image.new("RGBA", (W, W), (0, 0, 0, 0)), scale=1.0)
    full = draw_emblem(bg.copy(), scale=1.0)
    maskable = draw_emblem(bg.copy(), scale=0.80, center=(512, 512))

    save_rgb(full, res_dir / "icon.png", 1024)
    save_rgba(fg, res_dir / "icon-foreground.png", 1024)
    save_rgb(bg, res_dir / "icon-background.png", 1024)
    save_rgb(full, www_dir / "icon-512.png", 512)
    save_rgb(full, www_dir / "icon-192.png", 192)
    save_rgb(maskable, www_dir / "icon-maskable-512.png", 512)
    print("완료!")


if __name__ == "__main__":
    main()
