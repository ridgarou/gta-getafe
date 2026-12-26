"""Visible street enclosures in the K13 world. Geometry simplified for play.

Preserve public paths, road clearances, existing monuments and spawn sites.
No real aerodrome infrastructure is read. That piece uses the game's own
fictional rectangular flying club, with wide openings for street and runway.
"""
import math
from collections import Counter
import shapely
from shapely import STRtree, Point, Polygon, LineString, box
from shapely.ops import substring

from landmarks import Frame
from streets import unpack, AIRFIELD, HILL, TOWN, STADIUM
from mesh import BRICK, STONE, METAL, CEMENT, LAMP
from decks import segment, WALL, MESH, PARK, HEDGE, CLUB

HEIGHT={WALL:1.75,MESH:1.96,PARK:2.08,HEDGE:1.27,CLUB:2.32}
KIND={'wall':WALL,'retaining_wall':WALL,'hedge':HEDGE,'fence':MESH}


def pieces(shape):
    if shape.is_empty:return
    if shape.geom_type=='LineString':yield shape
    elif hasattr(shape,'geoms'):
        for item in shape.geoms:yield from pieces(item)


def protect(m):
    # Clip each boundary against its local keep-outs. This also cuts doors at
    # mapped footways and openings at both ends of raised crossings.
    block=[ln.buffer(r[2]+1.62,quad_segs=4) for ln,r in zip(m.g.lines,m.g.edges)]
    for k,t,p in m.g.ways:
        if len(p)<2:continue
        if t.get('highway') in ('path','steps','footway','cycleway') and t.get('tunnel')!='yes':
            block.append(LineString(p).buffer(2.07,quad_segs=3))
        elif t.get('railway')=='rail':
            block.append(LineString(p).buffer(2.3,quad_segs=3))
    for areas,r in [(m.points,6.8),(m.parked,6.4),(m.parking,3.98)]:
        for _,x,z,*_ in areas:block.append(Point(x,z).buffer(r,quad_segs=4))
    for x,z,*_ in m.metros:block.append(Point(x,z).buffer(7.7))
    for x,z in m.crossings:block.append(Point(x,z).buffer(6.7,quad_segs=5))
    for x,z,r in [(*TOWN,81.),(*HILL,507.),(*STADIUM,103.),(1632.,-1128.,48.),
                  (465.,-253.,82.),(5876.,-2124.,70.),(364.,-1688.,37.),(411.,-1562.,33.)]:
        block.append(Point(x,z).buffer(r))
    for x,z,r in m.islands:block.append(Point(x,z).buffer(r+.81,quad_segs=5))
    for x,z,u,v,y1,y2,h,k in m.boundaries:
        if max(y1,y2)<2.13:block.append(LineString([(x,z),(u,v)]).buffer(2.8))
    # Keep takeoff, recovery and all entrances to the fictional club generous.
    block.extend([box(744,535,826,651),box(735,2450,826,2529),box(697,2466,737,2515),
                  box(288,1199,352,1257),box(1250,1544,1291,1592)])
    return STRtree(block)


def gate(m):
    f=Frame(m,771.,560.,math.pi)
    # Freestanding signs flank the entrance so even tall service vehicles fit.
    for s in (-1,1):
        x=15.4*s
        f.solid(x,0,6.9,.55,2.1,'bcb8ae',CEMENT)
        f.sign(x,1.53,.39,0,6.31,.78,'334860','AEROCLUB     K13','fff0c4',True)
        f.sign(x,.67,.39,0,6.31,.68,'d9d4c6','GETAFE    ·    ACCESO','2c3546')
        f.box(x,2.14,0,7.23,.099,.78,'465664',METAL)
        f.box(x-s*3.13,2.24,0,.24,.31,.23,'ffbc69',LAMP)
        for j in range(3):
            f.cyl(x-s*(5.83+.85*j),.094,1.41,.109,.8,'364555',10)
            f.cyl(x-s*(5.83+.85*j),.731,1.41,.113,.087,'efc778',10)


