"""Geometry compiler for Kilómetro 13. Coordinates are metres, +x east, +z south."""
import math
import struct
import zstandard
from collections import defaultdict
from functools import lru_cache

WHITE='fff7dc'
ROAD, TILE, BRICK, FACADE, ROOF, GRASS, LAMP, GLASS, WATER = range(1,10)
PAINT, CEMENT, FIELD, BARK, NEON, RED, MODERN, RIBS, STONE, METAL, HALO = range(10,21)
BUILDING = (FACADE, MODERN)
# Each buffer contains one surface. Godot stores these five packed arrays natively.
PACK = struct.Struct('<II').pack
@lru_cache(maxsize=16384)
def rgb(color):
    if isinstance(color,tuple):
        return color
    return tuple(int(color[i:i+2],16)/255 for i in (0,2,4))

def tint(c,m):
    return tuple(min(1,v*m) for v in rgb(c))

class Buffer:
    def __init__(self):
        self.pts,self.nrms,self.cols,self.uvs,self.idx=[bytearray() for _ in range(5)]
        self.count=0

    def face(self,points,c,style,uv,n=None):
        a,b,d=points[0],points[1],points[-1]
        l=len(points)
        if n is None:
            e,f,g=b[0]-a[0],b[1]-a[1],b[2]-a[2]
            x,y,z=d[0]-a[0],d[1]-a[1],d[2]-a[2]
            nx,ny,nz=f*z-g*y,g*x-e*z,e*y-f*x
            inv=1/max(.000001,math.sqrt(nx*nx+ny*ny+nz*nz))
            n=(nx*inv,ny*inv,nz*inv)
        i=self.count
        if l==4:
            self.pts.extend(struct.pack('<12f',*a,*b,*points[2],*d))
            self.idx.extend(struct.pack('<6i',i,i+2,i+1,i+2,i,i+3))
            self.uvs.extend(struct.pack('<8f',*uv))
        else:
            self.pts.extend(struct.pack('<9f',*a,*b,*d))
            self.idx.extend(struct.pack('<3i',i,i+2,i+1))
            self.uvs.extend(struct.pack('<6f',*uv))
        if isinstance(n[0],(tuple,list)):
            self.nrms.extend(struct.pack('<%df'%(3*l),*(v for normal in n for v in normal)))
        else:
            self.nrms.extend(struct.pack('<3f',*n)*l)
        self.cols.extend(struct.pack('<4f',*rgb(c),style/255)*l)
        self.count+=l

    def index_vertices(self):
        """Weld matching corners only. Preserve every UV seam and normal break."""
        if not self.count:
            return
        chunks=(self.pts,self.nrms,self.cols,self.uvs)
        parts=(12,12,16,8)
        out=[bytearray() for _ in chunks]
        seen={}
        indices=[]
        for i in range(self.count):
            key=b''.join(data[i*width:(i+1)*width] for data,width in zip(chunks,parts))
            new=seen.get(key)
            if new is None:
                new=len(seen)
                seen[key]=new
                for target,data,width in zip(out,chunks,parts):
                    target.extend(data[i*width:(i+1)*width])
            indices.append(new)
        self.pts,self.nrms,self.cols,self.uvs=out
        self.count=len(seen)
        ids=[indices[v] for (v,) in struct.iter_unpack('<I',self.idx)]
        self.idx=bytearray(struct.pack(f'<{len(ids)}I',*ids))

    def serialize(self,compress):
        raw=bytearray()
        for kind,buf,width in [(36,self.pts,12),(36,self.nrms,12),(37,self.cols,16),(35,self.uvs,8),(30,self.idx,4)]:
            raw.extend(PACK(kind,len(buf)//width))
            raw.extend(buf)
        return len(raw),compress(raw)

def quad_uv(w,h):
    return (0,0,w,0,w,h,0,h)

class Model:
    def __init__(self,tile_size=120):
        self.tile_size=tile_size
        self.buffers=defaultdict(Buffer)
        self.level=0
        self.active_pos=(0,0)
        self.focus(0,0)

    def focus(self,x,z,level=0):
        self.active_pos=x,z
        self.level=level
        self.b=self.buffers[(math.floor(x/self.tile_size),math.floor(z/self.tile_size),level)]

    def detail(self,level):
        if self.level!=level:
            self.focus(*self.active_pos,level)

    def quad(self,a,b,c,d,color,style=0,uv=None,n=None):
        if uv is None:
            uv=quad_uv(math.dist(a,b), math.dist(a,d))
        self.b.face((a,b,c,d),color,style,uv,n)

    def tri(self,a,b,c,color,style=0,n=None):
        self.b.face((a,b,c),color,style,(0,0,1,0,0,1),n)

    def box(self,x,y,z,w,h,d,c,style=0,top=None,bottom=False,facade=None):
        # y is the elevation of the base. Faces use outward normals.
        a,b,l,r,t=x-w*.5,x+w*.5,z-d*.5,z+d*.5,y+h
        q=self.b.face
        u=quad_uv(w,h) if facade is None else quad_uv(*facade[0])
        v=quad_uv(d,h) if facade is None else quad_uv(*facade[1])
        q(((a,y,r),(b,y,r),(b,t,r),(a,t,r)),c,style,u,(0,0,1))
        q(((b,y,l),(a,y,l),(a,t,l),(b,t,l)),c,style,u,(0,0,-1))
        q(((b,y,r),(b,y,l),(b,t,l),(b,t,r)),c,style,v,(1,0,0))
        q(((a,y,l),(a,y,r),(a,t,r),(a,t,l)),c,style,v,(-1,0,0))
        if top is not False:
            q(((a,t,r),(b,t,r),(b,t,l),(a,t,l)),top or c,0 if top else style,quad_uv(w,d),(0,1,0))
        if bottom:
            q(((b,y,r),(a,y,r),(a,y,l),(b,y,l)),tint(c,.73),0,quad_uv(w,d),(0,-1,0))

    def rect(self,x,y,z,w,d,c,style=0):
        a,b,l,r=x-w*.5,x+w*.5,z-d*.5,z+d*.5
        self.b.face(((a,y,r),(b,y,r),(b,y,l),(a,y,l)),c,style,quad_uv(w,d),(0,1,0))

    def strip(self,x,z,xx,zz,y,width,c,style=0,off=0):
        dx,dz=xx-x,zz-z
        cap=math.hypot(dx,dz)
        if cap<.01:return
        u,v=-dz/cap,dx/cap
        a,b=off+width*.5,off-width*.5
        self.b.face(((x+u*a,y,z+v*a),(xx+u*a,y,zz+v*a),(xx+u*b,y,zz+v*b),(x+u*b,y,z+v*b)),c,style,quad_uv(cap,width),(0,1,0))

    def cyl(self,x,y,z,r,h,c,steps=8,rt=None,style=0,top=True,yaw=0):
        if rt is None: rt=r
        ring=rings(steps,yaw)
        for i in range(steps):
            a,b=ring[i],ring[(i+1)%steps]
            p=(x+a[0]*r,y,z+a[1]*r)
            q=(x+b[0]*r,y,z+b[1]*r)
            u=(x+a[0]*rt,y+h,z+a[1]*rt)
            v=(x+b[0]*rt,y+h,z+b[1]*rt)
            if rt>.001:
                self.quad(q,p,u,v,c,style)
                if top:
                    self.tri((x,y+h,z),v,u,c,style,(0,1,0))
            else:
                self.tri(q,p,u,c,style)

    def cone(self,x,y,z,r,h,c,steps=8):
        self.cyl(x,y,z,r,h,c,steps,0)

    def disk(self,x,y,z,r,c,steps=12,style=0):
        ring=rings(steps,0)
        for i in range(steps):
            a,b=ring[i],ring[(i+1)%steps]
            self.tri((x,y,z),(x+b[0]*r,y,z+b[1]*r),(x+a[0]*r,y,z+a[1]*r),c,style,(0,1,0))

    def serialize(self,path):
        if path.name in ('fleet.k13','people.k13'):
            before=sum(b.count for b in self.buffers.values())
            for b in self.buffers.values():
                b.index_vertices()
            print('Instanced vertex count',before,'->',sum(b.count for b in self.buffers.values()))
        with open(path,'wb') as f:
            compressor=zstandard.ZstdCompressor(level=18).compress
            f.write(b"K13Z")
            f.write(struct.pack('<II',self.tile_size,len(self.buffers)))
            for (x,z,level),b in sorted(self.buffers.items()):
                n,blob=b.serialize(compressor)
                f.write(struct.pack('<iiiII',x,z,level,n,len(blob)))
                f.write(blob)
        print(f'{path} | {sum(b.count for b in self.buffers.values()):,} vertices | {len(self.buffers)} batches')

@lru_cache(None)
def rings(steps,yaw):
    return [(math.cos(i*math.tau/steps+yaw),math.sin(i*math.tau/steps+yaw)) for i in range(steps)]
