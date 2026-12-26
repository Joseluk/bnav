"""What `tools/cards.py` draws of bnav: a trail of blood that finds its way between the walls."""
import math

import ink
from solid import Scene, box, path

NAME = "bnav"
TITLE = "bnav: a trail of blood that finds its way between walls"
LINES = [["Navigation meshes."], ["Paths and crowds for games."], [["pure Blood"], ", no FFI."]]
LAST = ["after ", ["Recast"], " and ", ["Detour"], "."]

# Walls: where they stand on the floor, and their width, height and depth.
WALLS = [(-2.9, -1.2, 1.5, 1.5, 2.6), (0.35, 1.0, 1.7, 1.1, 2.2), (0.9, -2.5, 2.4, 1.9, 1.2), (3.5, -0.4, 1.2, 1.5, 2.2)]
TRAIL = [(-4.6, 2.6), (-3.2, 2.5), (-1.3, 2.0), (-1.15, 0.2), (-0.9, -0.95), (0.6, -1.05), (2.1, -0.7), (2.2, 1.0), (2.5, 2.2), (4.2, 1.9)]


def pin(x, y, r, pen):
    """A drop of blood upside down: where the trail goes."""
    s, c = 0.80, 0.60
    return (
        f'<path fill="{ink.RED}" stroke="{ink.BLACK}" stroke-width="{3.2 * pen:.1f}" stroke-linejoin="round" fill-rule="evenodd" d="M{x:.1f} {y:.1f}'
        f'L{x - r * s:.1f} {y - r * 1.67 + r * c:.1f}A{r:.1f} {r:.1f} 0 1 1 {x + r * s:.1f} {y - r * 1.67 + r * c:.1f}Z'
        f'M{x + 0.4 * r:.1f} {y - 1.67 * r:.1f}a{0.4 * r:.1f} {0.4 * r:.1f} 0 1 0 {-0.8 * r:.1f} 0a{0.4 * r:.1f} {0.4 * r:.1f} 0 1 0 {0.8 * r:.1f} 0Z"/>'
    )


def picture(x, y, k):
    scene = Scene(x - 4, y + 22, 45 * k, yaw=27, pitch=40, far=24, pen=0.95 * k)
    scene.solid(box((0, -0.35, 0), (10.8, 0.7, 7.6)), layer=-2, tone=-0.3)
    # The mesh: a grid whose corners were moved, and each of its cells cut in two.
    wide, deep = 8, 6

    def corner(i, j):
        shift = [0 if edge else 0.62 * (ink.lattice(i, j, seed) - 0.5) for seed, edge in ((5, i in (0, wide)), (6, j in (0, deep)))]
        return (i + shift[0]) * 10.8 / wide - 5.4, 0.0, (j + shift[1]) * 7.6 / deep - 3.8

    def near(p):
        return min(math.dist((p[0], p[2]), (a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8)) for a, b in zip(TRAIL, TRAIL[1:]) for t in range(9))

    for i in range(wide):
        for j in range(deep):
            a, b, c, d = corner(i, j), corner(i + 1, j), corner(i + 1, j + 1), corner(i, j + 1)
            for three in ((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d)):
                at = tuple(sum(v) / 3 for v in zip(*three))
                tone = 5 if near(at) < 0.55 else 1 + round(1.4 * ink.lattice(i, j, 9))
                scene.put(f'<path d="{path([scene.point(p) for p in three])}" fill="url(#tone{tone})" stroke="{ink.BLACK}" stroke-width="{2.6 * k:.1f}" stroke-linejoin="round"/>', 0, -1)
    scene.vein([(a, 0.0, b) for a, b in TRAIL], 0.24, layer=0, depth=-99)
    for a, b, w, h, d in WALLS:
        scene.solid(box((a, h / 2, b), (w, h, d)), layer=1)
    # Who walks, and where to.
    scene.solid(box((TRAIL[0][0], 0.36, TRAIL[0][1]), (0.72, 0.72, 0.72), (0, 20, 0)), layer=1, tone=0.15)
    px, py = scene.point((TRAIL[-1][0], 0, TRAIL[-1][1]))
    scene.put(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{20 * k:.1f}" ry="{10 * k:.1f}" fill="#3a0a13"/>' + pin(px, py, 35 * k, k), 0, 3)
    for a, length, width in ((-3.6, 26, 7), (-1.2, 44, 8), (0.6, 18, 6), (3.3, 34, 7)):
        scene.drip((a, 0, 3.8), length, width, 0, layer=2)
    for b, length, width in ((-1.6, 24, 6), (1.7, 40, 7)):
        scene.drip((5.4, 0, b), length, width, 0, layer=2)
    return scene.svg()


def mark():
    scene = Scene(50, 69, 22.6, yaw=45, pitch=33, far=400, flat=True, pen=0.62)
    scene.solid(box((0, -0.3, 0), (2.9, 0.6, 2.9)), tone=-0.35)
    # The trail begins at the pin, and runs over the edge.
    scene.vein([(-0.8, 0, 1.4), (-0.7, 0, 0.9), (-0.2, 0, 0.75), (0.25, 0, 0.5), (0, 0, -0.1)], 0.3, layer=1, edge="#8f1226")
    scene.drip((-0.8, 0.02, 1.45), 19, 7, 0, layer=2)
    scene.drip((0.45, 0.05, 1.45), 12, 6, 0, layer=2)
    px, py = scene.point((0.0, 0, -0.1))
    return scene.svg() + pin(px, py, 24, 0.7)
