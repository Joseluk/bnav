"""Build the pinned reference and bnav, then compare their output for identical synthetic scenes."""

import argparse
from itertools import zip_longest
import math
from pathlib import Path
import re
import struct
import subprocess
import sys

from scenes import encode, random_scenes, scenes


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "target"
UPSTREAM = "https://github.com/recastnavigation/recastnavigation.git"
EXE = ".exe" if sys.platform == "win32" else ""
BUILD = TARGET / "parity-build"
BLOOD = TARGET / ("bnav-compare" + EXE)
PIN = re.search(r'RECAST_REVISION: str = "([0-9a-f]{40})"', (ROOT / "pkg/bnav/lib.blood").read_text())[1]


def run(*cmd, **kwargs):
    return subprocess.run(cmd, check=True, cwd=ROOT, **kwargs)


def reference_source(source):
    if source is None:
        source = TARGET / "recast"
        if not source.exists():
            run("git", "init", "-q", source)
            run("git", "-C", source, "fetch", "--depth=1", "--no-tags", UPSTREAM, PIN)
            run("git", "-C", source, "checkout", "-q", "--detach", PIN)
    head = run("git", "-C", source, "rev-parse", "HEAD", stdout=subprocess.PIPE).stdout.decode().strip()
    if head != PIN:
        raise SystemExit(f"Reference revision {head} differs from {PIN} in {source}")
    changes = run("git", "-C", source, "status", "--porcelain", "--untracked-files=all", "--",
                  "Recast", "Detour", "DetourCrowd", stdout=subprocess.PIPE).stdout
    if changes:
        raise SystemExit(f"Reference source has local changes in {source}")
    return source.resolve()


def build_reference(source):
    run("cmake", "-S", ROOT / "tools/parity", "-B", BUILD, f"-DRECAST_DIR:PATH={source.as_posix()}",
        "-DCMAKE_BUILD_TYPE=Release")
    run("cmake", "--build", BUILD, "--config", "Release", "--parallel", "1")
    name = "reference" + EXE
    return BUILD / "Release" / name if (BUILD / "Release" / name).is_file() else BUILD / name


def capture(executable, data, n):
    result = run(executable, input=data, stdout=subprocess.PIPE, timeout=120)
    blocks = []
    for line in result.stdout.decode("ascii").splitlines():
        if line.startswith("case "):
            if line != f"case {len(blocks)}":
                raise ValueError(f"{executable} emitted an unexpected case marker {line!r}")
            blocks.append([])
        elif not blocks or not line:
            raise ValueError(f"{executable} emitted an unexpected line {line!r}")
        else:
            blocks[-1].append(line)
    if len(blocks) != n or any(not block or not block[0].startswith("mesh ") for block in blocks):
        raise ValueError(f"Incomplete output from {executable}")
    return blocks


def value(token):
    return struct.unpack("<f", struct.pack("<I", int(token[1:])))[0]


def compare_rows(expected, actual, tolerance, stats):
    for line_no, (a, b) in enumerate(zip_longest(expected, actual), start=1):
        if not a or not b:
            return f"row {line_no} missing or extra, expected {a!r}, got {b!r}"
        for i, (x, y) in enumerate(zip_longest(a.split(), b.split()), start=1):
            if x and y and x.startswith("@") and y.startswith("@"):
                p, q = value(x), value(y)
                stats["floats"] += 1
                if x == y:
                    stats["identical"] += 1
                if math.isfinite(p) and math.isfinite(q) and abs(p - q) <= tolerance:
                    continue
                x, y = str(p), str(q)
            elif x == y:
                if x.lstrip("-").isdecimal():
                    stats["integers"] += 1
                continue
            return f"row {line_no} column {i}, expected {x}, got {y}\n  C++    {a}\n  Blood  {b}"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recast", type=Path, help="existing clean Git checkout at RECAST_REVISION")
    parser.add_argument("--random", type=int, default=16, help="additional procedural scenes")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--scene", help="run a single named scene")
    parser.add_argument("--tolerance", type=float, default=1e-5, help="maximum absolute float error")
    args = parser.parse_args()
    if not 0 <= args.random <= 10000 or not math.isfinite(args.tolerance) or args.tolerance < 0:
        parser.error("invalid random count or tolerance")
    cases = [*scenes(), *random_scenes(args.random, args.seed)]
    if args.scene:
        cases = [case for case in cases if case.name == args.scene]
        if not cases:
            parser.error("unknown scene for this seed and count")
    source = reference_source(args.recast)
    original = build_reference(source)
    run("blood", "build", "parity.main", "--release", "-o", BLOOD)
    stats = dict(floats=0, identical=0, integers=0)
    failures = 0
    # Limit the size of the input and both driver outputs even for a long sweep.
    for offset in range(0, len(cases), 64):
        group = cases[offset:offset + 64]
        data = encode(group)
        expected = capture(original, data, len(group))
        actual = capture(BLOOD, data, len(group))
        for scene, a, b in zip(group, expected, actual):
            mismatch = compare_rows(a, b, args.tolerance, stats)
            if mismatch:
                failures += 1
                if failures <= 10:
                    print(f"FAIL {scene.name} at {mismatch}", file=sys.stderr)
    print(f"Recast/Detour {PIN}, absolute tolerance {args.tolerance:g}")
    print(f"{len(cases) - failures}/{len(cases)} scenes matched, {sum(len(s.queries) for s in cases)} queries")
    if failures:
        raise SystemExit(1)
    print(f"{stats['integers']} integer fields matched, "
          f"{stats['identical']}/{stats['floats']} floats bit-identical")


if __name__ == "__main__":
    main()
