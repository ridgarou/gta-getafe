"""Street-scale architectural studies in local frames, oriented on the IGN plan.
All surfaces, structural details and signs are drawn in code. The reference
photographs and orthophotos are not mapped onto the game world.
"""
import math
from landmarks import Frame
from stations import stations
from campus import courtyard as university
from mesh import *
from sanctuary import roof, arch, steps, sculpture
from surface import oval, tube

STONEWORK='d5c7b1'
TRAVERTINE='ede3d2'
ZINC='3b4149'
SLATE='454852'
WROUGHT='333333'
OCHRE='ce8461'
PAVING=29
PLASTER=24


def turn(f,x,z,a):
    return Frame(f.parent,*f.xy(x,z),f.angle+a,f.scale,f.base)


def cruciform(f,x,y,z,h,c=WROUGHT):
    f.box(x,y,z,.044*h,h,.05*h,c)
    f.box(x,y+.66*h,z,.48*h,.043*h,.048*h,c,bottom=True)


def oculus(f,x,y,z,r,wall='cd9676',rim='d9b393',open_back=False):
    """Circular opening in a square spandrel. Complete returns on all four sides."""
    def circle(i,d,depth):
        a=i*math.tau/32
        return x+d*math.cos(a),y+d*math.sin(a),z+depth
    for i in range(32):
        def edge(j):
            a=j*math.tau/32
            return circle(j,r*1.63/max(abs(math.sin(a)),abs(math.cos(a))),0)
        f.quad(circle(i,r,0),edge(i),edge(i+1),circle(i+1,r,0),wall,BRICK,n=(0,0,1))
        f.quad(circle(i,r,.105),circle(i,1.3*r,.105),circle(i+1,1.3*r,.105),circle(i+1,r,.105),
               tint(rim,.921 if i%2 else 1.),STONE,n=(0,0,1))
        f.quad(circle(i,1.3*r,.105),circle(i,1.3*r,0),circle(i+1,1.3*r,0),circle(i+1,1.3*r,.105),wall)
        f.quad(circle(i,r,-.46),circle(i,r,.105),circle(i+1,r,.105),circle(i+1,r,-.46),wall,BRICK)
        if not open_back:
            f.tri((x,y,z-.045),circle(i,r,-.045),circle(i+1,r,-.045),'354655',GLASS,n=(0,0,1))


def arcade(f,x,y,z,w,h,top,d,c):
    """Lintel with a true semicircular void. Open to the sky on either side."""
    r=w*.5
    def point(i,s):
        a=math.pi*i/16
        return x+r*math.cos(a),y+h-r+r*math.sin(a),z+s*d*.5
    for i in range(16):
        for s in (-1,1):
            a,b=point(i,s),point(i+1,s)
            f.quad(a,b,(b[0],top,b[2]),(a[0],top,a[2]),c,BRICK,n=(0,0,s))
        f.quad(point(i,-1),point(i+1,-1),point(i+1,1),point(i,1),tint(c,.73),BRICK)
    f.rect(x,top,z,w,d,c,BRICK)


