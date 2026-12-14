"""Street network of Getafe compiled from a local ODbL extract.

Spatial coordinates are metres. This module is only used at build time.
"""
from collections import Counter
import gzip
import json
import math
from pathlib import Path

import networkx as nx
import numpy as np
from shapely import LineString, Point, Polygon, STRtree, box, line_merge, MultiLineString
from shapely.ops import substring

ROOT=Path(__file__).parent
DATA=ROOT/'data'
BOUNDS=(-2830,-3510,13840,4560)
CROP=box(*BOUNDS)
ROAD_CROP=CROP.buffer(-8)
# Game aeroclub and stunt course. Its layout is entirely invented.
AIRFIELD=(310,554,1272,2510)
TOWN=(-78.4,-61.5)
START=(-75.91,-60.4)
HILL=(3955.7,-414.4)
STADIUM=(1363,-2335)
# The coordinates give playable reference points, not cadastral centroids.
AREAS=[
    ('centro','Centro',-82,-66,'e7a573','old'),
    ('alhondiga','La Alhóndiga',-513,-350,'ec9571','brick'),
    ('isidro','San Isidro',-145,307,'efa974','old'),
    ('sector','Sector 3',-1416,1380,'eac272','house'),
    ('buena','Buenavista',-1899,489,'d7d882','modern'),
    ('bercial','El Bercial',-489,-2176,'a7ce8c','modern'),
    ('margas','Las Margaritas',342,-1428,'f8c983','brick'),
    ('juan','Juan de la Cierva',962,-664,'e79463','brick'),
    ('norte','Getafe Norte',1191,-1910,'a2c694','modern'),
    ('molinos','Los Molinos',2443,-1531,'91caae','modern'),
    ('perales','Perales del Río',6364,-1991,'afe1b6','village'),
    ('casar','El Casar',1756,-1523,'c9c78e','modern'),
    ('cerro','Cerro de los Ángeles',3956,-414,'98bd73','park'),
    ('base','Base Aérea',738,1399,'81a8bd','base'),
    ('angeles','Los Ángeles',2465,-500,'98bace','factory'),
    ('marcos','San Marcos',2756,730,'83a8bf','factory'),
    ('olivos','Los Olivos',4054,-1452,'8fcac4','factory'),
    ('carpet','La Carpetania',2617,1744,'88adca','tech'),
    ('lomo','El Lomo',1749,2978,'8cb3c2','factory'),
    ('tecno','TecnoGetafe',394,3362,'6cb0c7','tech'),
    ('andalucia','Área Empresarial Andalucía',1919,3729,'95b2cc','factory'),
    ('culebro','Arroyo Culebro',2889,4179,'96bc89','factory'),
    ('aldea','La Aldehuela',10967,104,'b8ce8e','village'),
    ('mezquitas','Las Mezquitas',-637,-1440,'a3bbce','factory'),
    ('kelvinator','Zona Kelvinator',-129,-1095,'e49764','modern'),
    ('roson','El Rosón',-286,-1228,'d2ab82','modern'),
    ('gavilanes','Los Gavilanes',4103,2606,'98bace','factory'),
    ('salobral','El Salobral',4318,-2096,'83a8bf','factory'),
    ('adaro','Sur Adaro',1861,166,'b0b892','factory'),
    ('ampliacion','Ampliación de Los Olivos',4615,-1380,'a8c0ce','factory'),
    ('cla','Centro Logístico de Abastecimiento',2730,3005,'6db295','factory'),
    ('prado','Prado Acedinos',-1785,3133,'bdaf7a','factory')
]
ZONE_NAMES={'Sector III':'sector',**{z[1]:z[0] for z in AREAS}}
ROADS={'motorway':6.05,'trunk':5.2,'primary':5.05,'secondary':4.64,'tertiary':4.57,
       'unclassified':3.93,'residential':3.64,'living_street':3.1,'pedestrian':3.8,'track':2.84,'service':2.81,
       'busway':3.1}
FALLBACK={'track':'Camino rural','service':'Vía de servicio','motorway':'Autovía','pedestrian':'Zona peatonal'}
def unpack(name):
    return json.loads(gzip.decompress((DATA/name).read_bytes()))

def area_at(x,z):
    return min(AREAS,key=lambda d:(x-d[2])**2+(z-d[3])**2)

def pair(p):
    return (round(float(p[0]),2),round(float(p[1]),2))

def road_width(t):
    k=t['highway']
    n=t.get('lanes','')
    w=3.63 if k.endswith('_link') else ROADS[k]
    if n.isdigit() and k!='pedestrian':
        w=min(8.5,max(w,int(n)*1.61+.28))
    return round(w,2)

def path_type(t):
    k=t.get('highway','')
    return (3 if k=='pedestrian' else 4 if k=='track' else
            2 if k in ['motorway','trunk','primary','secondary','tertiary'] or k.endswith('_link')
            else 1 if k=='service' else 0)

def split_line(shape,step=117):
    a=tuple(shape[0])
    for pt in shape[1:]:
        b=tuple(pt)
        length=math.dist(a,b)
        n=math.ceil(length/step)
        for i in range(1,n):yield pair((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n))
        yield b
        a=b

