# Up the Poudre — a GeoLibre story map

A story map of eight Poudre Canyon hiking trails, from Greyrock near the canyon mouth to
Zimmerman Lake below Cameron Pass, built with [GeoLibre](https://geolibre.app).

| Chapter | Trail | What the chapter shows |
|--|--|--|
| 1 | Up the Poudre | The whole canyon, the river and Highway 14 |
| 2 | Greyrock | Summit and Meadows trails to Greyrock Mountain (7,612 ft) |
| 3 | Hewlett Gulch | Creek crossings and 2012 burn scar |
| 4 | Young Gulch | Rebuilt after the 2013 flood |
| 5 | Mount McConnel | Kreutzer Nature Trail and summit (8,005 ft) |
| 6 | Dadd Gulch | A quieter trail above Rustic |
| 7 | Big South | Upstream into the Comanche Peak Wilderness |
| 8 | Blue Lake | Toward the Rawah Wilderness, under Clark Peak (12,949 ft) |
| 9 | Zimmerman Lake | Just below Cameron Pass (10,276 ft) |
| 10 | Made with GeoLibre | How the map was made |

## What's here

- `poudre-canyon-trails.geolibre.json`: the GeoLibre project. It holds the river, one
  layer per trail, the peaks, and the story. Open it in GeoLibre with
  **Project → Open from → File…**, then **Project → Story map…** to edit or **Present** it.
- `docs/index.html`: the standalone story page, exported with GeoLibre's **Export HTML**.
  To publish it, turn on GitHub Pages for this repository (Settings → Pages → Deploy from a
  branch, pick the branch and the `/docs` folder). The page loads MapLibre and scrollama from unpkg.com and
  the basemap tiles from USGS, so it needs an internet connection.
- `data/`: the trails, peaks and river as GeoJSON, usable in any GIS.
- `scripts/`: rebuilds everything from OpenStreetMap.

## Rebuilding

```sh
pip install mapbox-vector-tile shapely
python scripts/fetch_tiles.py /tmp/poudre-tiles      # ~600 z14 tiles from OpenFreeMap
python scripts/extract_osm.py /tmp/poudre-tiles data  # trails, peaks, river -> data/*.geojson
python scripts/build_project.py                       # -> poudre-canyon-trails.geolibre.json
```

Chapter text, camera views and colors live in `scripts/build_project.py`. After rebuilding,
open the project in GeoLibre and use **Export HTML** in the Story map panel to refresh
`docs/index.html`. You can also edit the story directly in GeoLibre and save the project.

## About the data

- Trails, peaks and the river come from OpenStreetMap, read from OpenFreeMap's vector tiles.
  © OpenStreetMap contributors, licensed under the
  [ODbL](https://www.openstreetmap.org/copyright).
- Each trail is the set of OpenStreetMap ways with the names listed in
  `scripts/extract_osm.py`. The "miles mapped in OSM" figure in each trail's popup is the
  length of those ways. It is not an official route length.
- Peak elevations are OpenStreetMap's.
- The basemap is the USGS National Map's USGS Topo tiles: shaded relief, contours in feet,
  and labels. They are public domain. It is a raster layer at the bottom of the project
  (`usgs-topo`), with GeoLibre's vector basemap left blank, so the exported page keeps it.
  USGS serves these tiles to zoom 16; closer than that they are enlarged.
- The chapter text is a draft. Check facts and current trail conditions against the
  Canyon Lakes Ranger District (Roosevelt National Forest) before publishing. Fire and flood
  closures in this canyon change from year to year.

Colors follow the Poudre Canyon Center palette: rust trails, spruce peaks, and a chalk
label halo.
