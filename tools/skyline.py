"""Fit storeys, time periods and stepped rooflines to the game's OSM footprints.

Usage: python tools/skyline.py A.ES.SDGC.BU.28065.zip
The output consists of game profiles keyed only by OSM way. It excludes cadastral
identifiers, addresses, exact dates and original polygons. It is not survey data.
"""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

import shapely
from shapely import Polygon, STRtree, box

from cadastre import DATA, project

# Match the additional roof geometry to the extent of the detailed street study.
CORE = box(-366., -828., 556., 228.)
SKIP = {'no', 'roof', 'canopy', 'construction', 'ruins', 'greenhouse', 'bridge'}


def members(archive, suffix):
    with archive.open(next(p for p in archive.namelist() if p.endswith(suffix))) as f:
        for _, element in ET.iterparse(f):
            if element.tag.endswith('}featureMember'):
                yield element
                element.clear()


def era(year):
    if not year or not year[:4].isdigit():
        return 0
    n = int(year[:4])
    return 1 if n < 1958 else 2 if n < 1985 else 3 if n < 2003 else 4


def parts(source):
    with zipfile.ZipFile(source) as archive:
        styles = {}
        for element in members(archive, '.building.gml'):
            key = element.findtext('.//{*}localId')
            styles[key] = era(element.findtext('.//{*}dateOfConstruction//{*}beginning'))
        for el in members(archive, '.buildingpart.gml'):
            count = int(el.findtext('.//{*}numberOfFloorsAboveGround') or '0')
            if not 0 < count <= 22:
                continue
            key = el.findtext('.//{*}localId').partition('_part')[0]
            for patch in el.findall('.//{*}PolygonPatch'):
                def ring(part):
                    values = iter(map(float, part.text.split()))
                    return [project(x, z) for x, z in zip(values, values)]
                outer = patch.find('.//{*}exterior//{*}posList')
                holes = [ring(p) for p in patch.findall('.//{*}interior//{*}posList')]
                shape = Polygon(ring(outer), holes)
                if not shape.is_valid:
                    shape = shape.buffer(0)
                if shape.area > 5.:
                    yield shape, count, styles.get(key, 0)


def rooflines(poly, merged, floors):
    # Recesses in broad, mixed-height blocks: keep the original footprint
    # at street level. Upper floors are rendered as inset penthouses.
    if floors < 2 or poly.area < 120 or not CORE.contains(poly):
        return []
    for podium in range(1, floors):
        footprint = [s for s, n in merged if n > podium]
        if not footprint:
            continue
        top = shapely.union_all(footprint).buffer(.81, join_style='mitre')
        top = top.buffer(-.68, join_style='mitre').simplify(.68)
        top = top.intersection(poly).buffer(-.16, join_style='mitre')
        if not .34 < top.area / poly.area < .84:
            continue
        terraces = []
        for face in shapely.get_parts(top):
            if face.area < 47 or face.area / face.length < 1.18:
                continue
            face = face.simplify(.56)
            if face.geom_type != 'Polygon' or len(face.interiors):
                continue
            outline = [[round(x * 4) * .25, round(z * 4) * .25]
                       for x, z in list(face.exterior.coords)[:-1]]
            if Polygon(outline).is_valid:
                terraces.append(outline)
        if sum(Polygon(p).area for p in terraces) > poly.area * .33:
            return [podium, terraces]
    return []


def fit(source):
    records = list(parts(source))
    index = STRtree([v[0] for v in records])
    osm = json.loads(gzip.decompress((DATA / 'getafe.json.gz').read_bytes()))
    result = []
    stats = Counter()
    for key, tags, p in osm['ways']:
        if not tags.get('building') or tags['building'] in SKIP or len(p) < 3:
            continue
        poly = Polygon(p).buffer(0)
        if poly.area < 16:
            continue
        votes, periods, fragments = Counter(), Counter(), []
        for i in sorted(index.query(poly, predicate='intersects')):
            other, count, period = records[i]
            overlap = poly.intersection(other)
            if overlap.area < max(4., poly.area * .009):
                continue
            votes[count] += overlap.area
            periods[period] += overlap.area
            fragments.append((overlap, count))
        total = sum(votes.values())
        if total < poly.area * .47:
            continue
        # The upper quartile of covered area retains the street frontage
        # when rear service buildings occupy part of the same block.
        accum = 0.
        for n in sorted(votes):
            accum += votes[n]
            if accum >= total * .74:
                break
        floors = max(1, min(n, 18))
        period = periods.most_common(1)[0][0]
        if 'building:levels' in tags:
            stats['declared'] += 1
            if tags['building:levels'] != str(floors):
                stats['different'] += 1
        else:
            stats['filled'] += 1
        recesses = rooflines(poly, fragments, floors)
        if recesses:
            stats['stepped'] += 1
        result.append([key, floors, period, *recesses])
    print(len(result), 'game profiles', stats)
    print('periods', Counter(v[2] for v in result), 'floors', Counter(v[1] for v in result))
    dest = DATA / 'skyline.json.gz'
    dest.write_bytes(gzip.compress(json.dumps(result, separators=(',', ':')).encode(), mtime=0))


if __name__ == '__main__':
    fit(Path(sys.argv[1]))
