# Contributing to bnav

For a bug, include the smallest synthetic triangles, build settings and query that reproduce it.
For a large change, please open an issue first. See the [current scope](README.md#status).

## Build and test

You need [Blood 0.0.23](https://github.com/anomalyco/blood#get-started) or later.

```sh
blood test --release      # while you work
blood check && blood lint # before you commit
python tools/compare.py   # compare against the pinned C++ implementation
```

On Linux, Blood links with Clang 16 or later: `sudo apt install clang lld` on Debian and Ubuntu. On Windows it needs
Clang and the Visual Studio Build Tools, as [its guide](https://github.com/anomalyco/blood/blob/HEAD/docs/windows-bootstrap.md#install-it) says.

## Follow Recast

Use [Recast Navigation](https://github.com/recastnavigation/recastnavigation) as the reference for
geometry, traversal and queries. Keep its arithmetic, constants and tie-sensitive loop order. Use
Blood ownership, slices and errors for the public contracts. Keep host access in example and test
programs. A file with ported code names its source at the top and identifies it as modified.

The [comparison notes](docs/navigation.md#reference-checks) describe the fixtures and differences.
Keep strict comparisons reproducible. Add regression tests for intentional differences.

## The pictures

What is in `assets/` is drawn by one command. It needs Python 3, and Chrome for the PNG image:

```sh
python tools/cards.py
```

Do not edit what it makes: `tools/art.py` has the mark and the picture of bnav. `tools/ink.py`, `tools/solid.py` and
`tools/cards.py` are the same in all the [family](README.md#the-family).

## Guidelines

- Write code, comments, commits and documentation in English.
- Follow the [Blood style guide](https://github.com/anomalyco/blood/blob/HEAD/docs/blood-style.md).
- Add a test for each behavior you add or fix.
- When you port code or tests, say where they come from, and add their license to `THIRD-PARTY-NOTICES.md`.
- Publish only times that were measured, with how to repeat them.

By contributing, you agree to license your work under the [MIT License](LICENSE).
