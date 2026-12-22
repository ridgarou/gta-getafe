"""Hand-built civic spaces around Calle Madrid.

Projected dimensions in metres from the road graph and PNOA. Ornamental
pieces are new meshes, simplified to keep the promenade playable.
"""
import math
from landmarks import Frame
from mesh import STONE, METAL, WATER, BRICK, ROOF, BARK, rings
from surface import oval, tube
from sanctuary import arch, sculpture, steps
from districts import cruciform
from paseo import FLAGSTONE

CREAM='e0d4bc'
LIME='e2d6c6'
COPPER='92703e'
TILE='a65445'
IRON='3c3b38'
SLATE='343443'
WOOD='83523b'
JET=41


def jet(f,p,q,h,r=.035,steps=9):
    points=[]
    for j in range(steps+1):
        a=j/steps
        x,y,z=[i+(k-i)*a for i,k in zip(p,q)]
        points.append((x,y+4*a*(1-a)*h,z))
    tube(f,points,r,'cfebe3',JET,5)


def pool(f,r,h=.415):
    f.cyl(0,.01,0,r,h,'a69883',48,r-.06,STONE)
    f.cyl(0,h,0,r+.044,.114,'d2c1a8',48,r+.041,STONE)
    f.disk(0,h+.122,0,r-.223,'479282',48,WATER)
    f.parent.collider([f.xy((r-.071)*a,(r-.071)*b) for a,b in rings(16,0)],h+.14)


def lion(f,x):
    def volume(y,z,w,h,d,c=CREAM):
        oval(f,(x,y,z),(w,h,d),c,STONE,12,7)
    volume(2.064,1.116,.271,.328,.835)
    volume(2.113,.601,.283,.364,.417)
    volume(2.28,1.68,.343,.468,.386)
    for k in range(3):
        volume(2.322+k*.098,1.61+k*.139,.42-k*.019,.483-k*.041,.244,
               'd3c4a4' if k%2 else CREAM)
    volume(2.565,2.035,.242,.286,.28)
    volume(2.471,2.269,.172,.143,.169)
    volume(2.538,2.408,.101,.054,.037,'887351')
    for s in (-1,1):
        v=x+s*.151
        oval(f,(v,2.789,1.978),(.071,.088,.05),CREAM,STONE,8,5)
        oval(f,(x+.12*s,2.606,2.251),(.036,.024,.021),'8c7758',STONE,8,5)
        for k in range(2):
            z=.619+1.062*k+.121*s
            tube(f,[(v,2.141,z),(v,1.864,z-.122*(1-k)),(v,1.525,z-.201+.282*k),
                    (v,1.337,z+.222*k)],[.144,.125,.081,.077],CREAM,STONE,8)
            oval(f,(v,1.304,z+.111+.222*k),(.108,.076,.148),CREAM,STONE,8,5)
    tube(f,[(x,2.231,.42),(x,2.127,.123),(x+.189,1.647,.231),
            (x+.281,1.674,.493)], [.052,.046,.039,.08],CREAM,STONE,7)


def cibelina(m):
    # The upper fountain's chariot and lions are seen from the pedestrian side.
    f=Frame(m,174.57,-465.8,-1.34)
    f.disk(0,.085,0,6.14,'92755a',64,FLAGSTONE)
    pool(f,4.76,.232)
    f.cyl(0,.34,0,2.21,.828,'c8b99a',40,2.218,STONE)
    f.cyl(0,1.148,0,2.342,.126,'b19264',40,2.32,STONE)
    f.box(0,1.18,1.525,1.721,.088,1.861,CREAM,STONE)
    for s in (-1,1):
        lion(f,s*.443)
    f.box(0,1.63,-1.121,1.592,.146,2.011,CREAM,STONE)
    f.box(0,1.763,-.911,1.349,.667,1.473,'cab58f',STONE)
    f.box(0,2.321,-.956,1.416,.323,1.262,IRON,STONE)
    sculpture(f,0,2.622,-.94,1.242,2,False,'ebdfc2')
    f.detail(1)
    for s in (-1,1):
        x=.761*s
        # Volutes, cart relief and a wheel on each side.
        f.quad((x,1.76,-1.964),(x,1.76,-.099),(x,2.166,.223),(x,2.694,-2.36),
               CREAM,STONE,n=(s,0,0))
        tube(f,[(x,2.166,.223),(x,2.694,-2.36)],.081,CREAM,STONE)
        tube(f,[(x,2.729-.023*j,-2.28-.041*j) for j in range(6)],.073,CREAM,STONE)
        tube(f,[(x,2.365+(.376-j*.011)*math.cos(j*.41),-2.447-(.376-j*.011)*math.sin(j*.41))
                for j in range(32)],.082,CREAM,STONE,6)
        for j in range(4):
            oval(f,(x*1.024,2.119,-.24-.452*j),(.048,.15,.116),CREAM,STONE,8,5)
        wheel=[(.859*s,1.806+.491*v,-1.44+.491*u) for u,v in rings(28,0)]
        tube(f,wheel+[wheel[0]],.064,CREAM,STONE)
        for i in range(0,28,2):
            tube(f,[(.859*s,1.806,-1.44),wheel[i]],.03,CREAM,STONE,5)
        oval(f,(.859*s,1.806,-1.44),(.089,.146,.146),CREAM,STONE,9,6)
        jet(f,(s*.444,2.42,2.382),(s*.483,.348,3.682),.45,.039)
    for u,v in rings(18,.12):
        if v<.76:jet(f,(2.267*u,1.229,2.267*v),(u*2.731,.34,v*2.731),.204,.075,6)
    for i,(u,v) in enumerate(rings(33,0)):
        if v<-.58:continue
        m.add('bush',*f.pos(u*5.415,.064,v*5.415),i,(.58,.396,.58))
    f.point('star',0,6.77,'La Cibelina')