def caserio(f):
    """Old church at the Caserío de Perales. The nave is open from above."""
    wall='ce9878'
    rim='d4a080'
    ashlar='c1bbb2'
    f.rect(0,.028,0,19,33,'cbbeb1',PAVING)
    f.rect(0,.039,0,13.28,27.56,'817e64',CEMENT)
    # Leave an open centre, including the upper window, oculus and paired bells.
    for s in (-1,1):
        a=turn(f,s*6.71,0,s*math.pi*.5)
        a.solid(0,0,27.76,.56,13.98,wall,BRICK)
        a.box(0,.05,.22,27.82,1.65,.32,ashlar,STONE)
        a.box(0,1.65,.3,27.85,.13,.26,STONEWORK,STONE)
        for i in range(5):
            x=(i-2)*5.48
            for j in range(4):
                a.box(x,2.24+j*2.03,.288,3.8,1.67,.04,'e1ccae',STONE)
            a.box(x-2.37,1.56,.36,.91,9.85,.23,wall,BRICK)
            a.box(x-2.37,11.31,.42,1.17,.23,.39,rim,BRICK)
            oculus(a,x,11.83,.43,.715,wall,rim)
            a.box(x,10.68,.46,2.41,.132,.18,'c38c68',BRICK)
        for y,h,dep in [(12.94,.18,.88),(13.31,.22,1.06),(13.77,.16,.91)]:
            a.box(0,y,0,28.27,h,dep,rim,BRICK,bottom=True)
    f.solid(0,-13.7,13.99,.64,13.97,wall,BRICK)
    f.box(0,13.32,-13.7,14.4,.33,1.,rim,BRICK)
    f.solid(0,13.72,13.98,.61,6.61,wall,BRICK)
    for s in (-1,1):
        f.box(3.904*s,6.58,13.72,6.16,4.08,.61,wall,BRICK)
        f.box(4.067*s,10.6,13.72,5.84,2.25,.61,wall,BRICK)
        f.box(4.43*s,.07,14.,5.18,1.66,.35,ashlar,STONE)
        for x in (2.12,5.73):
            f.box(x*s,1.68,14.06,.87,10.26,.224,wall,BRICK)
            f.box(x*s,11.74,14.11,1.24,.23,.33,rim,BRICK)
        f.box(4.51*s,2.12,14.06,1.17,2.11,.16,'b66b4b',BRICK)
    f.box(0,9.99,13.72,2.49,.62,.61,wall,BRICK)
    f.box(0,12.83,13.72,14.02,1.67,.64,wall,BRICK)
    f.box(0,13.27,13.72,14.39,.31,1.03,rim,BRICK)
    f.box(0,14.47,13.72,14.26,.18,.83,rim,BRICK)
    arch(f,0,.01,14.15,3.19,5.55,'493d37',TRAVERTINE,.453)
    f.box(0,.06,14.25,.035,3.89,.025,'171817')
    for i in range(-2,3):f.box(i*.29,6.51,13.87,.041,3.61,.046,WROUGHT)
    oculus(f,0,11.719,14.06,.708,wall,rim,True)
    # Rebuilt brick espadaña, with two empty arches.
    for i in (-1,0,1):f.box(2.05*i,14.47,13.75,.744,4.77,.73,wall,BRICK)
    for s in (-1,1):arcade(f,1.025*s,14.53,13.75,1.315,2.47,19.1,.728,wall)
    for y,h,w,d in [(17.22,.13,4.98,1.),(18.9,.26,5.09,1.08),(19.24,.13,5.21,1.18)]:
        f.box(0,y,13.75,w,h,d,rim,BRICK)
    for z in (-12.,-5.,3.,11.):
        f.plant(9.68,z,.718,'tree0')
    f.plant(-9.45,17.1,.84,'tree2')
    f.plant(7.92,16.3,.86,'tree1')
    f.point('star',0,17.44,'Antigua iglesia de los Santos Justo y Pastor')


