"""Santa María Magdalena, Getafe. Original model in metres.
Proportions from J. M. Real Pingarrón, El chapitel de la Catedral de la
Magdalena de Getafe (2020), pp. 4–5, 9 and 16–19. No scanned artwork in-game.
"""
import math
from landmarks import Frame
from mesh import METAL, tint
from surface import oval, tube

SLATE = 38
STONE = 'b7afa2'
IRON = '32363a'
SEAM = '9c9b95'
PITCH = '444857'
TOWER = 33.
PAVILION = 5.5
LANTERN = 3.8
NEEDLE = 12.7
CROSS = TOWER + PAVILION + LANTERN + NEEDLE


def bell(f, x, y, z, diameter, height):
    """Turned bronze, hollow mouth, suspended clapper and timber yoke."""
    r = diameter * .5
    contour = [(0.,1.), (.09,.97), (.19,.85), (.46,.71), (.83,.64), (.94,.58), (1.,.26)]
    for (a,ra),(b,rb) in zip(contour,contour[1:]):
        f.cyl(x,y+a*height,z,ra*r,(b-a)*height,'947451',20,rb*r,METAL,top=False)
    for t,rr in [(.05,.993),(.145,.926),(.8,.68),(.84,.68)]:
        f.cyl(x,y+t*height,z,rr*r,.022,'bc9e6d',20,style=METAL,top=False)
    f.disk(x,y+.059,z,r*.95,'382e29',20)
    f.cyl(x,y-.07,z,.032,.21,IRON,9)
    oval(f,(x,y-.068,z),(.067,.097,.067),'765237',METAL,10,5)
    f.box(x,y+height-.01,z,.134,.21,.093,IRON)
    f.box(x,y+height+.14,z,diameter*1.35,.17,.23,'634731',bottom=True)


def dormer(a,y,d,w,h):
    a.box(0,y,d-.29,w,h,.58,PITCH,SLATE)
    a.box(0,y+.04,d+.035,w*.61,h*.8,.086,'171923')
    a.box(0,y+h-.07,d-.2,w*1.22,.11,.73,SEAM,METAL,bottom=True)
    for s in (-1,1):
        a.box(s*w*.394,y,d+.07,w*.088,h,.095,SEAM,METAL)
        a.quad((0,y+h+.32,d+.22),(w*.66*s,y+h,d+.22),
               (w*.66*s,y+h,d-.65),(0,y+h+.32,d-.65),SEAM,METAL)
    a.tri((0,y+h+.32,d+.21),(-w*.66,y+h,d+.21),(w*.66,y+h,d+.21),IRON)
    a.cyl(0,y+h+.31,d+.11,.037,.27,IRON,8,.01)


