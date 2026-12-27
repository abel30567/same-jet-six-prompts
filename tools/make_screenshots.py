#!/usr/bin/env python3
"""Render the seven step screenshots for the README.

Deterministic (seeded) Pillow + NumPy renderer. Same composition at every
step -- three jets over a sea between mountains, HUD bottom-left -- with
one graphics technique switched on per step, mirroring the reel:

    0  Baseline                    flat colours, cone mountains, flat sea
    1  Erosion noise               ridged-fBm mountain profiles
    2  PBR materials               rock / snow / worn-metal shading
    3  Wave shader                 sea sparkle and sun glints
    4  Atmospheric scattering      sunset sky, sun glow, valley haze
    5  Volumetric clouds           soft warm-lit cloud puffs
    6  Motion blur + colour grade  streaks, warm grade, vignette

These are renders of this repo's own demo composition, NOT frames from
@itsflxkzy's video (only screenshots/reel-cover.jpg is his frame).

Usage:  python3 tools/make_screenshots.py
Output: screenshots/step-*.jpg at 1280x720, JPEG quality 82.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
SS = 2                      # supersampling factor, downscaled at the end
SW, SH = W * SS, H * SS
HORIZON = int(SH * 0.62)
SEED = 20261226
OUT_DIR = Path(__file__).resolve().parent.parent / "screenshots"

STEP_FILES = [
    "step-0-baseline.jpg",
    "step-1-erosion-noise.jpg",
    "step-2-pbr-materials.jpg",
    "step-3-wave-shader.jpg",
    "step-4-atmospheric-scattering.jpg",
    "step-5-volumetric-clouds.jpg",
    "step-6-motion-blur-color-grading.jpg",
]
STEP_LABELS = [
    "STEP 0 - BASELINE",
    "STEP 1 - EROSION NOISE",
    "STEP 2 - PBR MATERIALS",
    "STEP 3 - WAVE SHADER",
    "STEP 4 - ATMOSPHERIC SCATTERING",
    "STEP 5 - VOLUMETRIC CLOUDS",
    "STEP 6 - MOTION BLUR + COLOR GRADING",
]

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------

def rng_for(tag):
    return np.random.default_rng(SEED + tag)


def vgradient(top, mid, bottom, mid_at=0.55):
    """Vertical RGB gradient as a float array (SH, SW, 3), values 0..255."""
    t = np.linspace(0.0, 1.0, SH)[:, None]
    top, mid, bottom = (np.array(c, dtype=np.float32) for c in (top, mid, bottom))
    upper = top + (mid - top) * np.clip(t / mid_at, 0, 1)
    lower = mid + (bottom - mid) * np.clip((t - mid_at) / (1 - mid_at), 0, 1)
    col = np.where(t < mid_at, upper, lower)
    return np.repeat(col[:, None, :], SW, axis=1).astype(np.float32)


def noise2d(rng, cells_x, cells_y):
    """Smooth value noise in [0, 1] at full supersampled size."""
    small = (rng.random((cells_y, cells_x)) * 255).astype(np.uint8)
    img = Image.fromarray(small).resize((SW, SH), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


def fbm2d(rng, base=6, octaves=4):
    out = np.zeros((SH, SW), dtype=np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        out += amp * noise2d(rng, base * 2 ** o, max(2, base * 2 ** o // 2))
        total += amp
        amp *= 0.55
    return out / total


def ridged_profile(rng, n, base=5, octaves=5):
    """1-D ridged fBm in [0, 1] -- sharp crests like eroded mountains."""
    out = np.zeros(n, dtype=np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        cells = base * 2 ** o
        pts = rng.random(cells + 1).astype(np.float32)
        xs = np.linspace(0, cells, n)
        lo = np.floor(xs).astype(int)
        frac = xs - lo
        frac = frac * frac * (3 - 2 * frac)
        vals = pts[lo] * (1 - frac) + pts[np.minimum(lo + 1, cells)] * frac
        out += amp * (1.0 - np.abs(2 * vals - 1)) ** 1.6
        total += amp
        amp *= 0.55
    return out / total


def polygon_mask(points):
    img = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(img).polygon(points, fill=255)
    return np.asarray(img, dtype=np.float32) / 255.0


def composite(base, layer, alpha):
    a = np.clip(alpha, 0, 1)[..., None]
    return base * (1 - a) + layer * a


def screen_glow(base, cx, cy, radius, color, strength):
    """Additive/screen radial glow centred at (cx, cy) in supersample px."""
    r = int(radius)
    x0, x1 = max(0, int(cx - r)), min(SW, int(cx + r))
    y0, y1 = max(0, int(cy - r)), min(SH, int(cy + r))
    if x1 <= x0 or y1 <= y0:
        return base
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / radius
    fall = np.clip(1 - d, 0, 1) ** 2.2 * strength
    col = np.array(color, dtype=np.float32)
    patch = base[y0:y1, x0:x1]
    base[y0:y1, x0:x1] = 255 - (255 - patch) * (1 - fall[..., None] * col / 255.0)
    return base


# --------------------------------------------------------------------------
# scene pieces
# --------------------------------------------------------------------------

def sky(step):
    if step < 4:   # plain daylight
        return vgradient((96, 165, 235), (140, 195, 245), (205, 230, 250), 0.6)
    # sunset: deep blue-violet up top, orange at the horizon
    return vgradient((38, 48, 96), (196, 96, 84), (255, 176, 92), 0.62)


def mountain_layer(step, side, depth):
    """Return (mask, shade) for one ridge. side: -1 left, +1 right.

    depth 0 = far ridge (higher, paler), 1 = near ridge.
    """
    rng = rng_for(100 + depth * 7 + (0 if side < 0 else 3))
    xs = np.arange(SW)
    # ridge occupies its half, sloping down toward the centre valley
    if side < 0:
        reach = np.clip(1 - xs / (SW * 0.58), 0, 1)
    else:
        reach = np.clip(1 - (SW - xs) / (SW * 0.58), 0, 1)
    base_h = SH * (0.46 if depth == 0 else 0.34)
    if step == 0:
        # blocky cones: a few triangles
        prof = np.zeros(SW, dtype=np.float32)
        cones = [(0.10, 0.95, 0.16), (0.30, 0.70, 0.14), (0.47, 0.45, 0.11)] \
            if side < 0 else [(0.90, 1.0, 0.17), (0.70, 0.72, 0.14), (0.54, 0.42, 0.10)]
        for cx, hgt, wid in cones:
            prof = np.maximum(prof, hgt * np.clip(1 - np.abs(xs / SW - cx) / wid, 0, 1))
        heights = prof * base_h * (0.75 + 0.25 * reach)
    else:
        prof = ridged_profile(rng, SW, base=4 + depth)
        heights = (0.25 + 0.75 * prof) * base_h * reach ** 0.8
    ridge_y = HORIZON - heights
    yy = np.arange(SH)[:, None]
    mask = (yy >= ridge_y[None, :]).astype(np.float32)
    mask[HORIZON:, :] = 0
    # slope shading from profile derivative
    slope = np.gradient(ridge_y)
    shade = np.clip(0.72 - slope * 0.010, 0.35, 1.15)
    shade = np.repeat(shade[None, :], SH, axis=0)
    return mask, shade, ridge_y


def paint_mountains(img, step):
    for depth in (0, 1):
        for side in (-1, 1):
            mask, shade, ridge_y = mountain_layer(step, side, depth)
            if step == 0:
                colour = np.array((74, 160, 74) if depth else (110, 190, 105),
                                  dtype=np.float32)
                layer = np.broadcast_to(colour, (SH, SW, 3)).copy()
            elif step == 1:
                base = np.array((96, 128, 92) if depth else (70, 105, 70),
                                dtype=np.float32)
                layer = base[None, None, :] * shade[..., None]
            else:
                # PBR-ish: green lowlands, bare rock on steep/high, snow caps
                rng = rng_for(200 + depth)
                tex = fbm2d(rng, base=10, octaves=4)
                yy = np.arange(SH)[:, None] / SH
                rock = np.array((112, 96, 88), dtype=np.float32)
                green = np.array((62, 96, 58), dtype=np.float32)
                snow = np.array((238, 242, 248), dtype=np.float32)
                steep = np.clip((0.95 - shade) * 2.4, 0, 1)
                high = np.clip((0.52 - yy) * 3.2 + (tex - 0.5) * 0.35, 0, 1)
                layer = green[None, None, :] * np.ones((SH, SW, 1), np.float32)
                layer = composite(layer, rock[None, None, :] * np.ones((SH, SW, 1), np.float32),
                                  np.clip(steep + high * 0.55, 0, 1))
                layer = composite(layer, snow[None, None, :] * np.ones((SH, SW, 1), np.float32),
                                  np.clip(high - 0.45, 0, 1) * (0.55 + 0.45 * tex))
                layer *= (0.55 + 0.6 * shade[..., None]) * (0.82 + 0.36 * tex[..., None])
                if step >= 4:
                    layer *= 0.68
                if step >= 4:  # warm sunset rim on sun-facing slopes
                    warm = np.array((255, 150, 80), dtype=np.float32)
                    layer = composite(layer, warm[None, None, :] * np.ones((SH, SW, 1), np.float32),
                                      np.clip(shade - 0.85, 0, 1) * 0.35 * mask)
            img = composite(img, layer, mask)
    return img


def paint_sea(img, step):
    sea = np.zeros((SH, SW, 3), dtype=np.float32)
    if step < 3:
        top = np.array((38, 110, 205) if step == 0 else (30, 96, 178), dtype=np.float32)
        bot = np.array((30, 90, 190) if step == 0 else (18, 64, 140), dtype=np.float32)
        t = np.clip((np.arange(SH) - HORIZON) / max(1, SH - HORIZON), 0, 1)[:, None]
        sea[:] = (top[None, None, :] * (1 - t[..., None]) + bot[None, None, :] * t[..., None])
    else:
        rng = rng_for(300)
        waves = fbm2d(rng, base=64, octaves=4)
        # stretch noise horizontally for wave streaks
        streak = np.asarray(
            Image.fromarray((waves * 255).astype(np.uint8)).resize((SW // 6, SH), Image.BICUBIC)
            .resize((SW, SH), Image.BICUBIC), dtype=np.float32) / 255.0
        t = np.clip((np.arange(SH) - HORIZON) / max(1, SH - HORIZON), 0, 1)[:, None]
        if step < 4:
            deep = np.array((14, 58, 118), dtype=np.float32)
            lift = np.array((52, 130, 190), dtype=np.float32)
            glint_col = np.array((210, 235, 255), dtype=np.float32)
        else:
            deep = np.array((16, 24, 58), dtype=np.float32)
            lift = np.array((110, 58, 58), dtype=np.float32)
            glint_col = np.array((255, 190, 110), dtype=np.float32)
        sea[:] = deep[None, None, :] * (1 - t[..., None]) + lift[None, None, :] * t[..., None] * 0.55
        sea *= (0.82 + 0.36 * streak[..., None])
        # sparkle glints, denser in the sun column
        sparkle = np.clip((streak - 0.70) * 4.5, 0, 1) ** 2
        if step >= 4:
            xx = np.arange(SW)[None, :] / SW
            column = np.exp(-((xx - 0.56) ** 2) / 0.012)
            sparkle = np.clip(sparkle * (0.35 + 1.6 * column), 0, 1)
        sea = composite(sea, glint_col[None, None, :] * np.ones((SH, SW, 1), np.float32),
                        sparkle * 0.85)
    mask = np.zeros((SH, SW), dtype=np.float32)
    mask[HORIZON:, :] = 1.0
    return composite(img, sea, mask)


def jet_points(cx, cy, scale, bank=0.0):
    """Rear three-quarter jet silhouette, unit space scaled by `scale` px."""
    pts = [
        (0.00, -0.62), (0.10, -0.30), (0.13, 0.02),      # nose / spine right
        (0.95, 0.42), (0.98, 0.56), (0.30, 0.38),       # right wing
        (0.34, 0.62), (0.20, 0.62), (0.16, 0.44),       # right tailplane
        (0.13, 0.66), (-0.13, 0.66),                    # twin nozzles base
        (-0.16, 0.44), (-0.20, 0.62), (-0.34, 0.62),    # left tailplane
        (-0.30, 0.38), (-0.98, 0.56), (-0.95, 0.42),    # left wing
        (-0.13, 0.02), (-0.10, -0.30),                  # spine left
    ]
    cosb, sinb = np.cos(bank), np.sin(bank)
    out = []
    for x, y in pts:
        rx, ry = x * cosb - y * sinb, x * sinb + y * cosb
        out.append((cx + rx * scale, cy + ry * scale))
    return out


def paint_jet(img, step, cx, cy, scale, bank=0.0):
    pts = jet_points(cx, cy, scale, bank)
    mask = polygon_mask(pts)
    if step < 2:
        colour = np.array((150, 155, 160) if step else (170, 175, 180), dtype=np.float32)
        layer = np.broadcast_to(colour, (SH, SW, 3)).copy()
        img = composite(img, layer, mask)
    else:
        # worn metal: vertical gradient + panel noise + warm top light
        rng = rng_for(400 + int(cx))
        tex = fbm2d(rng, base=18, octaves=3)
        t = np.clip((np.arange(SH)[:, None] - (cy - scale)) / (2 * scale), 0, 1)
        top = np.array((122, 120, 118), dtype=np.float32)
        bot = np.array((28, 32, 42), dtype=np.float32)
        layer = top[None, None, :] * (1 - t[..., None]) + bot[None, None, :] * t[..., None]
        layer = np.repeat(layer, SW, axis=1)
        layer *= (0.80 + 0.40 * tex[..., None])
        if step >= 4:
            warm = np.array((255, 160, 90), dtype=np.float32)
            layer = composite(layer, warm[None, None, :] * np.ones((SH, SW, 1), np.float32),
                              np.clip(1 - t, 0, 1) * 0.22)
        img = composite(img, layer, mask)
        # canopy
        canopy = polygon_mask([(cx - 0.09 * scale, cy - 0.42 * scale),
                               (cx + 0.09 * scale, cy - 0.42 * scale),
                               (cx + 0.06 * scale, cy - 0.10 * scale),
                               (cx - 0.06 * scale, cy - 0.10 * scale)])
        img = composite(img, np.array((30, 44, 66), dtype=np.float32)
                        [None, None, :] * np.ones((SH, SW, 1), np.float32), canopy * 0.92)
    # twin afterburner glow
    strength = 0.35 if step == 0 else 0.55 if step < 4 else 0.85
    for dx in (-0.075, 0.075):
        nx, ny = cx + dx * scale, cy + 0.66 * scale
        img = screen_glow(img, nx, ny, scale * 0.34, (255, 120, 40), strength)
        img = screen_glow(img, nx, ny, scale * 0.16, (255, 220, 160), strength)
        img = screen_glow(img, nx, ny, scale * 0.07, (190, 225, 255), strength * 0.9)
    return img


def paint_clouds(img, step):
    rng = rng_for(500)
    puffs = []
    for _ in range(55):
        puffs.append((rng.uniform(0, SW), rng.uniform(SH * 0.18, SH * 0.52),
                      rng.uniform(50, 170) * SS / 2, rng.uniform(0.08, 0.20)))
    # a few big foreground wisps to fly through
    for _ in range(8):
        puffs.append((rng.uniform(0, SW), rng.uniform(SH * 0.45, SH * 0.85),
                      rng.uniform(160, 300) * SS / 2, rng.uniform(0.04, 0.09)))
    for cx, cy, radius, alpha in puffs:
        # warm rim first (offset up), then soft body
        img = screen_glow(img, cx, cy - radius * 0.18, radius,
                          (255, 170, 110), alpha * 0.9)
        r = int(radius)
        x0, x1 = max(0, int(cx - r * 2)), min(SW, int(cx + r * 2))
        y0, y1 = max(0, int(cy - r)), min(SH, int(cy + r))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = np.sqrt(((xx - cx) / (radius * 1.9)) ** 2 + ((yy - cy) / (radius * 0.5)) ** 2)
        fall = np.clip(1 - d, 0, 1) ** 1.8 * alpha
        body = np.array((246, 226, 214), dtype=np.float32)
        shade = np.array((120, 110, 140), dtype=np.float32)
        tt = np.clip((yy - (cy - radius * 0.55)) / (radius * 1.1), 0, 1)[..., None]
        layer = body[None, None, :] * (1 - tt) + shade[None, None, :] * tt
        img[y0:y1, x0:x1] = composite(img[y0:y1, x0:x1], layer, fall)
    return img


def paint_haze_and_sun(img, step):
    # sun low over the sea, slightly right of centre
    sx, sy = SW * 0.56, HORIZON - SH * 0.045
    img = screen_glow(img, sx, sy, SH * 0.42, (255, 150, 70), 0.55)
    img = screen_glow(img, sx, sy, SH * 0.16, (255, 205, 130), 0.8)
    img = screen_glow(img, sx, sy, SH * 0.055, (255, 240, 210), 0.95)
    # valley haze bands
    yy = np.arange(SH)[:, None] / SH
    for centre, width, strength in ((0.60, 0.05, 0.22), (0.55, 0.09, 0.10), (0.66, 0.06, 0.14)):
        band = np.exp(-((yy - centre) ** 2) / (2 * width ** 2)) * strength
        warm = np.array((255, 178, 118), dtype=np.float32)
        img = composite(img, warm[None, None, :] * np.ones((SH, SW, 1), np.float32),
                        np.repeat(band, SW, axis=1))
    # village lights along the shore
    rng = rng_for(600)
    for _ in range(130):
        side = rng.choice([-1, 1])
        x = SW * (rng.uniform(0.02, 0.30) if side < 0 else rng.uniform(0.70, 0.98))
        y = HORIZON + rng.uniform(-4, 26) * SS / 2
        img = screen_glow(img, x, y, rng.uniform(3, 7) * SS / 2, (255, 190, 110), 0.8)
    return img


def grade_and_blur(img):
    """Step 6: horizontal motion streaks + warm grade + vignette."""
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    blurred = pil.filter(ImageFilter.GaussianBlur(radius=1.1 * SS))
    arr = np.asarray(pil, dtype=np.float32)
    blur = np.asarray(blurred, dtype=np.float32)
    # directional streaks: blend horizontally shifted copies
    streak = arr.copy()
    for shift, weight in ((14, 0.10), (30, 0.06), (52, 0.035)):
        streak += weight * np.roll(blur, shift * SS // 2, axis=1)
        streak += weight * np.roll(blur, -shift * SS // 2, axis=1)
    img = streak / (1 + 2 * (0.10 + 0.06 + 0.035))
    img = arr * 0.45 + img * 0.55
    # warm grade: lift shadows toward amber, boost saturation
    img = img * np.array((1.07, 1.0, 0.92), dtype=np.float32) + np.array((10, 4, 0), np.float32)
    grey = img.mean(axis=2, keepdims=True)
    img = grey + (img - grey) * 1.22
    # vignette
    yy, xx = np.mgrid[0:SH, 0:SW]
    d = np.sqrt(((xx - SW / 2) / (SW * 0.72)) ** 2 + ((yy - SH / 2) / (SH * 0.72)) ** 2)
    img *= np.clip(1.12 - 0.42 * d ** 2, 0.55, 1.0)[..., None]
    return img


def paint_hud(img, step):
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(pil, "RGBA")
    big = ImageFont.truetype(FONT_BOLD, 30 * SS)
    small = ImageFont.truetype(FONT_BOLD, 21 * SS)
    label_font = ImageFont.truetype(FONT_BOLD, 24 * SS)
    # step label, top-left, on a translucent chip
    label = STEP_LABELS[step]
    tw = draw.textlength(label, font=label_font)
    draw.rounded_rectangle([18 * SS, 16 * SS, 18 * SS + tw + 28 * SS, 16 * SS + 44 * SS],
                           radius=8 * SS, fill=(10, 14, 24, 150))
    draw.text((32 * SS, 25 * SS), label, font=label_font, fill=(255, 255, 255, 255))
    # HUD bottom-left: GRAPHICS + bars, speed / altitude
    x, y = 34 * SS, SH - 118 * SS
    draw.text((x, y), "GRAPHICS", font=small, fill=(255, 255, 255, 235))
    bar_w, bar_h, gap = 34 * SS, 13 * SS, 7 * SS
    for i in range(6):
        bx = x + i * (bar_w + gap)
        by = y + 34 * SS
        if i < step:
            draw.rounded_rectangle([bx, by, bx + bar_w, by + bar_h],
                                   radius=3 * SS, fill=(255, 140, 30, 255))
        else:
            draw.rounded_rectangle([bx, by, bx + bar_w, by + bar_h],
                                   radius=3 * SS, fill=(255, 255, 255, 55))
    draw.text((x, y + 60 * SS), "436 KTS    46 FT", font=big, fill=(255, 255, 255, 255))
    return np.asarray(pil, dtype=np.float32)


def render(step):
    img = sky(step)
    if step >= 4:
        img = paint_haze_and_sun(img, step)
    img = paint_mountains(img, step)
    img = paint_sea(img, step)
    if step >= 4:  # second haze pass so ridges sit in the valley mist
        yy = np.arange(SH)[:, None] / SH
        band = np.exp(-((yy - 0.615) ** 2) / (2 * 0.035 ** 2)) * 0.18
        warm = np.array((255, 182, 120), dtype=np.float32)
        img = composite(img, warm[None, None, :] * np.ones((SH, SW, 1), np.float32),
                        np.repeat(band, SW, axis=1))
    if step >= 5:
        img = paint_clouds(img, step)
    # wingmen first, hero jet last
    img = paint_jet(img, step, SW * 0.205, SH * 0.565, 118 * SS / 2, bank=-0.06)
    img = paint_jet(img, step, SW * 0.815, SH * 0.545, 128 * SS / 2, bank=0.05)
    img = paint_jet(img, step, SW * 0.50, SH * 0.655, 300 * SS / 2, bank=0.0)
    if step >= 6:
        img = grade_and_blur(img)
    # subtle grain once materials exist
    if step >= 2:
        rng = rng_for(700 + step)
        img += rng.normal(0, 2.2, img.shape).astype(np.float32)
    img = paint_hud(img, step)
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    return pil.resize((W, H), Image.LANCZOS)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for step, name in enumerate(STEP_FILES):
        path = OUT_DIR / name
        render(step).save(path, "JPEG", quality=82)
        print(f"{name}: {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
