"""Original 3D interpretation of the summit of Cerro de los Ángeles, Getafe.

+Z in this frame goes from the basilica, across the forecourt, to the old
monument. The datum for the summit esplanade is taken from the relief grid.
"""
import math
import random

from landmarks import Frame
from mesh import *
from relief import ANGLE, CENTRE, TOP
from surface import oval, tube, surface, rangef, spline

LIME='e3ded0'
GRANITE='bcb6af'
SLATE='515860'
MORTAR='918b85'
CAP='ede8dd'
COPPER='59645c'
DARK='34333b'
ROSE='cc8663'
TILE_RED='b56545'
BRONZE='594338'
PINE='4d7753'
PLAZA=29


def steps(f,x,y,z,w,depth,h,count,c=GRANITE):
    """Top tread centred on (x, z). The flight rises towards local -Z."""
    for j in range(count):
        d=(count-1-j)*depth/count
        f.box(x,y+j*h/count,z+d*.5,w,h/count+.008,d+depth/count,c,STONE)
        if w>3:
            f.box(x,y+(j+1)*h/count-.033,z+d+depth/(2*count),w,.038,.058,CAP)


def roof(f,x,y,z,w,d,h,c=TILE_RED,hip=0.):
    for s in (-1,1):
        a,b=(x+w*.5*s,y,z+d*.5),(x+w*.5*s,y,z-d*.5)
        p,q=(x,y+h,z+d*.5-hip),(x,y+h,z-d*.5+hip)
        k=math.hypot(w*.5,h)
        f.quad(a,b,q,p,c,ROOF,n=(s*h/k,w*.5/k,0))
        f.tri((x-w*.5,y,z+s*d*.5),(x+w*.5,y,z+s*d*.5),p if s>0 else q,
              c if hip else ROSE,ROOF if hip else BRICK,n=(0,.7 if hip else 0,s*.71 if hip else s))
        f.box(x+s*w*.49,y-.14,z,.27,.15,d,'815b47')
    f.box(x,y+h-.04,z,.23,.145,d-2*hip+.08,'9c593a')


def arch(f,x,y,z,w,h,color,trim='d5c6ad',thickness=.19):
    r=w*.5
    spring=y+h-r
    f.box(x,y,z,w,h-r+.01,.092,color)
    for s in (-1,1):
        f.box(x+s*(r+thickness*.5),y,z+.015,thickness,h-r,.154,trim,STONE)
        f.box(x+s*(r+thickness*.5),spring-.14,z+.056,thickness+.21,.175,.21,trim,STONE)
    def p(i,radius,d=.0):
        a=math.pi*i/16
        return x+radius*math.cos(a),spring+radius*math.sin(a),z+.061+d
    for i in range(16):
        f.tri((x,spring,z+.061),p(i,r),p(i+1,r),color,n=(0,0,1))
        f.quad(p(i,r),p(i,r+thickness,.053),p(i+1,r+thickness,.053),p(i+1,r),
               tint(trim,.92 if i%2 else 1.),STONE,n=(0,0,1))


