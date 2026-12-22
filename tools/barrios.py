"""Additional stops outside the Casco: park, fairs and roundabout memorials.

The two aircraft are static civic exhibits. Local frames use +Z along the
length of the fuselage away from the nose, with the ground at y=0.
"""
import math
import random

from landmarks import Frame
from mesh import GRASS, STONE, METAL, WATER, GLASS, LAMP
from surface import oval, tube, surface, signed, spline
from plazas import jet, pool
from paseo import FLAGSTONE, FABRIC

FOIL='a8a99a'
SEAM='535959'
ALLOY='ced1ca'
IRON='393e3d'
RUBBER='27282a'
CAMO='6a7059'
CREAM='d8ccb8'
BRASS='b5a15c'
SAND=25


def platform(f,r,c):
    f.cyl(0,.01,0,r,.176,'c6bda8',52,r,STONE)
    f.disk(0,.196,0,r-.29,c,52,GRASS)


def shell(f,profile,c,n=22,power=.76):
    def point(u,v):
        z,y,w,h=spline(profile,v*(len(profile)-1))
        a=u*math.tau
        return w*signed(math.cos(a),power),y+h*signed(math.sin(a),power),z
    surface(f,point,n,len(profile)*2,c,METAL,closed=True)


def foil(f,s,x0,x1,y0,y1,z0,z1,d0,d1,t,c):
    """Tapered aerofoil. Two skins and a rounded leading edge."""
    def point(a,x,y,z,d):
        u=(1.-math.cos(a))*.5
        v=math.sin(a)*(.81+.64*math.cos(a))
        return x*s,y+v*t,z+u*d
    near=[point(math.tau*j/14,x0,y0,z0,d0) for j in range(14)]
    far=[point(math.tau*j/14,x1,y1,z1,d1) for j in range(14)]
    for j in range(14):
        f.quad(near[j-1],near[j],far[j],far[j-1],c if j<9 else ALLOY,METAL)
        f.tri((s*x1,y1,z1+d1*.5),far[j-1],far[j],c,METAL,n=(s,0,0))
    tube(f,[(x0*s,y0+t*.644,z0+d0*.776),(x1*s,y1+t*.644,z1+d1*.776)],.013,SEAM,METAL,5)


def fin(f,points,t,c):
    for s in (-1,1):
        for j in range(1,len(points)-1):
            f.tri((s*t,*points[0]),(s*t,*points[j]),(s*t,*points[j+1]),c,METAL,n=(s,0,0))
    for j,p in enumerate(points):
        q=points[j-1]
        f.quad((-t,*p),(t,*p),(t,*q),(-t,*q),c,METAL)


