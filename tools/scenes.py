"""Synthetic inputs for both drivers. Coordinates are in world units, Y up."""

from dataclasses import dataclass, field
import random


@dataclass
class Scene:
    name: str
    minimum: tuple = (0, 0, 0)
    maximum: tuple = (16, 8, 12)
    cs: float = 0.5
    ch: float = 0.25
    slope: float = 45.0
    height: int = 6
    climb: int = 2
    radius: int = 1
    low: int = 1
    ledge: int = 1
    clearance: int = 1
    monotone: int = 0
    min_area: int = 0
    merge_area: int = 0
    edge: int = 0
    error: float = 1.3
    nvp: int = 6
    border: int = 0
    triangles: list = field(default_factory=list)
    queries: list = field(default_factory=list)

    def quad(self, x0, z0, x1, z1, y=0, area=63, rise=0):
        a, b = (x0, y, z0), (x0, y, z1)
        c, d = (x1, y + rise, z1), (x1, y + rise, z0)
        self.triangles.extend([(area, *a, *b, *c), (area, *a, *c, *d)])
        return self

    def floor(self):
        return self.quad(self.minimum[0], self.minimum[2], self.maximum[0], self.maximum[2])

    def query(self, a, b, half=(0.6, 1, 0.6), area=63, cost=1.0):
        self.queries.append((*a, *b, *half, area, cost))
        return self

    def across(self):
        return self.query((2, 0, 6), (14, 0, 6))

    def tokens(self):
        yield from self.minimum
        yield from self.maximum
        yield from (self.cs, self.ch, self.slope, self.height, self.climb, self.radius, self.low,
                    self.ledge, self.clearance, self.monotone, self.min_area, self.merge_area,
                    self.edge, self.error, self.nvp, self.border, len(self.triangles))
        for tri in self.triangles:
            yield from tri
        yield len(self.queries)
        for query in self.queries:
            yield from query


def wall(name, **options):
    # A raised, non-walkable slab interrupts headroom over the floor.
    return Scene(name, **options).floor().quad(6, 2, 10, 8, y=1, area=0).across()


def scenes():
    yield (Scene("floor").floor().across()
           .query((2, 0, 2), (2, 0, 2))
           .query((1, 0, 1), (15, 0, 11))
           .query((0, 0, 6), (8, 0, 12), (1.25, 1, 1.25))
           .query((-4, 0, 6), (18, 0, 6)))
    yield (wall("obstacle")
           .query((14, 0, 6), (2, 0, 6))
           .query((8, 0, 5), (14, 0, 6))
           .query((2, 0, 6), (8, 0, 5))
           .query((2, 0, 10), (14, 0, 10)))
    yield wall("monotone", monotone=1)
    yield wall("triangles", nvp=3)
    yield wall("tessellated", edge=4, error=0.25, nvp=4)
    yield wall("point-agent", radius=0, ledge=0, error=0.2)
    yield (Scene("islands").quad(0, 0, 6, 12).quad(9, 0, 16, 12).across()
           .query((12, 0, 4), (2, 0, 7)))
    yield Scene("partition").floor().quad(7, 0, 9, 12, 1, 0).across()
    yield Scene("low-ceiling").floor().quad(4, 0, 12, 12, 1, 0).across()
    yield Scene("clear-ceiling").floor().quad(4, 0, 12, 12, 3, 0).across()
    yield Scene("low-obstacle").floor().quad(5, 0, 10, 12, 0.25, 0).across()
    yield Scene("step").quad(0, 0, 8, 12).quad(8, 0, 16, 12, 0.5).across()
    yield Scene("ledge").quad(0, 0, 8, 12).quad(8, 0, 16, 12, 2).query((3, 0, 4), (12, 2, 4))
    yield Scene("ramp").quad(0, 0, 16, 12, rise=4).query((2, 0.5, 6), (14, 3.5, 6))
    yield Scene("steep", slope=10).quad(0, 0, 16, 12, rise=6).across()
    yield (Scene("stacked").floor().quad(0, 0, 16, 12, 3)
           .query((2, 0, 3), (14, 3, 3)).query((2, 3, 6), (14, 3, 6)))
    yield (Scene("areas").floor().quad(6, 3, 10, 9, 0.25, 4)
           .query((2, 0, 5), (14, 0, 5), area=4, cost=8).across())
    yield Scene("pruned", min_area=64).floor().quad(3, 0, 6, 12, 1, 0).across()
    yield wall("merged", merge_area=100)
    yield wall("padded", border=3)
    yield (Scene("negative", minimum=(-8, -2, -6), maximum=(8, 4, 6))
           .floor().quad(-1.5, -4, 1.5, 1, 1, 0).query((-6, 0, -2), (6, 0, -2)))
    yield Scene("reversed").quad(16, 0, 0, 12).across()
    yield (Scene("clipped").quad(-7, -5, 20, 9).quad(9, -4, 10, 3, 1, 0)
           .query((2, 0, 3), (14, 0, 3)))
    yield (Scene("narrow", radius=2).quad(0, 0, 6, 12).quad(6, 5, 10, 7)
           .quad(10, 0, 16, 12).across())


def random_scenes(count, seed):
    rng = random.Random(seed)
    for i in range(count):
        scene = Scene(f"seed-{seed}-{i}", radius=rng.randrange(3), nvp=rng.choice([3, 4, 6]),
                      error=rng.choice([0.25, 1.3]), edge=rng.choice([0, 6, 12]),
                      monotone=rng.randrange(2), merge_area=rng.choice([0, 12, 24])).floor()
        for _ in range(rng.randint(1, 9)):
            x, z = rng.randint(6, 23), rng.randint(0, 19)
            w, h = rng.randint(2, 6), rng.randint(2, 10)
            scene.quad(x / 2, z / 2, (x + w) / 2, (z + h) / 2, 1, 0)
        scene.across()
        for _ in range(3):
            scene.query((2, 0, rng.randint(2, 10)), (14, 0, rng.randint(2, 10)))
        yield scene


def encode(cases):
    values = [str(len(cases))]
    for case in cases:
        values.extend(map(str, case.tokens()))
    return " ".join(values).encode("ascii")
