#!/usr/bin/env python3
"""Make the Astral Age pilot video (30 s, vertical 720x1280, 12 fps).

Original procedural visuals + synthesized audio; nothing borrowed.
6 shots x 5 s: the hooded traveller crosses a nebula sky, passes chrome
geometry and a glowing sigil, reaches the lantern, and rests beside it.
Frames are rendered with numpy + PIL (fixed seed: deterministic).
Audio is a synthesized synth-pad + bell motif WAV, muxed with ffmpeg.
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 720, 1280
FPS = 12
DUR = 30
NFRAMES = DUR * FPS
OUT = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(OUT, "frames")

rng = np.random.default_rng(7)
# fixed stars: (x, y, base brightness, twinkle phase)
STARS = [(float(rng.uniform(0, W)), float(rng.uniform(0, H)),
          float(rng.uniform(0.3, 1.0)), float(rng.uniform(0, 6.28)))
         for _ in range(220)]
# nebula blobs: (cx, cy, radius, color, drift)
BLOBS = [
    (0.25, 0.20, 420, (112, 48, 160), 0.010),
    (0.80, 0.30, 380, (32, 120, 140), -0.008),
    (0.55, 0.65, 460, (150, 60, 110), 0.006),
    (0.15, 0.85, 360, (40, 80, 150), -0.006),
    (0.85, 0.80, 340, (120, 40, 130), 0.009),
]
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def sky(t):
    """Nebula sky: vertical gradient + drifting blobs + stars."""
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    top = np.array([16, 8, 42], dtype=np.float32)
    mid = np.array([48, 20, 86], dtype=np.float32)
    bot = np.array([10, 40, 58], dtype=np.float32)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :, 0] = top[0] * (1 - g) + mid[0] * np.sin(g * math.pi) + bot[0] * g * g
    base[:, :, 1] = top[1] * (1 - g) + mid[1] * np.sin(g * math.pi) + bot[1] * g * g
    base[:, :, 2] = top[2] * (1 - g) + mid[2] * np.sin(g * math.pi) + bot[2] * g * g
    for (fx, fy, r, col, drift) in BLOBS:
        cx = fx * W + math.sin(t * drift * 6.28) * 30
        cy = fy * H + math.cos(t * drift * 5.0) * 20
        d2 = ((XX - cx) ** 2 + (YY - cy) ** 2) / (r * r)
        glow = np.exp(-d2 * 2.2) * 0.55
        for c in range(3):
            base[:, :, c] += glow * col[c]
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img, "RGBA")
    for (sx, sy, b, ph) in STARS:
        tw = b * (0.65 + 0.35 * math.sin(t * 1.7 + ph))
        r = 1.6 if tw > 0.75 else 1.0
        d.ellipse([sx - r, sy - r, sx + r, sy + r],
                  fill=(255, 250, 230, int(255 * tw)))
    return img


def glow_layer(draw_fn, blur=14):
    """Draw shapes on a transparent layer, blur, return for screen blend."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer, "RGBA"))
    return layer.filter(ImageFilter.GaussianBlur(blur))


def screen(img, layer):
    base = img.convert("RGBA")
    out = Image.alpha_composite(base, layer)
    return out.convert("RGB")


def draw_both(img, fn, blur=14):
    """Glow (blurred layer, screen blend) + the same shapes drawn crisp."""
    layer = glow_layer(fn, blur=blur)
    img = screen(img, layer)
    fn(ImageDraw.Draw(img, "RGBA"))
    return img


def draw_pyramid(d, cx, cy, s, rot, col=(190, 220, 255), alpha=235):
    """Wireframe pyramid (3D-ish, rotating) as glowing lines."""
    pts = []
    for k in range(4):
        a = rot + k * math.pi / 2
        pts.append((cx + s * math.cos(a) * 0.9, cy + s * math.sin(a) * 0.38))
    apex = (cx, cy - s * 1.15)
    for p in pts:
        d.line([apex, p], fill=col + (alpha,), width=3)
    d.polygon(pts, outline=col + (alpha,), width=3)
    d.ellipse([apex[0] - 4, apex[1] - 4, apex[0] + 4, apex[1] + 4],
              fill=(255, 255, 255, alpha))


