"""Interpretation of the UC3M courtyard and the historic Calle Madrid frontage."""
from mesh import *
from landmarks import Frame
from stations import doors
from surface import tube

ACADEMIC={136614315,136614316,136614317,136614318,136615049,136613124,1474142164,1474142165,
          1474142166,1474222114,1474222115,1474222116}
IRON='252d2f'
CERAMIC='b9654a'
STONEWORK='d5cebf'
BLUE='293e4b'


def glass_arc(f,x,y,z,w,h,bow,metal):
    """Projecting upper floor of the lecture buildings."""
    for j in range(22):
        def p(i,v,k=0.):
            a=i/11.-1.
            return x+w*.5*a,y+v,z+bow*(1.-a*a)+k
        f.quad(p(j,0),p(j+1,0),p(j+1,h),p(j,h),BLUE,GLASS)
        f.box(*p(j,0,.03),.078,h,.094,IRON)
        for v in (0.,h*.39,h*.91,h):
            f.quad(p(j,v,.04),p(j+1,v,.04),p(j+1,v+.086,.04),p(j,v+.086,.04),IRON)
        for v,t in [(0,-.25),(h,.28)]:
            f.quad(p(j,v+t,.49),p(j+1,v+t,.49),p(j+1,v+.01,.49),p(j,v+.01,.49),metal)
            f.tri((x,y+v,z),p(j,v,.49),p(j+1,v,.49),metal,n=(0,-1 if v==0 else 1,0))
            f.box(*p(j,v,.26),.086,.12,.87,IRON)


def wing(f):
    f.solid(0,0,122.25,12.23,11.86,CERAMIC,BRICK)
    # The real blocks have large multi-storey bays with exposed brick piers.
    f.box(0,11.82,0,122.54,.21,12.52,'974c38',BRICK)
    for i in range(-5,6):
        x=i*10.83
        f.box(x,.45,6.17,10.15,10.09,.22,IRON)
        f.box(x,.69,6.29,9.69,9.76,.08,BLUE,GLASS)
        f.box(x-5.415,.03,6.62,.92,10.69,1.37,CERAMIC,BRICK)
        f.box(x,10.57,6.62,10.98,1.33,1.37,CERAMIC,BRICK,bottom=True)
        for j in range(7):f.box(x+1.53*(j-3),.75,6.36,.096,9.84,.113,IRON)
        for y in (.82,2.1,3.8,5.23,6.76,8.35,9.62):f.box(x,y,6.36,9.81,.086,.14,IRON)
        f.box(x,11.93,2.37,2.,.54,1.75,'8e999c',RIBS)
    f.box(59.56,.03,6.62,.92,10.69,1.37,CERAMIC,BRICK)
    f.box(0,12.04,.21,17.4,1.72,6.82,'6b7a82',GLASS)
    for k in range(-5,6):f.box(1.71*k,12.04,3.69,.062,1.72,.13,IRON)
    glass_arc(f,0,6.61,7.37,23.76,3.87,4.36,IRON)
    for x in (-9.8,0.,9.8):
        f.box(x,.02,8.85,.81,6.66,.86,CERAMIC,BRICK)
    for z in (-1,1):
        doors(f,2.77*z,6.63,3.94,3.68)
        f.box(55*z,.03,16.,8.12,.47,1.4,'ab624d',BRICK)
        for k in range(6):f.plant(55*z+(k-2.5)*1.14,16.,.66,'bush',.46)
    f.rect(0,.038,11.8,33.,7.14,'b5a797',29)
    f.box(0,.016,17.6,13.16,.41,1.86,'a4563f',BRICK)
    for x in (4.87,-4.87):
        f.box(x,.41,17.6,3.27,.1,1.94,'ccbbad',STONE)