def courtyard(f):
    """Current parish of Perales, brick, tile, freestanding white bell opening.
    The frieze is an original abstract sun and olive branch motif."""
    brick='f3bc61'
    tile='bd7947'
    f.rect(.7,.027,13.1,26.,22.2,'dfcfbb',PAVING)
    for x in (-5.85,5.85):f.rect(x,.034,14.,.25,18.1,'9e5e49')
    f.solid(0,-3.86,18.4,16.46,8.52,brick,BRICK)
    f.box(0,8.44,-3.86,19.2,.36,17.28,'f5eddb',STONE,bottom=True)
    roof(f,0,8.78,-3.86,19.3,17.47,3.29,tile,5.72)
    f.cyl(0,11.98,-3.86,.71,1.03,'a95234',8)
    f.cone(0,13.01,-3.86,.9,.638,tile,8)
    cruciform(f,0,13.53,-3.86,1.32)
    f.solid(0,5.2,21.5,4.86,4.,brick,BRICK)
    roof(f,0,4.07,5.36,22.26,5.95,1.16,tile,2.6)
    f.box(0,3.9,5.37,22.31,.26,5.77,'f6eee1',STONE,bottom=True)
    f.box(0,.01,7.63,21.45,.65,.1,'535458')
    f.box(0,0,7.76,3.1,3.64,.33,'784029')
    f.box(0,.01,7.98,2.6,2.8,.12,'342626')
    f.sign(0,3.41,7.99,0,4.46,.64,'fbebcb','SANTOS JUSTO Y PASTOR','4c3628')
    for x in (-3.38,3.38):cruciform(f,x,1.46,7.86,1.16)
    for x in (-6.89,6.89):
        f.box(x,1.21,7.75,2.4,1.69,.2,'544a40',GLASS)
        for j in range(-5,6):f.box(x+j*.219,1.17,7.91,.039,1.84,.045,WROUGHT)
    f.box(0,5.16,4.36,16.,3.12,.148,'77513a')
    for i in range(-12,13):
        for j in range(5):
            f.quad((i*.617-.303,5.38+j*.538,4.461),(i*.617+.303,5.38+j*.538,4.461),
                   (i*.617+.303,5.91+j*.538,4.461),(i*.617-.303,5.91+j*.538,4.461),
                   ('bb8b55','b38048','a78659','c9a677','c59d72')[(i*i+2*j)%5],STONE)
    for k in (-5.7,-2.95,0.,2.95,5.7):
        for j in range(16):
            def ray(a,r):return k+r*math.sin(a*math.tau/16),6.73+r*math.cos(a*math.tau/16),4.481
            f.tri(ray(j,0),ray(j,1.17 if j%2 else .65),ray(j+1,.65 if j%2 else 1.17),
                  ('5d6554','dbc16f','724938','878155')[j%4])
        oval(f,(k,6.73,4.489),(.48,.48,.054),'d8ad5e',STONE,12,7)
    for s in (-1,1):
        f.solid(s*10.78,12.1,6.28,12.25,3.79,brick,BRICK)
        roof(f,10.78*s,3.8,12.1,7.14,12.87,1.29,tile,2.85)
        f.box(s*10.78,.11,12.12,6.34,.59,12.38,'535458')
        for z in (10.08,14.3):f.box(s*7.61,1.17,z,.18,1.58,2.28,'4a3e34',GLASS)
    # Campanile just right of the frieze.
    x,z=11.39,2.21
    f.solid(x,z,3.17,2.37,9.02,'dfd7bf',BRICK)
    for s in (-1,1):f.box(x+1.384*s,9.,z,.421,3.11,2.37,'ded9c8',BRICK)
    f.box(x,12.06,z,3.17,.41,2.37,'dfd9c9',BRICK,bottom=True)
    roof(f,x,12.47,z,3.72,2.94,1.05,'856147')
    cruciform(f,x,13.39,z,2.11)
    f.box(x,11.59,z,2.61,.14,.12,WROUGHT)
    f.cyl(x,9.99,z,.67,1.04,'514332',16,.35)
    f.cyl(x,11.01,z,.3,.67,'53442f',12)
    f.cyl(x,9.79,z,.11,.44,'3e3830',9)
    f.point('star',0,13.91,'Parroquia Santos Justo y Pastor')
    out=Frame(f.parent,6334.,-2109.2,1.08)
    out.box(0,.01,0,20.72,5.91,48.95,'d39169',FACADE,facade=[(7,2),(14,2)])
    out.block(0,0,20.72,48.95,5.91)
    roof(out,0,5.91,0,21.06,49.51,3.45,'b76a48',4.03)
    out.solid(0,-22.77,27.11,6.73,6.04,'e5ab7d',BRICK)
    roof(turn(out,0,-22.77,math.pi*.5),0,6.04,0,7.04,27.62,1.56,'a75f44')
    for x in (-14.6,-7.85,-1.7,5.7,13.4,18.4):
        f.plant(x,24.51,.91,'tree2')
    for z in (-11.,-2.,6.,14.,21.,27.):
        f.plant(19.2,z,1.06,'pine')


def district_landmarks(m):
    caserio(Frame(m,7649.,-1542.7,-math.pi*.25))
    courtyard(Frame(m,6349.69,-2165.83,1.078))
    cathedral(Frame(m,168.25,76.94,-1.411))
    stations(m)
    university(m)


def clock(f,x,y,z,r):
    for j in range(48):
        def p(i,k,a):
            t=i*math.tau/48
            return x+k*r*math.sin(t),y+k*r*math.cos(t),z+a
        f.tri((x,y,z),p(j,.97,0),p(j+1,.97,0),'f8f2de',n=(0,0,1))
        f.quad(p(j,.947,.05),p(j,1.04,.05),p(j+1,1.04,.05),p(j+1,.947,.05),ZINC,n=(0,0,1))
        if j%4==0:
            f.quad(p(j-.22,.68,.07),p(j-.16,.9,.07),p(j+.16,.9,.07),p(j+.22,.68,.07),ZINC,n=(0,0,1))
    for angle,size in [(-1.3,.57),(.49,.81)]:
        tube(f,[(x,y,z+.08),(x+r*size*math.sin(angle),y+r*size*math.cos(angle),z+.08)],.042,ZINC)
    oval(f,(x,y,z+.09),(.084,.084,.085),ZINC,0,8,4)


