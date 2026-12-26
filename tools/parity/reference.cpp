// Test driver for the unmodified Recast and Detour sources at RECAST_REVISION.
// The build sequence follows RecastDemo/Source/Sample_SoloMesh.cpp, modified for synthetic input.
// See THIRD-PARTY-NOTICES.md.
#include <cfloat>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <vector>

#include "Recast.h"
#include "DetourNavMeshBuilder.h"
#include "DetourNavMeshQuery.h"

namespace {
constexpr int capacity = 8192;

void check(bool ok, const char* stage) {
    if (!ok) throw std::runtime_error(stage);
}

void status(dtStatus result, const char* stage) {
    check(dtStatusSucceed(result) && !dtStatusDetail(result, DT_BUFFER_TOO_SMALL), stage);
}

void read_point(float* p) {
    std::cin >> p[0] >> p[1] >> p[2];
}

// Print float bits. The comparator can distinguish a one-ULP difference from exact parity.
void number(float value) {
    std::uint32_t bits;
    std::memcpy(&bits, &value, sizeof bits);
    std::cout << " @" << bits;
}

void point(const float* p) {
    for (int j = 0; j < 3; ++j) number(p[j]);
}

struct Scene {
    rcContext context{false};
    rcConfig config{};
    rcPolyMesh mesh;
    dtNavMesh nav;
    dtNavMeshQuery query;

    void build() {
        auto& c = config;
        int monotone, low, ledge, clearance, count;
        read_point(c.bmin);
        read_point(c.bmax);
        std::cin >> c.cs >> c.ch >> c.walkableSlopeAngle >> c.walkableHeight >> c.walkableClimb
                 >> c.walkableRadius >> low >> ledge >> clearance >> monotone >> c.minRegionArea
                 >> c.mergeRegionArea >> c.maxEdgeLen >> c.maxSimplificationError >> c.maxVertsPerPoly
                 >> c.borderSize >> count;
        check(std::cin && count > 0 && count <= 1000000, "input");
        std::vector<float> verts(9 * count);
        std::vector<int> indices(3 * count);
        std::vector<unsigned char> areas(count), marks(count);
        for (int i = 0; i < count; ++i) {
            int area;
            std::cin >> area;
            areas[i] = static_cast<unsigned char>(area);
            for (int j = i * 3; j < i * 3 + 3; ++j) {
                indices[j] = j;
                read_point(&verts[3 * j]);
            }
        }
        check(bool(std::cin), "triangles");
        rcCalcGridSize(c.bmin, c.bmax, c.cs, &c.width, &c.height);
        rcHeightfield field;
        check(rcCreateHeightfield(&context, field, c.width, c.height, c.bmin, c.bmax, c.cs, c.ch), "heightfield");
        rcMarkWalkableTriangles(&context, c.walkableSlopeAngle, verts.data(), count * 3,
                                indices.data(), count, marks.data());
        for (int i = 0; i < count; ++i) {
            if (!marks[i]) areas[i] = RC_NULL_AREA;
        }
        check(rcRasterizeTriangles(&context, verts.data(), areas.data(), count, field, c.walkableClimb), "rasterize");
        if (low) rcFilterLowHangingWalkableObstacles(&context, c.walkableClimb, field);
        if (ledge) rcFilterLedgeSpans(&context, c.walkableHeight, c.walkableClimb, field);
        if (clearance) rcFilterWalkableLowHeightSpans(&context, c.walkableHeight, field);

        rcCompactHeightfield compact;
        check(rcBuildCompactHeightfield(&context, c.walkableHeight, c.walkableClimb, field, compact), "compact");
        if (c.walkableRadius)
            check(rcErodeWalkableArea(&context, c.walkableRadius, compact), "erode");
        if (monotone) {
            check(rcBuildRegionsMonotone(&context, compact, c.borderSize, c.minRegionArea, c.mergeRegionArea), "monotone");
        } else {
            check(rcBuildDistanceField(&context, compact), "distance");
            check(rcBuildRegions(&context, compact, c.borderSize, c.minRegionArea, c.mergeRegionArea), "watershed");
        }
        rcContourSet contours;
        check(rcBuildContours(&context, compact, c.maxSimplificationError, c.maxEdgeLen, contours), "contours");
        check(rcBuildPolyMesh(&context, contours, c.maxVertsPerPoly, mesh), "polygons");
        std::cout << "mesh " << mesh.nverts << ' ' << mesh.npolys << '\n';
        if (!mesh.npolys) return;

        dtNavMeshCreateParams params{};
        params.verts = mesh.verts;
        params.vertCount = mesh.nverts;
        params.polys = mesh.polys;
        params.polyAreas = mesh.areas;
        params.polyFlags = mesh.flags;
        params.polyCount = mesh.npolys;
        params.nvp = mesh.nvp;
        params.walkableHeight = c.ch * c.walkableHeight;
        params.walkableClimb = c.ch * c.walkableClimb;
        params.walkableRadius = c.cs * c.walkableRadius;
        rcVcopy(params.bmin, mesh.bmin);
        rcVcopy(params.bmax, mesh.bmax);
        params.cs = c.cs;
        params.ch = c.ch;
        params.buildBvTree = false;
        for (int i = 0; i < mesh.npolys; ++i) mesh.flags[i] = 1;
        unsigned char* data = nullptr;
        int size = 0;
        check(dtCreateNavMeshData(&params, &data, &size), "create navmesh");
        status(nav.init(data, size, DT_TILE_FREE_DATA), "navmesh");
        status(query.init(&nav, capacity), "query");
        const auto* tile = static_cast<const dtNavMesh&>(nav).getTile(0);
        for (int i = 0; i < mesh.nverts; ++i) {
            std::cout << 'v';
            point(&tile->verts[i * 3]);
            std::cout << '\n';
        }
        for (int i = 0; i < mesh.npolys; ++i) {
            const auto& p = tile->polys[i];
            std::cout << "p " << mesh.regs[i] << ' ' << int(p.getArea()) << ' ' << p.flags << ' ' << int(p.vertCount);
            for (int j = 0; j < p.vertCount; ++j)
                std::cout << ' ' << p.verts[j] << ' ' << p.neis[j];
            std::cout << '\n';
        }
    }

