"""Cerro de los Ángeles, on a five-metre grid shared by rendering and physics.

Obra derivada de MDT05, servicio WCS consultado en 2026. CC BY 4.0 ign.es.
Run 'python tools/relief.py cerro.tif' to update the compact gameplay grid.
Data service and exact parameters are in docs/GETAFE.md. No network at runtime.
"""
from functools import lru_cache
import gzip
import json
import math
from pathlib import Path
import sys
import numpy as np
from mesh import GRASS, quad_uv

DEST=Path(__file__).parent/'data'/'cerro.json.gz'
OX,OZ=3455,-915
G=5
N=201
TOP=46.5
CENTRE=(3969.,-348.6)
ANGLE=math.atan2(-.37139,-.92848)


def soften(img,passes=1):
    for _ in range(passes):
        for axis in (0,1):
            img=(2*img+np.roll(img,1,axis)+np.roll(img,-1,axis))*.25
    return img


def smooth(a,b,q):
    f=np.clip((q-a)/(b-a),0,1)
    return f*f*(3-2*f)


def build(src):
    from PIL import Image
    from pyproj import Transformer
    image=Image.open(src)
    step=image.tag_v2[33550][0]
    _,_,_,left,top,_=image.tag_v2[33922]
    a=np.asarray(image,dtype=float)
    x,z=np.meshgrid(OX+np.arange(N)*G,OZ+np.arange(N)*G)
    east,north=Transformer.from_crs(4326,25830,always_xy=True).transform(x/85019.-3.731,40.3047-z/111041.)
    ex,ez=(east-left)/step-.5,(top-north)/step-.5
    i,j=np.floor(ex).astype(int),np.floor(ez).astype(int)
    if i.min()<0 or j.min()<0 or i.max()+1>=image.width or j.max()+1>=image.height:
        raise ValueError('The source raster must cover the whole hill')
    t,u=ex-i,ez-j
    field=(a[j,i]*(1-t)+a[j,i+1]*t)*(1-u)+(a[j+1,i]*(1-t)+a[j+1,i+1]*t)*u
    if not (585<field.min()<620 and 654<field.max()<680):
        raise ValueError('Unexpected elevation range')
    # Join the mountain to the flat road network and smooth lidar noise. Level
    # the forecourt and raised sanctuary terrace to suit the hand-built assets.
    h=soften(np.clip(field-610.5,0,TOP+4),15)
    ca,sa=math.cos(ANGLE),math.sin(ANGLE)
    ax=(x-CENTRE[0])*ca-(z-CENTRE[1])*sa
    az=(x-CENTRE[0])*sa+(z-CENTRE[1])*ca
    margin=np.maximum.reduce([ax-54.,-ax-85.,-az-53.,az-210.])
    margin=np.maximum(margin,np.minimum(-ax-51.,62.-az))
    margin=np.minimum(margin,np.maximum.reduce([ax+47.,-ax-105.,az-244.,138.-az]))
    mix=smooth(2,70,margin)
    h=soften(h*mix+(1-mix)*TOP,3)
    # The road climbs in a broad uninterrupted curve. Flatten its crossfall
    # near bends so the wheels of long vehicles can stay on the ground.
    data=json.loads(gzip.decompress((DEST.parent/'getafe.json.gz').read_bytes()))
    approach=next(p for k,t,p in data['ways'] if k==222299459)
    import shapely
    rr=shapely.LineString(approach)
    d=np.arange(0,rr.length+4.,4.)
    ends=shapely.line_interpolate_point(rr,d)
    qx=(shapely.get_x(ends)-OX)/G
    qz=(shapely.get_y(ends)-OZ)/G
    heights=h[np.clip(np.rint(qz).astype(int),0,N-1),np.clip(np.rint(qx).astype(int),0,N-1)]
    heights[:16]=0
    heights[-1]=TOP
    heights=np.maximum.accumulate(heights)
    for k in range(len(heights)-2,-1,-1):heights[k]=max(heights[k],heights[k+1]-.555)
    for _ in range(13):
        heights[1:-1]=heights[1:-1]*.5+(heights[:-2]+heights[2:])*.25
    pts=shapely.points(x,z)
    dist=shapely.distance(rr,pts)
    along=shapely.line_locate_point(rr,pts)
    w=(1.-smooth(5.,43.,dist))*smooth(14.,55.,along)
    h=h*(1-w)+w*np.interp(along,d,heights)
    h=soften(h,2)
    h[margin<-3]=TOP
    h*=1.-smooth(354.,490.,np.hypot(x-3955.,z+415.))
    h[:2,:]=h[-2:,:]=h[:,:2]=h[:,-2:]=0.
    cm=np.rint(h*100.).astype(int)
    out={'origin':[OX,OZ],'spacing':G,'width':N,'cm':cm.flatten().tolist()}
    DEST.write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0))
    print('Terrain',DEST,len(out['cm']),'points',cm.min()/100,cm.max()/100,'m')
    return out


