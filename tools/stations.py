"""Street entrances and station buildings, from the public station footprints."""
import math
from landmarks import Frame
from mesh import *
from surface import tube

IVORY='e0e3de'
STEEL='65727e'
TRACK='343938'
PALE='a5adae'
GLAZING='316178'
NAVY='123c83'
LEMON='d8aa4f'
PAVING=29

# Geometry below replaces the plain volumes. In particular platforms are not houses.
RAIL_FOOTPRINTS={118461531,117610298,117610322,119566038,119566039,118583252,118583270,1583380026,
                 880002496,432334552,1337931302,1257156144,455331846,455331847,320914924,
                 118455872,117789481,1263534613,1188092039,1257156143,1175933871}


def entrance(f,x,z,name,main=True):
    """E opens the network at any marked entrance. The map shows one label per station."""
    u,v=f.xy(x,z)
    f.parent.metros.append((round(u,2),round(v,2),name))
    if main:f.point('metro',x,z,name)


def doors(f,x,z,w,h):
    f.box(x,.02,z,w,h,.14,'233b49',GLASS)
    for i in range(5):f.box(x+w*(i*.25-.5),.03,z+.11,.068,h,.076,PALE)
    for y in (.16,h-.18):f.box(x,y,z+.13,w,.16,.11,STEEL)
    for y in (1.34,1.51):f.box(x,y,z+.16,w,.047,.03,IVORY)
    for d in (-1,1):f.box(x+.15*d,.78,z+.21,.043,.59,.071,IVORY)


def fan(m,x,z,a,rx,depth,base,slope,panels,central):
    """Elliptical glazed wall with a roof that rises across the long diameter."""
    f=Frame(m,x,z,a)
    def point(theta,off,high):
        u=(rx+off)*math.cos(theta)
        return u,base+slope*u+high,-(depth+off)*math.sin(theta)
    def at(theta,off,y):
        u,_,v=point(theta,off,0.)
        return u,y,v
    hull=[]
    for i in range(panels):
        t=i*math.pi/panels
        t1=(i+1)*math.pi/panels
        p,q=point(t,0.,0.),point(t1,0.,0.)
        u,v=p[0],p[2]
        hull.append(f.xy(u,v))
        if i==panels-1:hull.append(f.xy(q[0],q[2]))
        a0=at(t,0.,.05)
        a1=at(t1,0.,.05)
        f.quad(a0,a1,q,p,GLAZING,GLASS)
        f.box(u,.01,v,.12,p[1],.17,'223946')
        f.quad(at(t,.1,.03),at(t1,.1,.03),at(t1,.1,.51),at(t,.1,.51),LEMON if central else STEEL)
        for j in range(1,7 if central else 4):
            h=j*(1.82 if central else 1.49)
            if h>min(p[1],q[1])-.21:continue
            f.quad(at(t,.084,h),at(t1,.084,h),at(t1,.084,h+.078),at(t,.084,h+.078),'233d48')
        f.quad(point(t,1.42,.02),point(t1,1.42,.02),point(t1,1.42,.66),point(t,1.42,.66),IVORY,METAL)
        f.tri((0,base+.66,0),point(t,1.41,.66),point(t1,1.41,.66),PALE,METAL,n=(-slope,.99,0))
        f.quad(p,q,point(t1,1.42,.02),point(t,1.42,.02),'767c7d',METAL,n=(0,-1,0))
    f.parent.collider(hull,base+abs(slope)*rx)
    # Flat street face and continuous aluminium cap.
    for j in range(panels):
        u=rx*(j*2/panels-1)
        v=u+2*rx/panels
        h=base+u*slope
        k=base+v*slope
        f.quad((u,0,0),(v,0,0),(v,k,0),(u,h,0),GLAZING,GLASS)
        f.box(u,.01,.06,.085,h,.13,'293d46')
        for i in range(1,9):
            b=i*(1.71 if central else 1.51)
            if b>min(h,k)-.15:continue
            f.box((u+v)*.5,b,.051,v-u,.066,.12,'2c4047')
        f.quad((u,h,1.44),(v,k,1.44),(v,k+.66,1.44),(u,h+.66,1.44),IVORY,METAL)
        f.quad((u,h+.65,0),(v,k+.65,0),(v,k+.65,1.44),(u,h+.65,1.44),PALE,METAL,n=(-slope,.99,0))
        f.quad((u,h,0),(v,k,0),(v,k,1.44),(u,h,1.44),STEEL,METAL,n=(0,-1,0))
    return f