def pias(m):
    # West nave on the school plot, portal facing east. Preserve the exact
    # non-rectangular corners bordering Felipe Estévez for lane clearance.
    poly=[(-60.4,-252.),(-30.15,-251.6),(-27.03,-267.6),(-53.2,-269.),(-60.4,-269.)]
    m.collider(poly,18.86)
    f=Frame(m,-28.596,-259.6,math.atan2(16,3.12))
    h=17.33
    for j,(x,z) in enumerate(poly):
        u,v=poly[j-1]
        m.quad((x,.01,z),(u,.01,v),(u,h,v),(x,h,z),'d4c4a6',23)
        m.strip(x,z,u,v,.068,.92,'cec2b5',FLAGSTONE)
    # The axis of the historic roof is roughly east-west.
    g=Frame(m,-44.536,-260.11,math.pi*.5)
    for s,front,back in [(-1,(-30.15,-251.6),(-60.4,-251.9)),(1,(-27.03,-267.6),(-60.4,-269.))]:
        m.quad((front[0],17.37,front[1]),(back[0],17.37,back[1]),(-60.4,21.32,-260.5),
               (-28.59,21.32,-259.6),'9d4b37',ROOF,n=(0,.891,-s*.452))
    m.tri((-60.4,17.31,-269.),(-60.4,17.31,-251.9),(-60.4,21.32,-260.5),
          'b17757',BRICK,n=(-1,0,0))
    for s in (-1,1):
        for j in range(5):
            g.box(8.17*s,1.,j*5.773-13.,.336,15.92,.471,'c6af8a',STONE)
    # Red brick nave framed with four pale pilasters and a shell niche.
    f.focus(0,0)
    f.box(0,0,-.139,16.29,h,.398,'955140',BRICK)
    f.box(0,.012,.049,16.44,.934,.283,'908474',STONE)
    for s in (-1,1):
        for u in (2.43,7.823):
            f.box(u*s,.91,.08,.54,h-.97,.255,LIME,STONE)
            f.box(u*s,16.658,.128,.85,.39,.357,LIME,STONE)
    for y,th in ((10.413,.256),(16.89,.27),(17.16,.413)):
        f.box(0,y,.094,16.52,th,.414,LIME,STONE)
    f.tri((-8.129,h+.18,.155),(8.129,h+.18,.155),(0,h+3.99,.155),TILE,BRICK,n=(0,0,1))
    for s in (-1,1):
        for dy,w in [(0,.46),(.47,.19)]:
            f.quad((0,h+3.83+dy,.257),(8.51*s,h-.09+dy,.257),(8.51*s,h-.09+w+dy,.257),
                   (0,h+3.83+w+dy,.257),LIME,STONE,n=(0,0,1))
        f.box(1.954*s,.337,.167,.417,6.46,.44,LIME,STONE)
        f.box(1.968*s,6.124,.258,.658,.384,.487,LIME,STONE)
    oval(f,(0,18.771,.241),(1.059,1.063,.15),LIME,STONE,32,12)
    f.label(0,18.8,.409,0,1.214,'M A',IRON)
    cruciform(f,0,h+4.41,.236,1.47,IRON)
    steps(f,0,0,.231,4.252,1.06,.273,3)
    arch(f,0,.283,.191,3.33,6.12,'402719',LIME,.258)
    for i in range(8):
        x=(i-3.5)*.394
        for j in range(7):
            f.box(x,.467+.616*j,.234,.317,.516,.046,'533425',BARK)
    f.box(0,.36,.253,.061,5.854,.063,IRON,METAL)
    for s in (-1,1):
        f.cyl(1.873*s,.308,.507,.233,5.937,LIME,12,.174,STONE)
        oval(f,(.179*s,1.482,.29),(.067,.097,.034),COPPER,METAL,10,7)
    f.box(0,6.428,.238,4.762,.396,.737,LIME,STONE,bottom=True)
    f.box(0,6.849,.256,2.18,.327,.564,LIME,STONE)
    arch(f,0,7.131,.169,1.513,2.775,'b9a589',LIME,.181)
    sculpture(f,0,7.156,.336,2.167,1,False,'e6d9c2')
    arch(f,0,11.538,.112,1.853,3.182,'313439',LIME,.222)
    f.box(0,11.454,.174,2.438,.183,.377,LIME,STONE)
    for i in range(7):f.box((i-3)*.214,11.578,.179,.034,2.739,.061,IRON,METAL)
    # Small bell tower over the crossing with a dark, tapered spire.
    g.focus(0,0)
    g.box(0,17.31,-8.51,6.99,7.27,6.99,'d89864',BRICK)
    for y in (19.92,23.91,24.49):g.box(0,y,-8.51,7.46,.296,7.46,LIME,STONE)
    for i in range(4):
        t=Frame(m,*g.xy(0,-8.51),i*math.pi*.5)
        arch(t,0,20.31,3.517,2.1,3.26,'252321',LIME,.21)
        for s in (-1,1):t.box(2.958*s,20.,3.55,.364,3.97,.146,LIME,STONE)
    g.focus(0,0)
    for y,r,rt,h0 in [(24.75,5.29,2.466,2.08),(26.83,2.531,1.69,1.42),
                      (28.25,1.856,1.741,1.83),(30.08,1.964,1.041,.96),(31.04,1.081,.044,4.237)]:
        g.cyl(0,y,-8.51,r,h0,SLATE,4 if y<28 else 8,rt,38,yaw=math.pi*.25)
    cruciform(g,0,35.27,-8.51,1.47,IRON)
    for x,z in [(-18.27,-252.6),(-15.53,-252.5),(-12.93,-252.58),(-10.31,-252.52)]:
        m.plant(x,z,.771,'tree_pruned',.064)
    f.point('star',0,5.62,'Escuelas Pías')


