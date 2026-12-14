"""Smooth parametric mesh primitives for body panels, tyres, cloth and faces."""
import math
from mesh import rings

PI=math.pi
TAU=math.tau


def unit(a):
    d=math.sqrt(sum(v*v for v in a))
    if d<1.e-10:return (0.,1.,0.)
    return tuple(v/d for v in a)


def sub(a,b):
    return a[0]-b[0],a[1]-b[1],a[2]-b[2]


def cross(a,b):
    return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]


def scale(a,m):
    return a[0]*m,a[1]*m,a[2]*m


def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def lerp(a,b,f):
    return a+(b-a)*f


def blend(a,b,f):
    return tuple(lerp(x,y,f) for x,y in zip(a,b))


def rangef(n,a=0.,b=1.):
    return [lerp(a,b,i/n) for i in range(n+1)]


def signed(v,k):
    return math.copysign(abs(v)**k,v)


def spline(values,t):
    """Catmull-Rom with tangents at the open ends."""
    n=len(values)-1
    t=max(0.,min(float(n),t))
    i=min(n-1,int(t))
    x=t-i
    a,b,c,d=values[max(0,i-1)],values[i],values[i+1],values[min(i+2,n)]
    return tuple(v+.5*x*(w-u+x*(2*u-5*v+4*w-z+x*(3*(v-w)+z-u))) for u,v,w,z in zip(a,b,c,d))


def grid(m,rows,color,style=0,hint=None,closed=False,tex=None):
    """Build per-vertex normals from a continuous grid with optional wrapped U."""
    h=len(rows)
    w=len(rows[0])
    normals=[]
    for i,strip in enumerate(rows):
        normalrow=[]
        for j,p in enumerate(strip):
            dx=sub(strip[(j+1)%w if closed else min(j+1,w-1)],strip[(j-1)%w if closed else max(j-1,0)])
            dy=sub(rows[min(i+1,h-1)][j],rows[max(0,i-1)][j])
            n=unit(cross(dx,dy))
            if hint is not None:
                target=hint(p) if callable(hint) else hint
                if dot(target,n)<0:n=scale(n,-1)
            normalrow.append(n)
        normals.append(normalrow)
    end=w if closed else w-1
    for i in range(h-1):
        for j in range(end):
            k=(j+1)%w
            a,b,c,d=rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j]
            n=(normals[i][j],normals[i][k],normals[i+1][k],normals[i+1][j])
            if tex:
                uv=tex(j,i,k,end,h-1)
            else:
                x,y=j/end,i/(h-1)
                u,v=(j+1)/end,(i+1)/(h-1)
                uv=(x,y,u,y,u,v,x,v)
            m.quad(a,b,c,d,color,style,uv,n)


def surface(m,fn,u,v,color,style=0,hint=None,closed=False):
    if isinstance(u,int):u=rangef(u)[:u] if closed else rangef(u)
    if isinstance(v,int):v=rangef(v)
    grid(m,[[fn(x,y) for x in u] for y in v],color,style,hint,closed)


def oval(m,center,radii,color,style=0,steps=14,rings_v=9,power=.93,tilt=0.):
    """Smooth superellipsoid with optional rotation about the longitudinal axis."""
    cx,cy,cz=center
    rx,ry,rz=radii
    a,b=math.cos(tilt),math.sin(tilt)
    def pt(u,v):
        lat=PI*(v-.5)*.9994
        elevation=signed(math.sin(lat),power)
        width=signed(math.cos(lat),power)
        x=rx*width*signed(math.cos(TAU*u),power)
        z=rz*width*signed(math.sin(TAU*u),power)
        y=elevation*ry
        return cx+x*a-y*b,cy+x*b+y*a,cz+z
    surface(m,pt,steps,rings_v,color,style,lambda p:sub(p,center),True)


def tube(m,path,r,color,style=0,sides=7,caps=False):
    """Sweep a circular cross-section along a polyline using parallel transport."""
    if len(path)<2:return
    if isinstance(r,(float,int)):r=[r]*len(path)
    axes=[unit(sub(path[min(i+1,len(path)-1)],path[max(0,i-1)])) for i in range(len(path))]
    right=unit(cross(axes[0],(0.,1.,0.) if abs(axes[0][1])<.9 else (0.,0.,1.)))
    rows=[]
    for origin,axis,radius in zip(path,axes,r):
        up=unit(cross(axis,right))
        right=unit(cross(up,axis))
        rows.append([tuple(origin[k]+radius*(right[k]*x+up[k]*y) for k in range(3)) for x,y in rings(sides,0)])
    grid(m,rows,color,style,closed=True)
    if caps:
        for i in range(sides):
            j=(i+1)%sides
            m.tri(path[0],rows[0][j],rows[0][i],color,style,n=scale(axes[0],-1))
            m.tri(path[-1],rows[-1][i],rows[-1][j],color,style,n=axes[-1])