def c212(m):
    # Perales del Río, at the end of Calle Amnistía Internacional.
    f=Frame(m,6770.7,-2076.7,1.36)
    platform(f,24.423,'b8a973')
    f.disk(0,.201,0,21.74,'d9cdb6',56,FLAGSTONE)
    f.disk(0,.204,0,20.07,'b6a170',56,SAND)
    for i in range(8):
        a=math.tau*i/8
        u,v=math.sin(a),math.cos(a)
        r=17.374 if i%2==0 else 13.42
        f.tri((u*5.2-v*3.23,.211,v*5.2+u*3.23),(r*u,.211,r*v),
              (u*5.2+v*3.23,.211,v*5.2-u*3.23),'d9ccb0',STONE,n=(0,1,0))
    f.cyl(0,.209,0,6.854,.269,'817360',36,6.56,STONE)
    f.cyl(0,.461,0,1.5,.4,'817767',24,1.27,STONE)
    f.cyl(0,.85,0,1.138,4.59,'9c9689',16,.754,STONE)
    f.block(0,0,2.24,2.24,7.7)
    f.box(0,5.25,.04,1.96,.28,3.54,SEAM,METAL,bottom=True)
    shell(f,[(-7.74,6.032,.04,.05),(-7.41,6.038,.631,.545),(-6.26,6.171,.994,.833),
             (-5.346,6.537,1.159,1.18),(-4.628,6.607,1.23,1.278),(-2.51,6.62,1.247,1.29),
             (1.882,6.661,1.246,1.304),(3.094,6.723,1.115,1.14),(5.448,7.368,.602,.672),
             (7.41,7.681,.255,.368),(7.98,7.793,.017,.041)],'939074')
    fin(f,[(7.71,4.126),(10.929,6.08),(11.255,6.36),(11.255,7.26),(7.664,7.75)],.126,CAMO)
    for s in (-1,1):
        foil(f,s,.019,9.888,7.921,8.29,-2.523,-1.39,3.254,1.328,.196,CAMO)
        foil(f,s,.034,3.95,7.83,8.052,5.848,6.604,2.067,1.145,.122,CAMO)
        f.quad((s*.035,6.963,-6.775),(s*.919,6.907,-6.278),(s*1.056,7.591,-5.347),
               (s*.056,7.701,-5.717),'263b45',GLASS)
        f.quad((s*.965,6.93,-6.264),(s*1.233,6.831,-4.536),(s*1.179,7.521,-4.619),
               (s*1.062,7.561,-5.32),'253b43',GLASS)
        tube(f,[(s*.037,6.975,-6.781),(s*.055,7.743,-5.737)],.036,FOIL,METAL)
        f.box(s*1.25,5.596,-3.837,.046,1.864,.911,SEAM,METAL)
        f.box(s*1.283,5.622,-3.84,.041,1.8,.832,'99967e',METAL)
        for j in range(7):
            oval(f,(s*(1.305 if j==0 else 1.24),6.874,j*.884-3.827),(.047,.212,.226),
                 '28363c',GLASS,10,6)
        oval(f,(s*1.27,5.967,.871),(.374,.396,1.091),CAMO,METAL,18,8)
        f.box(s*.131,10.06,6.648,.016,.363,.576,'a3332d')
        f.box(s*.136,10.154,6.648,.018,.157,.58,'f2c345')
        f.label(s*1.25,6.172,-2.415,s*math.pi*.5,1.172,'C-212','343531')
        x=s*2.983
        oval(f,(x,7.805,-2.112),(.604,.696,2.21),CAMO,METAL,20,10,.79)
        oval(f,(x,7.652,-3.902),(.523,.554,.408),RUBBER,METAL)
        oval(f,(x,7.914,-4.341),(.288,.279,.398),'aaa382',METAL)
        for i in range(4):
            a=math.pi*(.10+i*.5)
            u,v=math.cos(a),math.sin(a)
            def pt(r,k):return x+u*r+v*k,7.904+v*r-u*k,-4.32
            f.quad(pt(.234,-.07),pt(.234,.079),pt(1.59,.111),pt(1.61,-.114),RUBBER,METAL)
            f.quad(pt(1.49,-.114),pt(1.49,.114),pt(1.66,.08),pt(1.68,-.08),'dfb23d')
    f.point('star',-12,-12,'Avión de Perales del Río')


def saeta(m):
    f=Frame(m,299.4,340.1,1.18)
    platform(f,12.598,'7d9457')
    f.rect(0,.217,0,23.93,6.23,'ddcfa9',FLAGSTONE)
    f.box(0,.228,0,2.75,.532,3.4,'a78f78',STONE)
    f.box(0,.718,0,1.167,3.066,1.088,'a49883',STONE)
    f.block(0,0,2.,2.,5.34)
    shell(f,[(-4.68,4.182,.037,.036),(-4.156,4.257,.45,.431),(-2.116,4.278,.685,.638),
             (-.38,4.306,.72,.675),(1.2,4.41,.63,.54),(3.94,4.643,.272,.296),
             (4.72,4.654,.084,.144)],'b7b7ad',18,.881)
    oval(f,(0,4.762,-1.36),(.486,.584,1.457),'324552',GLASS,20,11)
    fin(f,[(4.618,2.451),(6.491,3.532),(6.513,4.272),(4.642,4.691)],.079,ALLOY)
    for s in (-1,1):
        foil(f,s,.28,5.371,4.22,4.522,-.832,-.246,2.,1.16,.104,ALLOY)
        foil(f,s,.1,1.931,4.888,5.126,3.141,3.588,1.133,.64,.059,FOIL)
        oval(f,(s*.891,4.289,.033),(.412,.393,1.698),FOIL,METAL,18,8)
        oval(f,(s*.891,4.289,-1.529),(.293,.26,.159),IRON,METAL)
        oval(f,(s*5.362,4.54,.24),(.183,.191,1.198),ALLOY,METAL,12,8)
        f.box(s*.082,5.699,3.82,.017,.321,.613,'a94833')
        f.box(s*.094,5.766,3.818,.017,.184,.619,'f6d042')
    f.point('star',0,-9.6,'Monumento al Saeta')