def spire(f):
    """Octagonal lantern over the northern bell tower, capped with slate."""
    shade='383e48'
    for b,h,d,t in [(29.92,.36,4.92,4.85),(30.28,1.91,4.71,3.04),(32.19,.66,3.05,2.38),
                    (32.85,.21,2.5,2.6),(33.06,.25,2.6,2.18),(33.31,2.54,2.05,1.94),
                    (35.85,.24,2.4,2.24),(36.09,.82,2.32,1.43),(36.91,.15,1.75,1.65),
                    (37.06,1.55,1.37,1.31),(38.61,.14,1.61,1.55),(38.75,.95,1.47,.84),
                    (39.7,.26,1.07,1.08),(39.96,4.33,1.12,.055)]:
        f.cyl(0,b,0,d,h,shade,8,t,0,True,math.pi*.125)
    for j in range(8):
        a=turn(f,0,0,j*math.pi*.25)
        for y,depth,w,h in [(33.39,1.95,.86,2.17),(37.14,1.32,.56,1.32)]:
            arch(a,0,y,depth,w,h,'171921','877e76',.089)
            a.box(w*.73,y-.06,depth,.14,h+.29,.133,'7a7c7d')
        a.box(.777,32.96,1.897,.084,3.54,.088,'9c9688')
        if j%2==0:
            a.box(0,30.28,3.59,1.27,1.66,1.12,'434850',0)
            arch(a,0,30.48,4.19,.66,1.14,'272124','9c9b95',.135)
            roof(a,0,31.9,3.58,1.56,1.49,.47,SLATE)
    oval(f,(0,44.31,0),(.368,.386,.362),'897a4c')
    cruciform(f,0,44.55,0,2.21)