def draw_sigil(d, cx, cy, r, rot, col=(255, 210, 120), alpha=230):
    for rr, wdt in ((r, 3), (r * 0.72, 2), (r * 0.45, 2)):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  outline=col + (alpha,), width=wdt)
    for k in range(12):
        a = rot + k * math.pi / 6
        x1 = cx + (r * 0.72) * math.cos(a)
        y1 = cy + (r * 0.72) * math.sin(a)
        x2 = cx + r * math.cos(a)
        y2 = cy + r * math.sin(a)
        d.line([x1, y1, x2, y2], fill=col + (alpha,), width=2)
    tri = []
    for k in range(3):
        a = rot + k * 2 * math.pi / 3 - math.pi / 2
        tri.append((cx + r * 0.45 * math.cos(a), cy + r * 0.45 * math.sin(a)))
    d.polygon(tri, outline=col + (alpha,), width=3)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 240, 200, alpha))


def draw_traveller(d, cx, base_y, s, rim=(150, 220, 255)):
    """Hooded traveller silhouette: cloak + hood, rim light on one side."""
    hood_c = (cx, base_y - s * 1.52)
    hood_r = s * 0.30
    cloak = [(cx - s * 0.34, base_y), (cx - s * 0.20, base_y - s * 1.30),
             (cx - s * 0.10, base_y - s * 1.42), (cx + s * 0.10, base_y - s * 1.42),
             (cx + s * 0.20, base_y - s * 1.30), (cx + s * 0.34, base_y)]
    d.polygon(cloak, fill=(8, 8, 20, 255))
    d.ellipse([hood_c[0] - hood_r, hood_c[1] - hood_r,
               hood_c[0] + hood_r, hood_c[1] + hood_r], fill=(8, 8, 20, 255))
    # face shadow + rim light
    d.ellipse([hood_c[0] - hood_r * 0.55, hood_c[1] - hood_r * 0.45,
               hood_c[0] + hood_r * 0.55, hood_c[1] + hood_r * 0.45],
              fill=(2, 2, 8, 255))
    d.arc([hood_c[0] - hood_r, hood_c[1] - hood_r,
           hood_c[0] + hood_r, hood_c[1] + hood_r],
          start=-70, end=60, fill=rim + (255,), width=3)
    d.line([cx + s * 0.20, base_y - s * 1.28, cx + s * 0.30, base_y],
           fill=rim + (200,), width=2)
    # faint warm face glow inside the hood + a staff with a small orb
    d.ellipse([hood_c[0] - hood_r * 0.30, hood_c[1] - hood_r * 0.15,
               hood_c[0] + hood_r * 0.30, hood_c[1] + hood_r * 0.25],
              fill=(255, 200, 120, 60))
    sx = cx + s * 0.42
    d.line([sx, base_y - s * 1.55, sx, base_y], fill=(120, 140, 170, 255),
           width=3)
    d.ellipse([sx - s * 0.07, base_y - s * 1.66, sx + s * 0.07,
               base_y - s * 1.52], fill=(255, 220, 140, 255))


def draw_lantern(d, cx, cy, r, t, col=(255, 214, 130)):
    pulse = 1.0 + 0.08 * math.sin(t * 2.2)
    rr = r * pulse
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (255,))
    d.ellipse([cx - rr * 0.55, cy - rr * 0.55, cx + rr * 0.55, cy + rr * 0.55],
              fill=(255, 245, 220, 255))
    for k in range(8):
        a = k * math.pi / 4 + t * 0.15
        x1 = cx + rr * 1.15 * math.cos(a)
        y1 = cy + rr * 1.15 * math.sin(a)
        x2 = cx + rr * 1.7 * math.cos(a)
        y2 = cy + rr * 1.7 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=col + (170,), width=3)


def ground(d, y0, col=(6, 10, 26)):
    d.rectangle([0, y0, W, H], fill=col + (255,))
    # wet-cobble reflections: faint horizontal streaks
    for k in range(14):
        y = y0 + 30 + k * 28
        x = (k * 173) % W
        d.line([x, y, x + 90 + (k % 3) * 40, y],
               fill=(90, 140, 190, 36), width=2)


def vignette(img):
    ov = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(ov)
    dv.ellipse([-W * 0.25, -H * 0.25, W * 1.25, H * 1.25], fill=255)
    ov = ov.filter(ImageFilter.GaussianBlur(120))
    black = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(img, black, ov)


