"""El Carmen, Perales del Río. Walkable interpretation of the public arcade.

The outside follows the retail footprint at Groenlandia. Public photographs
inform the roof, bands of flooring and fluted columns. Store names, passages,
stair pitch, kiosks and upper walkways are original gameplay design.
"""
import math
from shapely import Polygon
from landmarks import Frame
from mesh import BRICK, STONE, METAL, CEMENT, NEON, GLASS, RIBS, TILE
from fronts import STORES
import decks

SITE=80408275
OX,OZ,ANGLE=5876.4,-2124.5,.2165
INK='283239'
IVORY='e0ddd0'
FASCIA='ecad28'
TRIM='c18846'
SKYLIGHT,MARBLE=48,49
STOREY=4.62


def retail(f,side,z,index):
    # The shop scene sits behind the metal frame, independently of its fascia.
    yaw=-side*math.pi/2
    g=Frame(f.parent,*f.xy(10.49*side,z),f.angle+yaw)
    g.detail(1)
    for level,y in enumerate((.08,STOREY)):
        name,picture,wall,panel,ink=STORES[(index+level*5)%len(STORES)]
        g.box(0,y,.031,7.63,4.14,.11,wall,STONE)
        for u,w,s in ((-2.36,2.38,picture),(0,2.03,6),(2.36,2.38,picture)):
            f.parent.add('window'+str(s),*g.pos(u,y+.13,.105),g.angle,(w,2.82,1.))
        g.sign(0,y+3.45,.19,0,7.55,.91,panel,name,ink)
        g.box(0,y+3.96,.24,7.65,.069,.54,TRIM,METAL,bottom=True)


def roof(f):
    m=f.parent
    # Long alternating bands of heat-tinted glazing. The opaque shader samples
    # daylight above the roof so it remains visible from both floors at night.
    for side in (-1,1):
        f.box(8.43*side,8.85,0,4.31,.48,103.,'bcb8ae',CEMENT,bottom=True)
        f.box(6.31*side,8.54,0,.19,.82,103.,'afa28c',STONE,bottom=True)
        for i in range(10):
            x,r=i*.637,(i+1)*.637
            y,t=12.4-i*.315,12.4-(i+1)*.315
            paint=['efe9da','efe5cb','74c2dd','e2ebdf','bfe3ed'][i%5]
            f.quad((side*x,y,-51.5),(side*r,t,-51.5),(side*r,t,51.5),(side*x,y,51.5),
                   paint,SKYLIGHT,n=(.444*side,.896,0))
            f.box(r*side,t-.089,0,.082,.141,103.,INK,METAL,bottom=True)
        for z in range(-48,49,6):
            decks.beam(m,f.pos(0,12.49,z),f.pos(side*6.41,9.34,z),.114,.237,'364047')
        for z in (-51.45,51.45):
            f.tri((side*6.38,9.15,z),(0,12.38,z),(0,9.15,z),'bddded',SKYLIGHT,n=(0,0,z/abs(z)))
        for z in (-40,-24,-8,8,24,40):
            f.box(5.32*side,8.01,z,.033,1.08,.04,'45403b')
            f.cyl(5.32*side,7.77,z,.411,.27,'7b8584',16,.135,METAL)
            f.cyl(5.32*side,7.7,z,.345,.079,'fff2c4',16,.4,NEON)
            f.disk(5.32*side,7.698,z,.345,'fff2c4',16,NEON)
        for z in (-31,-15,1,17,33):
            # Soft linen sunbreak, with a parabolic sag between steel joists.
            for j in range(12):
                def pt(t,a):
                    return side*6.2*t,9.27-2.18*(1.-t*t),z+a+.53*t
                a,b=j/12,(j+1)/12
                f.quad(pt(a,-1.47),pt(b,-1.47),pt(b,1.47),pt(a,1.47),'e6d9bd',24,n=(0,-1,0))
    f.box(0,12.36,0,.217,.22,103.12,'434d55',METAL)
    for z in (-48,-36,-20,-4,12,28,44):
        f.box(0,8.56,z,12.6,.38,.28,'867869',METAL,bottom=True)
        f.box(0,8.48,z,4.66,.08,.157,'fff9da',NEON,bottom=True)


