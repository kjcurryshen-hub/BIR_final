# Make data/south_map.json, the drawn map of 嘉義、台南 and 高雄 on the 「找店家」 page.
#
#   py tools/make_map.py towns-10t.json
#
# towns-10t.json comes from the npm package taiwan-atlas 2021.9.20 (MIT License, Daniel Kao), a TopoJSON version of the
# township boundaries published by the Ministry of the Interior (https://data.gov.tw/dataset/7441).
# Map units: 10 per kilometre, y downwards.

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "south_map.json"
CITIES = {"嘉義縣": "嘉義", "嘉義市": "嘉義", "台南市": "台南", "高雄市": "高雄"}
NEIGHBOURS = ("雲林縣", "彰化縣", "南投縣", "屏東縣", "台東縣", "花蓮縣")
SOUTH_END = 1700     # 高雄 also governs islands in the South China Sea; they are far below this line
WEST, NORTH = 120.0, 23.9
UNITS_Y = 1110.0                                      # units per degree of latitude
UNITS_X = UNITS_Y * math.cos(math.radians(23.35))     # and of longitude
TOLERANCE = 1.6
SMALLEST = 12        # islands with a smaller area (square units) are left out


def simplify(points, tolerance):
    # Douglas-Peucker without recursion.
    keep = {0, len(points) - 1}
    stack = [(0, len(points) - 1)]
    while stack:
        first, last = stack.pop()
        (x1, y1), (x2, y2) = points[first], points[last]
        length = math.hypot(x2 - x1, y2 - y1)
        far, index = 0, None
        for i in range(first + 1, last):
            x, y = points[i]
            gap = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / length if length else math.hypot(x - x1, y - y1)
            if gap > far:
                far, index = gap, i
        if far > tolerance:
            keep.add(index)
            stack += [(first, index), (index, last)]
    return [points[i] for i in sorted(keep)]


def read_arcs(topology):
    # Every boundary once, projected and simplified, so neighbours keep sharing the same line.
    (sx, sy), (tx, ty) = topology["transform"]["scale"], topology["transform"]["translate"]
    arcs = []
    for arc in topology["arcs"]:
        x = y = 0
        points = []
        for dx, dy in arc:
            x, y = x + dx, y + dy
            points.append(((x * sx + tx - WEST) * UNITS_X, (NORTH - y * sy - ty) * UNITS_Y))
        arcs.append(simplify(points, TOLERANCE))
    return arcs


def rings(geometry, arcs):
    polygons = [geometry["arcs"]] if geometry["type"] == "Polygon" else geometry["arcs"]
    for polygon in polygons:
        for ring in polygon:
            points = []
            for index in ring:
                line = arcs[index] if index >= 0 else arcs[~index][::-1]
                points += line if not points else line[1:]
            if abs(area(points)) >= SMALLEST and points[0][1] < SOUTH_END and points[0][0] > -200:
                yield points


def area(points):
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1])) / 2


def centre(points):
    size = area(points)
    pairs = list(zip(points, points[1:] + points[:1]))
    return [round(sum((a[axis] + b[axis]) * (a[0] * b[1] - b[0] * a[1]) for a, b in pairs) / (6 * size)) for axis in (0, 1)]


def path(shapes):
    return "".join("M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in shape) + "Z" for shape in shapes)


def main():
    topology = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    arcs = read_arcs(topology)
    towns, counties, around = [], [], []
    for geometry in topology["objects"]["towns"]["geometries"]:
        name = geometry["properties"]
        if name["COUNTYNAME"] in CITIES:
            shapes = list(rings(geometry, arcs))
            towns.append({"city": CITIES[name["COUNTYNAME"]], "name": name["TOWNNAME"], "at": centre(max(shapes, key=lambda s: abs(area(s)))),
                          "path": path(shapes)})
    for geometry in topology["objects"]["counties"]["geometries"]:
        name = geometry["properties"]["COUNTYNAME"]
        if name in CITIES:
            counties.append({"city": CITIES[name], "path": path(rings(geometry, arcs))})
        elif name in NEIGHBOURS:
            around.append(path(rings(geometry, arcs)))
    projection = {"west": WEST, "north": NORTH, "x": round(UNITS_X, 3), "y": UNITS_Y}
    OUTPUT.write_text(json.dumps({"source": "內政部鄉鎮市區界線，經 taiwan-atlas 簡化", "projection": projection, "towns": towns,
                                  "counties": counties, "around": around}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{OUTPUT.relative_to(ROOT)}：{len(towns)} 個鄉鎮市區")


if __name__ == "__main__":
    main()
