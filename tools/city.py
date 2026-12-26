"""Compile the offline world from the Getafe extract. Run with tools/requirements-map.txt."""
from collections import defaultdict
import json
import math
import random
from pathlib import Path
import time

import shapely
from shapely import Point, Polygon, STRtree, box, LineString
from mesh import *
from streets import Plan, BOUNDS, START, TOWN, AIRFIELD, AREAS, HILL, STADIUM, CROP, pair
from architecture import buildings, fill, ground_polygon, shapes, EARTH, GRANITE, PLASTER, FLAGSTONE, TARMAC
from landmarks import Frame
from relief import Relief
from sanctuary import build_cerro
from districts import district_landmarks
from civic import civic_landmarks
from arenas import coliseum, ring
from props import Catalogue
from paseo import shopping_street
from plazas import plazas
import barrios
import crossings
import footbridges
import glorietas
import parking
import boundaries

ROOT=Path(__file__).resolve().parents[1]/'world'
ASPHALT='626268'
WALK='beb29e'
PAVING='c79077'
CURB='dbd7c6'
LINE='f0efe2'
BANK=19.
SKYLINE=3


class City(Model):
    def __init__(self):
        super().__init__(152)
        self.g=Plan()
        self.cat=Catalogue()
        self.relief=Relief()
        self.labels=[]
        self.hits=[]
        self.polygons=[]
        self.parked=[]
        self.garages=[]
        self.metros=[]
        self.points=[]
        self.parks=[]
        self.lights=[]
        self.ramps=[]
        self.bridges=[]
        self.decks=[]
        self.promenades=[]
        self.boundaries=[]
        self.islands=[]
        self.rng=random.Random(28901)
        self.choose=self.rng.choice
        self.rnd=self.rng.uniform
        self.meadows=[]
        self.lakes=[Polygon(pts) for k,pts in self.g.raw['lakes']]
        self.banks=shapely.union_all([self.g.river.buffer(BANK+1.5),*[q.buffer(.73) for q in self.lakes]])
        shapely.prepare(self.banks)
        self.trees=defaultdict(list)
        self.map_hues=[]

    def add(self,name,x,y,z,yaw=0,s=1):
        self.cat.add(name,x,y+self.relief.at(x,z),z,yaw,s)

    def strip(self,x,z,xx,zz,y,width,c,style=0,off=0):
        length=math.hypot(xx-x,zz-z)
        if length<.01:return
        if abs(.5*(x+xx)-3955)>505+length*.5 or abs(.5*(z+zz)+415)>505+length*.5:
            return super().strip(x,z,xx,zz,y,width,c,style,off)
        u,v=(z-zz)/length,(xx-x)/length
        a,b=off+width*.5,off-width*.5
        points=[(x+u*a,z+v*a),(xx+u*a,zz+v*a),(xx+u*b,zz+v*b),(x+u*b,z+v*b)]
        self.relief.above(self,points,y,c,style)

    def disk(self,x,y,z,r,c,steps=12,style=0):
        if self.relief.at(x,z)<.005:return super().disk(x,y,z,r,c,steps,style)
        pts=[(x+r*a,z+r*b) for a,b in rings(steps,0)]
        self.relief.above(self,pts,y,c,style)

    def collider(self,pts,h):
        self.polygons.append(([round(t,2) for pt in pts for t in pt],round(h,2)))

    def label(self,x,y,z,yaw,w,title,color='fff1cc',long=False):
        self.labels.append((x,y,z,yaw,w,title,color,long))

    def plant(self,x,z,s=1,kind=None,y=.033):
        kind=kind or self.choose(('tree0','tree0','tree1','tree2','tree3','pine'))
        self.add(kind,x,y,z,self.rnd(0,6.28),s)
        self.trees[int(x//6),int(z//6)].append((x,z))

    def free(self,x,z,r=1.):
        p=Point(x,z)
        return not (len(self.walls.query(p,predicate='dwithin',distance=r))
                    or self.banks.contains(p) or math.dist((x,z),TOWN)<5.61)

    def try_plant(self,x,z,s=1,kind=None,gap=3.55):
        if math.dist((x,z),TOWN)<26.1 or math.dist((x,z),HILL)<170:return
        if barrios.reserved(x,z) or (-25<x<-10 and -267<z<-246):return
        if 125<x<141 and 76<z<89:return  # West door of La Magdalena
        if 442<x<500 and -329<z<-178:return
        if math.hypot(x-1302.,z+2257.)<14.:return
        if math.dist((x,z),STADIUM)<94 or math.hypot(x-1632,z+1128)<44:return
        if not self.free(x,z,.85*s):return
        if hasattr(self,'bridge_paths') and len(self.bridge_paths.query(Point(x,z),predicate='dwithin',distance=2.6+s)):return
        for i in range(math.floor(x/6)-1,math.floor(x/6)+2):
            for j in range(math.floor(z/6)-1,math.floor(z/6)+2):
                if any((u-x)**2+(v-z)**2<gap**2 for u,v in self.trees.get((i,j),())):return
        q,idx=self.g.nearest((x,z))
        if math.dist(q,(x,z))<self.g.edges[idx][2]+.16:return
        self.plant(x,z,s,kind)

    def car(self,kind,x,z,yaw=0,color=-1):

        self.parked.append([kind,x,z,yaw,color])

    def ground(self):
        for x in range(-3400,14500,256):
            for z in range(-4070,5150,256):
                self.focus(x+128,z+128)
                self.rect(x+128,-.093,z+128,256,256,'bfaf72',FIELD)
        # Fill urban ground beneath the roads with paved courtyards.
        for points in self.g.districts.values():
            ground_polygon(self,Polygon(points).buffer(0),-.063,'b5a796',CEMENT)
        for k,t,p in self.g.ways:
            if len(p)<3 or not (t.get('landuse') or t.get('natural') or t.get('leisure')
                      or t.get('highway') or t.get('amenity') or t.get('railway') or t.get('water')):continue
            street=t.get('highway')
            if street in ['path','footway','cycleway','steps'] and t.get('area')!='yes' or t.get('railway')=='rail':
                if t.get('tunnel')=='yes' or k in footbridges.SPANS:continue
                rail=t.get('railway')=='rail'
                shade='867865' if rail else 'a15343' if street=='cycleway' else 'b69e73' if street=='path' else 'c3b4a0'
                for a,b in zip(p,p[1:]):
                    self.focus((a[0]+b[0])/2,(a[1]+b[1])/2)
                    self.strip(*a,*b,.004 if rail else .012,3.8 if rail else 1.98,shade,EARTH if rail or street=='path' else TILE)
                    if rail:
                        for off in (-.81,.81):self.strip(*a,*b,.012,.12,'544e48',METAL,off)
                continue
            if len(p)<4 or p[0]!=p[-1]:continue
            land=t.get('landuse')
            sport=t.get('leisure')
            nature=t.get('natural')
            g=None
            if sport=='stadium':continue
            if land in ['farmland','farmyard','meadow','greenfield','orchard']:
                g=(-.072,self.choose(['afa059','cebb75','b58848','afad58','a89451']),FIELD)
            elif land in ['industrial','commercial','retail','residential','education'] or t.get('amenity')=='hospital':
                g=(-.046,'b7aa93' if land=='residential' else 'aea8a0',CEMENT)
            elif sport in ['park','garden','playground'] or land in ['forest','grass','flowerbed','recreation_ground'] or nature in ['wood','scrub','grassland']:
                g=(-.027 if land=='forest' or nature else -.011,self.choose(['899853','8e9d54','98a254','98a55f']),GRASS)
            elif t.get('amenity')=='parking':g=(-.009,'787777',ROAD)
            elif sport in ['pitch','track']:
                g=(-.004,'b47e62' if t.get('sport') in ['tennis','basketball'] else '568d60',GRASS)
            elif t.get('water') or nature=='water' or sport=='swimming_pool':
                g=(-.002,'42867d' if sport!='swimming_pool' else '409caa',WATER)
            elif street=='pedestrian' and t.get('area')=='yes':
                g=(.076 if k==93651763 else .051,'c5afa1' if k!=93651763 else 'ded1bf',FLAGSTONE if k==93651763 else TILE)
            if not g:continue
            shape=Polygon(p)
            if not shape.is_valid:shape=shape.buffer(0)
            if not CROP.intersects(shape):continue
            shape=shape.intersection(CROP).simplify(.34)
            for part in shapes(shape):
                if part.area<4:continue
                ground_polygon(self,part,*g)
                self.map_hues.append((list(part.exterior.coords),g[2]))
                if g[2]==GRASS and sport!='pitch' and part.area>50:
                    self.meadows.append((part,land=='forest' or nature=='wood'))
        for water in self.lakes:
            shore=list(water.exterior.coords)
            ground_polygon(self,water,.016,'427c71',WATER)
            self.map_hues.append((shore,WATER))
            for a,b in zip(shore,shore[1:]):
                self.focus(*a)
                self.strip(*a,*b,.025,.621,'cab798',STONE)
            rim=water.buffer(3.13,quad_segs=4)
            loop=list(rim.exterior.coords)
            for a,b in zip(loop,loop[1:]):
                self.focus(*a)
                self.strip(*a,*b,.022,2.52,'d0b183',EARTH)
            for i in range(0,int(rim.length),28):
                p=rim.exterior.interpolate(i)
                q=rim.exterior.interpolate(i+.28)
                self.add('bench',p.x,.026,p.y,math.atan2(q.y-p.y,p.x-q.x),.96)
            self.points.append(('star',-999.,45.,'Los Lagos · Parque Alhóndiga'))
        self.relief.draw(self)
        # Distant, muted profile of the Guadarrama skyline to the north.
        for i in range(140):
            x=-5600+i*180
            z=-4600+self.rnd(-380,80)
            self.focus(x,z,SKYLINE)
            self.cyl(x,-15,z,self.rnd(440,940),self.rnd(120,400),'8897a5',9,72)

    def roads(self):
        g=self.g
        circles={i for a,b,*_,ring in g.edges if ring for i in (a,b)}
        for p in g.nodes:
            if g.graph.degree[p]==0:continue
            width,title,kind,oneway,circle=max((g.graph[p][n]['info'] for n in g.graph[p]),key=lambda v:v[0])
            self.focus(*p)
            # Round joins leave the lane centre continuous through a curve.
            if kind!=4:self.disk(p[0],.024,p[1],width+2.42,'b8aa9a',10,TILE)
            self.disk(p[0],.041,p[1],width,'bd966e' if kind in (3,4) else ASPHALT,10,
                      EARTH if kind==4 else TILE if kind==3 else ROAD)
        for k,(a,b,r,name,kind,oneway,circle) in enumerate(g.edges):
            x,z=g.nodes[a]
            xx,zz=g.nodes[b]
            length=math.dist((x,z),(xx,zz))
            u,v=(xx-x)/length,(zz-z)/length
            self.focus((x+xx)/2,(z+zz)/2)
            major=kind==2
            def pos(t,s=0):
                return x+u*t-v*s,z+v*t+u*s
            def line(t,end,offset,w,c=LINE,h=.063,style=PAINT):
                if end>t:self.strip(*pos(t),*pos(end),h,w,c,style,offset)
            if kind!=4:
                line(0,length,0,2*r+(5.83 if kind==3 else 4.84),'b8aa9a',.023,TILE)
            if kind in (3,4):
                line(0,length,0,2*r,'b99772' if kind==4 else 'c39782',.04,EARTH if kind==4 else TILE)
                if kind==3:
                    for side in (-1,1):
                        line(0,length,r*.61*side,.35,'a89d96',.049,GRANITE)
            else:
                line(0,length,0,r*2,ASPHALT,.042,22 if major else 21)
            if length<3:continue
            low=(min(length*.5,5.75) if g.graph.degree[g.nodes[a]]>=3 else 0.)
            high=length-(min(length*.5,5.75) if g.graph.degree[g.nodes[b]]>=3 else 0.)
            if kind not in [3,4]:
                self.detail(1)
                for side in (-1,1):
                    line(low,high,side*(r+.09),.18,CURB,.058,CEMENT)
                    line(low,high,side*(r-.04),.116,'423f3e',.047,ROAD)
                    if major or r>3.85:line(low,high,side*(r-.32),.127)
                if r>3.52 and not circle and (not oneway or major):
                    for j in range(math.ceil(low),int(high-1.),8):
                        line(j,min(j+3.46,high),0,.136)
                        if r>=6.3 and oneway:
                            line(j,min(j+3.46,high),-r*.49,.111)
                            line(j,min(j+3.46,high),r*.49,.111)
                if not circle and length>19 and kind in (0,2):
                    for near,sign,t in [(a,-1,6.52),(b,1,length-6.52)]:
                        if near not in circles or sign<0 and oneway:continue
                        px,pz=pos(t,sign*(r+.644))
                        if self.free(px,pz,.317):
                            self.add("yield",px,.045,pz,math.atan2(-u*sign,-v*sign))
            if length<12 or kind==4:continue
            if kind==3 and name=='Calle Madrid':continue
            if 312<x<572 and -1251<z<-1060:continue
            old=kind==3 and math.hypot(x+76,z+68)<1095
            for side in (-1,1):
                yaw=math.atan2(side*v,-side*u)
                for j in range(8 if side==1 else 21,int(length-5),28 if old else 33):
                    f,h=pos(j,side*(r+.77 if not old else r-.55))
                    if -27<f<-6 and -266<h<-244:continue
                    if math.dist((f,h),TOWN)<22 or not self.free(f,h,.28):continue
                    self.add('lantern' if old else 'lamp',f,.035,h,yaw,1.05 if major else .96)
                    self.lights.append((f,h))
                    if kind==3 and old and length>33:
                        fx,fz=pos(j-2.56,side*(r-.46))
                        if self.free(fx,fz,.65):self.add('planter',fx,.061,fz,yaw,.89)
                    if self.rnd(0,1)<.54 and r<5.7:
                        fx,fz=pos(j-3.74,side*(r+.94))
                        if self.free(fx,fz,.69):self.add(self.choose(['bench','bin','bollard']),fx,.02,fz,yaw)
                if length>28 and kind in (0,2,3) and r<5.7:
                    for j in range(14,int(length-6),13 if major else 19):
                        if self.rnd(0,1)>.55:continue
                        f,h=pos(j,side*(r+1.42))
                        self.try_plant(f,h,self.rnd(.68,1.08),'tree'+str(k%4),5.2)
            if kind==3 and old and length>24:
                f,h=pos(length*.51,(r-.63)*(1 if k%2 else -1))
                if math.hypot(f-136.,h-81.)>14.1 and self.free(f,h,1.38):self.add('table',f,.06,h,math.atan2(u,v),.75)

        crossings.build(self)

    def river(self):
        coords=list(self.g.river.coords)
        prior=None
        for i,(x,z) in enumerate(coords):
            a=coords[max(0,i-1)]
            b=coords[min(i+1,len(coords)-1)]
            mag=math.dist(a,b)
            u,v=(b[0]-a[0])/mag,(b[1]-a[1])/mag
            self.focus(x,z)
            def pos(off,h):
                return x-v*off,h,z+u*off
            row=[pos(r,h) for r,h in [(-27.,.01),(-BANK,.119),(-BANK+.49,.033),(BANK-.49,.033),(BANK,.119),(27.,.01)]]
            if prior:
                for j in range(len(row)-1):
                    self.quad(prior[j],row[j],row[j+1],prior[j+1],
                              '488c88' if j==2 else 'b6976e' if j in (1,3) else '8b9954',
                              WATER if j==2 else EARTH if j in (1,3) else GRASS,n=(0,1,0))
            prior=row
            for sign in (-1,1):
                if not i%2:
                    for j in range(4):
                        px,_,pz=pos(self.rnd(21.,39.)*sign,0)
                        tx,tz=px+self.rnd(-6,6),pz+self.rnd(-6,6)
                        if all(math.dist((tx,tz),p)>37.3 for p,n,a_ in self.g.docks):
                            self.try_plant(tx,tz,self.rnd(.68,1.42),self.choose(['tree0','tree1','tree2','bush']))
                    px,_,pz=pos(19.2*sign,0)
                    self.add('stones',px,.01,pz,self.rnd(0,6.2),self.rnd(.51,1.34))
        for i in self.g.lookup.query(self.g.river,predicate='intersects'):
            ln=self.g.lines[i]
            p=ln.intersection(self.g.river)
            if p.geom_type!='Point':continue
            e=self.g.edges[i]
            a,b=ln.coords
            u,v=(b[0]-a[0])/ln.length,(b[1]-a[1])/ln.length
            x,z=p.x,p.y
            width=e[2]+(1.76 if e[2]<5 else .91)
            self.bridges.append((x,z,u,v,width))
            f=Frame(self,x,z,math.atan2(u,v))
            for j in range(-1,2):
                start,finish=[(-91,-38),(-38,38),(38,91)][j+1]
                low,high=[(.066,6.42),(6.42,6.42),(6.42,.066)][j+1]
                w=width
                def stripe(a,b,h,c,mat=0):
                    f.quad((a,low+h,start),(a,high+h,finish),(b,high+h,finish),(b,low+h,start),c,mat)
                stripe(-w,w,0,ASPHALT,ROAD)
                stripe(-w,w,-.77,'6a5d53',CEMENT)
                for side in (-1,1):
                    p0,p1=side*(w-.29),side*w
                    for y in (0.,.85):stripe(p0,p1,y,'dfddcb')
                    stripe(side*(w-1.02),side*(w-.84),.024,LINE)
                    f.quad((p1,low-.79,start),(p1,low+.2,start),(p1,high+.2,finish),(p1,high-.79,finish),'a79e8b',CEMENT)
                    for k in range(start,finish,4):
                        f.box(p0,low+(high-low)*(k-start)/(finish-start),k,.14,.95,.15,'697071')
                for k in range(start,finish-4,9):
                    h=low+(high-low)*(k-start)/(finish-start)
                    dh=(high-low)*4/(finish-start)
                    f.quad((-.088,h+.028,k),(-.088,h+.028+dh,k+4),(.088,h+.028+dh,k+4),(.088,h+.028,k),LINE)
            for s in (-1,1):
                f.box(0,0,s*34,width*1.6,6.,3.55,'b8ab96',CEMENT)
        for i,(p,n,angle) in enumerate(self.g.docks):
            frame=Frame(self,*p,angle)
            frame.box(-24,.12,0,22.,.19,5.8,'b5885f',PLASTER)
            for x in range(-34,-12):
                frame.box(x,.307,0,.98,.043,5.75,self.choose(['b58159','ac845e','c09169','bd8953']))
            for sign in (-1,1):
                for j in range(4):frame.cyl(-15-6*j,.0,2.77*sign,.14,.95,'8b6445',10)
            frame.car('boat',-11.28,0,math.pi if i!=1 else 0,i+1)
            frame.point('dock',-24,0,'Embarcadero '+['de Perales','del Manzanares','de la Aldehuela'][i])
            frame.sign(-28,2.27,-3.02,0,4.6,.68,'305365','RÍO MANZANARES')
            for offset in (-1,1):frame.box(-28+1.79*offset,0,-3.02,.12,2.27,.12,'483b35')

    def plants(self):
        for key,t,p in self.g.raw['nodes']:
            if t.get('natural')=='tree':
                self.try_plant(*p,self.rnd(.73,1.24),'tree'+str(key%4),2.52)
        for part,forest in self.meadows:
            x,z,xx,zz=part.bounds
            shapely.prepare(part)
            n=min(600,math.ceil(part.area/(95. if forest else 174.)))
            for _ in range(n):
                p=(self.rnd(x,xx),self.rnd(z,zz))
                if not shapely.contains_xy(part,*p):continue
                kind='pine' if forest or math.dist(p,HILL)<310 else None
                self.try_plant(*p,self.rnd(.56,1.42),kind)
        # Grass belongs in open ground, never on a road, a paved plaza or
        # under an open arcade. Keep all random draws independent of filtering.
        hardscape=STRtree([Polygon(p) for p,k in self.map_hues if k not in (FIELD,GRASS)])
        for _ in range(10500):
            x,z=self.rnd(2430,13350),self.rnd(-3300,4460)
            if self.free(x,z,.65):
                yaw,size=self.rnd(0,6.3),self.rnd(.83,2.3)
                pt=Point(x,z)
                on_road=any(self.g.lines[i].distance(pt)<self.g.edges[i][2]+2.1
                            for i in self.g.lookup.query(pt,predicate='dwithin',distance=18.))
                indoors=5830<x<5920 and -2185<z<-2062
                if not (indoors or on_road or barrios.reserved(x,z)
                        or len(hardscape.query(pt,predicate='dwithin',distance=.8))):
                    self.add('fieldgrass',x,-.045,z,yaw,size)
                if self.rnd(0,1)<.19:self.try_plant(x,z,self.rnd(.59,1.41),self.choose(['pine','bush','tree1','tree2']),6.)

    def landmarks(self):
        Frame(self,-103.95,-72.07,1.34948).council()
        Frame(self,-85.3,-57.9).square()
        for x,z,s,kind in [(-85.9,-72.9,1.31,'palm'),(-79.3,-82.6,1.04,'palm'),
                            (-103.9,-50,1.1,'tree1'),(-86.8,-68.5,.51,'palm'),
                            (-90.4,-61.1,.94,'tree2'),(-68.1,-54.4,.9,'tree3'),
                            (-70.1,-68.9,.86,'tree0'),(-99.6,-55,.45,'palm')]:
            self.plant(x,z,s,kind,.08)
            self.focus(x,z)
            self.disk(x,.086,z,.94,'685a4b',16,EARTH)
        for x,z in [(-91.86,-52.67),(-89.8,-80.2),(-71.6,-73.8),(-97.6,-45.6)]:
            self.add('squarelight',x,.078,z,.43)
            self.lights.append((x,z))
        for x,z,yaw in [(-87.2,-75,1.3),(-82.3,-49.7,2.86),(-69,-63.7,-1.7),(-73,-77,.28),(-95.5,-60,1.86)]:
            self.add('bench',x,.082,z,yaw)
        for i in range(5):self.add('bollard',-68.74-i*2.15,.077,-52.24+1.05*i,.13)
        district_landmarks(self)
        civic_landmarks(self)
        shopping_street(self)
        plazas(self)
        barrios.landmarks(self)
        footbridges.build(self)
        glorietas.build(self)
        parking.perales_signs(self)
        coliseum(self)
        ring(self)
        f=Frame(self,580.,800.)
        f.airfield()
        f.stunts()
        for z in [806,1036,1772,2002,2232]:
            self.focus(786,z)
            self.rect(786,.026,z,54,231,'474a4d',ROAD)
            for offset in (-24,24):self.rect(786+offset,.041,z,.3,230,WHITE)
            for j in range(-5,6):self.rect(786,.045,z+21*j,.55,10,WHITE)
        build_cerro(self)
        # Include the hand-built solids when placing vegetation, service signs and parking.
        self.walls=STRtree([Polygon(zip(p[::2],p[1::2])) for p,h in self.polygons])
        self.points.extend([('star',-853,-875,'Hospital Universitario'),('star',361,-1601,'Universidad Carlos III')])


    def side(self,point,offset=1.5,width=1.6,minimum=9,forward=False):
        """Find a nearby free position that follows the direction of the actual street."""
        ks=self.g.lookup.query(Point(point),predicate='dwithin',distance=142)
        best=None
        score=1e10
        for i in ks:
            ln=self.g.lines[i]
            w=self.g.edges[i][2]
            if ln.length<minimum:continue
            u,v=(ln.coords[1][0]-ln.coords[0][0])/ln.length,(ln.coords[1][1]-ln.coords[0][1])/ln.length
            r=min(ln.length-minimum*.39,max(minimum*.39,ln.project(Point(point))))
            for t in (r,ln.length*.5,ln.length-minimum*.39,minimum*.39):
                c=ln.interpolate(t)
                for s in (1,-1):
                    x,z=c.x-s*(w+offset)*v,c.y+s*(w+offset)*u
                    dist=math.dist(point,(x,z))+(19 if self.g.edges[i][4]==2 else 0)
                    if dist>=score or not self.free(x,z,width):continue
                    if any(math.dist((x,z),(q[1],q[2]))<8.4 for q in self.parked):continue
                    if not all(self.free(x+u*k,z+v*k,width*.66) for k in (-minimum*.32,minimum*.32)):continue
                    score=dist
                    yaw=math.atan2(-u*s,-v*s) if forward else math.atan2(v*s,-u*s)
                    best=(round(x,2),round(z,2),round(yaw,5))
        if best is None:raise ValueError(('No open site',point))
        return best

    def services(self):
        for p in [(-354,-80),(-1200,1642),(-174,-2037),(2593,-732),(4362,-1390),
                  (6348,-1789),(2585,1813),(593,3505),(2301,-1607)]:
            x,z,yaw=self.side(p,2.31,2.72,10.)
            f=Frame(self,x,z,yaw)
            f.rect(0,.085,0,7.61,4.18,'777971',CEMENT)
            for s in [-1,1]:
                f.box(3.41*s,.06,-1.73,.31,5.,.28,'40494a')
                f.box(3.41*s,2.47,-1.57,.23,1.8,.11,'59f4bd',NEON)
                f.rect(3.41*s,.13,0,.15,3.61,'ffc559')
            f.sign(0,5.,-1.6,0,7.72,1.23,'173e4b','TALLER    K13','5ae8c2',True)
            f.sign(0,5.,-1.89,math.pi,7.72,1.23,'173e4b','TALLER    K13','5ae8c2')
            self.garages.append((x,z))
            self.points.append(('garage',x,z,'Taller K13'))
        for code,p,paint in [('van',(2461,-512),7),('taxi',(-239,-586),1),('bus',(-281,-562),2),
                              ('ambulance',(-871,-835),7),('moto',(-97,-18),3),('bike',(-75,-92),6),
                              ('fire',(2564,710),4),('forklift',(2685,1684),5),('compact',(-146,-102),2),('sedan',(-43,6),4),('pickup',(2713,716),1),('truck',(2677,1706),2),
                              ('coupe',(336,-1427),4),('police',(-226,-449),7),('suv',(-255,-587),5)]:
            self.car(code,*self.side(p,-.04,1.58,17 if code in ['bus','truck'] else 8.3,True),paint)
        # Sparse permanent vehicles. The driving AI adds moving vehicles around the player.
        for i,(tag,title,x,z,col,family) in enumerate(AREAS):
            if tag in ['base','cerro','centro']:continue
            for j in range(3):
                point=(x+self.rnd(-128,128),z+self.rnd(-128,128))
                try:site=self.side(point,-.05,1.31,7.12,True)
                except ValueError:continue
                choices=('truck','pickup','van','compact','moto') if family in ['factory','tech'] else ('coupe','compact','sedan','suv','bike','moto')
                self.car(self.choose(choices),*site,self.rng.randrange(8))

    def build(self):
        start=time.monotonic()
        for step in (buildings,City.ground,City.roads,City.landmarks,City.river,City.plants,City.services,parking.build,boundaries.build):
            step(self)
            print(f'{time.monotonic()-start:.1f} s  {step.__name__}  {sum(b.count for b in self.buffers.values()):,} vertices',flush=True)
        self.serialize(ROOT/'city.k13')
        self.cat.save(ROOT)
        foliage=[idx for key,idx in self.cat.names.items()
                 if key.startswith("tree") or key in ("palm","pine","cypress","bush")]
        data=dict(foliage=foliage,signals=self.signals,crossings=self.crossings,bounds=BOUNDS,areas=AREAS,nodes=self.g.nodes,edges=self.g.edges,
            districts=self.g.districts,perimeter=self.g.boundary,river=list(self.g.river.coords),
            lakes=[list(lake.exterior.coords) for lake in self.lakes],
            bank=BANK,docks=self.g.docks,hill=HILL,terrain=self.relief.data,airfield=AIRFIELD,spawn=START,sport=TOWN,
            polygons=self.polygons,bridges=self.bridges,labels=self.labels,hits=self.hits,
            decks=self.decks,promenades=self.promenades,boundaries=self.boundaries,islands=self.islands,
            parking=self.parking,parked=self.parked,garages=self.garages,stations=self.metros,points=self.points,
            lights=[(x,z,self.relief.at(x,z)) for x,z in self.lights],ramps=self.ramps)
        def clean(v):
            if isinstance(v,float):return round(v,4)
            if isinstance(v,(list,tuple)):return [clean(i) for i in v]
            if isinstance(v,dict):return {k:clean(i) for k,i in v.items()}
            return v
        with open(ROOT/'city.json','w',encoding='utf-8') as f:json.dump(clean(data),f,ensure_ascii=False,separators=(',',':'))
        print(f'{len(self.polygons)} colliders · {len(self.labels)} signs · {len(self.parked)} parked vehicles')
        from atlas import bake
        bake(self,ROOT)
        import map_details
        map_details.build()


if __name__=='__main__':
    City().build()