def sculpture(f,cx,base,cz,h,pose=0,large=False,c=CAP):
    """Carved drapery, shoulders and hands of the stone figures, in proportion."""
    def p(x,y,z):return cx+x*h,base+y*h,cz+z*h
    def vol(x,y,z,a,b,d,shade=c,rot=0.,n=8):
        oval(f,p(x,y,z),(a*h,b*h,d*h),shade,STONE,n if large else 6,n//2+2 if large else 4,.945,rot)
    def path(seq,r,shade=c):
        tube(f,[p(*pt) for pt in seq],[v*h for v in r],shade,STONE,10 if large else 5,True)
    profile=[(.0,.137,.121,.011),(.047,.149,.112,.006),(.207,.124,.098,.002),
             (.397,.108,.085,.014),(.51,.119,.101,.006),(.618,.118,.089,.0),
             (.732,.136,.096,0.),(.797,.119,.084,.0),(.826,.054,.051,.003)]
    def cloth(u,v):
        y,w,d,z=spline(profile,v*(len(profile)-1))
        a=u*math.tau
        folds=1+.09*math.cos(10*a+v*1.67)+.038*math.sin(a*16-v*2.7)
        return p(math.sin(a)*w*folds-.019*(1-v),y,z+math.cos(a)*d*folds)
    surface(f,cloth,44 if large else 9,17 if large else 6,c,STONE,lambda a:(a[0]-cx,0.,a[2]-cz),True)
    vol(0,.841,.004,.046,.078,.052,n=10)
    vol(.0,.923,-.008,.076,.083,.073,tint(c,.87),n=18)
    vol(.0,.908,.034,.057,.079,.063,n=18)
    if large:
        vol(0,.893,.092,.01,.024,.016,n=10)
        vol(0,.858,.057,.047,.044,.037,tint(c,.9),n=12)
        for i in range(-2,3):
            x=.027*i
            path([(x,.933,-.071),(x*1.19,.876,-.067),(x*1.6,.822,-.055),(x*1.7,.807,-.069)],
                 [.022,.018,.019,.009],tint(c,.88))
        path([(-.093,.762,.049),(-.082,.56,.091),(-.067,.45,.104),(-.086,.16,.125),(-.074,.015,.137)],
             [.027,.019,.014,.017,.021],tint(c,.97))
        for s in (-1,1):
            vol(.073*s,.878,.021,.022,.075,.051,tint(c,.9),rot=.23*s,n=10)
            vol(.022*s,.919,.087,.021,.0045,.009,tint(c,.73),rot=.14*s)
            vol(.082*s,.022,.094,.035,.02,.055)
    for s in (-1,1):
        if large:
            elbow=(s*.225,.715 if s<0 else .581,.035)
            wrist=(s*.321,.805 if s<0 else .526,.117)
            hand=(s*.362,.84 if s<0 else .497,.134)
        else:
            arm=((pose+int(s))%5)
            elbow=(s*.144,.582+.024*arm,.052)
            wrist=(s*.078 if arm<3 else s*.18,.424+.087*arm,.147)
            hand=(wrist[0],wrist[1]+.029,wrist[2]+.025)
        path([(.076*s,.747,-.003),(.14*s,.721,.006),elbow,wrist],[.062,.07,.058,.043])
        if large:
            # Sleeves drape under the forearms with a fold from elbow to wrist.
            ex,ey,ez=elbow
            wx,wy,wz=wrist
            vol(ex,ey-.047,ez,.073,.109,.066,rot=-s*.12,n=14)
            path([(.126*s,.68,.007),(ex,ey-.11,ez),(wx*.957,wy-.045,wz)],
                 [.038,.051,.042],tint(c,.943))
            path([elbow,wrist,hand],[.039,.028,.021])
            for i in range(4):
                x,y,z=hand
                path([(x-.005*s,y+.008*i,z),(x+(.031-.003*abs(i-2))*s,y+.01*i+(.013 if s<0 else -.022),z+.006)],
                     [.006,.0035])
        else:vol(*hand,.026,.037,.023)


def basilica(f):
    f.focus(0,0)
    # White ashlar front, lateral doors and the three niches.
    f.solid(0,0,43.72,44.,8.78,LIME,STONE)
    f.block(0,0,8.07,8.07,51.74)
    f.solid(0,22.94,20.,2.1,8.8,'dedaca',STONE)
    for s in (-1,1):
        f.solid(s*22.87,-5.7,2.38,12.,7.53,GRANITE,STONE)
        f.box(s*21.6,0,0,.37,8.89,44.36,CAP,STONE)
        x=s*13.85
        f.box(x,.46,22.18,4.27,5.14,.33,MORTAR,STONE)
        f.box(x,.56,22.41,3.54,4.68,.22,'d4cfc5',STONE)
        f.box(x,.59,22.56,2.95,4.52,.113,'2b221f')
        for q in (-1,1):
            f.box(x+q*.711,.68,22.63,1.31,4.21,.074,'493128')
            f.box(x+q*.22,2.1,22.7,.09,.75,.13,'b88d53')
            for j in range(3):f.box(x+q*.71,1.05+1.23*j,22.704,1.02,1.02,.08,'301f19')
        f.box(x,5.61,22.29,4.79,.25,1.16,CAP,STONE)
        f.box(x,5.41,22.29,4.33,.2,.96,GRANITE,STONE)
        for j in range(5):f.box(s*21.82,0,-18+j*9,.52,8.66,.47,CAP,STONE)
        for j in range(6):
            f.box(s*21.96,2.8,-19.6+j*7.31,.1,2.82,2.61,'434642',GLASS)
        steps(f,x,.02,22.75,6.12,2.48,.61,5)
    for x in [-9.88,-5.9,-1.98,1.98,5.9,9.88]:
        f.box(x,.54,24.07,.53,7.89,.38,CAP,STONE)
    f.box(0,0,24.22,19.92,.88,.57,GRANITE,STONE)
    steps(f,0,.01,24.46,21,2.85,.88,6)
    for j in (-1,0,1):
        x=j*3.96
        arch(f,x,1.57,24.12,1.89,3.85,'5f615b','dbd4c7',.18)
        f.box(x,.92,24.39,1.64,.72,.76,LIME,STONE)
        f.box(x,5.88,24.12,2.04,1.63,.19,'c8c0b5',STONE)
        f.box(x,5.94,24.24,1.89,1.48,.081,LIME,STONE)
        sculpture(f,x,1.63,24.42,3.43,j,c='716f69')
    f.box(0,8.42,0,44.79,.38,44.88,GRANITE,STONE)
    f.box(0,8.73,0,45.11,.29,45.41,CAP,STONE)
    f.box(0,8.42,23,20.53,.61,3.02,CAP,STONE)
    f.box(0,7.53,24.23,20.35,.86,.37,'f0e9dd',STONE)
    for i,(a,x,w) in enumerate([('VENID A MÍ TODOS',-15.91,10.38),('LOS QUE TRABAJÁIS Y VIVÍS AGOBIADOS',0,19.1),
                                ('Y YO OS ALIVIARÉ',15.91,10.41)]):
        f.label(x,7.92,24.47 if i==1 else 22.14,0,w,a,'625b51',True)
    # Monumental double staircase and flanking carved groups.
    f.box(0,9.,0,16.3,4.96,15.82,'bcb8b0',STONE)
    for d in (-1,1):
        g=Frame(f.parent,f.x,f.z,f.angle+(math.pi if d==-1 else 0),base=TOP)
        steps(g,0,9.02,7.,12.45,14.4,4.88,29)
        for s in (-1,1):
            for j in range(7):
                x=s*(7.58+(j%2)*1.17)
                z=8.5+j*1.92
                y=13.57-j*.66
                g.box(s*8.01,9.,z,3.55,y-8.52,2.26,LIME,STONE)
                g.box(s*8.,y+.45,z,3.77,.21,2.31,CAP,STONE)
                sculpture(g,x,y+.66,z,2.62+(j*17%6)*.18,j+int(s),c='e6e3d8')
            tube(g,[(s*6.46,14.3,6.75),(s*6.46,9.52,21.38)],.27,CAP,STONE,6,True)
    f.block(0,0,16.3,15.82,14.2)
    for j in range(4):f.box(0,13.93+j*.47,0,11-j*.65,.47,10-j*.63,LIME if j%2 else GRANITE,STONE)
    for i in range(4):
        g=Frame(f.parent,f.x,f.z,f.angle+i*math.pi*.5,base=TOP)
        for y0,y1,a,b in [(15.81,19.2,4.47,4.34),(19.2,37.31,4.34,3.06),(37.31,39.61,3.06,2.71)]:
            g.quad((-a,y0,a),(a,y0,a),(b,y1,b),(-b,y1,b),LIME,STONE,n=(0,.06,.997))
            for s in (-1,1):
                g.quad((s*(a-.73),y0,a+.16),(s*a,y0,a+.16),(s*b,y1,b+.16),(s*(b-.73),y1,b+.16),CAP,STONE,n=(0,.063,.997))
        g.box(0,15.86,4.46,6.91,2.89,.32,GRANITE,STONE)
        g.box(0,16.08,4.74,5.14,2.51,.24,CAP,STONE)
        for s in (-1,1):g.box(s*1.82,16.42,4.94,.69,1.44,.181,'aea08b',STONE)
        g.box(0,19.11,4.4,8.04,.38,.72,CAP,STONE)
    f.box(0,37.06,0,6.83,.32,6.83,'c8c4ba',STONE)
    f.box(0,39.5,0,5.92,.36,5.9,LIME,STONE)
    for j,name in enumerate(['REINO','EN','ESPAÑA']):
        f.label(0,39.14-.69*j,3.28,0,[2.52,1.08,3.1][j],name,'827765',True)
    sculpture(f,0,31.8,3.44,4.77,c=LIME)
    for s in (-1,1):
        sculpture(f,s*1.44,25.45,4.21,5.36,int(s),c='dfdacd')
        for k in range(6):
            oval(f,(s*(2.88+.11*k),29.22+.32*k,4.),(1.48,.27,.42),LIME,STONE,8,4,.79,s*(.42+.087*k))
    oval(f,(0,30.69,4.29),(1.13,1.41,.7),GRANITE,STONE)
    oval(f,(0,30.7,4.77),(.91,1.12,.54),'e7dfc9',STONE)
    sculpture(f,0,39.81,0,11.96,large=True,c='ece8da')
    f.point('star',0,29,'Basílica del Sagrado Corazón')

def chapel(f):
    # Nave in exposed brick, twin courses of limestone, slate lantern.
    # The church follows the transverse axis of the plaza, facing its steps.
    f.focus(0,0)
    f.solid(0,0,11.44,36.,10.89,ROSE,BRICK)
    f.box(0,0,0,11.82,1.35,36.3,'c3ac91',STONE)
    f.box(0,10.63,0,12.02,.37,36.71,'e5b983')
    roof(f,0,11.,0,12.31,36.76,3.09)
    f.solid(0,-6,20.87,10.2,10.91,ROSE,BRICK)
    for s in (-1,1):
        for i in range(5):
            f.box(s*5.79,1.26,14.61-i*5.5,.44,9.43,.67,'d6a77a',BRICK)
            f.box(s*5.74,5.63,11.99-i*5.5,.22,3.48,1.96,'c5a184',STONE)
            f.box(s*5.83,5.82,11.99-i*5.5,.22,3.12,1.65,'3e3934',GLASS)
        f.box(s*3.23,1.22,18.19,.82,10.08,.46,'d49466',BRICK)
        for t in (3.18,7.44,10.47):
            f.box(0,t,18.18,11.78,.16,.29,'e2b78a',STONE)
        f.box(s*4.44,7.53,18.23,1.27,1.41,.2,'e6caa7',STONE)
        f.box(s*4.44,7.78,18.36,.77,.91,.12,'b78051')
    f.box(0,1.05,18.21,6.42,5.62,.52,'e7d2ae',STONE)
    arch(f,0,1.19,18.51,4.24,4.76,'201f22','e5d6b7',.47)
    f.label(0,6.31,18.61,0,5.47,'NTRA. SRA. DE LOS ÁNGELES','4e4738',True)
    f.box(0,6.68,18.46,6.84,.23,1.54,'e6d3ac',STONE)
    f.box(0,7.41,18.45,2.24,2.98,.25,'e0b588',STONE)
    f.box(0,7.67,18.62,1.74,2.49,.18,'493a34',GLASS)
    f.box(0,12.,18.21,.81,.82,.22,'e4c3a9')
    for s in (-1,1):
        tube(f,[(s*5.98,11.,18.4),(0,14.12,18.4)],.128,'e2bd98',STONE,6)
    steps(f,0,.03,18.69,7.3,4.16,1.16,7)
    for x,z,y in [(0,-6,13.),(-6.14,14.2,10.3)]:
        r=6.79 if x==0 else 3.13
        f.cyl(x,9.82,z,r,y-9.83,'c08157',8,style=BRICK,yaw=math.pi/8)
        f.cyl(x,y,z,r+.29,.35,'ebc7a6',8,style=STONE,yaw=math.pi/8)
        f.cyl(x,y+.35,z,r+.42,2.28,TILE_RED,8,2.74,ROOF,yaw=math.pi/8)
        f.cyl(x,y+2.55,z,2.78,4.9,'c98259',8,style=BRICK,yaw=math.pi/8)
        for i in range(8):
            a=math.tau*i/8.
            g=Frame(f.parent,*f.xy(x,z),f.angle+a,1.,TOP)
            arch(g,0,y+3.46,2.6,.88,2.36,'46352c','c99663',.145)
        f.cyl(x,y+7.37,z,3.01,.31,'e2ba92',8,yaw=math.pi/8)
        f.cyl(x,y+7.65,z,3.1,1.96,SLATE,8,.95,yaw=math.pi/8)
        f.cyl(x,y+9.58,z,.99,3.42,SLATE,8,.045)
        f.cyl(x,y+12.76,z,.096,2.35,'554132',8)
        f.box(x,y+14.22,z,1.43,.115,.115,'614931')
    # Corner bell tower with a square brick base beneath the octagonal spire.
    f.solid(-6.14,14.2,5.64,5.59,10.38,ROSE,BRICK)
    for i in range(3):f.box(-6.14,1.41+4.26*i,14.2,5.81,.22,5.83,'dbb78c',STONE)
    f.point('star',0,24,'Ermita de Nuestra Señora de los Ángeles')


def cloister(f,w,d,h,seminary=False):
    f.focus(0,0)
    # Keep the central courtyard open when seen from the aircraft.
    k=9.6
    for i in range(4):
        width,depth=(w,d) if i%2==0 else (d,w)
        g=Frame(f.parent,f.x,f.z,f.angle+i*math.pi/2,1.,TOP)
        z=depth*.5
        g.solid(0,z-k*.5,width,k,h,'c68060' if not seminary else 'd7b092',BRICK)
        r=Frame(f.parent,*g.xy(0,z-k*.5),g.angle+math.pi/2,1.,TOP)
        roof(r,0,h,0,k+.49,width+.47,2.27,hip=4.78)
        g.box(0,0,z+.08,width,1.13,.37,'c1a790',STONE)
        for j in range(3):
            y=1.84+j*(h-2.57)/3
            g.box(0,y-.45,z+.165,width,.24,.31,'e2bb8a')
            count=round(width/3.78)
            for s in range(count):
                x=((s+.5)/count-.5)*width
                g.box(x,y,z+.13,1.7,2.51,.22,'e1c49d',STONE)
                g.box(x,y+.131,z+.27,1.43,2.25,.12,'706151' if s%3 else '414440',GLASS)
                g.box(x,y+.17,z+.37,.071,2.19,.12,'c09a79')
        g.box(0,h-.3,z+.15,width+.56,.34,.72,'e4bc96',STONE)
    if not seminary:
        f.solid(0,d*.5+1,12.4,4.,h+3.36,ROSE,BRICK)
        f.box(0,h+3.25,d*.5+1.,13.44,.36,5.38,'e7bf98')
        roof(f,0,h+3.61,d*.5+1.,13.08,5.07,2.42)
        arch(f,0,.78,d*.5+3.05,3.22,4.97,BRONZE,'d6a16c',.48)
        steps(f,0,.03,d*.5+3.31,8.48,2.67,.76,5)
        for i in (-1,0,1):
            f.box(3*i,6.05,d*.5+3.,1.97,6.96,.21,'e8c89f',STONE)
            f.box(3*i,6.32,d*.5+3.17,1.44,6.45,.17,'654a36',GLASS)
        f.point('star',0,d*.5+7,'Convento de las Carmelitas')


def old_memorial(f):
    f.focus(0,0)
    f.solid(0,0,32.,15.46,3.41,'b2aba0',STONE)
    steps(f,0,.02,7.8,43.72,7.58,2.49,14)
    for i in range(5):
        f.box(0,3.25+i*.61,0,18-i*1.48,.65,9-i,'baa991',STONE)
    f.box(0,6.16,0,7.73,2.45,4.14,'b7aa94',STONE)
    oval(f,(0,9.04,.11),(.96,1.08,.88),'a69986',STONE,11)
    for s in (-1,1):
        f.solid(s*16.,0,3,14,2.54,GRANITE,STONE)
        for i in range(5):
            x=s*(4.1+i*2.39)
            h=5.28-.45*i
            sculpture(f,x,h,1.96*(i%2)-.71,3.05+.22*i,2*i,c='b4a896')
            if i<4:f.box(x,3.33,-.74,2.72,h-3.23,6.48,'bdad94',STONE)
        for z in [8.14,10.09,12.21,14.35]:
            f.box(s*8.55,0,z,.46,max(.4,(15.8-z)*.35),1.96,'bab4a9',STONE)
        for j in range(3):f.plant((14+3*j)*s,-6.,1.42+.18*j,'cypress')
    for x in range(-39,40):
        f.box(x*.43,2.52,7.72,.049,1.94,.07,'272827')
    for y in [2.91,4.28]:f.box(0,y,7.72,34.06,.091,.079,'282828')
    f.point('star',0,17.4,'Monumento antiguo')


def landscape(f):
    f.focus(0,83)
    f.rect(0,.067,84,70.43,122.4,'c6bdb0',PLAZA)
    for i in range(-3,4):f.rect(i*8.6,.075,84,.18,122.5,'988f85',STONE)
    for j in range(14):f.rect(0,.078,26+j*8.6,69.92,.17,'9a9187',STONE)
    f.rect(0,.07,145.5,68.79,5.3,'b5a999',STONE)
    f.rect(.0,.077,163.,71.6,26.92,'aea699',PLAZA)
    f.rect(0,.088,163.6,22.4,4.46,'bbafa6',STONE)
    # Twin lines of pines, benches, cypresses by the old monument.
    for s in (-1,1):
        x=s*31.7
        f.rect(x,.081,85.44,6.52,115.33,'818946',GRASS)
        for j in range(13):
            z=28.8+j*9.39
            f.plant(x,z,1.18+((j*3+int(s))%5)*.11,'pine')
            f.plant(x+1.5*s,z+1.8,.89,'bush')
            if j%2==1:
                f.parent.add('bench',*place(f,x-2.19*s,.084,z+1.12),f.angle-s*math.pi*.5)
            if j%3==0:
                u,v=f.xy(x-2.8*s,z+3.65)
                f.parent.add('lamp',u,.087,v,f.angle-s*1.571)
                f.parent.lights.append((u,v))
        for i in range(6):f.plant(s*(6.71+i*4.61),158.6,1.11 if i%2 else .91,'bush')
        for j in range(13):
            if s>0:f.plant(51.41,-5.+j*11.54,1.37,'cypress')
            elif j in (2,3,4,5):f.plant(-42.6,-5.+j*11.54,1.29,'pine')
    # A stone path and a continuous band of shrubs link the two north buildings.
    f.rect(-50.2,.068,161.1,8.68,8.87,'c9bdae',PLAZA)
    f.rect(-49.61,.068,131.,6.31,53.79,'c9bdae',PLAZA)
    for j in range(8):f.plant(-44.77,111.+j*5.,.97,'bush')
    f.point('star',0,82,'Cerro de los Ángeles')
    f.car('compact',-31,154.,0.,6)
    f.car('suv',29.6,153.1,math.pi,1)
    f.car('bike',24.8,153.,math.pi,4)


def place(f,x,y,z):
    a,b=f.xy(x,z)
    return (a,y,b)


def build_cerro(m):
    f=Frame(m,*CENTRE,ANGLE,base=TOP)
    basilica(f)
    landscape(f)
    old_memorial(Frame(m,*f.xy(0,192),ANGLE+math.pi,base=TOP))
    chapel(Frame(m,*f.xy(-78.4,163),ANGLE+math.pi/2,base=TOP))
    cloister(Frame(m,*f.xy(-79,129.2),ANGLE+math.pi/2,1.,TOP),41.8,39.,12.76)
    cloister(Frame(m,*f.xy(-80.4,224.1),ANGLE+math.pi/2,.965,TOP),31.4,35.,13.2,True)
    # Bracket the forecourt with rows of cypresses, then thicken the crowns
    # behind the promenade and along the switchback. Leave the right-hand
    # parking apron and the service lane open, as in the orthophoto.
    rng=random.Random(236)
    for j in range(1450):
        x,z=rng.uniform(-158,168),rng.uniform(-142,212)
        if -121<x<-20 and z>70:continue
        if -43<x<43 and -36<z<196:continue
        if -125<x<-68 and -12<z<70:continue
        if -45<x<54 and z>=180:continue
        px,pz=f.xy(x,z)
        if not m.free(px,pz,2.4):continue
        if any((u-px)**2+(v-pz)**2<32 for a in range(int(px//6)-1,int(px//6)+2)
               for b in range(int(pz//6)-1,int(pz//6)+2) for u,v in m.trees.get((a,b),())):continue
        q,idx=m.g.nearest((px,pz))
        if math.dist(q,(px,pz))<m.g.edges[idx][2]+2.93:continue
        m.plant(px,pz,rng.uniform(.91,1.56),'pine')
    # Roadside entrance and little picnic clearings in the pinewood.
    x,z=3575.3,-406.55
    gate=Frame(m,x,z,.121,base=m.relief.at(x,z))
    gate.solid(0,0,12.8,7.8,3.35,'bf6341',BRICK,-.96)
    roof(gate,0,2.41,0,13.34,8.,1.39)
    gate.label(0,1.55,3.98,0,9.59,'CERRO DE LOS ÁNGELES','28292a',True)
    gate.label(0,.76,3.98,0,4.4,'DIÓCESIS DE GETAFE','7a3d23')
    rng=random.Random(508)
    for j in range(5250):
        x,z=rng.uniform(3440,4487),rng.uniform(-879,76)
        q=(x-3956.)**2+(z+414.)**2
        if q<140**2 or q>472**2:continue
        if 3810<x<4104 and -682<z<-430:continue
        if 4050<x<4100 and -518<z<-352:continue
        m.try_plant(x,z,rng.uniform(.75,1.57),'pine',7.05)
    for x,z in [(3653,-430),(3783,-371),(3633,-655)]:
        for i in range(3):
            for dz in (-1,1):
                m.add('bench',x+i*4,.014,z+dz*.94,math.pi if dz>0 else 0)
                m.add('bin',x+i*4+1.6,.019,z+dz*1.4)
            m.add('table',x+i*4,.01,z,0,.84)
