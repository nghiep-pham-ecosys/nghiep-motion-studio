"""Compare two renders of one video frame by frame with SSIM. Written for this video; Python 3.12, stdlib only.

lab-to-prod pull request 92 rendered a published Short again after a dependency patch and compared it with the
original: SSIM mean 0.99997 over 1,320 frames, lowest 0.9998. The frames here are made up: 1,320 small grey frames
(48 x 32 pixels, 44 seconds at 30 frames per second) with a moving caption bar, drawn by this script.
SSIM here is the simple form: 8 x 8 blocks without overlap, then the mean over the blocks. Real tools slide a window.

Run:  python3 frame_check.py
"""
from statistics import fmean

W, H, FRAMES, BLOCK = 48, 32, 1320, 8
C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2


def frame(i, edge=0, drop=0):
    """Frame i: a soft background and a bright caption bar that slides; edge changes the pixels at its border."""
    x0 = 4 + i % 24
    y0 = 20 + drop
    img = []
    for y in range(H):
        row = []
        for x in range(W):
            v = 40 + 3 * y + (x * 7 + y * 3) % 11  # background with some texture
            if x0 <= x < x0 + 16 and y0 <= y < y0 + 6:
                v = 230 - (x - x0) * 2
                if edge and (x in (x0, x0 + 15) or y in (y0, y0 + 5)) and (x + y + i) % 3 == 0:
                    v -= edge  # a different rounding at the border of the bar
            row.append(v)
        img.append(row)
    return img


def ssim_block(a, b):
    n = len(a)
    ma, mb = fmean(a), fmean(b)
    va = sum((p - ma) ** 2 for p in a) / (n - 1)
    vb = sum((q - mb) ** 2 for q in b) / (n - 1)
    cov = sum((p - ma) * (q - mb) for p, q in zip(a, b)) / (n - 1)
    return ((2 * ma * mb + C1) * (2 * cov + C2)) / ((ma * ma + mb * mb + C1) * (va + vb + C2))


def ssim(f, g):
    scores = []
    for by in range(0, H, BLOCK):
        for bx in range(0, W, BLOCK):
            a = [f[y][x] for y in range(by, by + BLOCK) for x in range(bx, bx + BLOCK)]
            b = [g[y][x] for y in range(by, by + BLOCK) for x in range(bx, bx + BLOCK)]
            scores.append(ssim_block(a, b))
    return fmean(scores)


def check(label, render):
    scores = [ssim(frame(i), render(i)) for i in range(FRAMES)]
    worst = min(range(FRAMES), key=scores.__getitem__)
    below = sum(s < 0.999 for s in scores)
    print(f"{label}\n  mean {fmean(scores):.5f}, lowest {scores[worst]:.4f} at frame {worst}"
          f" ({worst / 30:.1f} s), frames below 0.999: {below}")


check("the same pixels", frame)
check("a render that rounds the edges of the bar differently", lambda i: frame(i, edge=6))
check("the same, and the bar 2 px lower for one second", lambda i: frame(i, edge=6, drop=2 if 600 <= i < 630 else 0))
