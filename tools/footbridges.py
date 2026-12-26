"""Walkable public footbridges, with separate elevation from the road below."""
import math
from shapely import Point, LineString, STRtree
from decks import beam, deck, rail, raised
from mesh import CEMENT, METAL
from surface import tube

# OSM way -> (name, first and last vertex of level span, width, material family).
# The tight turns on the A-42 have two parallel ramps less than two metres apart.
SPANS={
    202315922:('Pasarela de Estudiantes',3,4,2.14,'steel'),
    202315925:('Pasarela de La Alhóndiga',3,4,1.51,'steel'),
    242880680:('Pasarela de El Greco',4,5,1.46,'steel'),
    286799760:('Pasarela de Los Molinos norte',3,4,3.55,'arch'),
    286799764:('Pasarela del Parque de Andalucía',2,3,3.67,'arch'),
    119566035:('Pasarela de El Bercial',1,2,2.77,'blue'),
    31454846:('Pasarela de Los Olivos',5,6,2.16,'blue'),
    41382663:('Pasarela de la calle Leganés',2,3,1.98,'steel'),
}
IVORY='e0e0d9'
RIM={'steel':'8e928c','arch':'e9e9dc','blue':'2c5993'}
FLOOR={'steel':'9a9a91','arch':'b3aaa1','blue':'a1a39e'}


def offset(pts,i):
    # Miter a railing at a bend. It must not extend across the walking line.
    def normal(j):
        a,b=pts[j:j+2]
        length=math.dist(a,b)
        return (a[1]-b[1])/length,(b[0]-a[0])/length
    if i==0:return normal(0)
    if i==len(pts)-1:return normal(i-1)
    u,v=normal(i-1)
    x,z=normal(i)
    k=max(.61,1.+u*x+v*z)
    return (u+x)/k,(v+z)/k


def bow(m,a,b,side,width):
    x,y,z=a
    dx,dz=b[0]-x,b[2]-z
    dist=math.hypot(dx,dz)
    ux,uz=-dz/dist,dx/dist
    # The access ramps turn 90 degrees into the main span. Pull both spring
    # points beyond the landings so the inner arch never pierces that path.
    inset=width*.5+.66
    assert dist>inset*2.+10.
    x,z=x+dx*inset/dist,z+dz*inset/dist
    dx,dz=dx*(1.-2.*inset/dist),dz*(1.-2.*inset/dist)
    dist-=2.*inset
    def point(t,h):
        w=side*(width*.5+.31+.81*h)
        return x+t*dx+w*ux,y+h*dist*.156-.27,z+t*dz+w*uz
    path=[point(i/32,math.sin(i*math.pi/32)) for i in range(33)]
    tube(m,path,.271,IVORY,METAL,10,True)
    for i in range(1,16):
        t=i/16
        tube(m,[point(t,0.),path[i*2]],.063,IVORY,METAL,6)
    return path


def supports(m,a,b,width):
    # A pier is considered only where it can stand off the playing lanes.
    x,y,z=a
    count=max(1,math.ceil(math.dist(a,b)/16.8))
    for j in range(count):
        t=j/count
        height=y*(1-t)+b[1]*t
        if height<1.6:continue
        X,Z=x+(b[0]-x)*t,z+(b[2]-z)*t
        near=m.g.lookup.query(Point(X,Z),predicate='dwithin',distance=13.)
        if any(m.g.lines[i].distance(Point(X,Z))<m.g.edges[i][2]+1.65 for i in near):continue
        m.cyl(X,.03,Z,.411,height-.52,'b3b0a7',12,.345,CEMENT)
        m.cyl(X,height-.78,Z,.37,.45,'adafa7',12,min(.75,width*.49),CEMENT)


def build(m):
    ways={i:pts for i,t,pts in m.g.ways if i in SPANS}
    m.bridge_paths=STRtree([LineString(p) for p in ways.values()])
    for k,(title,first,last,width,kind) in SPANS.items():
        pts=ways[k]
        heights=[0.]
        for a,b in zip(pts,pts[1:]):heights.append(heights[-1]+math.dist(a,b))
        step=6.57 if kind=='arch' else 5.94
        path=[]
        for i,(x,z) in enumerate(pts):
            height=.067+step*min(heights[i]/heights[first],
                        (heights[-1]-heights[i])/(heights[-1]-heights[last]),1.)
            path.append((x,height,z))
        # Walkers use the longest flat section over traffic. Leave bend room.
        a,b=max(zip(path[first:last],path[first+1:last+1]),key=lambda q:math.dist(*q))
        if math.dist(a,b)>8.:
            m.promenades.append([a[0],a[2],b[0],b[2],a[1]])
        normals=[offset(pts,i) for i in range(len(pts))]
        def edge(i,side):
            x,y,z=path[i]
            u,v=normals[i]
            return x+side*width*.5*u,y,z+side*width*.5*v
        for i,(a,b) in enumerate(zip(path,path[1:])):
            m.focus((a[0]+b[0])*.5,(a[2]+b[2])*.5)
            deck(m,a,b,width,k)
            sides=[(edge(i,s),edge(i+1,s)) for s in (-1,1)]
            (A,B),(C,D)=sides
            mat=RIM[kind]
            # Continuous deck top, joints and underside. Keep it open below.
            m.quad(C,D,B,A,FLOOR[kind],CEMENT)
            m.quad(raised(A,-.36),raised(B,-.36),raised(D,-.36),raised(C,-.36),'747872',METAL)
            for s,(p,q) in zip((-1,1),sides):
                if math.dist(p,q)<.012:continue
                beam(m,raised(p,.09),raised(q,.09),.136,.54,mat)
                rail(m,p,q,mat,spacing=2.11,h=1.27)
                # Repeated slim pickets without thousands of separate draw calls.
                m.quad(raised(p,.114),raised(q,.114),raised(q,1.241),raised(p,1.241),mat,50)
            if i==first and kind=='arch':
                left=bow(m,a,b,-1,width)
                right=bow(m,a,b,1,width)
                for j in range(8,26,4):tube(m,[left[j],right[j]],.132,IVORY,METAL)
            elif i==first:
                # Fine protective wire mesh only above the through lanes.
                for p,q in sides:
                    m.quad(raised(p,1.282),raised(q,1.282),raised(q,2.296),raised(p,2.296),mat,51)
                    beam(m,raised(p,2.33),raised(q,2.33),.047,.063,mat)
                    n=math.ceil(math.dist(p,q)/3.83)
                    for j in range(n+1):
                        x,y,z=[u+(v-u)*j/n for u,v in zip(p,q)]
                        m.box(x,y+1.23,z,.053,1.07,.053,mat,METAL)
            supports(m,a,b,width)
        m.points.append(('bridge',*pts[0],title))
    print(len(ways),'walkable overpasses,',round(sum(LineString(p).length for p in ways.values())),'m')