def entry(f):
    """The long west frontage, seen from Calle de Groenlandia."""
    g=Frame(f.parent,*f.xy(-27.9,0),f.angle-math.pi*.5)
    for side in (-1,1):
        g.box(side*25.55,.04,.16,39.6,.63,.54,'968c7e',STONE)
        g.box(side*25.55,7.99,.53,39.6,.9,1.05,'b9b8b2',CEMENT,bottom=True)
        for i,(name,paint) in enumerate([('MERCADO','29635b'),('RESTAURANTE','972f2b'),('OCIO','294b6b')]):
            x=side*(11.31+i*11.83)
            g.box(x,3.54,.25,10.06,4.1,.37,'8f8174',METAL)
            g.sign(x,6.64,.52,0,9.8,1.55,paint,name,'fff5db',True)
            for j in range(3):
                n,layer,c,panel,ink=STORES[(3*i+j+3*side)%len(STORES)]
                g.sign(x+(j-1)*3.23,4.72,.52,0,3.18,2.06,panel,n,ink)
            g.box(x,1.12,.14,8.65,1.81,.33,'414547',RIBS)
        g.box(5.25*side,.04,.52,.71,10.,1.02,'b36d46',BRICK)
        for x in (4.39,3.71):
            g.box(side*x,.05,-.91,.127,3.95,.162,'54565c',METAL)
        g.box(4.06*side,.06,-.895,.58,3.89,.062,'314f5d',GLASS)
        for k in range(4):
            x=side*(5.2+k*1.72)
            g.cyl(x,.09,3.97,.106,.76,'37434c',12,.086,METAL)
            g.cyl(x,.69,3.97,.11,.08,'efe4c5',12)
    g.box(0,3.97,-7.77,11.44,4.84,19.28,'6a6b63',CEMENT,bottom=True)
    for i in range(-3,4):
        g.box(1.38*i,4.19,1.91,1.34,4.88,.18,'547381',GLASS)
        g.box(1.38*i+.683,4.19,2.02,.054,4.88,.095,'2d3941',METAL)
    g.box(0,8.98,1.01,11.38,.75,2.56,'b3b0a7',CEMENT,bottom=True)
    g.sign(0,6.76,2.28,0,9.92,1.61,'183f52','EL CARMEN','ffe9a8',True)
    g.sign(0,5.34,2.28,0,9.92,1.19,'ebdcc5','CENTRO COMERCIAL','263947',True)
    g.box(0,4.,1.41,11.4,.34,3.8,'b3a995',STONE,bottom=True)
    g.box(0,3.94,2.88,10.2,.07,.29,'ffedc5',NEON,bottom=True)
    g.rect(0,.044,4.31,29.,8.72,'b5775d',TILE)
    for x in range(-13,15,2):
        g.rect(x,.05,4.31,.63,8.71,'dfcdb3',TILE)
    g.point('retail',0,6.73,'Centro Comercial El Carmen · Perales del Río')


def columns(f):
    for sx in (-1,1):
        for z in (-44,-36,-28,-20,-12,-6,6,12,20,28,36,44):
            x=sx*6.18
            for y in (.072,STOREY):
                f.cyl(x,y,z,.431,.28,'57524b',20,style=STONE)
                f.cyl(x,y+.28,z,.317,2.12,'373535',20,style=METAL)
                for j in range(14):
                    a=math.tau*j/14.
                    f.cyl(x+.318*math.sin(a),y+.23,z+.318*math.cos(a),.035,2.01,TRIM,5)
                f.cyl(x,y+2.36,z,.323,2.06,'ffbd29',20)
                f.cyl(x,y+4.01,z,.42,.3,'424343',20,.57,METAL)
            f.block(x,z,.68,.68,8.84)