    int index(dtPolyRef id) const {
        return id ? int(nav.decodePolyIdPoly(id)) : -1;
    }

    void corridor(const dtPolyRef* ids, int n) const {
        std::cout << ' ' << n;
        for (int i = 0; i < n; ++i) std::cout << ' ' << index(ids[i]);
        std::cout << '\n';
    }

    dtPolyRef nearest(const char* label, const float* p, const float* half, const dtQueryFilter& filter, float* projected) {
        dtPolyRef id = 0;
        if (mesh.npolys)
            status(query.findNearestPoly(p, half, &filter, &id, projected), "nearest");
        std::cout << label << ' ' << index(id);
        if (id) point(projected);
        std::cout << '\n';
        return id;
    }

    void run_query() {
        float a[3], b[3], extents[3], start[3], end[3];
        read_point(a);
        read_point(b);
        read_point(extents);
        int area;
        float cost;
        std::cin >> area >> cost;
        check(bool(std::cin), "query input");
        dtQueryFilter filter;
        filter.setAreaCost(area, cost);
        auto s = nearest("start", a, extents, filter, start);
        auto e = nearest("end", b, extents, filter, end);
        if (!s || !e) return;

        std::vector<dtPolyRef> polys(capacity), refs(capacity);
        int count = 0;
        auto found = query.findPath(s, e, start, end, &filter, polys.data(), &count, capacity);
        status(found, "path");
        const bool complete = !dtStatusDetail(found, DT_PARTIAL_RESULT);
        std::cout << "path " << int(complete) << ' ' << int(dtStatusDetail(found, DT_OUT_OF_NODES));
        corridor(polys.data(), count);

        float target[3];
        rcVcopy(target, end);
        if (!complete) status(query.closestPointOnPoly(polys[count - 1], end, target, nullptr), "partial");
        std::vector<float> points(3 * capacity);
        std::vector<unsigned char> flags(capacity);
        int n = 0;
        status(query.findStraightPath(start, target, polys.data(), count, points.data(), flags.data(),
                                      refs.data(), &n, capacity), "straight path");
        std::cout << "corners " << n << '\n';
        for (int i = 0; i < n; ++i) {
            std::cout << "k " << int(flags[i]) << ' ' << index(refs[i]);
            point(&points[3 * i]);
            std::cout << '\n';
        }

        dtRaycastHit hit{};
        hit.path = polys.data();
        hit.maxPath = capacity;
        status(query.raycast(s, start, end, &filter, DT_RAYCAST_USE_COSTS, &hit), "ray");
        const bool wall = hit.t != FLT_MAX;
        std::cout << "ray " << int(wall);
        number(wall ? hit.t : 1.0f);
        point(hit.hitNormal);
        number(hit.pathCost);
        corridor(polys.data(), hit.pathCount);
    }
};
}

int main() {
    try {
        int cases;
        std::cin >> cases;
        check(bool(std::cin), "scene count");
        for (int i = 0; i < cases; ++i) {
            std::cout << "case " << i << '\n';
            Scene scene;
            scene.build();
            int queries;
            std::cin >> queries;
            check(bool(std::cin), "query count");
            for (int j = 0; j < queries; ++j) scene.run_query();
        }
    } catch (const std::exception& e) {
        std::cerr << "Reference failed at " << e.what() << '\n';
        return 1;
    }
}