def cathedral(f):
    """La Magdalena. Asymmetric west front, nave and polygonal east end."""
    brick='b97a5c'
    buff='ceb595'
    rock='d5bb9f'
    clay='aa7651'
    corn='bfa787'
    f.rect(0,.067,31.94,28.3,7.83,'c9b9ae',PAVING)
    f.solid(-.43,0,27.7,44.64,16.9,rock,STONE)
    f.box(-.43,16.81,0,28.33,.4,45.21,'a7907b',STONE,bottom=True)
    roof(f,-.43,17.21,.25,28.93,46.67,5.51,clay)
    for s in (-1,1):
        a=turn(f,-.43+13.81*s,0,math.pi*.5*s)
        a.box(0,0,.03,44.7,1.87,.29,'b5a18e',STONE)
        a.box(0,1.82,.13,44.82,.18,.36,STONEWORK,STONE)
        for j in range(4):
            x=-16.6+j*11.06
            arch(a,x,10.62,.12,2.68,4.25,'4c4745','dfc9ac',.26)
            a.box(x,10.52,.22,3.31,.23,.49,corn,STONE)
            for i in (-1,0,1):a.box(x+i*.67,10.69,.2,.08,3.42,.09,'674e40')
            a.box(x,13.43,.2,2.71,.12,.1,'745544')
        for x in (-21.75,-10.65,.12,11.02,21.79):
            for y,h,dep,w in [(0,2.12,2.06,1.79),(2.12,6.83,1.71,1.51),
                              (8.95,6.19,1.54,1.46),(15.14,1.98,.93,1.31)]:
                a.box(x,y,dep*.45,w,h,dep,'c8ac90',STONE)
                a.box(x,y+h-.164,dep*.45,w+.151,.17,dep+.15,'dfc8b0',STONE,bottom=True)
            a.tri((x-.72,17.45,.64),(x+.72,17.45,.64),(x,19.5,-1.7),corn,BRICK)
            roof(a,x,18.43,-2.62,1.98,2.94,1.05,clay)
            a.box(x,17.29,-1.4,1.27,1.34,.83,corn,STONE)
    f.cyl(-1.1,.03,-21.6,7.72,17.69,rock,8,7.72,STONE,True,math.pi*.125)
    f.cyl(-1.1,17.72,-21.6,7.99,.29,corn,8,8.11,STONE,True,math.pi*.125)
    f.cyl(-1.1,18.,-21.6,8.12,4.36,clay,8,0.,ROOF,False,math.pi*.125)
    f.block(-1.1,-24.12,11.37,7.96,17.74)
    for i in (-1,0,1):
        a=turn(f,-1.1,-21.6,math.pi+i*math.pi*.25)
        arch(a,0,11.12,7.18,1.36,3.96,'433f39','ddc8ad',.23)
        a.box(2.94,.04,7.16,1.05,15.46,1.3,'c0aa8d',STONE)
    for x,z,w,d,h in [(13.45,-25.1,12.54,8.78,8.46),(15.35,-15.86,8.68,10.93,8.04)]:
        f.solid(x,z,w,d,h,rock,STONE)
        roof(f,x,h,z,w+.59,d+.71,2.84,clay,3.)
        for k in (-2.47,1.88):f.box(x+k,3.4,z-d*.5,1.46,2.42,.124,'554a42')
    # Towers are different heights. The shorter one has a gently curved crest.
    for s,height in ((-1,29.52),(1,18.36)):
        x=-.39+s*8.46
        f.solid(x,25.9,8.02,7.95,height,brick,BRICK)
        for a in (0,s*math.pi*.5):
            side=turn(f,x,25.9,a)
            side.box(0,.06,3.98,8.05,2.11,.26,'c9ae91',STONE)
            side.box(0,2.04,4.08,8.17,.23,.37,'d8c4ac',STONE)
            for i in range(17 if s<0 else 14):
                side.box(0,2.33+i*1.096,4.,4.22+.501*(i%3),.817,.103,rock,STONE)
            side.box(0,8.04,4.04,8.2,.15,.28,'dcc9b4',STONE,bottom=True)
            if s==-1:
                for t in (-1,1):
                    arch(side,t*1.404,22.26,4.027,1.42,3.28,'2d2828','99573f',.231)
                    side.cyl(t*1.404,23.12,4.22,.595,.75,'736241',12,.266)
                    side.box(t*1.404,23.89,4.23,.29,1.37,.132,'554333')
                clock(side,0,27.65,4.181,1.14)
                for y,w in [(21.23,.2),(26.42,.13),(28.77,.14),(29.27,.23)]:
                    side.box(0,y,4.06,8.27,w,.4,'d79e7a',BRICK,bottom=True)
        if s==-1:
            f.box(x,29.41,25.9,8.72,.53,8.58,'d9a586',BRICK,bottom=True)
            spire(turn(f,x,25.9,0))
        else:
            def crown(q):
                return x+8.22*(q-.5),18.6+1.67*math.sin(math.pi*q)**2.4
            for i in range(18):
                (a,h),(b,k)=crown(i/18),crown((i+1)/18)
                f.quad((a,18.2,29.89),(b,18.2,29.89),(b,k,29.89),(a,h,29.89),brick,BRICK)
                f.quad((a,h,29.97),(b,k,29.97),(b,k,22.),(a,h,22.),clay,ROOF,n=(0,1,0))
                f.quad((a,h-.22,30.02),(b,k-.22,30.02),(b,k,30.02),(a,h,30.02),'d5a28a',BRICK)
    # Pale dressed limestone entrance against the ochre brick.
    f.solid(-.4,25.63,9.49,7.53,9.22,TRAVERTINE,STONE)
    steps(f,-.42,0,29.52,10.04,2.,.71,5)
    arch(f,-.41,.7,29.61,3.63,6.74,'3a2a27','b4a290',.37)
    f.box(-.41,.7,29.79,.139,4.86,.13,'87705d')
    for s in (-1,1):
        for j in range(2):
            x=-.41+s*(2.67+j*1.11)
            for y,h,r,rt in [(.5,1.08,.51,.51),(1.58,.26,.56,.47),(1.84,5.37,.423,.361),
                             (7.21,.34,.47,.566),(7.55,.37,.584,.584)]:
                f.cyl(x,y,29.71,r,h,'e9e1d4',12,rt,STONE)
        f.box(-.41+s*2.37,9.11,28.59,.67,3.88,1.26,TRAVERTINE,STONE)
        f.cyl(-.41+s*3.48,9.44,29.1,.23,1.55,TRAVERTINE,12,.06)
        oval(f,(-.41+s*3.48,11.,29.1),(.29,.32,.29),STONEWORK)
    for y,h,w,d in [(7.88,.36,9.37,1.41),(8.24,.77,9.18,1.32),(9.01,.31,9.77,1.86)]:
        f.box(-.41,y,29.37,w,h,d,'e4d7c6',STONE,bottom=True)
    f.box(-.41,9.22,27.76,5.24,3.56,2.6,TRAVERTINE,STONE)
    f.cyl(-.41,12.71,27.74,2.48,.61,'ddd2c7',16,1.83,STONE)
    f.cyl(-.41,13.32,27.74,1.83,.56,ZINC,16,1.11)
    f.cyl(-.41,13.88,27.74,.61,.7,ZINC,12,.31)
    cruciform(f,-.41,14.58,27.74,1.58)
    arch(f,-.41,9.66,29.11,1.6,2.65,'b4a591','ded3c7',.18)
    sculpture(f,-.41,9.68,29.37,2.31,0,False,'f1e7d6')
    f.tri((-8.14,17.1,23.725),(7.28,17.1,23.725),(-.43,22.73,23.725),rock,STONE,n=(0,0,1))
    cruciform(f,-.43,22.63,23.52,2.06,'83664b')
    f.point('star',0,34.,'Catedral de la Magdalena')
