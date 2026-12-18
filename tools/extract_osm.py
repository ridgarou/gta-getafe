"""Make the small Getafe input extract from Geofabrik's Madrid .osm.pbf.

© OpenStreetMap contributors, ODbL 1.0. No imagery, personal data or addresses.
Coordinates are local metres, +x east, +z south. Origin 40.3047, -3.731.
Usage: python tools/extract_osm.py madrid-latest.osm.pbf
"""
from pathlib import Path
import gzip
import json
import sys
import hashlib

import osmium as osm
import shapely
from shapely import Point, LineString, box
from shapely.ops import polygonize

OUT = Path(__file__).parent / "data" / "getafe.json.gz"
FIELDS = set("""building building:levels building:part building:material roof:shape roof:colour height name ref railway public_transport waterway natural water landuse leisure amenity place junction bridge tunnel area access highway lanes oneway layer surface boundary admin_level sport tourism historic building:colour""".split())
ROADS = set("""residential tertiary secondary primary motorway motorway_link trunk trunk_link primary_link secondary_link tertiary_link track pedestrian service living_street unclassified footway path steps cycleway busway""".split())
POINTS = {"tree", "fountain", "crossing", "traffic_signals", "station", "subway_entrance", "bus_stop", "monument", "statue", "memorial"}
AERODROME = box(324, 585, 1260, 2490)


def project(p):
    return round((p.lon + 3.731) * 85019, 1), round((40.3047 - p.lat) * 111041, 1)


def relevant(p):
    return p.valid() and -3.797 < p.lon < -3.55 and 40.225 < p.lat < 40.374


def keep_tags(tags):
    return {k:v for k,v in tags if k in FIELDS}


def extract(src):
    borders, districts, outlines = set(), [], set()
    lakes = {}
    for r in osm.FileProcessor(src, osm.osm.RELATION):
        if r.id == 7157531 and r.tags.get('water') == 'lake':
            # Los Lagos in Parque Alhóndiga is a multipolygon with two open ways.
            refs = [m.ref for m in r.members if m.type == 'w' and m.role == 'outer']
            lakes[r.id] = refs
            outlines.update(refs)
        if r.id == 345003:
            borders.update(m.ref for m in r.members if m.type == 'w')
        if (r.tags.get('admin_level') == '9' or r.tags.get('amenity') in ['university','hospital']
                or r.tags.get('leisure') == 'stadium') and 'name' in r.tags:
            refs = [m.ref for m in r.members if m.type == 'w' and m.role != 'inner']
            districts.append([r.tags['name'], refs])
            outlines.update(refs)
    if not borders:
        raise ValueError("This extract does not contain the municipality of Getafe")
    data = osm.FileProcessor(src).with_locations().with_filter(osm.filter.EntityFilter(osm.osm.WAY))
    lines = {}
    raw = []
    for w in data:
        if len(w.nodes) < 2:
            continue
        if w.id not in borders and not relevant(w.nodes[0].location):
            # River segments can start many kilometres upstream of the city.
            if w.tags.get('waterway') != 'river' or w.tags.get('name') != 'Río Manzanares':
                continue
        if 'military' in w.tags or w.tags.get('landuse') == 'military' or 'aeroway' in w.tags:
            continue
        if w.id in borders or w.id in outlines:
            lines[w.id] = [project(n.location) for n in w.nodes if n.location.valid()]
        t = keep_tags(w.tags)
        if not (t.get('highway') in ROADS or any(key in t for key in
                ('landuse','building','natural','amenity','leisure','waterway','place','water'))
                or t.get('railway') in ('rail','light_rail')):
            continue
        if t.get('access') in ('private','no') and 'highway' in t:
            continue
        if not (t.get('place') or 'highway' in t or 'waterway' in t or 'railway' in t or 'landuse' in t
                or t.get('amenity') in ('hospital','townhall','university','library','theatre','place_of_worship')
                or t.get('leisure') in ('park','stadium')):
            t.pop('name', None)
            t.pop('ref', None)
        pts = [project(n.location) for n in w.nodes if n.location.valid()]
        if len(pts) >= 2:
            raw.append((w.id,t,pts))
    city = max(polygonize(LineString(lines[k]) for k in sorted(borders)), key=lambda a:a.area)
    district_shapes = []
    for name,refs in districts:
        if not refs or not all(ref in lines for ref in refs):
            continue
        for shape in polygonize(LineString(lines[k]) for k in refs):
            if city.contains(shape.representative_point()):
                district_shapes.append([name, list(shape.simplify(1.2).exterior.coords)])
    # Keep streets which connect neighbourhoods just outside the administrative border.
    area = city.buffer(186).difference(AERODROME)
    shapely.prepare(area)
    shapely.prepare(AERODROME)
    ways = []
    for k,t,pts in raw:
        if t.get("waterway") == "river" and t.get('name') == 'Río Manzanares':
            if not area.intersects(LineString(pts)):
                continue
        elif not (area.contains(Point(pts[0])) or area.contains(Point(pts[-1]))):
            continue
        if AERODROME.intersects(LineString(pts)):
            continue
        ways.append([k,t,pts])
    water = []
    for k, refs in lakes.items():
        for lake in polygonize(LineString(lines[ref]) for ref in refs):
            water.append([k, list(lake.exterior.coords)])
    nodes = []
    source = osm.FileProcessor(src, osm.osm.NODE).with_filter(osm.filter.KeyFilter(
            'natural', 'highway', 'amenity', 'railway', 'historic'))
    for n in source:
        if not relevant(n.location) or not any(v in POINTS for k,v in n.tags):
            continue
        p = project(n.location)
        if not area.contains(Point(p)):
            continue
        t = keep_tags(n.tags)
        if t.get('railway') != 'station':
            t.pop('name', None)
            t.pop('ref', None)
        nodes.append([n.id,t,p])
    date = osm.io.Reader(src).header().get("osmosis_replication_timestamp")
    result = dict(credit="© OpenStreetMap contributors · https://www.openstreetmap.org/copyright",
                  licence="ODbL 1.0", timestamp=date, source_sha256=hashlib.sha256(Path(src).read_bytes()).hexdigest(),
                  perimeter=list(city.simplify(3.).exterior.coords), zones=district_shapes, ways=ways, nodes=nodes, lakes=water)
    OUT.write_bytes(gzip.compress(json.dumps(result,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
    print(date, len(ways), "ways,", len(nodes), "objects,", len(district_shapes), "districts or sites")
    print([a[0] for a in district_shapes])
    print(OUT, OUT.stat().st_size)


if __name__ == '__main__':
    extract(sys.argv[1])