def balconies(f):
    m=f.parent
    y=STOREY
    # Open gallery along both sides, plus crossovers at each end. One stair
    # rises in each direction and leaves a wide continuous passage at ground.
    for side in (-1,1):
        def at(x,z,h=y):return f.pos(side*x,h,side*z)
        f.box(side*8.15,y-.38,0,4.76,.38,102.91,'d4c8ad',STONE,bottom=True)
        f.box(side*5.79,y-.53,0,.149,.48,102.9,FASCIA,METAL,bottom=True)
        f.rect(side*8.15,y+.014,0,4.76,102.91,IVORY,MARBLE)
        f.rect(side*6.38,y+.019,0,.24,102.91,'483f3f',MARBLE)
        # Outer edge at the two upper-floor openings above the side doors.
        decks.rail(m,at(10.43,-5.78),at(10.43,5.78))
        decks.deck(m,at(8.15,-51.45),at(8.15,51.45),4.77)
        for a,b in [(-44.1,7.4),(23.9,44.1)]:
            decks.rail(m,at(5.82,a),at(5.82,b))
        decks.rail(m,at(5.82,7.4),at(5.82,21.08))
        f.box(0,y-.38,side*46.13,11.55,.38,4.,'d4c8ad',STONE,bottom=True)
        f.rect(0,y+.014,side*46.13,11.55,4.,IVORY,MARBLE)
        decks.deck(m,at(-5.84,46.13),at(5.84,46.13),4.03)
        for z in (44.14,48.08):decks.rail(m,at(-5.78,z),at(5.78,z))
        decks.rail(m,at(5.81,48.08),at(5.81,51.45))
        decks.rail(m,at(5.78,51.16),at(10.5,51.16))
        f.box(side*4.49,y-.38,side*22.48,2.66,.38,2.89,INK,METAL,bottom=True)
        decks.deck(m,at(3.13,22.48),at(5.85,22.48),2.93)
        decks.rail(m,at(3.15,23.9),at(5.79,23.9))
        decks.rail(m,at(3.15,21.08),at(3.15,23.9))
        a,b=at(4.49,10.28,.074),at(4.49,21.08)
        decks.deck(m,a,b,2.64)
        decks.beam(m,a,b,2.62,.29,INK)
        # Collision uses a continuous incline so the camera never bounces.
        for j in range(30):
            h=.074+(j+1)*(y-.074)/30
            z=side*(10.46+.36*j)
            f.box(side*4.49,h-.2,z,2.61,.2,.365,'525556',METAL)
            f.rect(side*4.49,h+.006,z-side*.147,2.58,.039,'dac082')
        for x in (3.15,5.77):
            decks.rail(m,at(x,10.28,.074),at(x,21.08),spacing=1.28)
        for z in range(-45,46,6):
            f.box(8.41*side,y-.428,z,.31,.053,2.69,'fff2d6',NEON,bottom=True)


def cafe(f):
    # Small yellow tables and bent steel stools facing the staircase.
    for side in (-1,1):
        for j in (10,14,18):
            x,z=-4.44*side,j*side
            f.cyl(x,.066,z,.28,.05,INK,16,style=METAL)
            f.cyl(x,.11,z,.067,.71,'5b6969',10,style=METAL)
            f.cyl(x,.804,z,.528,.057,'efc44e',28,style=STONE)
            f.block(x,z,.92,2.1,.84)
            for s in (-1,1):
                u=x+s*.093
                v=z+s*.8
                for a in (-1,1):
                    for b in (-1,1):
                        f.cyl(u+a*.134,.065,v+b*.17,.021,.411,INK,6,style=METAL)
                    f.cyl(u+a*.134,.454,v+s*.17,.021,.42,INK,6,style=METAL)
                f.box(u,.455,v,.406,.049,.401,'b7845b',24)
                f.box(u,.711,v+s*.185,.408,.157,.046,'b7845b',24)
        f.box(-5.27*side,.078,14*side,.18,1.,9.85,INK,METAL)
        f.box(-5.27*side,1.08,14*side,.24,.051,9.85,'b59679',STONE)
        for k in range(13):
            f.box(-5.27*side,.246,(9.61+k*.73)*side,.201,.64,.677,'54645e',METAL)


def info(f):
    x=2.84
    f.solid(x,0,3.2,5.4,1.33,'364044',RIBS)
    f.box(x,1.31,0,3.43,.103,5.58,'c3b4a1',STONE)
    f.box(x,.45,0,3.27,.208,5.46,'c6d6c9',METAL)
    for side in (-1,1):
        for a in (-1,1):
            f.cyl(x+1.41*side,1.34,a*2.35,.065,1.63,'36434a',10,style=METAL)
    f.box(x,2.97,0,3.65,.297,5.83,'343536',METAL,bottom=True)
    for side in (-1,1):
        f.label(x,3.12,2.929*side,0 if side>0 else math.pi,2.43,'INFORMACIÓN')
        f.label(x+side*1.844,3.12,0,side*math.pi/2,3.11,'P E R A L E S')
    f.cyl(x,3.26,0,.058,4.3,'676964')
    for s in (-1,1):
        # A double-sided directory hangs between the floors like a lightbox.
        yaw=0 if s==1 else math.pi
        f.box(x,3.42,.09*s,2.21,3.69,.16,'e9e2d5',STONE)
        f.sign(x,6.83,.21*s,yaw,2.19,.54,'1e5960','EL CARMEN','fff4ea',True)
        for j,(word,color) in enumerate([('MERCADO','ae5038'),('TIENDAS','da9b32'),('CAFÉS','50726b')]):
            h=6.01-j*.82
            f.sign(x+.23*s,h,.20*s,yaw,1.43,.46,'e9e2d5',word,'3e4646')
            f.box(x-.729*s,h-.244,.207*s,.44,.49,.108,color)
            f.label(x-.729*s,h,.274*s,yaw,.24,str(0 if j==0 else 1))
            f.box(x,h-.41,.209*s,1.93,.019,.081,'ae9f8c')
        for k in range(5):
            f.box(x,1.422+k*.054,s*1.41,.84,.042,1.38,'b35433' if k%2 else IVORY)
    for s in (-1,1):
        for j in (27,35):
            f.parent.add('bench',*f.pos(-3.2*s,.07,j*s),f.angle+math.pi*.5*s,.95)
            f.block(-3.2*s,j*s,.61,1.92,.88)
            for a in (-1,1):
                f.parent.add('planter',*f.pos(-3.21*s,.07,j*s+a*1.82),f.angle,.73)


