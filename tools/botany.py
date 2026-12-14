"""Geometry and procedural branch cards for the shared vegetation meshes.

Each card is a small tree generated from branching rules. All meshes and
cutouts are original, with different branching patterns for each species.
"""
from pathlib import Path
import math
import random

from PIL import Image, ImageDraw
from mesh import BARK, rings, tint

FOLIAGE=27
DEST=Path(__file__).resolve().parents[1]/'assets'/'materials'
TAU=math.tau


def grow(species):
    rng=random.Random(28633+species)
    uni=rng.uniform
    size=640
    page=Image.new('RGBA',(size,size),(78,98,54,0))
    draw=ImageDraw.Draw(page)

    def xy(x,y):
        if species!=2:
            # Taper the silhouette before it reaches the cutout boundary.
            x=.5+.485*math.tanh((x-.5)*1.994)
            y=.956-.949*math.tanh((.975-y)*1.256)
        return (int(x*size),int(y*size))

    def leaf(x,z,rot,length,width,value):
        cx,cz=math.cos(rot),math.sin(rot)
        def p(t,w):
            return xy(x+cx*t*length-cz*w*width,z+cz*t*length+cx*w*width)
        if species==2:
            color=(int(101*value),int(136*value),int(77*value))
        elif species==3:
            color=(int(88*value),int(126*value),int(64*value))
        else:
            color=(int(108*value),int(139*value),int(57*value))
        draw.polygon([p(0,0),p(.24,-.58),p(.56,-.88),p(.83,-.45),p(1,0),
                      p(.84,.51),p(.56,.85),p(.23,.71)],fill=color)
        draw.polygon([p(0,0),p(.57,-.03),p(1,0),p(.84,.54),p(.55,.89),p(.19,.62)],
                     fill=tuple(round(c*.79) for c in color))
        if species!=2:
            draw.line((p(.13,0),p(.84,.05)),fill=tuple(min(244,int(c*1.14)) for c in color))

    def branch(x,z,angle,length,depth,bend=0.):
        count=9 if depth else 5
        for i in range(count):
            angle+=uni(-.082,.082)+bend
            cx,cz=math.cos(angle),math.sin(angle)
            xx,zz=x+cx*length/count,z+cz*length/count
            draw.line([xy(x,z),xy(xx,zz)],fill=(72+8*i,62+6*i,38+5*i),width=int(1.+depth**2*.7*(1.-i*.068)))
            x,z=xx,zz
            if depth and (i>=2 and i%2==0 or i==count-2):
                s=1 if (i//2)%2==0 else -1
                branch(x,z,angle+s*uni(.61,1.27),length*uni(.39,.61)*(1-i*.038),depth-1,-s*.034)
            if depth==0 or depth==1 and i>1:
                for s in (-1,1):
                    ran=uni(.72,1.49)
                    if species==3:
                        for k in range(4):leaf(x,z,angle+s*uni(.29,1.63),uni(.021,.055),.0021,uni(.62,1.36))
                    else:
                        leaf(x,z,angle+s*uni(.41,1.33),.036*ran,.016*ran*(1 if species==0 else .7),uni(.72,1.36)*(1.08-z*.24))
    if species==2:
        # Frond, with curved rows of narrow blades.
        draw.line([xy(.5,.996),xy(.5,.004)],(164,150,86),width=6)
        for i in range(54):
            v=i/54
            length=(math.sin(v*math.pi)**.64*.29+.14)*uni(.83,1.1)
            for s in (-1,1):leaf(.5,.967-v*.876,-math.pi*.5+s*uni(.82,1.57),length,.013,uni(.77,1.19))
    else:
        for index in range(-2,3):
            bend=-.018*index
            branch(.5,.974,-math.pi*.5+.336*index,uni(.63,.77)*(.997-.103*abs(index)),3,bend)
    page.save(DEST/('crown'+str(species)+'.png'),compress_level=8)


def pipe(m,p,q,r,rt,sides=6):
    x,y,z=p
    u,v,w=q
    # Lower and upper sections bend with the branch rather than a stack of cones.
    length=math.dist(p,q)
    a=math.atan2(w-z,u-x)
    b=math.acos(min(1.,(v-y)/max(.001,length)))
    co,si=math.cos(a),math.sin(a)
    up,side=math.cos(b),math.sin(b)
    normals=[(j*si+i*co*up,-i*side,-j*co+i*si*up) for i,j in rings(sides,0)]
    def corner(origin,radius,i):
        return tuple(v+d*radius for v,d in zip(origin,normals[i]))
    for i in range(sides):
        j=(i+1)%sides
        m.quad(corner(p,r,i),corner(p,r,j),corner(q,rt,j),corner(q,rt,i),'78614b',BARK,
               (i/sides,0,(i+1)/sides,0,(i+1)/sides,length*.38,i/sides,length*.38),
               (normals[i],normals[j],normals[j],normals[i]))


def spray(m,start,end,angle,w,color,index,lean=.0):
    dx,dz=math.cos(angle)*w/2,math.sin(angle)*w/2
    x,y,z=start
    tx,ty,tz=end
    n=(math.sin(angle)*.55,.76,-math.cos(angle)*.55)
    m.quad((x-dx,y-lean,z-dz),(x+dx,y+lean,z+dz),(tx+dx,ty+lean,tz+dz),(tx-dx,ty-lean,tz-dz),
           color,FOLIAGE+index,(0,1,1,1,1,0,0,0),n)


def tree(m,index):
    rng=random.Random(index+5821)
    uni=rng.uniform
    c=['d5e1b8','adddb8','d6ce92','e0cb84'][index]
    kink=(uni(-.084,.111),2.1,uni(-.093,.13))
    pipe(m,(0,-.12,0),kink,.211,.142,9)
    pipe(m,kink,(0,5.1,.07),.16,.057,7)
    for i in range(13):
        f=i/13
        a=i*2.39+index*.918
        radius=uni(1.74,2.52)*(1.-f**2*.72)
        y=uni(3.47,4.59)+f*2.92
        u,v=math.cos(a),math.sin(a)
        elbow=(u*radius*.53,y-1.11,v*radius*.47)
        base=(u*radius*.84,y-.77,v*radius*.84)
        pipe(m,(kink[0]*.63,2.1+f*2.12,kink[2]*.63),elbow,.089,.059,5)
        pipe(m,elbow,base,.064,.023,4)
        for j in range(7):
            phi=a+uni(-1.63,1.56)
            d=uni(.77,2.21)
            t=(u*radius*.78+math.cos(phi)*d,y+uni(.26,2.),v*radius*.78+math.sin(phi)*d)
            tone=tint(c,uni(.83,1.14)*(.86+f*.23))
            spray(m,base,t,phi+math.pi*.5+uni(-.88,.88),uni(2.14,3.54),tone,index%2,uni(-.73,.73))


def stone_pine(m):
    # Aleppo and stone pines around the Cerro have an exposed, crooked trunk
    # and spreading, uneven crowns. Stagger the shoots over several whorls.
    rng=random.Random(8261)
    uni=rng.uniform
    trunk=[(0,-.23,0),(.081,2.56,.128),(.36,4.32,.08),(.24,6.17,-.16),(.04,7.47,-.35)]
    for j in range(4):pipe(m,trunk[j],trunk[j+1],.256-j*.06,.199-j*.06,7)
    for j in range(12):
        t=j/12.
        a=2.4*j
        u,v=math.cos(a),math.sin(a)
        reach=uni(1.66,2.81)*(1.-t**2*.72)
        elbow=(u*reach*.66,4.08+t*2.7+uni(-.64,.52),v*reach*.66)
        tip=(u*reach,5.39+t*2.41+uni(-.37,.32),v*reach)
        pipe(m,trunk[1+j//5],elbow,.101-t*.04,.057,5)
        pipe(m,elbow,tip,.059,.02,4)
        for k in range(7):
            phi=a+uni(-1.59,1.59)
            d=uni(1.1,2.12)
            dest=(tip[0]+math.cos(phi)*d,tip[1]+uni(.34,1.78),tip[2]+math.sin(phi)*d)
            tone=tint('a3b193',uni(.81,1.18)*(.78+t*.21))
            spray(m,tip,dest,phi+math.pi*.5+uni(-.86,.75),uni(2.74,3.76),tone,3,uni(-.91,.54))


def conifer(m,cypress=False):
    if not cypress:return stone_pine(m)
    rng=random.Random(175 if cypress else 772)
    pipe(m,(0,-.12,0),(0,8.52,0),.224,.026,8)
    for i in range(92):
        a=i*2.398
        t=i/92
        x,z=math.cos(a),math.sin(a)
        dist=(.77 if cypress else 2.77)*rng.uniform(.65,1.11)*(1-t**1.59)
        h=1.2+7.61*t if cypress else 2.54+6.84*t
        tip=(x*dist,h+(.83 if cypress else -.35)+rng.uniform(-.24,.49),z*dist)
        if i%5==1:pipe(m,(0,h,0),tip,.043,.012,4)
        start=(0,h-.68,0) if cypress else (0,h+.47,0)
        c=tint('768a76' if cypress else 'bada93',rng.uniform(.72,1.16))
        spray(m,start,tip,a+math.pi*.5,rng.uniform(.85,1.41) if cypress else 2.42*(1.-t*.62),c,3,rng.uniform(-.73,.73))


def palm(m):
    rng=random.Random(7731)
    pipe(m,(0,-.13,0),(.21,6.65,-.18),.336,.229,10)
    for i in range(21):
        m.cyl(.17,5.23+i*.117,-.114,.294+i*.012,.16,'735132',8,.279+i*.011,BARK,False,i*.157)
    for k in range(36):
        phi=k*2.398
        t=k/36
        u,v=math.cos(phi),math.sin(phi)
        color=tint('c2cb96',rng.uniform(.75,1.12)*(.76+.4*t))
        length=3.59*(1.-.77*t**4)
        origin=(.17,7.56,-.14)
        prior=None
        for i in range(7):
            f=i/6.
            r=length*f
            h=7.51+math.sin(f*math.pi*.879)*1.46+f*(t*5.2-2.93)
            c=(origin[0]+u*r,h,origin[2]+v*r)
            w=.59
            row=[(c[0]+v*w*s,h-.28*abs(s),c[2]-u*w*s) for s in (-1,0,1)]
            if prior:
                for s in range(2):
                    m.quad(prior[s],prior[s+1],row[s+1],row[s],color,FOLIAGE+2,
                           (s*.5,1.-(i-1)/6,(s+1)*.5,1.-(i-1)/6,(s+1)*.5,1.-i/6,s*.5,1.-i/6),(.27*u,.81,.27*v))
            prior=row


def bush(m):
    rng=random.Random(64)
    for j in range(24):
        a=j*2.398
        d=rng.uniform(.45,1.52)
        spray(m,(0,0,0),(math.cos(a)*d,rng.uniform(.64,1.84),math.sin(a)*d),a+1.57,
              1.65,tint('a1ce8b',rng.uniform(.83,1.11)),1,rng.uniform(-.38,.38))


if __name__=='__main__':
    for i in range(4):grow(i)
