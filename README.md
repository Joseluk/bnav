<p align="center">
  <img src="assets/cover.svg" width="830" alt="bnav: a trail of blood that finds its way between walls">
</p>

<p align="center">
  <b>Navigation meshes and pathfinding for games, written in Blood.</b>
</p>

<p align="center">
  <a href="https://github.com/Joseluk/bnav/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/Joseluk/bnav/ci.yml?branch=main&style=flat-square&label=ci"></a>
  <a href="#status"><img alt="Status: early" src="https://img.shields.io/badge/status-early-636b74?style=flat-square"></a>
  <a href="https://github.com/anomalyco/blood"><img alt="Blood 0.0.23 or later" src="https://img.shields.io/badge/blood-0.0.23%2B-dc1f3a?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-dc1f3a?style=flat-square"></a>
</p>

## Status

bnav builds a navigation mesh from Y-up triangles in [Blood](https://github.com/anomalyco/blood).
It reworks [Recast Navigation at 9f4ce64](https://github.com/recastnavigation/recastnavigation/tree/9f4ce64458dfae86e1239c525ddc219c4e9e06f1).
A client and a server can build or query the same surfaces. The core has no host capabilities,
FFI, renderer, physics engine or world model. The API is early and may change.

- Recast rasterizes triangles, filters spans for headroom and climb, erodes by radius, partitions
  by watershed or monotone sweeps, traces contours and merges convex polygons.
- Detour projects points, queries heights and nearby polygons, finds weighted A* corridors,
  pulls corners through portals and tests straight walks against walls.
- Load and unload tiles independently. Edges connect across tile boundaries where the walkable
  intervals overlap. Stacked floors can share a tile.

## Try it

In this checkout with Blood 0.0.23 on your path, run

```sh
blood run demo.route.main --release
blood run demo.tiles.main --release
```

[Four triangles](examples/navigation/scene.blood) make a floor and a low slab. A straight walk
from (2, 0, 6) to (14, 0, 6) hits the slab. The [route](examples/navigation/route.blood)
uses four of the six polygons. Its middle corner is (8, 0.25, 8.5). The floor is one vertical
voxel above the input plane because Recast gives even a flat span a thickness.

```blood
pub fn plan(triangles: [bnav.Triangle], start: bnav.Pos, goal: bnav.Pos)
        -> bnav.Route fails { bnav.BuildError, bnav.QueryError } {
    let mesh = bnav.NavMesh.build(triangles, bnav.BuildConfig {})?
    let half_extents = bnav.Pos.new(0.6, 1.0, 0.6)
    mesh.route(start, goal, half_extents, bnav.QueryFilter {})?
}
```

**Check `route.corridor.complete` before accepting a destination.** A disconnected goal can
produce a useful partial route ending on reachable ground. A missing projection fails with
`NoStart` or `NoEnd`. If `out_of_nodes` is set, the search ran out of node storage.
Use `Query.new(max_nodes)` for a different budget and reuse one query per concurrent search.

See the [guide](docs/navigation.md) for units, filtering, tile borders and limits.

## Comparing with Recast and Detour

```sh
blood check
blood lint
blood test --release
python tools/compare.py
```

The [comparison](tools/compare.py) needs Python 3, Git, CMake and a C++17 compiler. It fetches
the pinned sources into `target/recast` on first use, verifies the revision, builds a separate
C++ executable and sends both programs identical [synthetic triangles and queries](tools/scenes.py).
It compares vertex order, polygon indices, neighbors, areas, regions, projections, path status,
corridors, corners and surface rays. Integer fields must agree. The default absolute tolerance for
floating-point results is 0.00001. Use `--tolerance 0` for exact numeric comparison.

The [comparison notes](docs/navigation.md#reference-checks) explain how to reproduce a mismatch
and why equal-length contour bridges can give different polygon numbering.

## The family

Libraries for games in Blood. bworld is built on becs, and each of the others is of use on its own:

| Library | For | State |
|---|---|---|
| [bgpu](https://github.com/Joseluk/bgpu) | graphics | works |
| [bbox3d](https://github.com/Joseluk/bbox3d) | physics | works |
| [becs](https://github.com/Joseluk/becs) | entities and systems | in planning |
| **bnav** | navigation | early |
| [bozz](https://github.com/Joseluk/bozz) | animation | in planning |
| [bmeshopt](https://github.com/Joseluk/bmeshopt) | meshes | in planning |
| [bworld](https://github.com/Joseluk/bworld) | large multiplayer worlds | in planning |
| [bnet](https://github.com/Joseluk/bnet) | networking | in planning |
| [baudio](https://github.com/Joseluk/baudio) | audio | in planning |
| [bui](https://github.com/Joseluk/bui) | interfaces | in planning |
| [bfx](https://github.com/Joseluk/bfx) | effects | in planning |

## Contributing

Small reproductions and corrections are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), and please report
security problems [privately](SECURITY.md).

## License

[MIT](LICENSE). See the [third-party notices](THIRD-PARTY-NOTICES.md) for Recast Navigation.
