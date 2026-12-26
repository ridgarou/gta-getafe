"""Shared elevated strips, landings and railings. Positions use (east, height, south).

A deck is indexed separately from the roads and supports a walker only when
approached at its own elevation. Cars crossing below keep their road height.
"""
import math
from mesh import METAL

# Markers used in city.json. A zero kind is an upstairs railing, never a plot.
RAIL, WALL, MESH, PARK, HEDGE, CLUB = range(6)


def segment(m,a,b,h,kind):
    x,y,z=a
    u,v,w=b
    if math.hypot(u-x,w-z)>.005:
        m.boundaries.append([x,z,u,w,y,v,h,kind])


def beam(m,a,b,width,depth,paint,style=METAL):
    """Rectangular beam along a slope. a and b are on its upper surface."""
    x,y,z=a
    u,v,w=b
    d=math.hypot(u-x,w-z)
    if d<.005:return
    nx,nz=(z-w)*.5*width/d,(u-x)*.5*width/d
    A=(x+nx,y,z+nz)
    B=(u+nx,v,w+nz)
    C=(u-nx,v,w-nz)
    D=(x-nx,y,z-nz)
    E=(x+nx,y-depth,z+nz)
    F=(u+nx,v-depth,w+nz)
    G=(u-nx,v-depth,w-nz)
    H=(x-nx,y-depth,z-nz)
    for p,q,r,s in [(A,B,C,D),(E,H,G,F),(E,F,B,A),(G,H,D,C),(H,E,A,D),(F,G,C,B)]:
        m.quad(p,q,r,s,paint,style)


def deck(m,a,b,width,group=0):
    # group 0 = covered retail gallery. The other values identify footbridges.
    m.decks.append([*a,*b,width,group])


def raised(p,h):
    return p[0],p[1]+h,p[2]


def rail(m,a,b,paint='34434d',spacing=1.6,h=1.1,solid=True):
    """Tubular upper and lower rails, with a collision surface at deck level."""
    x,y,z=a
    u,v,w=b
    steps=max(1,math.ceil(math.hypot(u-x,w-z)/spacing))
    for j in range(steps+1):
        t=j/steps
        m.box(x+(u-x)*t,y+(v-y)*t,z+(w-z)*t,.065,h,.065,paint,METAL)
    for k in (.116,h*.57,h):
        beam(m,raised(a,k),raised(b,k),.086 if k==h else .045,.057,paint)
    if solid:segment(m,a,b,h,RAIL)
