#!/usr/bin/env python3
"""Render the editable 2.5D storybook example via Pillow, NumPy, and FFmpeg."""
import argparse, json, math, shutil, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent
CFG = json.loads((BASE / 'layout.json').read_text(encoding='utf-8'))
D = CFG['delivery']
W, H, FPS = D['w'], D['h'], D['fps']
L = Image.Resampling.LANCZOS
B = Image.Resampling.BICUBIC
PI = math.pi


def ease(x):
    return x * x * (3 - 2 * x)


def mix(a, b, t):
    return a + (b - a) * t


class Scene:
    def __init__(self, root=BASE):
        self.root = Path(root)
        self.cfg = json.loads((self.root / 'layout.json').read_text(encoding='utf-8'))
        self.d = self.cfg['delivery']
        self.w, self.h, self.fps = self.d['w'], self.d['h'], self.d['fps']
        self.assets = {}
        self.bg_rgb = {}
        self.premul = {}
        for k in ('wide', 'close'):
            for i, n in enumerate(self.cfg[k]['layers']):
                with Image.open(self.root / 'layers' / n) as img:
                    rgba = img.convert('RGBA')
                    self.assets[n] = rgba
                    lo, hi = rgba.getchannel('A').getextrema()
                    if i == 0 and (lo, hi) != (255, 255):
                        raise ValueError(f'Background plate must be opaque: {n}')
                    if i > 0 and not (lo == 0 and hi > 0):
                        raise ValueError(f'Overlay needs visible pixels and transparent space: {n}')
                    if i == 0:
                        self.bg_rgb[n] = rgba.convert('RGB')
                    else:
                        self.premul[n] = rgba.convert('RGBa')

    @staticmethod
    def _composite(canvas, out_pre, x0, y0, opacity=1.0):
        patch = np.asarray(out_pre, dtype=np.float32)
        ph, pw = patch.shape[:2]
        alpha = (patch[..., 3:4] / 255.0) * opacity
        src = patch[..., :3] * opacity
        region = canvas[y0:y0 + ph, x0:x0 + pw]
        canvas[y0:y0 + ph, x0:x0 + pw] = np.clip(region * (1.0 - alpha) + src, 0.0, 255.0)

    def world(self, x, y, transform):
        scale, tx, ty = transform
        return (x - self.w / 2) * scale + self.w / 2 + tx, (y - self.h / 2) * scale + self.h / 2 + ty

    def bg(self, name, camera):
        im = self.bg_rgb[name]
        z, tx, ty = camera
        x, y = self.world(0, 0, camera)
        a, b = im.width / (self.w * z), im.height / (self.h * z)
        rgb = im.transform((self.w, self.h), Image.Transform.AFFINE, (a, 0, -a * x, 0, b, -b * y), B)
        return np.asarray(rgb, dtype=np.float32)

    def stage(self, canvas, name, xywh, opacity=1.0):
        x, y, w, h = xywh
        if opacity <= 1e-4 or w <= 0 or h <= 0:
            return
        opacity = min(float(opacity), 1.0)
        x0 = max(0, math.floor(x) - 2)
        y0 = max(0, math.floor(y) - 2)
        x1 = min(self.w, math.ceil(x + w) + 2)
        y1 = min(self.h, math.ceil(y + h) + 2)
        if x0 >= x1 or y0 >= y1:
            return
        raw_pre = self.premul[name]
        rw, rh = raw_pre.size
        sx, sy = rw / w, rh / h
        inv = (sx, 0.0, sx * (x0 - x), 0.0, sy, sy * (y0 - y))
        out_pre = raw_pre.transform((x1 - x0, y1 - y0), Image.Transform.AFFINE, inv, B)
        self._composite(canvas, out_pre, x0, y0, opacity)

    def posed_lantern(self, canvas, name, anchor, height, scale, angle, pivot):
        raw_pre = self.premul[name]
        rw, rh = raw_pre.size
        hf = height * scale
        if hf <= 0:
            return
        k = hf / rh
        inv_k = 1.0 / k
        px, py = pivot[0] * rw, pivot[1] * rh
        ax, ay = anchor
        ck, sk = math.cos(angle) * k, math.sin(angle) * k
        corners = [(ax + ck * (u - px) - sk * (v - py), ay + sk * (u - px) + ck * (v - py))
                   for u in (0, rw) for v in (0, rh)]
        x0 = max(0, math.floor(min(t[0] for t in corners)) - 2)
        y0 = max(0, math.floor(min(t[1] for t in corners)) - 2)
        x1 = min(self.w, math.ceil(max(t[0] for t in corners)) + 2)
        y1 = min(self.h, math.ceil(max(t[1] for t in corners)) + 2)
        if x0 >= x1 or y0 >= y1:
            return
        ca, sa = math.cos(angle) * inv_k, math.sin(angle) * inv_k
        inv = (ca, sa, px + ca * (x0 - ax) + sa * (y0 - ay),
               -sa, ca, py - sa * (x0 - ax) + ca * (y0 - ay))
        out_pre = raw_pre.transform((x1 - x0, y1 - y0), Image.Transform.AFFINE, inv, B)
        self._composite(canvas, out_pre, x0, y0, 1.0)

    def state(self, t):
        cut = self.d['cut_seconds']
        key = 'wide' if t < cut else 'close'
        spec = self.cfg[key]
        v = t / cut if key == 'wide' else (t - cut) / (self.d['seconds'] - cut)
        v = max(0.0, min(1.0, v))
        u = ease(v)
        cam = [mix(a, b, u) for a, b in zip(spec['camera_from'], spec['camera_to'])]
        if key == 'wide':
            return dict(shot=key, camera=cam, u=u, mist_dx=spec['mist_dx'] * v, plant_dx=spec['plant_dx'] * u)
        t1 = t - cut
        anchor = self.world(spec['peg_normalized'][0] * self.w, spec['peg_normalized'][1] * self.h, cam)
        wave = math.sin(2 * PI * t1 / spec['swing_period'] - .57) * (1 - .31 * v)
        return dict(shot=key, camera=cam, u=u, anchor=anchor, angle=spec['swing_degrees'] * wave, t1=t1)

    def frame(self, t, hide=()):
        s = self.state(t)
        key = s['shot']
        cfg = self.cfg[key]
        n = cfg['layers']
        canvas = self.bg(n[0], s['camera'])
        if key == 'wide':
            z_ratio = s['camera'][0] / cfg['camera_from'][0]
            m_scale = z_ratio ** cfg.get('mist_zoom_power', 1.15)
            mx, my, mw, mh = cfg['mist_xywh']
            a = [
                (mx - self.w / 2) * m_scale + self.w / 2 + s['mist_dx'],
                (my - self.h / 2) * m_scale + self.h / 2 + 8 * s['u'],
                mw * m_scale,
                mh * m_scale,
            ]
            p_scale = z_ratio ** cfg.get('plant_zoom_power', 1.8)
            px0, py0, pw0, ph0 = cfg['plant_xywh']
            b = [
                (px0 - self.w / 2) * p_scale + self.w / 2 + s['plant_dx'],
                (py0 - self.h) * p_scale + self.h + 3 * math.sin(t * 1.5),
                pw0 * p_scale,
                ph0 * p_scale,
            ]
            if n[1] not in hide:
                self.stage(canvas, n[1], a, .76 + .18 * math.sin(.75 * t))
            if n[2] not in hide:
                self.stage(canvas, n[2], b)
        else:
            wind = list(cfg['wind_xywh'])
            w = s['t1']
            wind[0] += 26 * w + 5 * math.sin(w * 1.3)
            wind[1] -= 9 * w
            op = .74 * math.exp(-((w - 1.65) / .84) ** 2) + .48 * math.exp(-((w - 4.2) / .59) ** 2)
            if n[2] not in hide:
                self.stage(canvas, n[2], wind, min(op, 1.0))
            if n[1] not in hide:
                self.posed_lantern(
                    canvas, n[1], s['anchor'], cfg['lantern_height'],
                    s['camera'][0], math.radians(s['angle']), cfg['ring_pivot_normalized']
                )
        return Image.fromarray(np.clip(np.rint(canvas), 0, 255).astype(np.uint8), mode='RGB')


def render(scene, output):
    if shutil.which('ffmpeg') is None:
        raise RuntimeError('FFmpeg is required on PATH to encode video')
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    count = round(scene.d['seconds'] * scene.fps)
    cmd = [
        'ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{scene.w}x{scene.h}', '-r', str(scene.fps), '-i', '-', '-an',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '21',
        '-maxrate', '3M', '-bufsize', '6M', '-pix_fmt', 'yuv420p',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
        '-movflags', '+faststart', str(output)
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(count):
            p.stdin.write(scene.frame(i / scene.fps).tobytes())
    finally:
        p.stdin.close()
    if p.wait():
        raise RuntimeError('FFmpeg did not encode successfully')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=None)
    parser.add_argument('--frame', type=float, help='Render only this timestamp to an image (e.g. PNG).')
    a = parser.parse_args()
    scene = Scene()
    if a.frame is None:
        render(scene, a.out or Path('Chiec-den-tren-doi-che.mp4'))
    else:
        out = a.out or Path('frame.png')
        if out.suffix.lower() == '.mp4':
            raise ValueError('Pass an image extension such as .png when using --frame')
        out.parent.mkdir(parents=True, exist_ok=True)
        scene.frame(a.frame).save(out)