def spire(f):
    """Square slate pavilion, open octagonal lantern, four dormers and vane."""
    def face(i):
        return Frame(f.parent, f.x, f.z, f.angle+i*math.pi*.25, f.scale, f.base)

    def tier(y,h,r,t,color=PITCH,style=SLATE):
        f.cyl(0,y,0,r,h,color,8,t,style,yaw=math.pi/8)

    # The 1988 survey gives the width across the cornice as 8.10 m.
    f.box(0,32.76,0,8.10,.24,8.10,'d5a182',3,bottom=True)
    for i in range(0,8,2):
        a=face(i)
        for (h,w),(k,v) in [((33.,4.05),(33.7,3.54)),((33.7,3.54),(37.46,2.44))]:
            a.quad((-w,h,w),(w,h,w),(v,k,v),(-v,k,v),PITCH,SLATE)
            tube(a,[(w,h,w),(v,k,v)],.045,SEAM,METAL,6)
        dormer(a,33.65,3.68,.96,1.52)
    # Taper out from the square to the octagonal gallery.
    f.box(0,37.42,0,4.91,.16,4.91,SEAM,METAL,bottom=True)
    tier(37.56,.64,2.84,3.48)
    tier(38.2,.12,3.5,3.48,SEAM,METAL)
    tier(38.32,.18,3.44,3.2)
    for i in range(8):
        a=face(i)
        # One arched opening per face, with daylight between the jambs.
        half=2.27*math.sin(math.pi/8)
        d=2.27*math.cos(math.pi/8)
        r=.572
        for sign in (-1,1):
            a.box(sign*(half+r)*.5,38.48,d,half-r+.024,3.52,.244,PITCH,SLATE)
            a.box(sign*r,38.52,d+.142,.078,2.49,.104,SEAM,METAL)
        for j in range(12):
            def arc(index,radius,z):
                theta=index*math.pi/12
                return radius*math.cos(theta),40.94+radius*math.sin(theta),z
            l,b=arc(j,r,d+.12),arc(j+1,r,d+.12)
            a.quad(l,b,(b[0],42.,b[2]),(l[0],42.,l[2]),PITCH,SLATE,n=(0,0,1))
            a.quad(arc(j,r,d+.162),arc(j,r+.07,d+.162),
                   arc(j+1,r+.07,d+.162),arc(j+1,r,d+.162),SEAM,METAL,n=(0,0,1))
            a.quad(l,arc(j,r,d-.12),arc(j+1,r,d-.12),b,IRON)
        # Sloped gallery with wrought iron balusters, ball finials and spikes.
        a.box(0,39.43,3.054,2.56,.055,.067,IRON,METAL,bottom=True)
        for j in range(10):
            x=(j-5)*.253
            a.box(x,38.37,3.054,.078 if j==0 else .03,1.11,.042,IRON,METAL)
        a.box(-1.265,38.36,3.054,.121,1.24,.121,IRON,METAL)
        oval(a,(-1.265,39.68,3.054),(.114,.113,.113),IRON,METAL,10,6)
        a.cyl(-1.265,39.77,3.054,.061,.434,IRON,8,0.)
    bell(f,0,40.31,.1,1.02,.85)
    bell(f,0,38.89,.1,.53,.90)
    for s in (-1,1):
        f.box(s*.731,38.5,0,.136,3.51,.19,'533e32')
    f.box(0,39.93,0,1.53,.1,.15,IRON,METAL)
    f.box(0,41.32,0,1.55,.18,.27,'654936')
    tier(41.94,.18,2.44,2.54,SEAM,METAL)
    tier(42.12,.18,2.55,2.57)
    tier(42.3,1.82,2.56,1.23)
    tier(44.12,.48,1.23,1.05)
    tier(44.6,.18,1.08,1.36,SEAM,METAL)
    for i in range(0,8,2):
        dormer(face(i),42.55,2.086,.735,1.08)
    # 18.94 m from the base to the seat of the ball.
    tier(44.78,.86,1.36,.975)
    tier(45.64,6.3,.975,.052)
    for i in range(8):
        angle=i*math.pi/4+math.pi/8
        tube(f,[(math.cos(angle)*r,h,math.sin(angle)*r) for h,r in
                [(44.78,1.36),(45.64,.975),(51.94,.052)]],.027,SEAM,METAL,5)
    f.cyl(0,51.83,0,.057,CROSS-51.83,IRON,10)
    oval(f,(0,52.34,0),(.4,.4,.4),'957a52',METAL,22,12)
    vane=face(1)
    vane.box(0,53.35,0,2.74,.068,.071,IRON,METAL,bottom=True)
    vane.tri((-1.63,53.38,0),(-1.09,53.58,0),(-1.09,53.16,0),IRON,METAL)
    vane.quad((.35,53.42,0),(1.39,53.74,0),(1.16,53.36,0),(.35,53.22,0),IRON,METAL)
    vane.box(0,54.45,0,1.23,.089,.092,IRON,METAL,bottom=True)
    for j in (-1,1):
        vane.box(j*.53,54.335,0,.081,.31,.095,IRON,METAL)
