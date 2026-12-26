"""Raised green islands from closed roundabout cycles and two distinct monuments."""
import math
import networkx as nx
from shapely import Polygon
from mesh import GRASS, STONE, TILE, METAL, WATER, LAMP, rings
from landmarks import Frame
from surface import tube, oval
from plazas import jet
import barrios

# These locations already have purpose-built meshes and pools.
EXISTING=[(6770.7,-2076.7),(299.4,340.1),(1265.6,-2017.26)]


def ribbon(f):
    """The steel Lazo Azul stands over the elliptical fountain by the campus."""
    for j in range(64):
        def rim(i,r,h):
            a=math.tau*i/64
            return r*math.cos(a)*11.74,h,r*math.sin(a)*18.3
        f.quad(rim(j,1.,.207),rim(j+1,1.,.207),rim(j+1,.992,.63),rim(j,.992,.63),'b3a78d',STONE)
        f.quad(rim(j,.992,.63),rim(j+1,.992,.63),rim(j+1,.961,.63),rim(j,.961,.63),'d0c3ac',STONE,n=(0,1,0))
        f.tri((0,.584,0),rim(j+1,.967,.584),rim(j,.967,.584),'457c82',WATER,n=(0,1,0))
        if j%2==0:
            jet(f,rim(j,.886,.574),rim(j,.72,.584),.86+.41*math.sin(j*.5)**2,.048)
    f.parent.collider([f.xy(c*11.74,s*18.3)for c,s in rings(26,0)],.64)
    # Three chords and a triangulated web, all on the same loop in space.
    def centre(t):
        theta=math.pi*(1.9*t-.95)
        return 7.47*math.sin(1.47*theta),.63+23.4*math.cos(theta/1.9),1.81*math.sin(theta)
    def chord(j,k):
        t=j/32.
        x,h,z=centre(t)
        x0,h0,_=centre(t-.006)
        a=math.atan2(h-h0,x-x0)
        theta=math.tau*k/3+t*math.pi*1.35
        r=.77+.215*math.cos(t*math.tau)
        return x+r*math.cos(theta)*math.sin(a),max(.59,h-r*math.cos(theta)*math.cos(a)),z+r*math.sin(theta)
    for k in range(3):
        path=[chord(i,k)for i in range(33)]
        tube(f,path,.104,'8595a3',METAL,8,True)
        for i,p in enumerate(path):
            oval(f,p,(.155,.155,.155),'dde0d1',LAMP,8,4)
            tube(f,[p,chord(i,k+1)],.057,'56718a',METAL,6)
            if i<32:tube(f,[p,chord(i+1,k+1)],.055,'4f718e',METAL,6)
    for x,z in [(-13,6),(14,-7),(-10,-13),(10,13)]:
        f.plant(x,z,.83,'palm',.19)
        f.parent.add('bush',*f.pos(x+1.25,.25,z),0,1.3)
    f.point('star',-3.3,21.04,'Lazo Azul · Victoria Kent')


def obelisk(m):
    # Different site from the ribbon: the pedestrian square, 135 m to the SE.
    f=Frame(m,411.7,-1562.1,-.078)
    f.disk(0,.031,0,15.87,'b77d5e',48,TILE)
    f.rect(0,.048,0,10.62,10.62,'857f75',STONE)
    f.solid(0,0,2.52,2.52,.62,'797166',STONE)
    f.block(0,0,1.8,1.8,15.3)
    for j in range(4):
        def pt(i,b,y):
            return b*math.cos(i*math.pi*.5+.7854),y,b*math.sin(i*math.pi*.5+.7854)
        f.quad(pt(j+1,1.29,.62),pt(j,1.29,.62),pt(j,.42,14.61),pt(j+1,.42,14.61),'bc7067',STONE)
        f.tri(pt(j+1,.42,14.61),pt(j,.42,14.61),(0,15.38,0),'ca826d',STONE)
    for i in range(-4,5):
        x=i*4.3
        f.box(x,.01,-12.43,.17,3.8,.17,'583c2e',METAL)
        f.box(x,.01,-15.86,.17,3.8,.17,'583c2e',METAL)
        if i%2==0:
            f.box(x,.04,-14.12,1.49,.62,1.48,'92614b',STONE)
            f.plant(x,-14.,.8,'bush',.57)
        else:m.add('bench',*f.pos(x,.03,-13.93),f.angle)
    for i in range(5):f.box(0,3.77,-12.-i*1.04,35.86,.21,.157,'593c2a',METAL)
    for i in range(-21,22):f.box(i*.83,3.97,-14.06,.105,.093,4.52,'724832')
    f.point('star',4.72,10.41,'Obelisco de la plaza Victoria Kent')


def island(m,x,z,r):
    f=Frame(m,x,z)
    n=48 if r>15 else 32 if r>7 else 20
    f.cyl(0,.045,0,r,.157,'bfb8aa',n,r-.072,STONE)
    f.disk(0,.209,0,r-.37,'948c79',n,TILE)
    f.disk(0,.219,0,r-.75,'8d9554' if r>6 else 'b2a072',n,GRASS)
    # The outer edge stays out of the playable circulation lane.
    m.islands.append((x,z,r))
    if math.hypot(x-361,z+1688)<8:
        ribbon(Frame(m,364.3,-1688.5,.04))
        return
    if r<6:return
    tier=int(x*11+z*2)%4
    f.detail(1)
    if tier==0:
        f.disk(0,.227,0,r*.58,'bcaa89',n,25)
        f.cyl(0,.28,0,.12,7.63,'687171',8,.078,METAL)
        for a,b in rings(4,0.):
            f.box(.42*a,7.78,.42*b,.33,.31,.52,'efe3b8',LAMP)
    elif tier==1:
        f.disk(0,.228,0,r*.47,'bba88a',n,25)
        f.disk(0,.235,0,r*.39,'738142',n,GRASS)
    for i,(u,v) in enumerate(rings(min(13,max(5,int(r*.78))),.72)):
        k='bush' if tier!=3 or i%3 else 'cypress'
        m.add(k,*f.pos(u*r*.51,.21,v*r*.51),i*1.16,.83 if k=='cypress' else .82+.21*(i%3))


def build(m):
    g=nx.Graph()
    g.add_edges_from((a,b)for a,b,*t in m.g.edges if t[-1])
    for cycle in nx.cycle_basis(g):
        poly=Polygon([m.g.nodes[i] for i in cycle])
        if not poly.is_valid or poly.area<20:continue
        origin=poly.centroid
        x,z=origin.coords[0]
        if not poly.contains(origin) or any(math.hypot(x-u,z-v)<18. for u,v in EXISTING):continue
        if barrios.reserved(x,z) or m.relief.at(x,z)>.05:continue
        near=m.g.lookup.query(origin,predicate='dwithin',distance=.27*poly.length+8.)
        r=min(m.g.lines[i].distance(origin)-m.g.edges[i][2] for i in near)-.51
        if r<1.78 or len(m.walls.query(origin,predicate='dwithin',distance=r+.25)):continue
        island(m,x,z,min(r,41.))
    obelisk(m)
    print(len(m.islands),'additional raised roundabouts')
