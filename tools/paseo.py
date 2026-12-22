"""Furniture for the pedestrian section of Calle Madrid and nearby squares.

The points along the street come from the same projected road graph used by
the game. Sails and planters are an interpretation of the municipal redesign.
"""
import math
import random

from shapely import LineString, Point
from botany import pipe, spray
from landmarks import Frame
from mesh import LAMP, METAL, STONE, BARK, tint, rings
from surface import blend, oval, tube

FLAGSTONE, FABRIC = 29, 40
CHROME = 'a4acac'
STEEL = '515458'
CANVAS = ('93954d','a1a561','969846','b7b474','858d4b')
OCHRE = 'ad8867'
IVORY = 'ded4c2'
GRANITE = '958e82'


def topiary(m):
    """Pruned crown, with a tier of short branches supporting the leaf sprays."""
    rng = random.Random(64)
    pipe(m,(0,-.12,0),(.04,1.34,.04),.16,.11,10)
    pipe(m,(.04,1.34,.04),(0,2.52,0),.11,.092,9)
    for j in range(10):
        a=j*2.399
        u,v=math.cos(a),math.sin(a)
        tip=(u*.74,2.87+rng.random()*.32,v*.74)
        pipe(m,(.018,1.94+.033*j,.03),tip,.061,.024)
        pipe(m,tip,(u*1.12,3.55,v*1.12),.028,.009,5)
    for j in range(94):
        a=j*2.39996
        u,v=math.cos(a),math.sin(a)
        h=(j+.13)/94.
        r=(1.-(2*h-1.)**2)**.36
        end=(u*r*1.38,2.84+h*2.22,v*r*1.38)
        start=(u*r*.89,2.39+h*1.11,v*r*.89)
        shade=tint('c0d395',rng.uniform(.83,1.09)*(.84+h*.2))
        spray(m,start,end,a+math.pi*.5+rng.uniform(-.42,.42),
              .93+.37*r,shade,j%2,rng.uniform(-.17,.17))


def bed(m):
    # Flush corten edging and perennials. The trunk is planted separately.
    for s in (-1,1):
        m.box(0,.01,s*.676,3.16,.26,.053,'895341',METAL)
        m.box(s*1.56,.01,0,.053,.26,1.34,'895341',METAL)
    m.box(0,.01,0,3.10,.198,1.306,'4d3728',BARK)
    rng=random.Random(384)
    for i in range(32):
        x,z=rng.uniform(-1.43,1.43),rng.uniform(-.59,.59)
        tone=rng.choice(['ab993c','798837','6a8637','37623f','9f9e48'])
        for j in range(13):
            a=j*2.394
            u,v=math.cos(a),math.sin(a)
            d=rng.uniform(.09,.27)
            h=.28+rng.uniform(.21,.62)*(1.26-2*d)
            m.tri((x-v*.042,.191,z+u*.042),(x+v*.042,.191,z-u*.042),
                  (x+u*d,h,z+v*d),tint(tone,rng.uniform(.82,1.2)),n=(u*.57,.78,v*.57))
        if i%2==0:
            pop=rng.choice(['dd7251','ae76a0','e6ae7b'])
            for j in range(3):
                u=x+rng.uniform(-.128,.128)
                m.cyl(u,.25,z,.012,.46,'717b46',4,.007)
                m.cyl(u,.67,z,.031,.083,pop,6,.053)


def planter(m):
    """A turned terracotta pot for the streets of the old town."""
    for y,h,r,rt,c in [(0,.089,.37,.38,'84513e'),(.089,.49,.38,.533,'a86243'),
                       (.579,.094,.556,.554,'ba724f'),(.673,.026,.55,.548,'713e2e')]:
        m.cyl(0,y,0,r,h,c,22,rt,STONE)
    m.disk(0,.701,0,.49,'403328',22)
    rng=random.Random(184)
    for i in range(63):
        a=i*2.4
        u,v=math.cos(a),math.sin(a)
        r=rng.uniform(.23,.64)
        h=1.47-.95*r*r
        for sign in (-1,1):
            m.tri((u*.12,.676,v*.12),(u*r+sign*.16*v,h-.17,v*r-sign*.16*u),
                  (u*(r+.09),h,v*(r+.09)),tint('456c2c',rng.uniform(.71,1.54)),n=(u*.6,.8,v*.6))
        if i%3==0:
            m.cyl(u*r,h-.04,v*r,.047,.118,'c23b56' if i%2==0 else 'df705d',6,.093)