def aficion(m):
    # Circular garden and three-lobed ornamental pool in Getafe Norte.
    f=Frame(m,1265.62,-2017.26,.092)
    platform(f,15.46,'778449')
    pool(f,5.77,.676)
    f.disk(0,.228,0,11.89,'62988b',60,WATER)
    for j in range(3):
        a=math.tau*j/3
        u,v=math.sin(a),-math.cos(a)
        x,z=7.579*u,7.579*v
        f.cyl(x,.18,z,3.73,.14,'b4a584',28,3.75,STONE)
        f.disk(x,.326,z,3.474,'388991',28,WATER)
        f.cyl(x,.24,z,1.336,.327,'dad1ba',20,1.419,STONE)
        f.disk(x,.575,z,1.302,'369692',20,WATER)
        for k in range(4):
            p,q=math.cos(k*math.pi*.5),math.sin(k*math.pi*.5)
            jet(f,(x+p,.561,z+q),(x+.87*p,.334,z+2.58*q),1.41,.055)
        jet(f,(x,.56,z),(x+.08,.57,z+.312),2.223,.116)
    def ring(a):
        u,v=math.sin(a),-math.cos(a)
        r=10.82+1.414*math.cos(a*3.)
        return u*r,.407,v*r
    tube(f,[ring(i*math.tau/81) for i in range(82)],.191,CREAM,STONE,7)
    f.cyl(0,.681,0,2.637,.471,'a89875',32,2.596,STONE)
    f.cyl(0,1.112,0,1.791,.625,'c2ac89',28,1.289,STONE)
    for j in range(10):
        u,v=math.cos(j*math.tau/10),math.sin(j*math.tau/10)
        jet(f,(.696*u,1.681,.696*v),(4.78*u,.777,4.78*v),1.847,.065)
    jet(f,(0,1.724,0),(.134,1.74,.206),3.37,.157)
    f.point('star',0,13.04,'Fuente de la Afición')


def san_isidro(m):
    f=Frame(m,-235.6,441.3,-.338)
    f.disk(0,.128,0,7.712,'c4baa1',48,FLAGSTONE)
    f.disk(0,.14,0,6.733,'e5c773',48)
    for j in range(5):
        a=j*math.tau/5
        u,v=math.cos(a),math.sin(a)
        f.disk(3.252*u,.148+j*.002,3.252*v,3.197,'d99b42' if j%2 else 'dec090',26)
        f.cyl(4.41*u,.173,4.41*v,.157,.046,ALLOY,12,style=METAL)
        jet(f,(4.41*u,.19,4.41*v),(2.981*u,.19,2.981*v),1.211,.022)
    f.disk(0,.169,0,1.89,'f5dd9b',28)
    for j,x in enumerate([-3.29,0,3.29]):
        y=2.79 if j==1 else 2.26
        c='2b8fc1' if j==1 else 'ec9b2c'
        z=-1.87 if j==1 else .741
        tube(f,[(x,.164,z),(x,y,z),(x,y+.264,z+.19),(x,y+.267,z+.779)],
             [.094,.079,.095,.048],c,METAL,10,True)
        f.cyl(x,.17,z,.245,.104,'c2d2ce',14,.131,METAL)
        for s in (-1,1):
            f.tri((x,y+.167,z),(x+1.043*s,y+.75,z-.26),(x+s*.186,y-.416,z),c)
        for k in range(-2,3):jet(f,(x+.012*k,y+.267,z+.775),(x+.35*k,.185,z+1.786),.397,.017)
    f.point('star',0,7.,'Fuente de San Isidro')


