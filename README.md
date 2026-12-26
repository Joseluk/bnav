<p align="center">
  <img src="assets/cover.svg" width="830" alt="bnav: a trail of blood that finds its way between walls">
</p>

<p align="center">
  <b>Navigation meshes and pathfinding for games, written in Blood.</b>
</p>

<p align="center">
  <a href="https://github.com/Joseluk/bnav/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/Joseluk/bnav/ci.yml?branch=main&style=flat-square&label=ci"></a>
  <a href="#status"><img alt="Status: planning" src="https://img.shields.io/badge/status-planning-636b74?style=flat-square"></a>
  <a href="https://github.com/anomalyco/blood"><img alt="Blood 0.0.23 or later" src="https://img.shields.io/badge/blood-0.0.23%2B-dc1f3a?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-dc1f3a?style=flat-square"></a>
</p>

## What it will be

Characters need to know where they can walk, and how to get there. A navigation mesh is a map of the ground for that,
made from the same triangles that the game draws.

bnav will be a port of [Recast Navigation](https://github.com/recastnavigation/recastnavigation) to
[Blood](https://github.com/anomalyco/blood). A client and a server can use the same one: the first to move its
characters, and the second to check where they say that they went.

## Status

Only the workspace, the checks and the pictures are here. **There is nothing to use yet.**
It follows [Recast Navigation](https://github.com/recastnavigation/recastnavigation) at [`9f4ce64`](https://github.com/recastnavigation/recastnavigation/commit/9f4ce64458dfae86e1239c525ddc219c4e9e06f1).

The plan, in this order:

- [ ] **Recast:** makes the mesh from the triangles of a level.
- [ ] **Detour:** finds paths on it, and answers what is near, what is seen and where the ground is.
- [ ] **Tiles:** a large world in parts, which load and unload.
- [ ] **Crowds:** many that move at once, and go around each other.
- [ ] **Obstacles:** a mesh that changes while the game runs.

## How we will know that it is right

Recast and bnav will get the same levels and the same questions, and a script will compare the meshes and the paths, as
[bbox3d](https://github.com/Joseluk/bbox3d#the-same-as-box3d) does with Box3D.

## The family

Libraries for games in Blood. bworld is built on becs, and each of the others is of use on its own:

| Library | For | State |
|---|---|---|
| [bgpu](https://github.com/Joseluk/bgpu) | graphics | works |
| [bbox3d](https://github.com/Joseluk/bbox3d) | physics | works |
| [becs](https://github.com/Joseluk/becs) | entities and systems | in planning |
| **bnav** | navigation | in planning |
| [bozz](https://github.com/Joseluk/bozz) | animation | in planning |
| [bmeshopt](https://github.com/Joseluk/bmeshopt) | meshes | in planning |
| [bworld](https://github.com/Joseluk/bworld) | large multiplayer worlds | in planning |
| [bnet](https://github.com/Joseluk/bnet) | networking | in planning |
| [baudio](https://github.com/Joseluk/baudio) | audio | in planning |
| [bui](https://github.com/Joseluk/bui) | interfaces | in planning |
| [bfx](https://github.com/Joseluk/bfx) | effects | in planning |

## Contributing

Ideas and corrections to the plan are welcome in the issues. See [CONTRIBUTING.md](CONTRIBUTING.md), and please report
security problems [privately](SECURITY.md).

## License

[MIT](LICENSE). See the [third-party notices](THIRD-PARTY-NOTICES.md) for Recast Navigation.
