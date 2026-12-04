"""Build the GeoLibre project (with its story map) from the GeoJSON in data/.

Usage: python scripts/build_project.py

Writes poudre-canyon-trails.geolibre.json, which opens in GeoLibre
(File -> Open, then Project -> Story Map). The format follows
https://github.com/opengeos/GeoLibre/blob/main/docs/project-format.md.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "poudre-canyon-trails.geolibre.json")

# Poudre Canyon Center palette ("Chalk & Spruce").
RUST, SPRUCE, DEEP_SPRUCE, CHALK = "#b85c38", "#2e4a38", "#1a2820", "#f7f5f0"
RIVER_BLUE = "#3f7f99"
DIM = 0.3  # opacity for trails that are not the chapter's subject

LABELS_DEFAULT = {
    "enabled": False, "field": "", "expression": "", "placement": "point", "lineGap": False,
    "lineGapPadding": 3, "lineSpacing": 250, "onePerPolygon": True, "size": 13,
    "color": "#111827", "haloColor": "#ffffff", "haloWidth": 1.5, "minZoom": 0, "maxZoom": 24,
    "allowOverlap": False, "anchor": "center", "offsetX": 0, "offsetY": 0, "rotation": 0,
    "maxWidth": 10, "transform": "none", "numberFormatEnabled": False, "numberDecimals": 0,
    "numberLocale": "", "dedupe": "off", "sizeExpression": "", "colorExpression": "",
    "opacityExpression": "", "visibilityExpression": "", "priorityExpression": "",
}


def load(name):
    with open(os.path.join(DATA, name)) as fh:
        return json.load(fh)


def layer(layer_id, name, features, style, labels=None, popup_fields=()):
    st = dict(style)
    st["labels"] = {**LABELS_DEFAULT, **(labels or {})}
    return {
        "id": layer_id,
        "name": name,
        "type": "geojson",
        "visible": True,
        "opacity": 1,
        "style": st,
        "metadata": {},
        "source": {"type": "geojson"},
        "geojson": {"type": "FeatureCollection", "features": features},
        "popup": {"click": True, "hover": False, "titleField": "name", "showFeatureId": False,
                  "fields": [{"field": f, "label": lbl} for f, lbl in popup_fields]} if popup_fields else {"click": True, "titleField": "name", "showFeatureId": False},
        "descriptiveMetadata": {
            "title": name,
            "license": "ODbL-1.0",
            "attribution": "© OpenStreetMap contributors",
            "lineage": "Extracted from OpenFreeMap z14 vector tiles (OpenStreetMap data) by scripts/extract_osm.py.",
        },
    }


# Chapter copy. Facts are kept to ones the map data or well-documented history supports;
# peak elevations come from the OpenStreetMap data in data/peaks.geojson.
CHAPTERS = [
    {
        "id": "intro",
        "title": "Up the Poudre",
        "description": (
            "<p>The Cache la Poudre is Colorado's only National Wild and Scenic River, "
            "designated in 1986. Highway 14 follows it west from the canyon mouth near "
            "Fort Collins to Cameron Pass at 10,276 ft.</p>"
            "<p>This story climbs the canyon trail by trail, eight of them, from the "
            "foothills granite of Greyrock to the alpine lakes below the Never Summer peaks.</p>"
        ),
        "trail": None,
        "location": {"center": [-105.56, 40.615], "zoom": 9.7, "pitch": 30, "bearing": 0},
    },
    {
        "id": "greyrock",
        "title": "Greyrock",
        "description": (
            "<p>Cross the footbridge over the river from Highway 14 and the trail splits: "
            "the Summit Trail climbs straight up the gulch, and the Meadows Trail swings west "
            "through open grassland. Join them for a loop.</p>"
            "<p>Both end at a granite dome. The last stretch is a scramble to the top of "
            "Greyrock Mountain at 7,612 ft, with the Poudre valley and the plains spread out below.</p>"
        ),
        "trail": "greyrock",
        "location": {"center": [-105.295, 40.706], "zoom": 13.4, "pitch": 55, "bearing": -20},
    },
    {
        "id": "hewlett",
        "title": "Hewlett Gulch",
        "description": (
            "<p>A mile upstream, Hewlett Gulch climbs north along a small creek, crossing it "
            "again and again. Fire burned through here in 2012, and the hillsides now hold "
            "standing snags above new grass and shrubs.</p>"
            "<p>The upper gulch opens into meadows with long views back toward Greyrock.</p>"
        ),
        "trail": "hewlett",
        "location": {"center": [-105.32, 40.707], "zoom": 13.3, "pitch": 55, "bearing": 15},
    },
    {
        "id": "young",
        "title": "Young Gulch",
        "description": (
            "<p>Young Gulch runs south from the highway toward Stove Prairie Road, threading "
            "a narrow valley with a creek you cross many times.</p>"
            "<p>The 2013 flood tore out much of the old trail. It has been rebuilt, and it is "
            "one of the busiest trails in the lower canyon on summer weekends.</p>"
        ),
        "trail": "young",
        "location": {"center": [-105.355, 40.666], "zoom": 12.9, "pitch": 50, "bearing": 20},
    },
    {
        "id": "mcconnel",
        "title": "Mount McConnel",
        "description": (
            "<p>From Mountain Park, the Kreutzer Nature Trail and the Mount McConnel Trail "
            "climb into the Cache la Poudre Wilderness. The nature trail honors William Kreutzer, "
            "the first U.S. forest ranger.</p>"
            "<p>The summit, at 8,005 ft, looks straight down on the river and across to the "
            "ridges of the upper canyon.</p>"
        ),
        "trail": "mcconnel",
        "location": {"center": [-105.461, 40.677], "zoom": 14.1, "pitch": 55, "bearing": 20},
    },
    {
        "id": "dadd",
        "title": "Dadd Gulch",
        "description": (
            "<p>Past Rustic the canyon widens and the crowds thin. Lower Dadd Gulch climbs "
            "north from the highway through quiet forest, a good choice when the trailheads "
            "near Fort Collins are full.</p>"
        ),
        "trail": "dadd",
        "location": {"center": [-105.554, 40.686], "zoom": 13.4, "pitch": 50, "bearing": -10},
    },
    {
        "id": "bigsouth",
        "title": "Big South",
        "description": (
            "<p>Big South follows the Poudre upstream into the Comanche Peak Wilderness, "
            "staying close to the water as the river narrows and steepens.</p>"
            "<p>The 2020 Cameron Peak Fire, the largest wildfire in Colorado's recorded history, "
            "burned much of this drainage. Expect open views, burned timber, and changing trail "
            "conditions; check with the Canyon Lakes Ranger District before you go.</p>"
        ),
        "trail": "bigsouth",
        "location": {"center": [-105.782, 40.58], "zoom": 12.2, "pitch": 50, "bearing": -15},
    },
    {
        "id": "bluelake",
        "title": "Blue Lake",
        "description": (
            "<p>Near the top of the canyon, the Blue Lake Trail leaves Highway 14 and climbs "
            "west toward the Rawah Wilderness, ending at a cirque lake under Clark Peak "
            "(12,949 ft) and Cameron Peak (12,123 ft).</p>"
            "<p>This is high country: snow can linger on the upper trail into July.</p>"
        ),
        "trail": "bluelake",
        "location": {"center": [-105.898, 40.616], "zoom": 12.5, "pitch": 50, "bearing": -20},
    },
    {
        "id": "zimmerman",
        "title": "Zimmerman Lake",
        "description": (
            "<p>Just below Cameron Pass, a short, steep climb reaches Zimmerman Lake and a loop "
            "around its shore. The Nokhu Crags (12,484 ft) rise to the south.</p>"
            "<p>In winter the same trail is a popular snowshoe route.</p>"
        ),
        "trail": "zimmerman",
        "location": {"center": [-105.873, 40.536], "zoom": 13.6, "pitch": 55, "bearing": 0},
    },
    {
        "id": "made-with-geolibre",
        "title": "Made with GeoLibre",
        "description": (
            "<p>This story map was built in <a href=\"https://geolibre.app\">GeoLibre</a>, a free "
            "and open-source GIS that runs in the browser, on the desktop, and in Jupyter.</p>"
            "<p>The trails, peaks, and river come from OpenStreetMap, the map anyone can edit. "
            "If a trail here is wrong or missing, fix it in OpenStreetMap and rebuild this "
            "project with the scripts in its repository.</p>"
        ),
        "trail": None,
        "location": {"center": [-105.56, 40.615], "zoom": 9.7, "pitch": 0, "bearing": 0},
    },
]


USGS_TOPO_URL = "https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/tile/{z}/{y}/{x}"


def terrain_basemap():
    """USGS Topo raster tiles: shaded relief, contours, and labels. Public domain."""
    return {
        "id": "usgs-topo",
        "name": "USGS Topo (shaded relief)",
        "type": "xyz",
        "visible": True,
        "opacity": 1,
        "style": {"minZoom": 0, "maxZoom": 24},
        "source": {
            "type": "raster",
            "tiles": [USGS_TOPO_URL],
            "url": USGS_TOPO_URL,
            "tileSize": 256,
            "maxzoom": 16,
            "attribution": "<a href=\"https://www.usgs.gov/the-national-map\">USGS The National Map</a>",
        },
        "metadata": {"sourceKind": "xyz-url"},
    }


def main():
    trails = load("trails.geojson")["features"]
    peaks = load("peaks.geojson")["features"]
    river = load("river.geojson")["features"]

    layers = [
        terrain_basemap(),
        layer("river", "Cache la Poudre River", river,
              {"strokeColor": RIVER_BLUE, "strokeWidth": 3, "strokeOpacity": 0.9},
              labels={"enabled": True, "field": "name", "placement": "line", "size": 12,
                      "color": RIVER_BLUE, "haloColor": CHALK, "haloWidth": 1.5}),
    ]
    trail_ids = []
    for f in trails:
        tid = "trail-" + f["properties"]["id"]
        trail_ids.append((f["properties"]["id"], tid))
        layers.append(layer(
            tid, f["properties"]["name"] + " trail", [f],
            {"strokeColor": RUST, "strokeWidth": 3.5, "strokeOpacity": 1},
            labels={"enabled": True, "field": "name", "placement": "line", "size": 13,
                    "color": DEEP_SPRUCE, "haloColor": CHALK, "haloWidth": 2, "minZoom": 11},
            popup_fields=[("mapped_miles", "Miles mapped in OSM"), ("osm_names", "OSM trail names")],
        ))
    layers.append(layer(
        "peaks", "Peaks and passes", peaks,
        {"fillColor": SPRUCE, "strokeColor": CHALK, "strokeWidth": 1.5, "fillOpacity": 1, "circleRadius": 5},
        labels={"enabled": True, "field": "label", "size": 12, "color": DEEP_SPRUCE,
                "haloColor": CHALK, "haloWidth": 2, "anchor": "top", "offsetY": 0.8},
        popup_fields=[("elevation_ft", "Elevation (ft)"), ("elevation_m", "Elevation (m)")],
    ))

    chapters = []
    for c in CHAPTERS:
        if c["trail"] is None:
            enter = [{"id": f"{c['id']}-{lid}", "layerId": lid, "opacity": 1, "duration": 800}
                     for _, lid in trail_ids]
        else:
            enter = [{"id": f"{c['id']}-{lid}", "layerId": lid,
                      "opacity": 1 if key == c["trail"] else DIM, "duration": 800}
                     for key, lid in trail_ids]
        chapters.append({
            "id": c["id"],
            "title": c["title"],
            "description": c["description"],
            "alignment": "left",
            "hidden": False,
            "location": c["location"],
            "mapAnimation": "flyTo",
            "rotateAnimation": False,
            "durationSeconds": 20,
            "onChapterEnter": enter,
            "onChapterExit": [],
        })

    project = {
        "version": "0.2.0",
        "name": "Poudre Canyon Trails",
        "mapView": {"center": [-105.56, 40.615], "zoom": 9.7, "bearing": 0, "pitch": 0},
        # The USGS raster layer is the basemap; a blank style sits under it.
        "basemapStyleUrl": "",
        "basemapVisible": True,
        "basemapOpacity": 1,
        "layers": layers,
        "styles": {},
        "metadata": {
            "description": "A story map of eight Poudre Canyon hiking trails, built with GeoLibre.",
            "attribution": "Trail, peak and river data © OpenStreetMap contributors (ODbL).",
        },
        "storymap": {
            "title": "Up the Poudre",
            "subtitle": "Eight trails from the canyon mouth to Cameron Pass",
            "byline": "Built with GeoLibre",
            "footer": (
                "Trails, peaks and river © <a href=\"https://www.openstreetmap.org/copyright\">"
                "OpenStreetMap contributors</a> (ODbL). Shaded-relief basemap from "
                "<a href=\"https://www.usgs.gov/the-national-map\">USGS The National Map</a>. Trail lines show what "
                "OpenStreetMap has mapped, not official route lengths. Check current conditions "
                "with the Canyon Lakes Ranger District before you go."
            ),
            "theme": "light",
            "showMarkers": False,
            "markerColor": RUST,
            "inset": False,
            "insetPosition": "bottom-right",
            "hideChapterNav": False,
            "startSlide": "adjacent",
            "endSlide": "none",
            "chapters": chapters,
        },
    }
    with open(OUT, "w") as fh:
        json.dump(project, fh, indent=1)
        fh.write("\n")
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(layers)} layers, {len(chapters)} chapters, "
          f"{os.path.getsize(OUT) // 1024} KB")


if __name__ == "__main__":
    main()
