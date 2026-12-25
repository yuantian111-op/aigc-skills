# -*- coding: utf-8 -*-
"""帧间稳定性度量：median / p90 帧差、高频时域能量、运动量。

用法：python frame_stability.py a.mp4 [b.mp4 ...]
"""
import sys
import numpy as np


def measure(path):
    import av
    from scipy.signal import convolve2d

    c = av.open(path)
    vs = c.streams.video[0]
    prev = None
    med, p90, mean, lap = [], [], [], []
    k = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float32)
    n = 0
    for fr in c.decode(vs):
        im = np.asarray(fr.to_image().convert('L'), dtype=np.float32)
        if prev is not None:
            d = np.abs(im - prev)
            med.append(float(np.median(d)))
            p90.append(float(np.percentile(d, 90)))
            mean.append(float(d.mean()))
            l0 = np.abs(convolve2d(prev, k, mode='valid'))
            l1 = np.abs(convolve2d(im, k, mode='valid'))
            lap.append(float(np.abs(l1 - l0).mean()))
        prev = im
        n += 1
    c.close()
    if not med:
        return {'frames': n, 'note': 'too short'}
    return {
        'frames': n,
        'median_px_diff': round(float(np.mean(med)), 3),
        'p90_px_diff': round(float(np.mean(p90)), 2),
        'mean_px_diff': round(float(np.mean(mean)), 2),
        'hf_temporal': round(float(np.mean(lap)), 2),
    }


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p.split(chr(92))[-1], measure(p))