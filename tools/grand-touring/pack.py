"""Combine the path-traced passes into touring_mph.wad and touring_kmh.wad.

    pip install etcpak texture2ddecoder opencv-python-headless numpy
    python tools/grand-touring/pack.py RENDER_DIR

RENDER_DIR holds A_mph.png and B_mph.png (whole picture) and the km/h dials
A_kmL, A_kmR, B_kmL, B_kmR (.png, crops at LEFT and RIGHT). Color is the
housing in daylight, alpha the light of the printed scales. The cluster reads
the result as etc2rgba, one byte a pixel. The files are stored deflated.
The km/h file holds the difference from the mph picture.
Run tools/build_catalog.py afterwards, which writes their sizes and hashes.
"""
from pathlib import Path
import sys
import zlib
import cv2
import etcpak
import numpy as np
import texture2ddecoder

PACK = Path(__file__).resolve().parents[2] / 'packs' / 'grand-touring-3d'
W, H = 2048, 768
LEFT, RIGHT, SIDE = (197, 129), (1291, 129), 560


def load(file):
    im = cv2.imread(str(file), cv2.IMREAD_UNCHANGED)
    return im[..., 2::-1].astype(np.float32) / 65535


def psnr(a, b):
    return 10 * np.log10(255 ** 2 / np.mean((a.astype(np.float32) - b) ** 2))


def feather():
    """Round mask, so the km/h dial blends in on the bezel outside its scale."""
    y, x = np.mgrid[0:SIDE, 0:SIDE] - (SIDE - 1) / 2
    return np.clip((262 - np.hypot(x, y)) / 6, 0, 1)[..., None]


def main():
    src = Path(sys.argv[1])
    passes = {p: load(src / (p + '_mph.png')) for p in 'AB'}
    for unit in ('mph', 'kmh'):
        a, b = passes['A'].copy(), passes['B'].copy()
        if unit == 'kmh':
            for side, (x, y) in (('L', LEFT), ('R', RIGHT)):
                for name, whole in (('A', a), ('B', b)):
                    box = whole[y:y + SIDE, x:x + SIDE]
                    box += (load(src / f'{name}_km{side}.png') - box) * feather()
        # A light unsharp mask restores the edge the pixel filter softens.
        a = np.clip(a * 1.3 - cv2.GaussianBlur(a, (0, 0), 1) * .3, 0, 1)
        light = b.max(axis=2)
        light = np.clip(light * 1.25 - cv2.GaussianBlur(light, (0, 0), .9) * .25, 0, 1)
        # Path-tracing noise far from any print would glow at night.
        light[light < 5 / 255] = 0
        rgba = (np.dstack([a, light]) * 255).round().astype(np.uint8)
        data = etcpak.compress_etc2_rgba(rgba.tobytes(), W, H)
        back = np.frombuffer(texture2ddecoder.decode_etc2a8(data, W, H), np.uint8).reshape(H, W, 4)[..., [2, 1, 0, 3]]
        dials = np.s_[150:650, 220:1830]
        print(unit, len(data), 'bytes, dials %.1f dB, print %.1f dB' % (psnr(back[dials][..., :3], rgba[dials][..., :3]), psnr(back[..., 3], rgba[..., 3])))
        assert len(data) == W * H
        # Only the figures differ, so km/h is stored as the difference from mph.
        stored = data if unit == 'mph' else bytes(p ^ q for p, q in zip(data, mph))
        mph = data if unit == 'mph' else mph
        (PACK / f'touring_{unit}.wad').write_bytes(zlib.compress(stored, 9))


if __name__ == '__main__':
    main()