class Plan:
    def __init__(self):
        d=unpack("getafe.json.gz")
        self.raw=d
        self.ways=d["ways"]
        self.boundary=d['perimeter']
        self.districts={ZONE_NAMES[k]:p for k,p in d['zones'] if k in ZONE_NAMES}
        self.city=Polygon(self.boundary)
        self.river=self._river()
        self.graph=nx.Graph()
        self._roads()
        self._index()
        self._aeroclub()
        self._index()
        self._docks()
        self._index()

    def _river(self):
        sections=[p for i,t,p in self.ways if t.get('waterway')=='river' and t.get('name')=='Río Manzanares']
        line=line_merge(MultiLineString(sections)).intersection(CROP)
        if line.geom_type=='MultiLineString':line=max(line.geoms,key=lambda s:s.length)
        if line.coords[0][0]>line.coords[-1][0]:line=line.reverse()
        pts=list(line.simplify(1.4).coords)
        pts=[pts[0],*split_line(pts,30)]
        return LineString(pts)

    def _roads(self):
        paths=[]
        count=Counter()
        for i,t,p in self.ways:
            k=t.get('highway','')
            if k not in ROADS and not k.endswith('_link'):continue
            if t.get('area')=='yes' or t.get('access')=='no':continue
            if k=='service' and not t.get('name') and LineString(p).length<27:continue
            width=road_width(t)
            title=t.get('name') or t.get('ref') or FALLBACK.get(k,'Vía urbana')
            one=t.get('oneway') in ('yes','1','-1') or t.get('junction')=='roundabout'
            if t.get('oneway')=='-1':p=p[::-1]
            path=[tuple(q) for q in p]
            if not all(BOUNDS[0]+8<x<BOUNDS[2]-8 and BOUNDS[1]+8<z<BOUNDS[3]-8 for x,z in path):
                clipped=LineString(p).intersection(ROAD_CROP)
                if clipped.is_empty or clipped.geom_type!='LineString':continue
                path=[pair(q) for q in clipped.coords]
            if k=='track' and LineString(path).distance(self.river)<22.4:continue
            count.update(set(path))
            paths.append((path,(width,title,path_type(t),int(one),int(t.get('junction')=='roundabout'))))
        for path,info in paths:
            start=0
            for i in range(1,len(path)):
                if i==len(path)-1 or count[path[i]]>1:
                    piece=LineString(path[start:i+1]).simplify(.72)
                    if piece.length>.08:
                        pts=list(piece.coords)
                        self._add([pts[0],*split_line(pts)],info)
                    start=i
        # The playable network must be fully connected. This removes isolated
        # private car parks, incomplete ways and stubs outside the map edge.
        groups=sorted(nx.connected_components(self.graph),key=len,reverse=True)
        print("Components:",[len(g) for g in groups[:6]])
        self.graph.remove_nodes_from(set(self.graph)-groups[0])

    def _add(self,pts,info):
        for a,b in zip(pts,pts[1:]):
            if a==b:continue
            self.graph.add_edge(a,b,info=info,first=a,weight=math.dist(a,b))

    def _index(self):
        self.nodes=list(self.graph)
        self.ids={p:i for i,p in enumerate(self.nodes)}
        self.edges=[]
        self.lines=[]
        for a,b,data in self.graph.edges(data=True):
            if a!=data['first']:a,b=b,a
            self.edges.append((self.ids[a],self.ids[b],*data['info']))
            self.lines.append(LineString((a,b)))
        self.lookup=STRtree(self.lines)

    def nearest(self,p):
        i=self.lookup.nearest(Point(p))
        shape=self.lines[i]
        at=shape.interpolate(shape.project(Point(p)))
        return pair(at.coords[0]),i

    def link(self,p,point,title,width=3.3,kind=1,via=()):
        pos,i=self.nearest(p)
        edge=self.edges[i]
        a,b=self.nodes[edge[0]],self.nodes[edge[1]]
        if math.dist(pos,a)<3:pos=a
        elif math.dist(pos,b)<3:pos=b
        else:
            self.graph.remove_edge(a,b)
            self._add([a,pos,b],edge[2:])
        path=[pos,*via,point]
        self._add([pos,*split_line(path)],(width,title,kind,0,0))
        self._index()

    def _aeroclub(self):
        self.link((814,355),(769,1110),'Acceso al aeroclub',5.7,0,[(771,533)])
        self.link((614,2780),(735,1939),'Camino de la Aviación',4.5,0,[(730,2480)])
        self._add([(769,1110),(735,1194),(735,1305),(735,1405),(735,1509),(735,1607),
                   (735,1714),(735,1817),(735,1939)],(4.5,'Paseo del Aire',1,0,0))

    def _docks(self):
        self.docks=[]
        for near in [(6243,-2470),(7933,-1924),(11120,-228)]:
            p=self.river.interpolate(self.river.project(Point(near)))
            dist=self.river.project(p)
            a=self.river.interpolate(dist-10)
            b=self.river.interpolate(dist+10)
            angle=math.atan2(b.x-a.x,b.y-a.y)
            normal=(-math.cos(angle),math.sin(angle))
            p=pair(p.coords[0])
            self.docks.append((p,normal,angle))
            coast=pair((p[0]+normal[0]*35,p[1]+normal[1]*35))
            q,i=self.nearest(coast)
            # Keep the access to this invented pier on the same bank.
            if LineString((q,coast)).intersects(self.river):
                normal=(-normal[0],-normal[1])
                self.docks[-1]=(p,normal,angle+math.pi)
                coast=pair((p[0]+normal[0]*35,p[1]+normal[1]*35))
                q,i=self.nearest(coast)
            if math.dist(q,coast)>31:
                self.link(coast,coast,'Embarcadero del Manzanares',2.93,4)

    def describe(self):
        print(len(self.nodes),'vertices',len(self.edges),'streets',round(sum(line.length for line in self.lines)*.001,1),'km')
        print('Manzanares',round(self.river.length),'m',self.docks)
        for area,name,x,z,_,_ in AREAS:
            q,i=self.nearest((x,z))
            print(name,round(math.dist((x,z),q)),q,self.edges[i][3])
        print("Corridor crossings",len(self.lookup.query(self.river,predicate='intersects')))


if __name__=='__main__':
    Plan().describe()
