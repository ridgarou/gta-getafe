"""Candidate curb spaces for driveable, locally streamed parked vehicles."""
import math
import random
from collections import defaultdict

from shapely import Point, LineString, STRtree
from landmarks import Frame
from mesh import PAINT, ROAD, METAL
from streets import HILL

# The compact bay is instanced, including the two white corner ticks.
def register(cat):
    m=cat.register('parking_bay')
    m.rect(0,.0,0,2.127,6.12,'66666a',ROAD)
    m.rect(1.039,.014,0,.136,6.12,'ced0bc',PAINT)
    for s in (-1,1):
        m.rect(.658,.014,s*2.91,.713,.118,'e6e2d5',PAINT)
        m.rect(-.968,.014,s*2.91,.31,.118,'e6e2d5',PAINT)


def build(m):
    # Keep doors, lamps, pedestrian crossings, landmarks and the driving lanes free.
    posts=[]
    for name in ['lamp','lantern','bench','bollard','planter','bin','light0','light1','crossing',
                 'yield','shelter','bush','tree0','tree1','tree2','tree3','pine','palm','tree_pruned']:
        posts.extend(Point(x,z) for x,y,z,*_ in m.cat.instances[m.cat.names[name]])
    furniture=STRtree(posts)
    crossings=STRtree([Point(x,z) for x,z in m.crossings])
    special=STRtree([Point(x,z) for _,x,z,*_ in m.parked+m.points])
    taken=defaultdict(list)
    rng=random.Random(13712)
    m.parking=[]
    for k,(a,b,r,title,kind,oneway,circle) in enumerate(m.g.edges):
        if kind not in (0,2) or circle or r>5.1 or r<3.19 or title in ('Vía urbana','Autovía','Getafe'):continue
        if title.startswith(('M-','A-','R-','Carretera','Autovía','Autopista')):continue
        x,z=m.g.nodes[a]
        u,v=m.g.nodes[b]
        length=math.dist((x,z),(u,v))
        if length<34.1 or math.dist((x,z),HILL)<485.:continue
        if x>7920 or 270<x<1337 and 526<z<2700:continue
        angle=math.atan2(u-x,v-z)
        f=Frame(m,x,z,angle)
        for side in [1,-1]:
            if side<0 and (oneway or k%3==0):continue
            if rng.random()>.64:continue
            for j in range(13,int(length-11.),7):
                if rng.random()<.196:continue
                xx,zz=f.xy(-side*(r+.884),j)
                p=Point(xx,zz)
                if math.hypot(xx,zz)<88 or 419<xx<510 and -346<zz<-161:continue
                if len(crossings.query(p,predicate='dwithin',distance=r+3.46)):continue
                if len(special.query(p,predicate='dwithin',distance=9.16)):continue
                if len(m.g.lookup.query(p,predicate='dwithin',distance=r+.56)):continue
                if not len(m.walls.query(p,predicate='dwithin',distance=34.)):continue
                car=LineString([f.xy(-side*(r+.884),j+offset) for offset in (-1.76,1.76)])
                if len(m.walls.query(car,predicate='dwithin',distance=2.178)) or m.banks.intersects(car):continue
                if len(furniture.query(car,predicate='dwithin',distance=1.51)):continue
                gx,gz=int(xx//7),int(zz//7)
                if any(math.hypot(x0-xx,z0-zz)<6.99 for i in range(gx-1,gx+2)
                       for l in range(gz-1,gz+2) for x0,z0 in taken[i,l]):continue
                taken[gx,gz].append((xx,zz))
                yaw=angle+(math.pi if side>0 else 0)
                m.add('parking_bay',xx,.056,zz,yaw)
                if rng.random()<.83:
                    kind_id=rng.choice(['compact','compact','sedan','suv','coupe','moto','van'])
                    m.parking.append([kind_id,round(xx,2),round(zz,2),yaw,rng.choice([6,7,10,7,10,2,4,0,9,6])])
    print(len(m.parking),'streaming parking candidates')


def perales_signs(m):
    # S-500 signs face incoming traffic on the two approaches. Housing and the
    # L4/411 stop are placed relative to the actual edge of the road.
    for target,street in [((6695,-2135),'Carretera de San Martín de la Vega'),
                                  ((5660,-1915),'Calle Sierra Nevada')]:
        candidates=[]
        for i,e in enumerate(m.g.edges):
            if e[3]!=street:continue
            line=m.g.lines[i]
            if line.length<16:continue
            candidates.append((line.distance(Point(target)),i))
        if not candidates:continue
        _,idx=min(candidates)
        a,b,r,_,_,oneway,_=m.g.edges[idx]
        p,q=m.g.nodes[a],m.g.nodes[b]
        if not oneway and p[0]>q[0]:p,q=q,p
        yaw=math.atan2(p[0]-q[0],p[1]-q[1])
        half=Frame(m,(p[0]+q[0])*.5,(p[1]+q[1])*.5,yaw)
        f=Frame(m,*half.xy(r+2.831,0),yaw)
        if not m.free(f.x,f.z,2.21):continue
        for s in [-1,1]:f.cyl(s*1.231,0,0,.066,2.645,'a6a8a4',10,style=METAL)
        f.box(0,1.573,0,4.231,1.167,.113,'ede9d6')
        f.box(0,1.622,.057,4.133,1.069,.048,'991a1b')
        f.box(0,1.681,.081,4.017,.951,.047,'f7f5e7')
        f.label(0,2.142,.111,0,3.54,'PERALES DEL RÍO','272827',True)
    p,q=(6766.3,-2025.4),(6758.5,-1953.7)
    yaw=math.atan2(q[0]-p[0],q[1]-p[1])
    f=Frame(m,*p,yaw)
    g=Frame(m,*f.xy(-5.4,39.6),yaw+math.pi*.5)
    if m.free(g.x,g.z,1.193):
        m.add('shelter',g.x,.029,g.z,g.angle)
        g.sign(0,2.761,.68,0,3.999,.496,'187687','L4   411    PERALES')
        g.point('star',1.,1.62,'Amnistía Internacional')