def section(m,a,b,kind):
    x,z=a
    u,v=b
    w=math.hypot(u-x,v-z)
    if w<.64:return
    h=HEIGHT[kind]
    f=Frame(m,(x+u)*.5,(z+v)*.5,math.atan2(z-v,u-x))
    f.detail(1)
    if kind==WALL:
        brick=int(x+z)%4!=0
        f.box(0,.01,0,w,h-.078,.262,'ae7156' if brick else 'aea796',BRICK if brick else CEMENT)
        f.box(0,h-.07,0,w,.093,.37,'c1b6a2',STONE)
    elif kind==HEDGE:
        f.box(0,.02,0,w,h,.51,'6d8134',6)
        f.box(0,.015,0,w,.27,.68,'aea587',STONE)
    else:
        park=kind==PARK
        club=kind==CLUB
        paint='515d56' if park else '5d696d' if club else '767d74'
        y=.44 if park else .37 if club else .146
        f.box(0,.012,0,w,y,.33 if park else .217,'b4a693' if park else 'aaa69b',STONE)
        f.quad((-w/2,y,0),(w/2,y,0),(w/2,h-.065,0),(-w/2,h-.065,0),
               paint,50 if park else 51,n=(0,0,1))
        f.box(0,h-.109,0,w,.084,.085,paint,METAL)
        f.box(0,y+.024,0,w,.063,.078,paint,METAL)
        posts=max(1,math.ceil(w/(5.2 if park else 4.12)))
        key='park_pier' if park else 'club_stile' if club else 'mesh_stile'
        for j in range(posts+1):
            m.add(key,*f.pos((j/posts-.5)*w,0.,0.),f.angle)
    segment(m,(x,.02,z),(u,.02,v),h,kind)


def register(catalog):
    f=catalog.register('park_pier')
    f.box(0,0,0,.377,2.281,.403,'caba9e',STONE)
    f.box(0,2.27,0,.482,.149,.523,'d8ceb6',STONE)
    f.box(0,0,0,.469,.611,.51,'b5a689',STONE)
    for name,height in [('mesh_stile',1.98),('club_stile',2.38)]:
        f=catalog.register(name)
        f.box(0,.016,0,.082,height,.083,'526269',METAL)
        f.box(0,height-.06,0,.118,.121,.121,'7b8080',METAL)


def build(m):
    data=unpack('boundaries.json.gz')
    blocked=protect(m)
    existing=[]
    radius=Counter()
    def clip(line,kind):
        polys=list(blocked.geometries.take(blocked.query(line)))
        if kind!=CLUB:
            for i in m.walls.query(line,predicate='dwithin',distance=.62):
                polys.append(m.walls.geometries[i].buffer(.62,quad_segs=3))
        if polys:
            line=line.difference(shapely.union_all(polys))
        for piece in pieces(line):
            if piece.length<4.2:continue
            # Continuous enclosures get additional walk-in gaps even when the
            # source did not have a pedestrian entrance tagged.
            length=146. if kind==CLUB else 72. if kind==PARK else 92.
            for j in range(0,math.ceil(piece.length),int(length)):
                stop=min(j+length-(8. if kind==CLUB else 4.2),piece.length)
                if stop-j<3.12:continue
                cut=substring(piece,j,stop).simplify(.273)
                if cut.geom_type!='LineString':continue
                pairs=list(cut.coords)
                for a,b in zip(pairs,pairs[1:]):
                    section(m,a,b,kind)
                    radius[kind]+=math.dist(a,b)
    # Use the known limits of the public gardens. Railings and new openings
    # are an interpretation, not a claim that proposed works are complete.
    for i,typ,p in data['parcels']:
        outline=LineString(p)
        clip(outline,PARK if typ=='park' else MESH)
        existing.append(outline.buffer(3.41,quad_segs=3))
    prior=STRtree(existing)
    for i,typ,p in data['barriers']:
        line=LineString(p)
        # Exclude tiny courtyards, isolated field boundaries and interior walls.
        if line.is_ring and line.length<83.:continue
        if line.length<36. and typ in ('wall','retaining_wall'):continue
        if not len(m.g.lookup.query(line,predicate='dwithin',distance=19.)):continue
        overlap=prior.query(line)
        if len(overlap):line=line.difference(shapely.union_all(prior.geometries.take(overlap)))
        for p in pieces(line):
            if p.length>3.1:clip(p,KIND[typ])
    club=box(*AIRFIELD).buffer(-6.,join_style='mitre')
    clip(LineString(club.exterior.coords),CLUB)
    gate(m)
    print('Enclosures in metres:',{k:round(r) for k,r in radius.items()})