def central(m):
    f=fan(m,-246.5,-576.6,1.212,37.42,26.67,9.92,-.143,44,True)
    f.rect(0,.067,3.8,77.1,7.63,'cbb9aa',PAVING)
    for i in range(13):
        x=-9.2+3.46*i
        c=['d3a448','d1a153','d8a44d','dda947'][i%4]
        f.box(x,.02,.218,3.437,5.63,.24,c,METAL)
        for j in range(1,4):f.box(x,1.427*j,.34,3.435,.045,.02,'88612a')
    f.box(8.92,.1,.376,13.43,3.63,.39,'333635')
    for j in (-1,0,1):doors(f,8.92+4.08*j,.643,3.78,3.24)
    f.box(7.11,3.91,2.25,32.42,.26,4.52,IVORY,METAL,bottom=True)
    for x in (-7.81,-.12,18.,22.46):f.cyl(x,.02,3.91,.083,3.92,STEEL,10)
    f.sign(8.97,5.093,.501,0,12.67,1.06,IVORY,'Getafe Central','202f39',True)
    f.sign(1.34,5.09,.52,0,1.87,1.1,'b83432','C')
    f.sign(16.6,5.09,.52,0,1.87,1.1,NAVY,'M')
    for x in (-28.,-16.5,26.8):
        f.plant(x,5.32,.68,'tree1')
    for j in range(24):
        x=-33.56+j*2.85
        if 2.4<x<15.21:continue
        m.add('bollard',*f.pos(x,.03,6.42),0,.87)
    entrance(f,8.97,3.64,'Getafe Central')


def canopy(f,name,w,d,main=True):
    """Splayed glazed metro entrance with blue portal frame and railings."""
    c=w*.5
    k=d*.5
    f.rect(0,.057,0,w+1.6,d+2.06,'bcb4a7',PAVING)
    f.rect(0,.084,-.78,w-.51,d-1.6,'4e5455')
    f.box(0,5.78,0,w+1.03,.22,d+1.05,IVORY,METAL,bottom=True)
    f.box(0,5.56,0,w+.88,.26,d+1.02,STEEL,RIBS,bottom=True)
    for i in range(11):
        z=k-1.91-i*.42
        f.rect(0,.091,z,w-1.75,.39,tint('738182',1.-i*.059),CEMENT)
    for s in (-1,1):
        f.box(s*(c-.57),.02,0,.54,.42,d,'adb4ad',CEMENT)
        f.box(s*(c-1.25),.08,k-1.06,.53,3.58,.78,NAVY)
        for j in range(5):
            z=-k+d*j*.25
            tube(f,[(s*(c-.61),.38,z),(s*c,5.71,z)],.089,'80929e',METAL,7)
            f.box(0,5.38,z,w+.14,.21,.168,PALE)
        for j in range(4):
            z=-k+d*j*.25
            p,q=z+.09,z+d*.25-.089
            for y in (1.36,2.84,4.22):
                x0=s*(c-.58+.108*y)
                f.box(x0,y,z+d*.125,.22,.11,d*.25,PALE)
            for y in range(3):
                h=.45+y*1.6
                x0=s*(c-.57+.108*h)
                x1=x0+s*.168
                f.quad((x0,h,p),(x0,h,q),(x1,h+1.482,q),(x1,h+1.482,p),
                       '577c89',GLASS,n=(s,-.108,0))
        f.box(s*(c-1.48),1.01,k-3.23,.094,.1,4.39,STEEL)
        for j in range(6):f.box(s*(c-1.48),.08,k-1.28-j*.773,.065,.96,.073,STEEL)
    f.box(0,.02,-k,w-.36,5.53,.21,GLAZING,GLASS)
    f.box(0,3.18,k-1.06,w-1.99,.64,.87,NAVY,bottom=True)
    f.box(0,4.07,k,w+.12,.133,.16,PALE)
    f.sign(0,3.49,k-.53,0,w-2.19,.47,'122c53',name.upper())
    f.sign(0,4.8,k-.15,0,w-.5,.93,'bfcece',name,'202337',True)
    f.sign(c-.84,3.62,k,0,1.15,.84,'c63436','M')
    f.sign(-c+.84,3.62,k,0,1.15,.84,NAVY,'C' if name=='El Casar' else '12')
    f.block(0,-1.34,w-.39,d-2.68,5.96)
    entrance(f,0,k+.93,name,main)


def elevator(m,x,z,yaw):
    f=Frame(m,x,z,yaw)
    f.solid(0,0,3.36,3.38,3.88,GLAZING,GLASS)
    f.box(0,3.87,0,3.47,.33,3.47,STEEL,bottom=True)
    doors(f,0,1.741,1.92,2.72)
    for s in (-1,1):
        for t in (-1,1):f.box(s*1.64,.01,t*1.64,.125,3.89,.125,PALE)


