"""Turn the public INSPIRE building parts for Getafe into supplemental game volumes.

These are simplified, merged and resized architectural volumes. Raw GML,
addresses and parcel references are neither needed nor redistributed.
Usage: python tools/cadastre.py A.ES.SDGC.BU.28065.zip
"""
from collections import defaultdict, Counter
import gzip
import json
from pathlib import Path
import sys
import zipfile
import xml.etree.ElementTree as ET

import shapely
from pyproj import Transformer
from shapely import Polygon, STRtree, Point, box

DATA = Path(__file__).parent / 'data'
TR = Transformer.from_crs(25830, 4326, always_xy=True)


def project(x,y):
    lon,lat = TR.transform(x,y)
    return ((lon+3.731)*85019, (40.3047-lat)*111041)


def transform(src):
    osm = json.loads(gzip.decompress((DATA/'getafe.json.gz').read_bytes()))
    existing = [Polygon(p).buffer(0) for i,t,p in osm['ways']
                if 'building' in t and len(p)>3 and t['building'] not in ['no','roof','carport']]
    existing.append(box(196,361,1700,2559))
    nearby = STRtree(existing)
    volumes = defaultdict(list)
    with zipfile.ZipFile(src) as z:
        with z.open(next(s for s in z.namelist() if s.endswith('.buildingpart.gml'))) as f:
            for _,el in ET.iterparse(f):
                if not el.tag.endswith('}featureMember'):
                    continue
                count = int(el.findtext('.//{*}numberOfFloorsAboveGround') or '0')
                group = el.findtext('.//{*}localId').partition('_part')[0]
                if count>0:
                    for part in el.findall('.//{*}exterior//{*}posList'):
                        seq = iter(map(float,part.text.split()))
                        pts = [project(x,y) for x,y in zip(seq,seq)]
                        if len(pts)<4:
                            continue
                        footprint = Polygon(pts)
                        if footprint.area < 18:
                            continue
                        volumes[group].append((count,footprint.buffer(0)))
                el.clear()
    towers = []
    for group in volumes.values():
        # Merge podiums with the floors above. Omit small rooftop structures.
        floors = max([n for n,p in group if p.area>=65] or [1])
        surfaces = shapely.union_all([p for n,p in group if n>=max(1,floors-3)])
        for p in shapely.get_parts(surfaces):
            if p.area<46 or p.geom_type!='Polygon':
                continue
            if len(nearby.query(p.representative_point(),predicate='intersects')):
                continue
            clipped = p
            for index in nearby.query(p, predicate='intersects'):
                clipped = clipped.difference(existing[index].buffer(.65))
            if clipped.area < p.area*.67:
                continue
            for shape in shapely.get_parts(clipped.buffer(-.48,join_style='mitre')):
                if shape.geom_type!='Polygon' or shape.area<48:
                    continue
                shape = shape.simplify(1.3)
                rect = shape.minimum_rotated_rectangle
                if rect.area < shape.area*1.14:
                    shape = rect
                # Snap architectural bounds to a half-metre game grid.
                outline = [[round(x*2)*.5,round(y*2)*.5] for x,y in list(shape.exterior.coords)[:-1]]
                if len(outline)>2:
                    towers.append((min(floors,15),outline))
    encoded = json.dumps(towers,separators=(',',':')).encode()
    (DATA/'volumes.json.gz').write_bytes(gzip.compress(encoded,mtime=0))
    print(len(towers),"supplemental game volumes from DGC building geometry",Counter(n for n,pts in towers))


if __name__ == '__main__':
    transform(sys.argv[1])