class Relief:
    def __init__(self):
        self.data=json.loads(gzip.decompress(DEST.read_bytes()))
        assert self.data['origin']==[OX,OZ] and self.data['spacing']==G and self.data['width']==N
        self.grid=[v*.01 for v in self.data['cm']]

    def at(self,x,z):
        if not (OX<x<OX+(N-1)*G and OZ<z<OZ+(N-1)*G):return 0.
        f,g=(x-OX)/G,(z-OZ)/G
        i,j=int(f),int(g)
        u,v=f-i,g-j
        n=j*N+i
        h=self.grid
        if u+v<=1:return h[n]*(1.-u-v)+h[n+1]*u+h[n+N]*v
        return h[n+N+1]*(u+v-1)+h[n+N]*(1.-u)+h[n+1]*(1.-v)

    @lru_cache(maxsize=60000)
    def normal(self,i,j):
        n=N*j+i
        if i<=0 or j<=0 or i>=N-1 or j>=N-1:return (0.,1.,0.)
        x,z=self.grid[n-1]-self.grid[n+1],self.grid[n-N]-self.grid[n+N]
        k=1./math.sqrt(x*x+z*z+4*G*G)
        return x*k,2*G*k,z*k

    def draw(self,m):
        for j in range(N-1):
            z=OZ+j*G
            for i in range(N-1):
                n=j*N+i
                if max(self.grid[n],self.grid[n+1],self.grid[n+N],self.grid[n+N+1])<=0.:continue
                x=OX+i*G
                m.focus(x,z)
                # Same diagonal as Godot ground() and the decal clipper below.
                p=[(x+i0*G,self.grid[n+j0*N+i0]-.009,z+j0*G) for i0,j0 in [(0,1),(1,1),(1,0),(0,0)]]
                norms=[self.normal(i+i0,j+j0) for i0,j0 in [(0,1),(1,1),(1,0),(0,0)]]
                m.b.face(p,'898f52',GRASS,quad_uv(G,G),norms)

    def above(self,m,points,y,c,kind):
        """Split road markings at grid edges. This prevents stripes and
        footpaths from cutting through the road at changes of grade.
        """
        x,z=zip(*points)
        imin,imax=math.floor((min(x)-OX)/G),math.floor((max(x)-OX)/G)
        jmin,jmax=math.floor((min(z)-OZ)/G),math.floor((max(z)-OZ)/G)
        for i in range(imin,imax+1):
            x0=OX+i*G
            line=clip(clip(points,1,0,x0),-1,0,-x0-G)
            if len(line)<3:continue
            for j in range(jmin,jmax+1):
                z0=OZ+j*G
                piece=clip(clip(line,0,1,z0),0,-1,-z0-G)
                if len(piece)<3:continue
                for sign in (-1,1):
                    face=clip(piece,sign,sign,sign*(x0+z0+G))
                    if len(face)<3:continue
                    p=[(a,y+self.at(a,b),b) for a,b in face]
                    for k in range(2,len(p)):
                        a,b,d=p[0],p[k-1],p[k]
                        if abs((b[0]-a[0])*(d[2]-a[2])-(b[2]-a[2])*(d[0]-a[0]))<.000003:continue
                        m.tri(a,b,d,c,kind,n=self.normal(i,j))


def clip(poly,a,b,c):
    out=[]
    if not poly:return out
    x,z=poly[-1]
    d=a*x+b*z-c
    for px,pz in poly:
        f=a*px+b*pz-c
        if (d>=0)!=(f>=0):
            t=d/(d-f)
            out.append((x+t*(px-x),z+t*(pz-z)))
        if f>=0:out.append((px,pz))
        x,z,d=px,pz,f
    return out


if __name__=='__main__':
    build(sys.argv[1])