def build(m,polys):
    start=len(m.polygons)
    f=Frame(m,OX,OZ,ANGLE)
    f.rect(0,.046,0,56.1,103.12,'dcd5c3',MARBLE)
    for i in range(-25,26):
        f.rect(0,.054,i*2,20.86,.391,'5d5b59',MARBLE)
    for s in (-1,1):
        f.rect(5.95*s,.057,0,.27,102.91,'373b40',MARBLE)
        f.rect(6.23*s,.058,0,.047,102.91,'c9a974',METAL)
    for side in (-1,1):
        for end in (-1,1):
            f.solid(side*19.17,end*28.62,17.4,45.76,9.12,'bf7048',BRICK,top='a39c90')
            f.box(side*19.17,8.82,end*28.62,17.74,.44,45.98,'b1ada3',CEMENT)
            for i in range(6):
                retail(f,side,end*(9.55+i*7.62),i+side*3+end*4)
        f.box(19.17*side,9.11,0,17.4,.31,12.,'aaa696',CEMENT,bottom=True)
        f.box(19.17*side,8.48,0,17.4,.64,11.48,'ddd5bd',STONE,bottom=True)
        for s in (-1,1):
            f.box(side*19.17,4.42,s*5.69,17.4,.32,.32,FASCIA,METAL)
            f.box(side*19.17,.25,s*5.7,17.4,.37,.31,'5b5048',STONE)
            f.box(side*19.17,3.54,s*5.44,13.18,.083,.167,'ffedbf',NEON,bottom=True)
        f.box(0,4.12,51.19*side,20.98,5.06,.61,'b76a46',BRICK,bottom=True)
        f.sign(0,6.41,51.61*side,0 if side>0 else math.pi,15.48,1.82,'255667','EL CARMEN  ·  PERALES','fff4ea',True)
        f.box(0,3.97,51.46*side,21.09,.39,1.91,'aea99e',STONE,bottom=True)
        for x in (-7.82,7.82):
            f.solid(x,51.06*side,5.15,.88,4.22,'c77b53',BRICK)
    # Display windows on the east facade, interrupted by a second open access.
    for s in (-1,1):
        f.box(27.84,4.62,s*28.62,.2,.48,45.71,'bab3a9',CEMENT)
        for j in range(8):
            f.box(27.91,1.11,s*(8.74+j*5.57),.138,2.44,4.78,'365360',GLASS)
    entry(f)
    roof(f)
    balconies(f)
    columns(f)
    cafe(f)
    info(f)
    # Give shoppers routes at their own height instead of sampling roads.
    for a,b,y in [((-.4,-35),(-.4,39),.062),((-1.87,43),(-1.87,-41),.062),
                  ((7.85,-32),(7.85,24),.062),((-8.27,37),(-8.27,-26),.062),
                  ((8.81,-47),(8.81,43),STOREY),((-7.96,46),(-7.96,-46),STOREY),
                  ((7.42,35),(7.42,-27),STOREY),((-9.31,-34),(-9.31,23),STOREY)]:
        m.promenades.append([*f.xy(*a),*f.xy(*b),y])
    for z in range(-40,41,10):m.lights.append(f.xy(-.46,z))
    for p,h in m.polygons[start:]:
        polys.append(Polygon(zip(p[::2],p[1::2])))
    f.point('retail',-1.42,32.,'Galería de El Carmen')
