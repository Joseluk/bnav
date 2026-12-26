# Navigation in Blood

## Use the package

The library lives in `pkg/bnav`. Add it to a workspace through a local path dependency.
For example, from a package beside the bnav checkout use
`Dep { name: "bnav", source: .Path { path: "../bnav/pkg/bnav" }, caps: [] }`.
The [example manifest](../examples/navigation/package.blood) uses the shorter form for a member
of the same workspace. Only the programs that print results ask for standard I/O.

Use world coordinates, with positive Y up. For a floor, wind the triangle so that
`b.sub(a).cross(c.sub(a)).y` is positive. A downward-facing or too-steep triangle contributes
solid voxels. Area zero can explicitly mark an obstruction. The other area ids run from 1 to 63.
All walkable polygons initially have flags 1.

## Choose a grid

`BuildConfig` follows the units of Recast's build settings.

| Setting | Meaning |
| --- | --- |
| `cell_size`, `cell_height` | Horizontal cell size and vertical voxel size in world units |
| `walkable_slope_angle` | Degrees from horizontal, with a strict normal test |
| `walkable_height` | Vertical voxels of open space, at least 3. Round agent height up |
| `walkable_climb` | Vertical voxels an agent can step up. Round climb down |
| `walkable_radius` | Horizontal cells to erode from obstacles. Round radius up |
| `min_region_area`, `merge_region_area` | Region thresholds in spans, already squared if derived from a side length |
| `max_simplification_error`, `max_edge_len` | Contour tolerance and wall edge length in horizontal cells |
| `max_verts_per_poly` | Convex polygon size from 3 to 6 |
| `partition` | `.Watershed` by default, or `.Monotone` |
| `bounds` | Optional rasterization box in world units, otherwise the bounds of the input |
| `border_size` | Number of cells stripped from all four sides after region construction |

The filters for low obstacles, ledges and insufficient headroom are enabled by default.
An agent radius of zero disables erosion. Even then, ledge filtering can remove the outer row
of a floor. A flat floor occupies at least one vertical voxel. Project positions before using
their height. The default height surface is Detour's triangle fan over each polygon.

A valid build can have zero polygons. This is normal after erosion or slope filtering.
Empty input requires explicit bounds. Nonfinite coordinates, invalid settings, an invalid
contour or an unrepresentable result produce a `BuildError`.

## Query a surface

Build once and share the read-only mesh. Call `nearest` with a box of **half** extents. It
compares polygon bounding boxes, projects the point and favors ground directly below it
within the climb threshold. Check the actual projection distance if your application limits
how far a position may snap. `poly_height` follows Detour's half-open edge test. Use
`closest_point` when points outside a polygon should clamp to the nearest edge.

`QueryFilter` admits a polygon when some included flag matches and no excluded flag matches.
`set_poly_flags` can temporarily close a polygon. `set_poly_area` and `area_costs` change the
cost of traversing ground. Rates must be finite and between 1 and 10¹². Use flags to exclude
a surface. Recompute a path when its policy changes.

For known `NavPoint` endpoints, `Query.find_path` returns the corridor. Pass its polygon
references to `NavMesh.straight_path` with `.Turns`, `.Areas` or `.All`. For arbitrary positions
`NavMesh.route` combines projection, A* and string pulling. The last corner has kind `.End`
even for partial routes. A complete route reaches the projected goal. An empty corridor, stale
reference or missing portal is an error when pulling a string.

`raycast` tests whether a segment can walk straight through passable polygons in XZ. A clear ray
has `hit == false`, `t == 1` and zero normal. It cannot establish that the endpoint belongs to
a different floor or test visibility through 3D geometry. Use projected endpoints and an actual
path for that floor. Ground cost uses 3D distance between edge crossings.

## Stream tiles

Start with `NavMesh.tiled(origin, width, depth)` in world units. The grid can extend to negative
tile coordinates. Use `tile_config` to create a padded box, then build each tile from triangles
that overlap that full box. Use a consistent cell size and agent settings on both sides.
The padding includes at least the radius plus three cells. Trimming it leaves an edge that can
connect to the adjacent tile. See [the streaming example](../examples/navigation/tiles.blood).

`add_tile` rejects a duplicate coordinate or misaligned bounds. `remove_tile` detaches its links
and gives back the tile. A `PolyRef` belongs to the mesh and lifetime of its tile. A reloaded tile
gets a new generation. Use `is_valid` on retained references and replan as necessary. Do not send
raw references to another mesh instance as persistent object ids.

## Practical limits

- Each build accepts at most 1,048,576 triangles, 1,048,576 grid cells, 65,534 cells along
  either axis and 8,190 vertical voxel intervals. Split larger inputs into padded tiles.
- The rasterizer limits live solid spans to 2,097,152. Compact columns hold at most 255
  spans and a connection can address one of the first 63 layers. The erosion radius fits
  in 127 cells. Coordinates are finite and bounded to ±100,000,000 world units.
- A tile has fewer than 32,768 polygons. Mesh construction also limits contour size and
  repeated scans. A build may fail with `LimitExceeded` before exhausting the index space.
- Each mesh can address 65,536 tile slots. A query uses 2,048 search nodes by default,
  configurable from 1 to 65,535. Polygon references are checked at the API boundary.
- The package uses portable Blood containers and f32 arithmetic. Test the desired target with
  the corresponding Blood toolchain. The native tests do not establish device performance.

## Reference checks

`python tools/compare.py` runs the pinned C++ path with a single tile, linear polygon lookup
and Detour's fallback detail fan. This is separate from tests of tile streaming. The default
suite includes thresholds, reversed winding, headroom, stacked surfaces, ramps, narrow
passages, erosion, area costs, disconnected islands, clipping and seeded obstacles.

```sh
python tools/compare.py --scene obstacle
python tools/compare.py --recast target/recast --random 0
python tools/compare.py --random 4096 --seed 20261226 --tolerance 0
python tools/compare.py --random 500 --seed 20261226 --scene seed-20261226-499
```

The last two commands deliberately exercise an ordering difference. The C++ hole bridge
comparator returns equality for all diagonals of the same length. Its C library can reorder
those ties. bnav uses the original vertex index for a deterministic choice. This can rotate
a contour, change triangle splits or renumber polygons. The strict comparison reports this
as a mismatch. The corresponding Blood regression checks route corners independently.
A different bridge can also change the route in other scenes. There is no general claim
of binary compatibility or identical results on every input.

The C++ checkout must be clean and at the full revision recorded in
[`pkg/bnav/lib.blood`](../pkg/bnav/lib.blood). The comparison never links its C++ code into the library.
