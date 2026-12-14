import importlib.util
import json
import math
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import render  # noqa: E402

EVAL_PATH = ROOT / 'whimsical-storybook-style' / 'scripts' / 'evaluate.py'
spec = importlib.util.spec_from_file_location('evaluate', EVAL_PATH)
evaluate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluate)


class TestSkillAndEval(unittest.TestCase):
    def test_workspace_discovery_manifest_and_frontmatter(self):
        skills_cfg = json.loads((ROOT / '.agents' / 'skills.json').read_text(encoding='utf-8'))
        entries = skills_cfg['entries']
        self.assertTrue(entries)
        entry = entries[0]
        self.assertEqual(entry['include_only'], ['whimsical-storybook-style'])
        skill_dir = (ROOT / entry['path'] / 'whimsical-storybook-style').resolve()
        skill_md = skill_dir / 'SKILL.md'
        self.assertTrue(skill_md.is_file())
        text = skill_md.read_text(encoding='utf-8')
        m = re.match(r'^---\n(.*?)\n---\n', text, flags=re.DOTALL)
        self.assertIsNotNone(m, 'SKILL.md missing YAML frontmatter')
        fm = m.group(1)
        self.assertIn('name: whimsical-storybook-style', fm)
        self.assertIn('description:', fm)

    def test_relative_markdown_links_exist(self):
        skill_dir = ROOT / 'whimsical-storybook-style'
        md_files = [skill_dir / 'SKILL.md'] + list((skill_dir / 'references').glob('*.md'))
        for md in md_files:
            content = md.read_text(encoding='utf-8')
            for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)', content):
                if target.startswith(('http://', 'https://', '#')):
                    continue
                resolved = (md.parent / target).resolve()
                self.assertTrue(resolved.exists(), f'Broken relative link {target} in {md}')

    def test_evaluate_verify_prompts_and_score_reproducibility(self):
        out = subprocess.check_output([sys.executable, str(EVAL_PATH), 'verify'], text=True)
        manifest = json.loads(out)
        self.assertEqual(manifest, {'manifest': 'valid', 'jobs': 9})

        jobs = {j['id']: j for j in evaluate.plan()}
        self.assertEqual(len(jobs), 9)
        self.assertNotIn('European', jobs['H2-skill']['prompt'])
        self.assertEqual(jobs['H1-skill']['prompt'].count('European'), 1)
        self.assertIn('do not add European cottages', jobs['H1-skill']['prompt'])

        obs_path = ROOT / 'review' / 'general-still-observations.json'
        metrics_path = ROOT / 'review' / 'General-still-metrics.json'
        scored = subprocess.check_output([sys.executable, str(EVAL_PATH), 'score', str(obs_path)], text=True)
        self.assertEqual(scored.strip(), metrics_path.read_text(encoding='utf-8').strip())

    def test_evaluate_rejects_malformed_observations(self):
        jobs = {j['id']: j for j in evaluate.plan()}
        valid_row = {
            'id': 'TC1-control',
            'native_px': [1344, 756],
            'delivery_px': [1344, 756],
            'mode_pass': True,
            'latency_sec': 12.5,
            'scores': {k: 2 for k in evaluate.METRICS},
        }
        # Out-of-range score
        bad_score = {**valid_row, 'scores': {**valid_row['scores'], 'clean': 3}}
        with self.assertRaises(ValueError):
            evaluate.check(bad_score, jobs['TC1-control'])
        # Boolean latency must be rejected
        bad_lat = {**valid_row, 'latency_sec': True}
        with self.assertRaises(ValueError):
            evaluate.check(bad_lat, jobs['TC1-control'])
        # Zero dimension
        bad_dim = {**valid_row, 'native_px': [0, 756]}
        with self.assertRaises(ValueError):
            evaluate.check(bad_dim, jobs['TC1-control'])


