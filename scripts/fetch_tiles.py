"""Download OpenFreeMap (OpenStreetMap-derived) z14 vector tiles covering Poudre Canyon.

Usage: python scripts/fetch_tiles.py <out_dir>
"""
import math, os, sys, urllib.request, concurrent.futures as cf
Z=14; OUT=sys.argv[1]
TPL='https://tiles.openfreemap.org/planet/20261122_124456_pt/{z}/{x}/{y}.pbf'
def tile(lon,lat):
    n=2**Z; x=int((lon+180)/360*n); r=math.radians(lat)
    y=int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*n); return x,y
x0,y0=tile(-105.93,40.78); x1,y1=tile(-105.19,40.49)
jobs=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
print(len(jobs),'tiles')
def get(xy):
    x,y=xy; p=f'{OUT}/{x}_{y}.pbf'
    if os.path.exists(p): return
    for _ in range(3):
        try:
            d=urllib.request.urlopen(urllib.request.Request(TPL.format(z=Z,x=x,y=y),headers={'User-Agent':'geolibre-storymap-builder/1.0'}),timeout=60).read(); open(p,'wb').write(d); return
        except Exception as e: err=e
    print('fail',xy,err)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(get,jobs))
