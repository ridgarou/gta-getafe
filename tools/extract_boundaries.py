"""Selective ODbL supplement to getafe.json.gz, from the very same PBF.

Usage: python tools/extract_boundaries.py madrid.osm.pbf
Only the geometry and type of longer walls, fences, hedges and selected public
open spaces are kept. No site names, security infrastructure or access tags.
"""
from pathlib import Path
import gzip
import json
import hashlib
import sys

import osmium as osm
import shapely
from shapely import Polygon, LineString, box

from extract_osm import project, relevant, AERODROME
from streets import unpack, AIRFIELD, DATA

OUT=DATA/'boundaries.json.gz'
PARKS={28070464,28539709,90056205,263696720}


def extract(src):
    city=unpack('getafe.json.gz')
    if hashlib.sha256(Path(src).read_bytes()).hexdigest()!=city['source_sha256']:
        raise ValueError('Rebuild getafe.json.gz from this extract first')
    area=Polygon(city['perimeter']).buffer(6.)
    omitted=AERODROME.union(box(*AIRFIELD)).buffer(35.)
    shapely.prepare(area)
    shapely.prepare(omitted)
    ways=osm.FileProcessor(src).with_locations().with_filter(
        osm.filter.EntityFilter(osm.osm.WAY)).with_filter(osm.filter.KeyFilter(
            'barrier','landuse','leisure','amenity'))
    barriers=[]
    parcels=[]
    for w in ways:
        t=w.tags
        kind=t.get('barrier')
        land=t.get('landuse')
        space='park' if w.id in PARKS else 'plot' if land in ('construction','brownfield') else None
        if not space and kind not in ('wall','retaining_wall','fence','hedge'):continue
        if len(w.nodes)<2 or not relevant(w.nodes[0].location):continue
        if 'military' in t or 'aeroway' in t or land=='military':continue
        pts=[project(n.location) for n in w.nodes if n.location.valid()]
        if len(pts)<2:continue
        line=LineString(pts)
        if not area.intersects(line) or omitted.intersects(line):continue
        if space and line.is_ring and len(pts)>3:
            if space=='park' or 550<Polygon(pts).area<38000:
                parcels.append((w.id,space,list(line.simplify(.65).coords)))
        if kind in ('wall','retaining_wall','fence','hedge') and line.length>=28.:
            barriers.append((w.id,kind,list(line.simplify(.34).coords)))
    result={k:city[k] for k in ('timestamp','credit','source_sha256','licence')}
    result.update(barriers=barriers,parcels=parcels)
    OUT.write_bytes(gzip.compress(json.dumps(result,ensure_ascii=False,separators=(',',':')).encode(),mtime=0))
    print(len(barriers),'outlines,',len(parcels),'public areas and plots,',OUT.stat().st_size,'bytes')


if __name__=='__main__':
    extract(sys.argv[1])