def terrace(m, umbrella=True):
    """Cafe table with bent metal chairs, fabric ribs and a cup."""
    m.cyl(0,0,0,.282,.052,STEEL,14,.239,METAL)
    m.cyl(0,.044,0,.053,.67,STEEL,9,.042,METAL)
    m.cyl(0,.704,0,.498,.054,'74513e',20,.49)
    m.cyl(0,.746,0,.495,.026,'a97753',20)
    m.cyl(.233,.774,.125,.11,.016,IVORY,12)
    m.cyl(.233,.788,.125,.047,.078,'f5eddf',12,.064)
    m.disk(.233,.867,.125,.055,'442417',12)
    for s in (-1,1):
        center=s*.739
        m.box(center,.439,0,.424,.044,.443,'34393b',bottom=True)
        for t in (-1,1):
            for side in (-1,1):
                tube(m,[(center+.207*side,.0,.213*t),(center+.164*side,.456,.182*t)],
                     .018,CHROME,METAL,5)
            tube(m,[(center+s*.162,.449,t*.184),(center+s*.258,.876,t*.184)],
                 .021,CHROME,METAL,5)
        for j in range(4):
            m.box(center+s*(.195+.018*j),.61+.071*j,0,.031,.058,.415,'785544')
        for j in range(5):m.box(center+.082*j-.164,.483,0,.077,.013,.454,'855d46')
    if not umbrella:return
    m.cyl(0,.772,0,.043,2.06,STEEL,9,.032,METAL)
    m.cyl(0,2.829,0,.067,.067,CHROME,9,.05,METAL)
    cycle=rings(12,math.pi/12.)
    for j,(u,v) in enumerate(cycle):
        a,b=cycle[j-1]
        p,q=(1.61*u,2.24,1.61*v),(1.61*a,2.24,1.61*b)
        m.tri(p,q,(0,2.83,0),'ebddc2' if j%2 else 'decfb1',FABRIC)
        tube(m,[(0,2.78,0),p],.013,STEEL,METAL,5)
        m.quad(p,q,(q[0],2.103,q[2]),(p[0],2.103,p[2]),'957d62',FABRIC)


def register(catalogue):
    catalogue.register('tree_pruned',topiary)
    catalogue.register('flowerbed',bed)
    catalogue.register('bistro',terrace,False)


def sail(m,anchors,c,slack=.29):
    """Triangular membrane with curved tension edges and a shallow catenary."""
    centroid=tuple(sum(a[i] for a in anchors)/3 for i in range(3))
    pts=[blend(a,centroid,.083) for a in anchors]
    def pt(i,j,n=8):
        u,v=i/n,j/n
        w=1-u-v
        weights=[u,v,w]
        # Draw edges inwards, toward the opposite support.
        curved=[t-.097*t*(1-t)+.194*weights[(k+1)%3]*weights[(k+2)%3]
                for k,t in enumerate(weights)]
        x,y,z=[sum(a[k]*b for a,b in zip(pts,curved)) for k in range(3)]
        return (x,y-slack*(3*(u*v+u*w+v*w)),z)
    n=8
    for i in range(n):
        for j in range(n-i):
            a,b,d=pt(i,j),pt(i+1,j),pt(i,j+1)
            m.tri(a,b,d,c,FABRIC)
            if i+j<n-1:m.tri(b,pt(i+1,j+1),d,c,FABRIC)
    for path in [[pt(i,0) for i in range(n+1)],[pt(0,i) for i in range(n+1)],
                 [pt(i,n-i) for i in range(n+1)]]:
        tube(m,path,.024,tint(c,.73),FABRIC,5)
    for a,b in zip(anchors,pts):
        tube(m,[a,b],.017,STEEL,METAL,5)
        tube(m,[blend(a,b,.41),blend(a,b,.68)],.035,CHROME,METAL,6)