def bercial(m):
    f=Frame(m,101.,-2730.,.61)
    f.solid(0,0,32.3,25.08,6.51,'547ba3',METAL)
    f.solid(0,-19.45,17.92,14.52,6.,'5d84ad',METAL)
    f.rect(0,.055,16.9,37.,11.1,'baad9e',PAVING)
    for j in range(16):
        for side in (-1,1):
            f.box(-15.17+2.02*j,.11,12.58*side,.045,6.34,.08,'375271')
    f.box(0,.01,12.59,14.93,5.17,.23,GLAZING,GLASS)
    for j in range(12):f.box(-7.12+1.298*j,.08,12.76,.054,4.93,.077,STEEL)
    for j in (-1,0,1):doors(f,j*3.1,12.79,3.02,2.69)
    f.sign(0,3.24,12.85,0,10.44,.57,'244575','EL BERCIAL')
    f.box(0,6.51,0,32.76,.28,25.64,PALE,METAL,bottom=True)
    f.box(0,6.,-19.45,18.3,.28,14.91,PALE,METAL,bottom=True)
    entrance(f,0,15.2,'El Bercial')


def platform(f,x,d):
    f.rect(x,.121,0,3.38,d,'988d80',CEMENT)
    for j in (-1,1):f.rect(x+j*1.56,.127,0,.19,d,'ffe48a')
    for z in range(-int(d*.46),int(d*.47),12):
        f.box(x,0,z,.32,4.73,.29,STEEL)
        f.box(x,4.51,z,5.16,.22,.29,PALE)
    f.box(x,4.71,0,5.42,.27,d,IVORY,METAL,bottom=True)


def suburban(m):
    f=fan(m,312.72,-2030.94,1.217+math.pi,21.13,11.31,7.41,.003,29,False)
    f.box(0,3.74,0,42.4,.51,.5,'b34735')
    for s in (-1,1):
        platform(Frame(m,306.82,-2031.7,-.352),s*5.35,125.3)
    # Entrance on the arc facing the forecourt.
    f=Frame(m,323.32,-2026.84,1.217)
    for s in (-1,1):doors(f,1.87*s,.363,3.62,3.26)
    f.sign(0,5.27,.14,0,14.2,1.18,'bb3738','LAS MARGARITAS UNIVERSIDAD',IVORY,True)
    entrance(f,0,2.54,'Las Margaritas Universidad')
    f=Frame(m,-537.08,1819.27,-.086)
    for s in (-1,1):platform(f,5.52*s,234.)
    for x,z,yaw,w,d,name in [(-554.9,1825.2,-1.65,13.64,15.,'Getafe Sector 3'),
                              (1971.96,-85.35,-1.46,20.44,6.,'Getafe Industrial')]:
        f=Frame(m,x,z,yaw)
        f.solid(0,0,w,d,4.33,'be7259',BRICK)
        f.box(0,4.29,0,w+1.55,.47,d+2.55,PALE,bottom=True)
        for i in (-1,1):f.box(i*w*.34,1.14,d*.5,w*.23,1.64,.09,GLAZING,GLASS)
        doors(f,0,d*.5+.09,3.74,2.91)
        f.sign(0,3.62,d*.5+.19,0,10.4,.81,'ad3231',name,IVORY,True)
        entrance(f,0,d*.5+2.39,name)


def stations(m):
    central(m)
    bercial(m)
    suburban(m)
    for name,x,z,a,w,d,main in [
        ('El Casar',1785.3,-1545.75,math.pi+.104,7.6,20.8,True),
        ('El Casar',1853.2,-1488.6,.1,11.32,17.9,False),
        ('Los Espartales',1078.4,-2176.7,.922,8.19,17.72,True),
        ('Juan de la Cierva',714.,-791.6,-.65,7.73,15.93,True),
        ('Juan de la Cierva',733.85,-776.35,math.pi-.65,7.68,15.46,False),
        ('Arroyo Culebro',-2196.75,1748.85,.04+math.pi,8.06,15.04,True),
        ('Alonso de Mendoza',-454.7,435.55,1.56,7.96,17.49,True),
        ('Conservatorio',-1285.4,1251.85,1.1+math.pi,7.97,20.83,True)]:
        canopy(Frame(m,x,z,a),name,w,d,main)
    for x,z,a in [(733.5,-821.1,-.65),(-491.1,422.5,1.56),(1104.6,-2162.4,.922),(-2189,1792.3,.04)]:
        elevator(m,x,z,a)
