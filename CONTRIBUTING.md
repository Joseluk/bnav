# Contributing to bnav

bnav is in planning, so what helps most now is an issue: what your game needs, what the plan in the
[README](README.md#status) leaves out, or what will not work. For a large change, please open one first.

## Build and test

You need [Blood 0.0.23](https://github.com/anomalyco/blood#get-started) or later.

```sh
blood test --release      # while you work
blood check && blood lint # before you commit
```

On Linux, Blood links with Clang 16 or later: `sudo apt install clang lld` on Debian and Ubuntu. On Windows it needs
Clang and the Visual Studio Build Tools, as [its guide](https://github.com/anomalyco/blood/blob/HEAD/docs/windows-bootstrap.md#install-it) says.

## Follow Recast

bnav should give the same meshes and paths as [Recast Navigation](https://github.com/recastnavigation/recastnavigation).
Keep its arithmetic, its constants and the order of its loops. Its license asks that changed versions say so: a file
that has ported code names the file it comes from at the top.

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
