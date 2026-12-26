"""Compact foreground layers for the interactive map, from the project's OSM extract.

Run separately from city.py to change map detail without recompiling 3D geometry.
All positions are game metres. The aeroclub keeps its authored layout.
"""
from pathlib import Path
import gzip
import json
from collections import Counter
from shapely import LineString, Point, Polygon, STRtree, box

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / 'world'


def items(shape, kind):
    if shape.is_empty:
        return
    if isinstance(shape, kind):
        yield shape
    elif hasattr(shape, 'geoms'):
        for part in shape.geoms:
            yield from items(part, kind)


def flat(coords):
    return [round(c, 2) for pair in coords for c in pair]


def build():
    raw = json.loads(gzip.decompress((ROOT / 'tools/data/getafe.json.gz').read_bytes()))
    city = json.loads((WORLD / 'city.json').read_text('utf-8'))
    area = box(*city['bounds']).difference(box(*city['airfield']))
    features = []
    parks = []
    for _, tags, pts in raw['ways']:
        if tags.get('access') in ('private','no'):
            continue
        category = None
        if tags.get('leisure') in ('park','garden') or tags.get('landuse') in (
                'grass','recreation_ground','forest','village_green') or tags.get('natural') == 'wood':
            category = 'park' if tags.get('leisure') == 'park' else 'garden'
        elif tags.get('leisure') == 'pitch':
            category = 'pitch'
        elif tags.get('landuse') in ('industrial','retail','commercial','education','construction'):
            category = 'campus' if tags['landuse']=='education' else 'business' if tags['landuse']!='construction' else 'plot'
        elif tags.get('landuse') in ('farmland','meadow','orchard','greenfield','farmyard'):
            category = 'field'
        elif tags.get('amenity') in ('school','college','hospital','university','kindergarten') and not tags.get('building'):
            category = 'campus'
        elif tags.get('amenity')=='parking' and tags.get('parking') not in ('underground','multi-storey'):
            category = 'carpark'
        elif tags.get('highway')=='pedestrian' and tags.get('area')=='yes':
            category = 'square'
        elif tags.get('leisure')=='playground':
            category = 'play'
        elif tags.get('natural')=='water' or tags.get('water') or tags.get('leisure')=='swimming_pool':
            category = 'water'
        if category and len(pts) >= 4 and pts[0] == pts[-1]:
            shape = Polygon(pts).buffer(0).intersection(area).simplify(.54)
            polygons = sorted(items(shape,Polygon),key=lambda p:-p.area)
            for i, poly in enumerate(polygons):
                if poly.area < (29 if category in ('square','carpark','water','play') else 80):
                    continue
                features.append([category, flat(list(poly.exterior.coords)[:-1])])
                if i == 0 and category == 'park' and tags.get('name'):
                    park = poly.representative_point()
                    parks.append([tags['name'],round(park.x,2),round(park.y,2),round(poly.area)])
            continue
        if tags.get('tunnel') in ('yes','building_passage') or tags.get('area') == 'yes':
            continue
        if tags.get('railway') == 'rail':
            category = 'rail'
        elif tags.get('highway') == 'cycleway':
            category = 'bike'
        elif tags.get('highway') in ('footway','path','steps'):
            category = 'walk'
        else:
            continue
        shape = LineString(pts).intersection(area).simplify(.39)
        for part in items(shape,LineString):
            if part.length >= 5.:
                features.append([category, flat(part.coords)])
    # Recover the painted direction and width from the same clipped game roads.
    roads = [e for e in city['edges'] if e[4] not in (3,4) and not e[6]]
    segments = [LineString([city['nodes'][e[0]],city['nodes'][e[1]]]) for e in roads]
    tree = STRtree(segments)
    signals = {tuple(s[2:4]) for s in city['signals']}
    stripes = []
    for point in city['crossings']:
        x,z = point
        i = int(tree.nearest(Point(point)))
        (u,v),(a,b) = segments[i].coords
        scale = (roads[i][2]-.18)/max(.01,segments[i].length)
        stripes.append([x,z,round((a-u)*scale,3),round((b-v)*scale,3),int((x,z) in signals)])
    parks.sort(key=lambda row:(-row[3],row[0]))
    result = dict(features=features, parks=parks, stripes=stripes)
    (WORLD/'detail.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(f"Map layers: {dict(Counter(f[0] for f in features))}, {len(parks)} names and {len(stripes)} crossings")


if __name__ == '__main__':
    build()