def courtyard(m):
    # Between the old barracks, the play space has a stone-grid plaza, a flagpole
    # court and the large glazed overhang of the east gallery.
    f=Frame(m,442.73,-1152.32,-.098)
    f.rect(0,.033,0,124.4,71.9,'c5afa1',29)
    for x in range(-7,8):f.rect(8.*x,.046,0,.165,70.91,'d9d4c8')
    for z in range(-4,5):f.rect(0,.047,z*8.,123.7,.161,'e0d9c9')
    for s in (-1,1):
        for x in (-25.,25.):
            f.rect(x,.051,s*14.23,44.1,15.92,'819654',GRASS)
            for i in range(-2,3):
                f.plant(x+8.*i,s*20.78,.81,'tree2')
                f.plant(x+8.*i,s*8.15,.85,'tree1')
                if i%2==0:
                    m.add('bench',*f.pos(x+8.*i,.086,s*6.66),f.angle+(.0 if s<0 else math.pi))
                if i%2:
                    m.add('lamp',*f.pos(x+8.*i,.064,s*6.1),f.angle+(.0 if s<0 else math.pi),.89)
        for j in (-1,0,1):
            f.cyl(s*54+j*2,.056,s*7.77,.076,10.27,IRON)
            f.box(s*54+j*2+.72,8.27,s*7.77,1.43,1.85,.041,['bf3736','b5332e','294fb1'][j+1])
            if not j:f.box(s*54+j*2+.72,8.81,s*7.77,1.43,.79,.05,'f5ce54')
    for x,z,a in [(446.87,-1193.95,-.111),(438.95,-1110.94,math.pi-.111)]:
        wing(Frame(m,x,z,a))
    for x,z in [(449,-1219),(436.54,-1085.93)]:
        g=Frame(m,x,z,-.11)
        g.box(0,0,0,122.48,10.6,11.08,'b66047',FACADE,top='9d6044',facade=[(31,3),(3,3)])
        g.block(0,0,122.48,11.,10.6)
        g.box(0,10.58,0,123.22,.25,11.75,'ba7753',ROOF)
        # Enclosed glass walkway along the inward side. Open below for pedestrians.
        side=1 if z<-1200 else -1
        g.box(0,4.68,12.08*side,5.08,4.97,13.07,'6b858d',GLASS,bottom=True)
        for t in (5.43,8.52):g.box(0,t,12.08*side,5.23,.19,13.19,IRON)
    # Close off the east and west ends with the two round galleries.
    for x,z,yaw,w in [(524.21,-1145.,-1.669,122.5),(360.9,-1161.98,1.673,54.64)]:
        g=Frame(m,x,z,yaw)
        g.box(0,.01,0,w,9.26,11.79,'c18c6c',FACADE,facade=[(int(w/3.15),2),(4,2)])
        g.block(0,0,w,11.79,9.26)
        g.box(0,9.27,0,w+.48,.24,12.5,'514939',bottom=True)
        glass_arc(g,0,4.33,6.14,27.56,4.36,6.89,IRON)
        for side in (-1,1):
            g.box(side*16.,.06,5.88,2.03,9.32,1.56,'d0b596',STONE)
    f=Frame(m,548.35,-1142.,-1.65)
    f.box(0,.04,0,89.41,9.36,9.99,'c5a17e',FACADE,facade=[(25,2),(3,2)])
    f.block(0,0,89.41,9.99,9.36)
    # University entrance at Calle Madrid, aligned with the pedestrian crossing.
    f=Frame(m,343.32,-1210.55,-1.47)
    for x in (-10.21,10.21):
        f.box(x,.01,0,2.53,5.73,2.82,'cb8765',BRICK)
        f.box(x,5.6,0,2.76,.34,3.,STONEWORK,STONE)
    f.box(0,4.32,.21,19.1,1.44,.88,STONEWORK,STONE,bottom=True)
    f.label(0,5.,.707,0,16.21,'Universidad Carlos III de Madrid','263962',True)
    f.point('star',0,4.75,'Campus de Getafe · UC3M')
    for z in range(-1607,-1230,15):
        u=353.-(z+1550)*.096
        for sign in (-1,1):
            if m.free(u+sign*9.,z,1.07):m.try_plant(u+sign*9.,z,1.21,'tree1' if z%2 else 'tree2')