def shopping_street(m):
    graph=m.g
    # Order the pedestrian edges from Plaza de la Constitución to General Palacio.
    segments=[(graph.nodes[a],graph.nodes[b]) for a,b,r,name,kind,*_ in graph.edges
              if name=='Calle Madrid' and kind==3]
    coords=sorted(set(p for e in segments for p in e),key=lambda p:-p[1])
    if len(coords)<2:return
    path=LineString(coords)
    def place(t,d=0):
        p=path.interpolate(t)
        q=path.interpolate(min(t+.08,path.length))
        a=math.atan2(q.x-p.x,q.y-p.y)
        return p.x+math.cos(a)*d,p.y-math.sin(a)*d,a

    def clear(x,z,room):
        if not m.free(x,z,room):return False
        for i in graph.lookup.query(Point(x,z),predicate='dwithin',distance=4.68):
            if graph.edges[i][3]!='Calle Madrid' and graph.lines[i].distance(Point(x,z))<room+2.7:
                return False
        return True

    # Granite paving and warm transverse courses. Leave the centre unobstructed.
    for a,b in segments:
        m.focus(*a)
        m.strip(*a,*b,.081,12.21,'d7d0bc',FLAGSTONE)
        for k in (-1,1):
            m.strip(*a,*b,.084,.162,'9c9688',STONE,k*2.37)
            m.strip(*a,*b,.087,.033,'514e47',METAL,k*2.37)
            m.strip(*a,*b,.085,.383,'bb9979',FLAGSTONE,k*3.89)
        m.disk(a[0],.08,a[1],5.98,'d7d0bc',20,FLAGSTONE)
    for t in range(5,int(path.length)-5,5):
        x,z,a=place(t)
        f=Frame(m,x,z,a)
        f.detail(1)
        for s in (-1,1):
            f.rect(s*3.49,.092,0,3.66,.362,OCHRE,FLAGSTONE)
            f.rect(s*2.37,.093,1.1,.19,.414,'666359',METAL)
            for i in range(6):f.rect(s*2.37,.097,.96+i*.053,.145,.028,'34373b',METAL)

    sockets=[]
    rng=random.Random(2891)
    for i,t in enumerate(range(8,int(path.length)-13,10)):
        side=1 if i%2 else -1
        for d in [3.69,3.25,2.81]:
            x,z,a=place(t,d*side)
            if clear(x,z,.49):break
        else:continue
        h=6.01+(i%4)*.48
        f=Frame(m,x,z,a)
        f.cyl(0,.081,0,.154,.195,'a7a5a0',14,.156,METAL)
        f.cyl(0,.223,0,.095,h-.097,CHROME,12,.068,METAL)
        f.cyl(0,h-.107,0,.096,.134,STEEL,10,.095,METAL)
        f.cyl(0,h+.127,0,.088,.041,'c4c6c6',10,.062,METAL)
        if i%2==1 or i%5==0:
            f.box(-side*.288,4.92,0,.666,.075,.149,STEEL,METAL,bottom=True)
            f.box(-side*.578,4.928,0,.625,.102,.31,CHROME,METAL,bottom=True)
            f.box(-side*.578,4.894,0,.578,.045,.276,'fff7db',LAMP,bottom=True)
            m.lights.append((x,z))
        sockets.append((i,(x,h,z)))
        for shift in (-4.65,5.08):
            u,v,b=place(t+shift,side*(3.46+rng.uniform(-.1,.24)))
            if not clear(u,v,1.31):continue
            if shift>0:
                m.add('flowerbed',u,.087,v,b+math.pi*.5,.92)
                m.plant(u,v,rng.uniform(.859,1.027),'tree_pruned',.115)
            elif i%3==1:
                m.add('bistro',u,.103,v,b+math.pi*.5,.945)
                u2,v2,b2=place(t+shift-2.44,side*3.48)
                if clear(u2,v2,1.08):m.add('bistro',u2,.103,v2,b2+math.pi*.5,.915)
            else:
                m.add('bench',u,.093,v,b-side*math.pi*.5,.91)
        if i%7==3:
            f.focus(0,0,1)
            for k in [-1,1]:
                f.label(0,2.72,k*.066,math.pi if k<0 else 0,.832,'CALLE MADRID')
            f.box(0,2.53,0,1.134,.366,.129,'24425c',bottom=True)
    for (i,p),(j,q),(k,r) in zip(sockets,sockets[1:],sockets[2:]):
        if k-i!=2 or i%8 in (5,6):continue
        m.focus(q[0],q[2])
        sail(m,(p,q,r),CANVAS[i%len(CANVAS)])
    m.points.append(('star',-25.4,-147.1,'Calle Madrid'))