def fairground(m):
    f=Frame(m,-320.,-2054.,.366)
    f.rect(0,.088,0,86.2,45.11,'d2c19e',SAND)
    f.rect(0,.098,0,76.,30.6,'d5c8b4',FLAGSTONE)
    palette=('e6a139','d97840','929744','ebcf71','c66040','c1c699','60826f','e4d7b4')
    metal='d1d1c9'
    rng=random.Random(926)
    for group in range(4):
        x0=group*17.98-27.01
        for j in range(4):
            x=x0+(j-1.5)*4.56
            for s in (-1,1):
                f.box(x,.085,s*10.546,.197,5.42,.23,metal,METAL)
                f.box(x,.083,s*10.553,.246,.209,.266,'827e73',METAL)
            f.box(x,5.447,0,.189,.292,21.45,metal,METAL,bottom=True)
        for j in range(3):
            x=x0+(j-1)*4.56
            for k in range(12):
                z=(k-5.5)*1.69
                for l in range(3):
                    a=x+(l-1)*1.493
                    f.rect(a,5.36,z,1.451,1.64,rng.choice(palette),FABRIC)
                for s in [-1,1]:f.box(x,5.37,z+s*.819,4.51,.036,.023,metal,METAL,bottom=True)
            for s in [-1,1]:
                f.box(x,5.38,10.45*s,4.615,.147,.165,metal,METAL,bottom=True)
                m.add('bench',*f.pos(x,.102,9.63*s),f.angle+(.0 if s<0 else math.pi))
                if j==1:f.box(x,5.307,10.37*s,2.36,.083,.073,'fff7d9',LAMP,bottom=True)
        if group in (0,3):
            f.sign(x0,5.226,-10.709,math.pi,11.08,1.063,'225953','EL BERCIAL','f9e9c2')
    f.point('star',0,-16.3,'Recinto Ferial de El Bercial')


def buenavista(m):
    f=Frame(m,-1944.,435.,.52)
    f.rect(0,.084,0,51.32,34.2,'c2baa7',FLAGSTONE)
    for x,z in [(-1950.8,434.8),(-1938.7,427.4)]:
        g=Frame(m,x,z,.52)
        g.box(0,.08,0,2.973,.286,2.973,'9b9b8e',STONE)
        g.rect(0,.371,0,2.63,2.63,'408b95',WATER)
        jet(g,(0,.38,0),(.046,.383,.082),1.383,.039)
    f.focus(0,0)
    f.box(0,.088,10.1,17.1,.38,1.473,'746752',STONE)
    f.box(0,.453,10.1,16.843,.062,1.324,'5e5042')
    for j in range(6):f.plant((j-2.5)*6.54,-12.1,.74,'tree_pruned',.084)
    f.point('star',0,2.,'Plaza de Buenavista')


def molinos(m):
    # Elongated decorative pool on the median. The concrete portal is
    # a visual interpretation of the neighbourhood's entry photograph.
    f=Frame(m,1976.52,-1436.34,-.444)
    f.rect(0,.071,0,17.185,25.39,'6e8a4c',GRASS)
    f.box(0,.077,0,9.89,.519,20.571,'9a9b91',STONE)
    f.rect(0,.602,0,9.18,19.953,'558280',WATER)
    f.block(0,0,9.806,20.46,.63)
    for s in (-1,1):
        f.box(s*3.488,.526,1.34,.874,8.382,1.867,'b4b1a7',STONE)
        f.block(s*3.488,1.34,.86,1.84,8.88)
    f.box(0,8.793,1.34,7.844,1.058,1.846,'b4b1a7',STONE,bottom=True)
    for i,ch in enumerate("GETAFE"):
        y=1.177+i*1.471
        f.label(-4.685,y,1.92,0,1.186,ch,'d1d1c8',True)
        f.box(-4.238,y-.035,1.84,.692,.062,.07,IRON,METAL)
    for s in (-1,1):
        f.plant(s*7.624,8.22,.91,'tree_pruned')
        f.plant(s*7.624,-8.22,.81,'tree_pruned')
    f.point('star',0,13.8,'Pórtico de Getafe')


SITES=[
    (6770.7,-2076.7,25.1),(299.4,340.1,12.7),(-320.,-2054.,43.),
    (1265.62,-2017.26,16.7),(-235.6,441.3,7.94),(1976.52,-1436.34,13.6),
    (-1944.,435.,18.)]


def reserved(x,z):
    return any(abs(x-u)<r and abs(z-v)<r and (x-u)**2+(z-v)**2<r*r for u,v,r in SITES)


def landmarks(m):
    c212(m)
    saeta(m)
    aficion(m)
    san_isidro(m)
    fairground(m)
    buenavista(m)
    molinos(m)