class TestMotionRendererAndKit(unittest.TestCase):
    def test_aspect_ratio_fidelity_in_layout(self):
        cfg = render.CFG
        checks = [
            ('wide', 'plant_xywh', 'W03-la-tien-canh.png'),
            ('close', 'wind_xywh', 'C03-net-gio.png'),
        ]
        for shot, key, fname in checks:
            with Image.open(ROOT / 'layers' / fname) as im:
                nat_r = im.width / im.height
            _, _, sw, sh = cfg[shot][key]
            stg_r = sw / sh
            self.assertLess(abs(stg_r / nat_r - 1.0), 0.015, f'{fname} aspect distorted: {stg_r} vs {nat_r}')

    def _make_isolated_scene_dir(self, tmp: Path):
        (tmp / 'layers').mkdir(parents=True, exist_ok=True)
        w, h = 320, 240
        # Flat cream plates
        cream = Image.new('RGB', (400, 300), (246, 235, 215))
        cream.save(tmp / 'layers' / 'bg_wide.jpg', quality=98)
        cream.save(tmp / 'layers' / 'bg_close.jpg', quality=98)

        # Tiny dummy mist & wind
        ov = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
        ov.putpixel((32, 16), (255, 255, 255, 80))
        ov.save(tmp / 'layers' / 'mist.png')
        ov.save(tmp / 'layers' / 'wind.png')

        # Exact analytical antialiased orange disk on (0,0,0,0) for premul halo test
        yy, xx = np.mgrid[0:200, 0:200]
        dist = np.sqrt((xx - 100.0) ** 2 + (yy - 100.0) ** 2)
        alpha_d = np.clip(80.5 - dist, 0.0, 1.0) * 255.0
        d_arr = np.zeros((200, 200, 4), dtype=np.uint8)
        d_arr[alpha_d > 0, :3] = [240, 130, 20]
        d_arr[..., 3] = np.rint(alpha_d).astype(np.uint8)
        Image.fromarray(d_arr, mode='RGBA').save(tmp / 'layers' / 'disk.png')

        # Subpixel horizontal strip copied from W03 or synthetic bar
        bar = Image.new('RGBA', (240, 60), (0, 0, 0, 0))
        ImageDraw.Draw(bar).ellipse([20, 10, 220, 50], fill=(70, 110, 60, 255))
        bar.save(tmp / 'layers' / 'fg.png')

        layout = {
            'delivery': {'w': w, 'h': h, 'fps': 24, 'seconds': 4, 'cut_seconds': 2, 'codec': 'h264', 'audio': False},
            'wide': {
                'layers': ['bg_wide.jpg', 'mist.png', 'fg.png'],
                'camera_from': [1.0, 0.0, 0.0], 'camera_to': [1.0, 0.0, 0.0],
                'mist_xywh': [10, 10, 64, 32], 'mist_dx': 0.0,
                'plant_xywh': [40, 170, 240, 60], 'plant_dx': -12.0,
            },
            'close': {
                'layers': ['bg_close.jpg', 'disk.png', 'wind.png'],
                'camera_from': [1.0, 0.0, 0.0], 'camera_to': [1.0, 0.0, 0.0],
                'peg_normalized': [0.5, 0.5],
                'lantern_height': 140, 'ring_pivot_normalized': [0.5, 0.5],
                'swing_degrees': 7.0, 'swing_period': 2.0,
                'wind_xywh': [10, 10, 64, 32],
            },
        }
        (tmp / 'layout.json').write_text(json.dumps(layout), encoding='utf-8')
        return render.Scene(root=tmp)

    def test_premultiplied_affine_prevents_dark_halo_and_subpixel_continuity(self):
        with tempfile.TemporaryDirectory() as td:
            sc = self._make_isolated_scene_dir(Path(td))
            self.assertEqual((sc.w, sc.h), (320, 240))

            # 1. Premultiplied affine halo check: orange (240,130,20) over cream (246,235,215)
            canvas = sc.bg('bg_close.jpg', [1.0, 0.0, 0.0])
            sc.posed_lantern(canvas, 'disk.png', (160.0, 120.0), 140.0, 1.0, math.radians(7.0), [0.5, 0.5])
            # Every pixel's red channel must stay >= min(240, 246) - 1.5 (no black-bleed darkening)
            min_red = float(canvas[..., 0].min())
            self.assertGreaterEqual(min_red, 238.5, f'Dark edge fringe detected in premultiplied rotation: min R={min_red}')

            # 2. Subpixel continuity check: slow moving foreground produces 30/30 distinct consecutive frames
            frames = [np.asarray(sc.frame(i / 24.0, hide=['mist.png']), dtype=np.int16) for i in range(31)]
            diffs = [float(np.abs(b - a).max()) for a, b in zip(frames, frames[1:])]
            self.assertTrue(all(d > 0 for d in diffs), f'Found integer-stepping stall frames: {diffs}')

    def test_cli_frame_export_and_invalid_mp4_guard(self):
        with tempfile.TemporaryDirectory() as td:
            out_png = Path(td) / 'nested' / 'frame.png'
            subprocess.check_call([
                sys.executable, str(ROOT / 'render.py'),
                '--frame', '6.7', '--out', str(out_png)
            ])
            self.assertTrue(out_png.is_file())
            with Image.open(out_png) as im:
                self.assertEqual(im.size, (1280, 720))

            proc = subprocess.run(
                [sys.executable, str(ROOT / 'render.py'), '--frame', '6.7', '--out', str(Path(td) / 'bad.mp4')],
                capture_output=True, text=True
            )
            self.assertNotEqual(proc.returncode, 0)

    def test_end_to_end_render_and_verify(self):
        with tempfile.TemporaryDirectory() as td:
            mp4 = Path(td) / 'e2e_test.mp4'
            subprocess.check_call([sys.executable, str(ROOT / 'render.py'), '--out', str(mp4)])
            out = subprocess.check_output([sys.executable, str(ROOT / 'verify.py'), str(mp4)], text=True)
            report = json.loads(out)
            self.assertEqual(report['media']['frames'], 240)
            self.assertTrue(report['layers']['C02-den-long.png']['apertures_verified'])
            self.assertTrue(report['checks']['decoded_edge_smoke_test_passed'])
            self.assertTrue(report['checks']['aspect_distortion_checked'])
            self.assertEqual(report['checks']['non_duplicate_adjacent_frames'], 239)


if __name__ == '__main__':
    unittest.main()
