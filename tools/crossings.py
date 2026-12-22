"""Road markings, crossing signs and two-phase lights from mapped OSM points."""
from collections import defaultdict
import math
from shapely import Point

from landmarks import Frame
from mesh import PAINT, METAL
from surface import oval, tube

STRIPE='eee9db'
BLUE='1f58a5'
DARK='202a2d'
POLE='615e58'
METAL_POLE='93999a'


def signal(m,phase):
    m.cyl(0,0,0,.117,.279,DARK,12,.089,METAL)
    m.cyl(0,.27,0,.079,3.54,'2a5a51',10,.061,METAL)
    m.box(0,2.38,.118,.472,1.396,.214,DARK,bottom=True)
    m.box(0,2.425,.216,.426,1.307,.06,'d9d5bd')
    m.box(0,2.447,.248,.384,1.262,.044,'141d1e')
    for j,tone in enumerate(('44faad','ffc23b','ff3731')):
        y=2.671+j*.397
        oval(m,(0,y,.266),(.177,.18,.071),DARK,0,12,6)
        oval(m,(0,y,.314),(.145,.147,.05),tone,42+j+3*phase,14,7)
        for k in range(10):
            a,b=math.pi*(k/10),math.pi*((k+1)/10)
            def p(t,z):return .171*math.cos(t),y+.173*math.sin(t),z
            m.quad(p(a,.285),p(b,.285),p(b,.492),p(a,.492),'252b2a')
    # Tactile push button and post bands.
    m.box(0,1.012,.076,.157,.247,.131,'f4b545')
    oval(m,(0,1.162,.151),(.045,.047,.016),DARK,0,8,5)


def crossing_sign(m):
    m.cyl(0,0,0,.056,3.08,METAL_POLE,8,.047,METAL)
    m.box(0,2.209,.057,.877,.871,.05,'eaeade',bottom=True)
    m.box(0,2.232,.085,.834,.825,.021,BLUE)
    m.tri((-.381,2.355,.101),(.381,2.355,.101),(0,3.011,.101),STRIPE,n=(0,0,1))
    for j in range(5):m.box((j-2)*.116,2.382,.102,.069,.023,.012,DARK)
    oval(m,(.033,2.767,.117),(.042,.041,.013),DARK,0,8,4)
    for path in [[(.029,2.709),(-.009,2.569),(-.113,2.458)],
                 [(-.009,2.581),(.081,2.512),(.117,2.461)],
                 [(-.121,2.571),(-.063,2.669),(.033,2.691),(.111,2.607)]]:
        tube(m,[(x,y,.117) for x,y in path],.021,DARK,0,5)


def yield_sign(m):
    m.cyl(0,0,0,.054,3.11,METAL_POLE,8,.045,METAL)
    for k,color in enumerate(['ae2529','eee8d7']):
        s=.491-.108*k
        z=.063+.009*k
        m.tri((-s,2.852+s*.58,z),(s,2.852+s*.58,z),(0,2.852-s*1.16,z),color,n=(0,0,1))
    oval(m,(0,1.817,.051),(.385,.385,.034),BLUE,0,15,7)
    for k in range(3):
        a=k*math.tau/3.
        def p(t,r):return r*math.cos(t),1.817+r*math.sin(t),.101
        tube(m,[p(a+.14*j,.228) for j in range(9)],.032,STRIPE,0,5)
        m.tri(p(a+1.09,.125),p(a+1.196,.306),p(a+1.69,.211),STRIPE,n=(0,0,1))


def zebra(m,count):
    for j in range(count):
        # The unit width is scaled to the road edge, eliminating overshoot.
        m.rect((j+.5)/count-.5,0,0,.49/count,3.1,STRIPE,PAINT)


def register(cat):
    for i in range(2):cat.register('light'+str(i),signal,i)
    cat.register('crossing',crossing_sign)
    cat.register('yield',yield_sign)
    for k in [5,7,9,11,15]:cat.register('zebra'+str(k),zebra,k)


def band(m,x,z,yaw,r):
    n=min([5,7,9,11,15],key=lambda count:abs(count-2*r))
    m.add('zebra'+str(n),x,.071,z,yaw,(2*r-.284,1.,1.))


def build(m):
    graph=m.g
    found=[]
    signals=[]
    seen=defaultdict(list)
    for _,tags,p in graph.raw['nodes']:
        code=tags.get('highway')
        if code not in ('traffic_signals','crossing'):continue
        point=Point(p)
        idx=graph.lookup.nearest(point)
        line=graph.lines[idx]
        a,b,r,title,kind,one,circle=graph.edges[idx]
        if line.distance(point)>2.63 or kind in (3,4) or circle:continue
        if title.startswith(('A-','M-45','M-50','R-')):continue
        t=line.project(point)
        if code=='traffic_signals' and (t<3. or line.length-t<3.) and line.length>17:
            t=6.75 if t<3. else line.length-6.75
        spot=line.interpolate(t)
        x,z=spot.x,spot.y
        u,v=(graph.nodes[b][j]-graph.nodes[a][j] for j in [0,1])
        angle=math.atan2(u,v)
        found.append((code!='traffic_signals',x,z,int(idx),angle))
    # Keep physical signals before adding redundant zebra nodes at the same stop.
    for ordinary,x,z,idx,yaw in sorted(found):
        a,b,r,title,kind,one,circle=graph.edges[idx]
        gx,gz=math.floor(x/9),math.floor(z/9)
        nearby=[q for i in range(gx-1,gx+2) for j in range(gz-1,gz+2) for q in seen[i,j]]
        if any(math.hypot(x-u,z-v)<(7.6 if ordinary else 10.36) and abs(math.cos(yaw-angle))>.81
               for u,v,angle in nearby):continue
        if 310.<x<1272. and 554.<z<2510.:continue
        f=Frame(m,x,z,yaw)
        band(m,x,z,yaw,r)
        seen[gx,gz].append((x,z,yaw))
        phase=int(abs(math.cos(yaw))>abs(math.sin(yaw)))
        # Only the approaching driver sees the lamps. Phase is encoded in the
        # reusable surface and in the navigation table, with a shared clock.
        for s in ([1] if one else [1,-1]):
            u,v=f.xy(-s*(r+.535),-s*2.087)
            if not m.free(u,v,.33):continue
            if ordinary and (s<0 or kind==1 or kind==0 and idx%3):continue
            name='crossing' if ordinary else 'light'+str(phase)
            m.add(name,u,.038,v,yaw+(math.pi if s==1 else 0))
            if not ordinary:
                f.rect(0 if one else -.5*s*r,.074,-s*2.364,2*r-.391 if one else r-.251,.282,STRIPE,PAINT)
                signals.append([a if s==1 else b,b if s==1 else a,x,z,phase])
    m.signals=signals
    m.crossings=[(x,z) for group in seen.values() for x,z,_ in group]
    print(f'{len(m.crossings)} mapped crossings and {len(signals)} controlled approaches')
