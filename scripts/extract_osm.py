"""Extract the story's trails, peaks and the Cache la Poudre River from z14 vector tiles.

Usage: python scripts/extract_osm.py <tile_dir> <data_dir>

Each tile's geometry is clipped to the tile's own square so features are not
duplicated in the tiles' overlap buffers. Data (c) OpenStreetMap contributors, ODbL.
"""
import json, math, os, sys
import mapbox_vector_tile as mvt
from shapely.geometry import LineString, MultiLineString, box, mapping, shape
from shapely.ops import linemerge, unary_union

Z = 14
N = 2 ** Z

# Story trail -> OSM way names that make it up (checked against their mapped extents).
TRAILS = {
    "greyrock": ("Greyrock", ["Greyrock Trail", "Greyrock Summit Trail", "Greyrock Meadow Trail"]),
    "hewlett": ("Hewlett Gulch", ["Hewlett Gulch Trail"]),
    "young": ("Young Gulch", ["Young Gulch Trail"]),
    "mcconnel": ("Mount McConnel", ["Mount McConnel Trail", "Mount McConnel Nature Trail", "Mt. Mcconnell Summit Trail"]),
    "dadd": ("Dadd Gulch", ["Lower Dadd Gulch Trail"]),
    "bigsouth": ("Big South", ["Big South Trail"]),
    "bluelake": ("Blue Lake", ["Blue Lake Trail"]),
    "zimmerman": ("Zimmerman Lake", ["Zimmerman Lake Loop Trail"]),
}
PEAKS = {
    "Greyrock Mountain": "greyrock", "Mount McConnel": "mcconnel", "Cameron Peak": "bluelake",
    "Clark Peak": "bluelake", "Nokhu Crags": "zimmerman", "Cameron Pass": "zimmerman",
    "Comanche Peak": "bigsouth", "Hagues Peak": "bigsouth",
}
RIVER = "Cache la Poudre River"


def to_lonlat(x, y, px, py, ext):
    lon = (x + px / ext) / N * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + py / ext) / N))))
    return (lon, lat)


def project(geom, x, y, ext):
    """Clip tile-pixel geometry to the tile square, then convert to lon/lat lines."""
    g = shape(geom).intersection(box(0, 0, ext, ext))
    parts = getattr(g, "geoms", [g])
    out = []
    for p in parts:
        if isinstance(p, LineString) and len(p.coords) > 1:
            out.append(LineString([to_lonlat(x, y, px, py, ext) for px, py in p.coords]))
    return out


def miles(line):
    total = 0.0
    c = list(line.coords)
    for (lon1, lat1), (lon2, lat2) in zip(c, c[1:]):
        p1, p2 = math.radians(lat1), math.radians(lat2)
        a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
        total += 2 * 6371.0088 * math.asin(math.sqrt(a))
    return total * 0.621371


def rounded(geom, nd=5):
    m = mapping(geom)
    def r(c):
        return [round(v, nd) for v in c] if isinstance(c[0], float) else [r(i) for i in c]
    m["coordinates"] = r(m["coordinates"])
    return m


def main(tile_dir, data_dir):
    wanted = {n: tid for tid, (_, names) in TRAILS.items() for n in names}
    trail_lines = {tid: [] for tid in TRAILS}
    river_lines, peaks = [], {}
    for f in sorted(os.listdir(tile_dir)):
        x, y = map(int, f[:-4].split("_"))
        t = mvt.decode(open(os.path.join(tile_dir, f), "rb").read(), default_options={"y_coord_down": True})
        for feat in t.get("transportation_name", {}).get("features", []):
            tid = wanted.get(feat["properties"].get("name"))
            if tid:
                trail_lines[tid] += project(feat["geometry"], x, y, t["transportation_name"]["extent"])
        for feat in t.get("waterway", {}).get("features", []):
            if feat["properties"].get("name") == RIVER:
                river_lines += project(feat["geometry"], x, y, t["waterway"]["extent"])
        for feat in t.get("mountain_peak", {}).get("features", []):
            p = feat["properties"]
            if p.get("name") in PEAKS and feat["geometry"]["type"] == "Point":
                peaks[p["name"]] = (to_lonlat(x, y, *feat["geometry"]["coordinates"], t["mountain_peak"]["extent"]), p)

    trails = []
    for tid, (label, names) in TRAILS.items():
        merged = linemerge(unary_union(trail_lines[tid])).simplify(0.00002)
        lines = list(getattr(merged, "geoms", [merged]))
        trails.append({
            "type": "Feature",
            "properties": {
                "id": tid, "name": label, "osm_names": ", ".join(names),
                "mapped_miles": round(sum(miles(l) for l in lines), 1),
            },
            "geometry": rounded(MultiLineString(lines)),
        })
    peak_feats = [{
        "type": "Feature",
        "properties": {"name": name, "chapter": PEAKS[name], "elevation_ft": p.get("ele_ft"),
                       "elevation_m": p.get("ele"), "kind": p.get("class"),
                       "label": f"{name} · {p.get('ele_ft'):,} ft" if p.get("ele_ft") else name},
        "geometry": {"type": "Point", "coordinates": [round(lon, 5), round(lat, 5)]},
    } for name, ((lon, lat), p) in sorted(peaks.items())]
    river = linemerge(unary_union(river_lines)).simplify(0.00005)
    river_feat = {"type": "Feature", "properties": {"name": RIVER}, "geometry": rounded(river)}

    os.makedirs(data_dir, exist_ok=True)
    for fname, feats in [("trails.geojson", trails), ("peaks.geojson", peak_feats), ("river.geojson", [river_feat])]:
        with open(os.path.join(data_dir, fname), "w") as fh:
            json.dump({"type": "FeatureCollection", "features": feats}, fh, separators=(",", ":"))
    for tr in trails:
        print(f"{tr['properties']['name']:16s} {tr['properties']['mapped_miles']:5.1f} mi mapped")
    print("peaks:", [p["properties"]["label"] for p in peak_feats])
    missing = set(PEAKS) - set(peaks)
    if missing:
        print("missing peaks:", missing)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
