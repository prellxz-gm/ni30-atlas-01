#!/usr/bin/env python3
"""Render the atlas base map for ni30-atlas-01 (variant C).

Reads a world countries GeoJSON (public domain data, downloaded at build
time to /tmp, NOT shipped in the repo) and draws an equirectangular world
map: parchment land on deep navy ocean, faint graticule. Output is
assets/map_base.png (992x384), used by render_entry.py.

Run: python3 scripts/render_map.py
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

GEOJSON = Path("/tmp/countries.geo.json")
OUT = Path(__file__).resolve().parent.parent / "assets" / "map_base.png"

W, H = 992, 384
LON_MIN, LON_MAX = -180.0, 180.0
LAT_MAX, LAT_MIN = 78.0, -58.0  # top, bottom (Antarctica cut off)

OCEAN = (14, 36, 56, 255)        # deep navy
LAND = (216, 205, 176, 255)     # parchment
LAND_EDGE = (138, 127, 99, 255)  # parchment edge
GRAT = (255, 255, 255, 22)       # faint graticule


def project(lon, lat):
    x = (lon - LON_MIN) / (LON_MAX - LON_MIN) * W
    y = (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * H
    return x, y


def draw_ring(draw, ring):
    pts = [project(lon, lat) for lon, lat in ring]
    if len(pts) < 3:
        return
    draw.polygon(pts, fill=LAND, outline=LAND_EDGE)


def main():
    data = json.loads(GEOJSON.read_text())
    img = Image.new("RGBA", (W, H), OCEAN)
    draw = ImageDraw.Draw(img)

    # Graticule every 30 degrees (drawn first, under land).
    for lon in range(-180, 181, 30):
        x, _ = project(lon, 0)
        draw.line([(x, 0), (x, H)], fill=GRAT, width=1)
    for lat in range(-60, 79, 30):
        _, y = project(0, lat)
        draw.line([(0, y), (W, y)], fill=GRAT, width=1)

    skipped = 0
    for feat in data["features"]:
        name = (feat.get("properties") or {}).get("name", "")
        if name == "Antarctica":
            skipped += 1
            continue
        geom = feat["geometry"]
        if geom is None:
            continue
        gtype = geom["type"]
        coords = geom["coordinates"]
        polys = coords if gtype == "MultiPolygon" else [coords]
        for poly in polys:
            for ring in poly:
                draw_ring(draw, ring)

    # Thin outline pass is baked into polygon outline above.
    img = img.convert("RGB")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, optimize=True)
    print(f"wrote {OUT} {W}x{H} (skipped {skipped} Antarctica feature)")


if __name__ == "__main__":
    sys.exit(main())