def eras(m):
    f=Frame(m,463.,-304.6,.044)
    f.rect(0,.066,.5,43.72,59.42,'cebea7',FLAGSTONE)
    f.rect(0,.068,.33,27.,31.87,'a29d91',FLAGSTONE)
    # Open wooden pergola, with breaks aligned with the two footpaths.
    for x,z,angle,n in [(-13.6,0,math.pi/2,10),(13.6,0,math.pi/2,8),
                         (-8.,16.22,0,4),(8.,16.22,0,3),(-7.,-16.22,0,4),(9.,-16.22,0,3)]:
        g=Frame(m,*f.xy(x,z),angle+f.angle)
        for j in range(n+1):
            t=(j-n*.5)*3.377
            for side in (-1,1):
                g.box(t,.067,side*1.571,.25,3.38,.25,WOOD,BARK)
                g.box(t,.066,side*1.571,.319,.446,.317,'454445',METAL)
        for side in (-1,1):g.box(0,3.23,side*1.571,n*3.377+.768,.294,.237,WOOD,BARK,bottom=True)
        for j in range(n*10+1):
            g.box((j-n*5)*.338,3.478,0,.133,.227,4.322,'97664a',BARK,bottom=True)
        for j in range(1,n,2):
            m.add('bench',*g.pos((j-n*.5)*3.377,.075,0),g.angle,1.)
    f.focus(0,0)
    f.box(3.21,.065,5.29,13.27,.271,8.29,'b5a992',STONE)
    f.rect(3.21,.351,5.29,12.748,7.813,'579386',WATER)
    f.block(3.21,5.29,13.27,8.29,.34)
    for i in (-1,0,1):
        jet(f,(3.21+i*3.533,.36,5.29),(3.36+i*3.533,.36,5.42),1.04,.083)
    f.point('star',-3.,22.,'Plaza de las Eras')
    f=Frame(m,474.52,-195.10)
    f.disk(0,.063,0,7.136,'c8b587',40,FLAGSTONE)
    pool(f,4.427,.305)
    f.cyl(0,.395,0,.631,.738,'a18d70',22,.456,STONE)
    f.cyl(0,1.132,0,.688,.31,'baa384',24,1.671,STONE)
    f.cyl(0,1.443,0,1.716,.159,'cabb9d',28,1.73,STONE)
    f.disk(0,1.611,0,1.579,'559280',28,WATER)
    for u,v in rings(14,.14):
        jet(f,(u*1.682,1.596,v*1.682),(2.87*u,.419,2.87*v),.416)
    for i,(u,v) in enumerate(rings(19,.12)):
        m.plant(474.52+u*(11+i%3),-195.+v*(11+i%3),.82+i%3*.087,'tree'+str(i%4))
    for i in range(8):
        for s in (-1,1):
            f.plant(s*(14.+i%3),-22.-i*6.71,.815,'tree'+str((i+1)%4))
            f.plant(s*(8.-i%2),-25.-i*6.71,.73,'tree'+str((i+2)%4))
    for u,v in rings(8,0):
        m.add('bench',474.52+u*7.61,.054,-195.1+v*7.61,math.atan2(-u,-v))


def plazas(m):
    pias(m)
    cibelina(m)
    eras(m)
