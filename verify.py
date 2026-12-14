#!/usr/bin/env python3
"""Validate the actual encoded file, layer independence, aspect integrity, and animation geometry."""
import json, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
from render import Scene, CFG, BASE, D, W, H, FPS

if shutil.which('ffprobe') is None or shutil.which('ffmpeg') is None:
    raise RuntimeError('ffprobe and ffmpeg must be installed on PATH')

video = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / 'Chiec-den-tren-doi-che.mp4'
probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(video)]))
streams = probe['streams']
assert len(streams) == 1, streams
s = streams[0]
count = round(D['seconds'] * FPS)
cut_idx = round(D['cut_seconds'] * FPS) - 1
assert (s['codec_name'], s['width'], s['height'], s['pix_fmt'], s['avg_frame_rate'], int(s['nb_frames'])) == ('h264', W, H, 'yuv420p', f'{FPS}/1', count)
assert abs(float(probe['format']['duration']) - D['seconds']) < .01
report = {'media': {'duration_sec': D['seconds'], 'width': W, 'height': H, 'fps': FPS, 'frames': count, 'codec': 'H.264', 'audio': False}, 'layers': {}}

for shot in ('wide', 'close'):
    for n in CFG[shot]['layers']:
        with Image.open(BASE / 'layers' / n) as im:
            im.verify()
        with Image.open(BASE / 'layers' / n) as im:
            alpha = im.getchannel('A').getextrema() if im.mode == 'RGBA' else None
            report['layers'][n] = {'pixels': list(im.size), 'alpha_min_max': alpha}
            if n.endswith('.png'):
                assert alpha[0] == 0 and alpha[1] > 0
            if n.startswith('W03'):
                pw, ph = CFG['wide']['plant_xywh'][2], CFG['wide']['plant_xywh'][3]
                assert abs((pw / ph) / (im.width / im.height) - 1) < .02, f'W03 aspect distortion too high: {(pw/ph)/(im.width/im.height)}'
            if n.startswith('C02'):
                a = im.getchannel('A')
                ring_pt = (round(0.495 * im.width), round(0.124 * im.height))
                glass_pt = (round(0.495 * im.width), round(0.454 * im.height))
                left_hole = (round(0.191 * im.width), round(0.462 * im.height))
                right_hole = (round(0.809 * im.width), round(0.462 * im.height))
                assert a.getpixel(ring_pt) == 0 and a.getpixel(glass_pt) > 200
                assert a.getpixel(left_hole) == 0 and a.getpixel(right_hole) == 0
                report['layers'][n]['apertures_verified'] = True

raw = subprocess.check_output([
    'ffmpeg', '-v', 'error', '-xerror', '-i', str(video),
    '-map', '0:v:0', '-vf', 'scale=160:90,format=gray', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'
])
a = np.frombuffer(raw, np.uint8).reshape(-1, 90, 160).astype(np.int16)
assert len(a) == count
steps = np.abs(a[1:] - a[:-1]).mean(axis=(1, 2))
i = int(np.argmax(steps))
assert i == cut_idx
assert steps[i] > max(np.delete(steps, i)) * 5
assert np.min(steps) > 0.005
assert np.quantile(np.delete(steps, i), .95) < 3.0

seq = Scene()
f = seq.state(0)
g = seq.state(4.96)
assert abs(g['plant_dx'] - f['plant_dx']) > 45
assert abs(g['mist_dx'] - f['mist_dx']) > 45
assert g['plant_dx'] * g['mist_dx'] < 0
angles = [seq.state(5 + k / FPS)['angle'] for k in range(count - round(D['cut_seconds'] * FPS))]
assert min(angles) < -3.5 and max(angles) > 3.5
for t in range(round(D['cut_seconds'] * FPS), count, 3):
    s0 = seq.state(t / FPS)
    x, y = s0['anchor']
    assert seq.world(CFG['close']['peg_normalized'][0] * W, CFG['close']['peg_normalized'][1] * H, s0['camera']) == (x, y)


def diff(first, second):
    arr = np.asarray(first, dtype=np.int16) - np.asarray(second, dtype=np.int16)
    return float(np.mean(np.any(np.abs(arr) > 9, axis=2)))


fg = diff(seq.frame(1.8), seq.frame(1.8, hide=['W03-la-tien-canh.png']))
lan = diff(seq.frame(6.2), seq.frame(6.2, hide=['C02-den-long.png']))
assert .025 < fg < .36 and .035 < lan < .30

smoke_ts = [0, .25, 2.5, 4.958, 5, 5.8, 6.65, 8, 9.958]
for t in smoke_ts:
    fr = np.asarray(seq.frame(t))
    for edge in (fr[0], fr[-1], fr[:, 0], fr[:, -1]):
        assert np.mean(np.max(edge, axis=1) < 6) < .035

smoke_idx = sorted({min(count - 1, max(0, round(t * FPS))) for t in smoke_ts})
sel_expr = '+'.join(f'eq(n\\,{idx})' for idx in smoke_idx)
decoded_raw = subprocess.check_output([
    'ffmpeg', '-v', 'error', '-xerror', '-i', str(video),
    '-map', '0:v:0', '-vf', f'select={sel_expr}', '-fps_mode', 'passthrough',
    '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'
])
decoded_frames = np.frombuffer(decoded_raw, np.uint8).reshape(len(smoke_idx), H, W, 3)
for fr in decoded_frames:
    for edge in (fr[0], fr[-1], fr[:, 0], fr[:, -1]):
        assert np.mean(np.max(edge, axis=1) < 6) < .035

report['checks'] = {
    'full_decode_frame_count': len(a),
    'cut_after_frame_zero_based': i,
    'first_close_sec': (i + 1) / FPS,
    'hard_cut_gray_delta': round(float(steps[i]), 2),
    'p95_in_shot_gray_delta': round(float(np.quantile(np.delete(steps, i), .95)), 2),
    'non_duplicate_adjacent_frames': int(np.sum(steps > .005)),
    'lantern_swing_degrees': [round(min(angles), 2), round(max(angles), 2)],
    'pretimed_layer_drift_px': {'foreground': round(g['plant_dx'], 1), 'mist': round(g['mist_dx'], 1)},
    'hide_foreground_changes_percent': round(fg * 100, 2),
    'hide_lantern_changes_percent': round(lan * 100, 2),
    'edge_smoke_test_timestamps': smoke_ts,
    'decoded_edge_smoke_test_passed': True,
    'aspect_distortion_checked': True
}
print(json.dumps(report, indent=2, ensure_ascii=False))