def render_frame(i):
    t = i / FPS
    shot = min(5, int(t // 5))
    p = (t % 5) / 5  # progress inside the shot
    img = sky(t)
    d = ImageDraw.Draw(img, "RGBA")
    ground(d, 1130)
    if shot == 0:  # wide: pyramid far, traveller small, walking in
        img = draw_both(img, lambda g: draw_pyramid(g, 360, 430, 150 + p * 20,
                                                    t * 0.25))
        d = ImageDraw.Draw(img, "RGBA")
        draw_traveller(d, 300 + p * 90, 1130, 150)
    elif shot == 1:  # sigil ring on the ground, traveller mid-shot
        img = draw_both(img, lambda g: draw_sigil(g, 360, 1000, 150 + p * 25,
                                                  t * 0.3))
        d = ImageDraw.Draw(img, "RGBA")
        draw_traveller(d, 360, 1070, 230)
        img = draw_both(img, lambda g: draw_pyramid(g, 540, 330, 90, t * 0.4),
                        blur=10)
        d = ImageDraw.Draw(img, "RGBA")
    elif shot == 2:  # chrome geometry close-up
        img = draw_both(img, lambda g: draw_pyramid(g, 360, 560, 260 + p * 30,
                                                    t * 0.5))
        d = ImageDraw.Draw(img, "RGBA")
        draw_traveller(d, 130, 1130, 130)
    elif shot == 3:  # sigil close-up, runes pulsing
        img = draw_both(img, lambda g: draw_sigil(g, 360, 620, 300 + p * 40,
                                                  t * 0.45), blur=16)
        d = ImageDraw.Draw(img, "RGBA")
        draw_traveller(d, 360, 1130, 170)
    elif shot == 4:  # lantern reveal
        img = draw_both(img, lambda g: draw_lantern(g, 360, 480, 70 + p * 55, t),
                        blur=18)
        d = ImageDraw.Draw(img, "RGBA")
        draw_traveller(d, 300 - p * 40, 1130, 210)
    else:  # traveller rests beside the lantern, wide vista
        img = draw_both(img, lambda g: draw_lantern(g, 480, 520, 120, t),
                        blur=18)
        img = draw_both(img, lambda g: draw_pyramid(g, 180, 380, 110, t * 0.2),
                        blur=10)
        d = ImageDraw.Draw(img, "RGBA")
        draw_traveller(d, 330, 1130, 200)
    img = vignette(img)
    return img


def make_audio(path):
    """Synth pad (Am-F-C-G) + bell motif + soft wind, 30 s stereo WAV."""
    sr = 44100
    n = DUR * sr
    tt = np.arange(n) / sr
    chords = [(110.0, 130.81, 164.81), (87.31, 110.0, 130.81),
              (130.81, 164.81, 196.0), (98.0, 123.47, 146.83)]
    y = np.zeros(n)
    seg = n // 4
    for ci, chord in enumerate(chords):
        s0, s1 = ci * seg, min(n, (ci + 1) * seg)
        env = np.minimum(1.0, np.arange(s1 - s0) / (sr * 1.5))
        env *= np.exp(-np.maximum(0, np.arange(s1 - s0) - (s1 - s0 - sr * 2)) / (sr * 1.0))
        env = np.clip(env, 0, 1)
        for f in chord:
            y[s0:s1] += 0.10 * env * np.sin(2 * np.pi * f * tt[s0:s1])
            y[s0:s1] += 0.05 * env * np.sin(2 * np.pi * f * 2 * tt[s0:s1])
    # bell motif at each shot boundary: E5, C5, G4, B4, E5, C5
    bells = [(0.0, 659.25), (5.0, 523.25), (10.0, 392.0),
             (15.0, 493.88), (20.0, 659.25), (25.0, 523.25)]
    for (bt, f) in bells:
        i0 = int(bt * sr)
        ln = int(2.5 * sr)
        e = np.exp(-np.arange(ln) / (sr * 0.7))
        y[i0:i0 + ln] += 0.16 * e * np.sin(2 * np.pi * f * tt[i0:i0 + ln])
        y[i0:i0 + ln] += 0.05 * e * np.sin(2 * np.pi * f * 2.76 * tt[i0:i0 + ln])
    # soft wind: lowpassed noise
    noise = rng.standard_normal(n)
    k = np.ones(64) / 64
    wind = np.convolve(noise, k, mode="same") * 0.02
    y += wind
    y = np.clip(y * 0.9, -1, 1)
    stereo = np.stack([y, y], axis=1)
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((stereo * 32767).astype(np.int16).tobytes())


def main():
    os.makedirs(FRAMES, exist_ok=True)
    for i in range(NFRAMES):
        img = render_frame(i)
        img.save(os.path.join(FRAMES, f"f{i:04d}.png"))
        if i % 60 == 0:
            print(f"frame {i}/{NFRAMES}", flush=True)
    make_audio(os.path.join(OUT, "audio.wav"))
    subprocess.run([
        "ffmpeg", "-v", "error", "-y",
        "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%04d.png"),
        "-i", os.path.join(OUT, "audio.wav"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        os.path.join(OUT, "video.mp4"),
    ], check=True)
    print("video.mp4 done", flush=True)


if __name__ == "__main__":
    main()
