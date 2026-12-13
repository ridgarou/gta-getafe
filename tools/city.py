"""Bake city geometry and gameplay metadata. Run from any directory with Python 3."""
import json
import random
from pathlib import Path
from mesh import *
from layout import *
from props import Catalogue

ROOT=Path(__file__).resolve().parents[1]/'world'
ASPHALT='56606a'
WALK='d2c4af'
PAVING='c79077'
CURB='eae4cf'
LINE='f6eed5'
BRICKS=['ca7f5a','cd674b','dda573','ce805a','e4986c','be6444','e7c196','c96049']
LIGHT=['f2d394','eedcc4','fff0d6','e69376','e7b68b','f2d2a7','ea9877']
PALE=['ded8bd','e9e9de','ccd0d1','edb185','e0d2b2','e9e7d8']
SHOPS=[('CAFÉ SUR','b94136'),('LIBRERÍA','28506c'),('LAS CAÑAS','145849'),('FARMACIA +','148660'),
       ('TALLER ROJAS','c35224'),('MERCADO','28684e'),('LA TAHONA','a36432'),('BAR EL 13','bc3839'),
       ('FRUTAS LOLA','658627'),('PIZZA CLUB','c93841'),('MUEBLES','375781'),('ESTANCO','842d28'),
       ('EL COLMADO','166675'),('MADRID SUR','b73b36'),('BAZAR','4954a2'),('HELADOS','ce6170'),
       ('DISCOS 91','383763'),('TABERNA','bc492a'),('PAN Y SAL','b95a31'),('MODA VERA','16676a')]
FACTORIES=['PAQUETERÍA','SUR LOGÍSTICA','HERMANOS GIL','TALLERES RÍO','ALMACENES','TRANSPORTES 13','METAL SUR','DISTRIBUCIÓN','LA COOPERATIVA']
SIDES=[(0,1,0),(1,0,math.pi/2),(0,-1,math.pi),(-1,0,-math.pi/2)]

class City(Model):
    def __init__(self):
        super().__init__(136)
        self.grid=Grid()
        self.cat=Catalogue()
        self.add=self.cat.add
        self.labels=[]
        self.hits=[]
        self.parked=[]
        self.garages=[]
        self.metros=[]
        self.points=[]
        self.parks=[]
        self.lights=[]
        self.ramps=[]
        self.rng=random.Random(28901)
        self.choose=self.rng.choice
        self.rnd=self.rng.uniform

    def block(self,x,z,w,d,height):
        self.hits.append((x-w*.5,z-d*.5,x+w*.5,z+d*.5,height))

    def solid(self,x,z,w,d,h,c,style=0,y=.1,top=None):
        self.box(x,y,z,w,h,d,c,style,top=top)
        self.block(x,z,w,d,h+y)

    def label(self,x,y,z,yaw,w,title,color='fff1cc',long=False):
        self.labels.append((x,y,z,yaw,w,title,color,long))

    def sign(self,x,y,z,yaw,w,h,c,title,ink='fff6dc',long=False):
        nx,nz=math.sin(yaw),math.cos(yaw)
        self.box(x,y-h*.5,z,w*abs(nz)+.21*abs(nx),h,w*abs(nx)+.21*abs(nz),c,bottom=True)
        self.label(x+nx*.12,y,z+nz*.12,yaw,min(w*.89,h*.445*len(title)),title,ink,long)

    def plant(self,x,z,s=1,kind=None,y=.108):
        kind=kind or self.choose(('tree0','tree0','tree1','tree2','tree3','pine'))
        self.add(kind,x,y,z,self.rnd(0,6.28),s)
        # Tight trunk collision for pedestrians; cars can push through small shrubs.
        if s>.95 and kind not in ('bush','stones','fieldgrass'):
            self.block(x,z,.4,.4,4*s)

    def car(self,kind,x,z,yaw=0,color=-1):
        self.parked.append([kind,x,z,yaw,color])

    def ground(self):
        for x in range(-1500,2250,150):
            for z in range(-1350,1650,150):
                self.focus(x+75,z+75)
                color=self.choose(['bac071','abbd66','c3b567','c2bf75','d8bf7c','a3b960','ccb975'])
                self.rect(x+75,-.088,z+75,150,150,color,FIELD)
                for i in range(4):
                    px,pz=x+self.rnd(0,150),z+self.rnd(0,150)
                    if any(x0-10<px<x1+10 and z0-10<pz<z1+10 for _,_,_,x0,z0,x1,z1,_ in land()):continue
                    if -230<px<600 and 330<pz<905 or 830<px<1270 and -210<pz<290:continue
                    if abs(px-river(pz))<46 or self.distance_road(px,pz)<16:continue
                    self.add('fieldgrass',px,-.067,pz,self.rnd(0,6),2.3)
                    if i%2==0:self.plant(px,pz,self.rnd(.61,1.53),y=-.085)
                    elif i==3:self.add('stones',px,-.09,pz,self.rnd(0,6),self.rnd(.7,1.85))
        # A continuous distant mountain silhouette, visible beyond the road network.
        for i in range(105):
            a=math.tau*i/105
            x,z=340+math.cos(a)*2610,math.sin(a)*2050
            self.focus(x,z,3)
            h=self.rnd(74,235) if z<0 else self.rnd(28,114)
            self.cyl(x,-15,z,self.rnd(310,600),h,self.choose(['728a91','85a3aa','889a97','909d91']),7,55)

    def distance_road(self,x,z):
        best=1e6
        for a,b,_,_ in self.grid.edges:
            ax,az=self.grid.nodes[a]
            bx,bz=self.grid.nodes[b]
            if x+best<ax or x-best>bx:continue
            u,v=bx-ax,bz-az
            t=max(0,min(1,((x-ax)*u+(z-az)*v)/(u*u+v*v)))
            best=min(best,math.hypot(ax+t*u-x,az+t*v-z))
        return best

    def roads(self):
        g=self.grid
        for k,(x,z) in enumerate(g.nodes):
            self.focus(x,z)
            r=max(g.data[k,n][0] for n in g.neighbors[k])
            self.rect(x,.006,z,r*2+.1,r*2+.1,ASPHALT,ROAD)
        for k,(a,b,r,name) in enumerate(g.edges):
            x,z=g.nodes[a]
            xx,zz=g.nodes[b]
            length=math.dist((x,z),(xx,zz))
            u,v=(xx-x)/length,(zz-z)/length
            self.focus((x+xx)/2,(z+zz)/2)
            major=r>8
            bridge=x<1320 and xx>1450 and z in BRIDGES
            def pos(t,s=0):
                return x+u*t-v*s,z+v*t+u*s
            def line(t,end,offset,w,c=LINE,h=.035,style=PAINT):
                self.strip(*pos(t),*pos(end),h,w,c,style,offset)
            if bridge:
                self.bridge(x,xx,z,r)
                continue
            line(0,length,0,r*2,ASPHALT,.013+(.009 if u!=0 else .004),22 if major else 21)
            self.detail(1)
            for s in (-1,1):
                line(11,length-11,s*(r-.48),.126)
                if major:
                    line(10,length-10,s*.17,.108,'ffd783')
                for i in range(13,int(length-14),8):
                    line(i,i+3.68,(4.45*s if major else 0),.15)
                    if not major:break
            if not major:
                for i in range(21,int(length-13),8):
                    line(i,i+3.68,0,.146)
            for t,sign in ((11,1),(length-11,-1)):
                if length<42:continue
                idx=a if sign==1 else b
                if len(g.neighbors[idx])>=3:
                    for side in range(-int(r)+1,int(r)):
                        line(t,t+2.86*sign,side,.51,h=.043)
                    line(t+4.05*sign,t+4.38*sign,-sign*r*.48,r*.85,h=.04)
                    if (major or k%4==0) and not bridge:
                        f,h=pos(t+3.6*sign,-sign*(r+.48))
                        self.add('signal',f,.111,h,math.atan2(u*sign,v*sign))
            if length<46 or bridge:continue
            for side in (-1,1):
                facing=math.atan2(side*v,-side*u)
                for t in range(23,int(length-14),32):
                    f,h=pos(t,side*(r+.79))
                    self.add('lamp',f,.09,h,facing)
                    if k%4==0:
                        self.lights.append([f+side*v*1.6,h-side*u*1.6])
                if r<8 and k%3!=0 and (abs(u)<.01 or abs(v)<.01):
                    for t in range(30,int(length-15),22):
                        f,h=pos(t,side*(r+1.03))
                        if (abs(f)<15 and -88<h<49) or (-209<f<570 and 345<h<903):continue
                        if self.rnd(0,1)<.76:
                            self.rect(f,.122,h,1.38,1.39,'7c7160')
                            self.plant(f,h,self.rnd(.66,.93))
                if (k+side)%7==0:
                    f,h=pos(length*.58,side*(r+1.32))
                    self.add('bin',f,.108,h)
                    f,h=pos(length*.6+3,side*(r+1.53))
                    self.add('bench',f,.111,h,facing)
                if k%13==0 and side>0:
                    f,h=pos(length*.46,side*(r+1.8))
                    self.add('shelter',f,.106,h,facing)
                    self.label(f+math.sin(facing)*1.12,2.833,h+math.cos(facing)*1.12,facing,3.8,'GETAFE   /   BUS')
                if (k*2+side)%5==0 and not major:
                    f,h=pos(length*.62,side*(r-1.6))
                    if -40<f<125 and -120<h<52:continue
                    kind=self.choose(['coupe','compact','compact','moto','van','taxi','suv','sedan','bike','pickup'])
                    self.car(kind,f,h,math.atan2(-u*side,-v*side))
                if k%8==4 and side==1 and (u==0 or v==0):
                    f,h=pos(17,side*(r+1))
                    self.box(f,.1,h,.093,2.28,.092,'536376')
                    self.sign(f,2.47,h,facing,3.2,.56,'215a91',name.upper())

    def bridge(self,x,xx,z,r):
        # Shallow approach ramps and a high central span keep navigation clear.
        start,end=x+56,xx-56
        k=6.4
        def deck_y(u):
            return .014+max(0,min(1,(u-x-12)/44,(xx-u-12)/44))*k
        def strip(a,b,offset,width,y,col,style=0):
            p,q=z+offset+width/2,z+offset-width/2
            ya,yb=deck_y(a)+y,deck_y(b)+y
            self.quad((a,ya,p),(b,yb,p),(b,yb,q),(a,ya,q),col,style)
        for a,b in [(x,x+12),(x+12,start),(start,end),(end,xx-12),(xx-12,xx)]:
            self.focus((a+b)*.5,z)
            strip(a,b,0,r*2+4.4,-.17,'e7cda5',CEMENT)
            strip(a,b,0,r*2,.021,ASPHALT,ROAD)
            strip(a,b,0,r*2+4.4,-.68,'786f68')
            for side in (-1,1):
                if a==x or b==xx:continue
                strip(a,b,side*(r-1),.18,.047,LINE,PAINT)
                strip(a,b,side*(r+1.1),2.2,.059,'e7d4be',TILE)
                if r>8:strip(a,b,side*.21,.161,.048,'ffd56c',PAINT)
                p=z+side*(r+2.06)
                for low,high,c in [(-.7,.28,'aaa7a0'),(.28,.5,'ffeed6'),(1.05,1.3,'33788a')]:
                    ya,yb=deck_y(a),deck_y(b)
                    self.quad((a,ya+low,p),(b,yb+low,p),(b,yb+high,p),(a,ya+high,p),c,n=(0,0,side))
                    strip(a,b,side*(r+2.06),.32,high,c)
                for px in range(int(a)+1,int(b),4):
                    self.box(px,deck_y(px)+.42,p,.116,.75,.152,'337587')
                self.block((a+b)*.5,p,b-a,.31,8.)
            if a==x or b==xx:continue
            for px in range(int(a)+1,int(b-1),9):
                if r>8:
                    for side in (-1,1):strip(px,min(px+4,b),side*4.45,.184,.049,LINE,PAINT)
                else:strip(px,min(px+4,b),0,.19,.048,LINE,PAINT)
        for px in (x+32,xx-32):
            for side in (-1,1):
                self.cyl(px,-.16,z+side*r*.71,1.65,deck_y(px)-.44,'b7aa9e',10,2.1)
        for px in range(int(x)+22,int(xx)-9,38):
            for side in (-1,1):self.add('lamp',px,deck_y(px)+.09,z+side*(r+1.53),math.pi if side>0 else 0)
        for side in (-1,1):
            p=(xx-13 if side>0 else x+13)
            self.box(p,deck_y(p),z+side*(r+1.15),.13,3.8,.14,'384758')
            self.sign(p,deck_y(p)+3.6,z+side*(r+1.15),math.pi/2 if side>0 else -math.pi/2,5.25,.84,'237293','RÍO MANZANARES')

    def riverside(self):
        for i,z in enumerate(range(-1260,1580,12)):
            x,xx=river(z),river(z+12)
            self.focus(x,z)
            self.quad((x-33,-.03,z),(xx-33,-.03,z+12),(xx+33,-.03,z+12),(x+33,-.03,z),'299cae',WATER,n=(0,1,0))
            for s in (-1,1):
                self.quad((x+32*s,-.05,z),(xx+32*s,-.05,z+12),(xx+42*s,-.05,z+12),(x+42*s,-.05,z),'e0c58b',GRASS,n=(0,1,0))
                if any(abs(z-b)<19 for b in BRIDGES):continue
                if i%2==0:self.plant(x+s*self.rnd(37,44),z,self.rnd(1,1.4),'tree1',-.07)
                self.plant(x+s*self.rnd(33,38),z,self.rnd(.8,2),'bush',-.06)
                self.add('stones',x+32.5*s,-.21,z,0,self.rnd(.7,2.2))
        for z,s in [(-604,1),(181,-1),(710,-1)]:
            x=river(z)
            self.focus(x,z)
            self.box(x+36*s,.005,z,25,.123,7,'ac7352',TILE)
            for i in [-1,1]:
                for j in range(3):self.cyl(x+(24+j*7)*s,.05,z+3.45*i,.21,1,'623e32',6)
            self.car('boat',x+20*s,z,-math.pi if s<0 else 0,1)
            self.points.append(('dock',x+27*s,z,'Embarcadero'))
        self.sign(1432,2.5,-602,math.pi/2,4.6,.9,'216b88','RÍO MANZANARES')
        self.box(1432,-.08,-602,.14,2.4,.15,'695047')

    def base_tile(self,x,z,w,d,grass=False):
        self.box(x,.024,z,w,.075,d,CURB,top=False)
        self.rect(x,.101,z,w,d,WALK if not grass else '7da64e',TILE if not grass else GRASS)
        if not grass:
            self.detail(1)
            self.rect(x,.107,z,w-.58,d-.58,'c8bba9',TILE)
            self.detail(0)

    def label_shop(self,x,z,w,d,index,shops=None,base=.1):
        a,b,yaw=SIDES[index]
        width=(w if b else d)
        f=x+a*(w*.5+.058)
        g=z+b*(d*.5+.058)
        def panel(off,dep,y,length,h,c,style=0):
            self.box(f+off*b+a*dep,base+y,g-off*a+b*dep,
                     length*abs(b)+.083*abs(a),h,length*abs(a)+.083*abs(b),c,style)
        name,color=self.choose(shops or SHOPS)
        panel(0,.01,.1,width-.36,2.65,'294458',GLASS)
        for t in range(1,int(width),3):
            panel(t-width*.5,.08,.08,.13,2.78,'e7dac1')
        panel(0,.08,.1,width-.14,.19,'544d4f')
        if width>8:
            panel(width*.29,.1,.05,1.55,2.49,'1c313d')
            panel(width*.29+.49,.18,1,.063,.76,'ffbd64')
        self.sign(f+a*.1,base+3,g+b*.1,yaw,min(width-.31,11),.89,color,name)
        if width>10:
            k=self.rng.randrange(4)
            for j in (-1,0,1):
                self.add('awning'+str(k),f+b*2.824*j+a*.12,base+2.64,g-a*2.824*j+b*.12,yaw)
        if self.rnd(0,1)<.32:
            self.add('planter',f-b*width*.36+a*.88,base,g+a*width*.36+b*.88)

    def apartment(self,x,z,w,d,kind,fronts=(0,),floors=None,shop=False,col=None):
        self.focus(x,z)
        modern=kind in ('modern','tech')
        low=kind in ('village','house')
        if not floors:
            floors=self.rng.randint(*{'modern':(4,8),'old':(2,4),'brick':(4,8),'house':(1,2),'village':(1,2),'tech':(2,4)}[kind])
        color=col or self.choose(LIGHT if kind in ('old','village') else PALE if modern else BRICKS)
        base=3.64 if shop else .34
        h=3.22*floors+base
        self.block(x,z,w,d,h+.46)
        if shop:self.box(x,.104,z,w,3.54,d,self.choose(['ceb7a0','e6d5aa','a68676','b2afa2']),STONE)
        else:self.box(x,.104,z,w+.14,.25,d+.14,'877462')
        nx=max(2,round(w/3.62))
        nz=max(2,round(d/3.62))
        self.box(x,base,z,w,h-base,d,color,MODERN if modern else FACADE,top='d7cabe',
                 facade=((nx,floors),(nz,floors)))
        self.box(x,h,z,w+.43,.39,d+.43,'fff4d8' if modern else 'efd9b7',top='927666',bottom=True)
        if low or kind=='old' and self.rnd(0,1)<.47:
            a,b,l,r=x-w*.5-.3,x+w*.5+.3,z-d*.5-.3,z+d*.5+.3
            top=h+.38+min(d*.27,3)
            q=h+.389
            red=self.choose(['ba5a36','b85638','d06741','c25132','b7432c'])
            self.quad((a,q,r),(b,q,r),(b,top,z),(a,top,z),red,ROOF)
            self.quad((b,q,l),(a,q,l),(a,top,z),(b,top,z),red,ROOF)
            self.tri((a,q,l),(a,q,r),(a,top,z),color)
            self.tri((b,q,r),(b,q,l),(b,top,z),color)
            self.box(x+w*.24,top-.94,z+.86,1.14,1.92,.94,color)
            self.box(x+w*.24,top+.95,z+.86,1.35,.24,1.15,'f3e8cd')
        else:
            if self.rnd(0,1)<.82:
                self.box(x,h+.38,z,min(6.7,w*.43),2.27,min(5,d*.45),tint(color,.9),top='e3ded2')
                self.add('antenna',x+1,h+2.64,z)
            if modern:
                for k in (-1,1):
                    self.add('sunroof',x+w*.31*k,h+.4,z-d*.35,0)
            else:self.add('vent',x-w*.25,h+.41,z+d*.28)
        self.detail(1)
        if shop:self.box(x,3.52,z,w+.51,.24,d+.51,'faefd5',bottom=True)
        if modern:
            for i in range(1,floors):
                self.box(x,base+3.22*i-.12,z,w+.29,.2,d+.29,'ebe4d9')
            if w>18:self.box(x+w*.33,base,z,1.37,h-base,d+.29,'83584a' if self.rnd(0,1)>.38 else '636674')
        for j in fronts:
            ux,uz,yaw=SIDES[j]
            cx,cz=x+ux*(w*.5+.02),z+uz*(d*.5+.02)
            length,count=(w,nx) if uz else (d,nz)
            if shop:self.label_shop(x,z,w,d,j)
            elif length>5:
                self.box(cx,.14,cz,2.1 if uz else .34,2.68,.34 if uz else 2.1,'343e4c',GLASS)
                self.box(cx,.14,cz,.27 if uz else .42,2.68,.42 if uz else .27,'7b4e3e')
                self.box(cx,2.77,cz,2.56 if uz else 1.26,.14,1.26 if uz else 2.56,'f1dfbf',bottom=True)
            balcony=self.rng.randrange(0,3)
            for i in range(count):
                off=length*((i+.5)/count-.5)
                px,pz=cx+off*uz,cz-off*ux
                if (i+balcony)%3==0:
                    for k in range(0 if shop else 1,floors):
                        self.add('flowers' if self.rnd(0,1)<.25 else 'balcony',px,base+.05+3.22*k,pz,yaw)
                elif self.rnd(0,1)<.44 and floors>=2:
                    k=self.rng.randrange(1,floors)
                    self.add('ac',px,base+3.22*k-.13,pz,yaw)
                elif floors>=2 and self.rnd(0,1)<.41:
                    k=self.rng.randrange(1,floors)
                    self.add('awning'+str(self.rng.randrange(4)),px,base+3.22*k+2.59,pz,yaw,.81)
        self.detail(0)

    def courtyards(self,x,z,w,d,kind):
        if kind in ('house','village'):
            for s in (-1,1):
                count=max(2,int((w+.5)/14))
                for i in range(count):
                    px=x-w*.5+w/count*(i+.5)
                    pz=z+s*(d*.5-10.7)
                    self.apartment(px,pz,w/count-1.42,14,kind,[0 if s==1 else 2],floors=2 if kind=='house' else None)
                    self.plant(px-4,pz-s*10,.9,'cypress')
                    self.box(px,.111,pz-s*9,w/count-1.2,.78,.26,'ebd3a6')
                    self.rect(px,.12,pz-s*14,w/count-1.8,9,'8eb956',GRASS)
                    if i%2==1:self.add('bush',px,.14,pz+s*8,0,1.17)
            self.rect(x,.135,z,w-1,4.2,'bb9f7d',TILE)
            for i in range(5):self.plant(self.rnd(x-w*.4,x+w*.4),z+self.choose([-5,5]),.85)
        elif kind in ('old','brick'):
            # Buildings line the outer street faces. A central passage keeps each patio accessible.
            depth=min(d*.27,self.rnd(13,17))
            for s in (-1,1):
                n=max(2,round(w/self.rnd(20,29)))
                gap=3.5 if s>0 else .36
                width=(w-gap*(n-1))/n
                for i in range(n):
                    xx=x-w*.5+width*.5+i*(width+gap)
                    dd=depth-self.rnd(0,1.8)
                    sides=[0 if s>0 else 2]
                    if i==0:sides.append(3)
                    elif i==n-1:sides.append(1)
                    self.apartment(xx,z+s*(d-dd)*.5,width,dd,kind,sides,shop=self.rnd(0,1)<(.87 if kind=='old' else .42))
            gap=d-2*depth-4
            if gap>10:
                for s in (-1,1):
                    self.apartment(x+s*(w*.5-7.5),z,15,gap,kind,[1 if s>0 else 3],shop=self.rnd(0,1)<.5)
            self.focus(x,z)
            self.rect(x,.119,z,w*.33,d*.26,'86b255',GRASS)
            for i in range(3):self.plant(x+self.rnd(-.19,.19)*w,z+self.rnd(-.1,.1)*d)
            self.add('bench',x+2,.13,z-d*.15)
        elif kind=='modern':
            self.rect(x,.113,z,w-1,d-1,'91b957',GRASS)
            self.rect(x,.118,z,w+1,5.25,'dbbc91',TILE)
            self.rect(x,.123,z,4.77,d+1,'dbbc91',TILE)
            for a in (-1,1):
                for b in (-1,1):
                    self.apartment(x+a*w*.267,z+b*d*.275,w*.35,d*.32,'modern',[0 if b>0 else 2,1 if a>0 else 3],shop=self.rnd(0,1)<.23)
            for s in (-1,1):
                for i in range(4):self.plant(x+s*.11*w,z-d*.34+i*d*.222,1.17)
            if self.rnd(0,1)<.14:self.add('crane',x+3,.2,z+4)
        else:self.industry(x,z,w,d,kind)

    def industry(self,x,z,w,d,kind):
        self.rect(x,.119,z,w+3,d+4,'9e9c92',CEMENT)
        tech=kind=='tech'
        w1,d1=w*.69,d*.64
        h=self.rnd(8.8,14.4)
        f=x-w*.10
        g=z-d*.135
        c=self.choose(['b5bbc1','d4ccc0','d0cfc7','c3b9a2','bcbeaf'])
        band=self.choose(['326a87','d26336','b4383c','286063','415774'])
        self.solid(f,g,w1,d1,h,c,RIBS,top='ede7d7')
        self.box(f,h-1,g,w1+.35,1.1,d1+.35,band)
        for i in range(4):
            self.box(f+(i-1.5)*w1/4,h+.1,g,2.63,1.06,d1-4,'8b9b9d',top='acc6cb')
        if tech:
            self.apartment(f+w1*.27,g+d1*.53,w1*.42,14,'tech',[0,1],3)
        else:
            for i in range(5):
                px,pz=f+(i-2)*w1/5,g+d1*.5
                self.box(px,.13,pz,7.23,5.68,.42,band)
                self.box(px,.14,pz+.16,6.51,5.3,.24,'434b52',RIBS)
                self.box(px,3.67,pz+.33,5.94,.76,.14,'79acbb',GLASS)
                self.box(px,5.76,pz+.87,7.22,.19,1.88,'c4c0af',bottom=True)
            if self.rnd(0,1)<.35:
                self.cyl(f+4,h,g,1.47,20,'e4cdaa',10,.77)
                for i in range(3):self.cyl(f+4,h+10+i*3,g,1.18-i*.11,1.68,'d95738',10,1.15-i*.11)
        self.sign(f,h-2.27,g+d1*.5+.36,0,24,2.15,band,self.choose(FACTORIES),long=True)
        self.sign(f+w1*.5+.08,h-2.67,g,math.pi/2,23,2.93,band,'K13    /    GETAFE',long=True)
        for i in range(6):
            px,pz=x+w*.34,z-d*.31+3.29*i
            self.add('container',px,.12,pz)
            self.block(px,pz,5.8,2.4,2.66)
            if i%3==0:self.add('container',px,2.64,pz)
        for i in range(-4,5):self.rect(x+3.41*i,.133,z+d*.39,.134,6,LINE)
        for i in (-1,1):self.add('cone',x+13*i,.12,z+d*.29)
        if self.rnd(0,1)<.58:self.car(self.choose(['truck','van','pickup']),x-7,z+d*.39,math.pi)
        self.add('lamp',x+w*.37,.12,z+d*.12,1.5)

    def park(self,x,z,w,d,lake=False):
        self.rect(x,.12,z,w,d,'81ae4c',GRASS)
        self.parks.append((x,z,w,d))
        self.rect(x,.134,z,w+3,4,'dec586',TILE)
        self.rect(x,.132,z,4,d+3,'dec586',TILE)
        for i in (-1,1):
            self.rect(x+i*w*.33,.131,z,3,d,'e0c393',TILE)
            self.add('bench',x+i*6,.14,z+3.2,math.pi)
            self.add('bin',x+i*8,.14,z+3.2)
            for j in (-1,1):
                for k in range(7):
                    tx=x+i*self.rnd(.067,.47)*w
                    tz=z+j*self.rnd(.067,.47)*d
                    if abs(abs(tx-x)-w*.33)<1.9:continue
                    self.plant(tx,tz,self.rnd(.74,1.5))
        if lake:
            self.cyl(x,.13,z,16,.146,'e0c98e',19)
            self.disk(x,.28,z,15.2,'399fb3',19,WATER)
            for i in range(6):self.add('stones',x+math.cos(i)*14,.15,z+math.sin(i)*14)
        else:self.fountain(x,z,3.36)

    def fountain(self,x,z,r):
        self.cyl(x,.112,z,r,.61,'e6c6a2',16)
        self.cyl(x,.67,z,r*1.04,.18,'f4e5c7',16)
        self.disk(x,.86,z,r*.916,'4cc1c6',18,WATER)
        self.cyl(x,.87,z,.55,2.29,'e3c9a8',9,.28)
        self.cyl(x,2.43,z,.28,.41,'eee3c5',12,1.42)
        self.cyl(x,2.82,z,1.44,.14,'dfc8a9',12)
        self.cyl(x,2.97,z,.16,1.32,'9fe6d9',8,.07,LAMP)
        for i in range(7):
            a=math.tau*i/7
            self.cyl(x+math.cos(a)*1.32,.86,z+math.sin(a)*1.32,.058,1.99,'9ee7db',5,.1)
        self.block(x,z,r*1.56,r*1.56,1.2)

    def plaza(self,x,z,w,d):
        # The opening view faces the clock tower. Keep a direct path to Calle Madrid.
        self.rect(x,.128,z,w+2,d+2,'e6c499',TILE)
        for t in range(-4,5):
            self.rect(x+t*8,.134,z,.28,d+2,'afa08d')
            self.rect(x,.1345,z+t*8,w+2,.28,'afa08d')
        a,b=x+2,z-d*.31
        col='e0a079'
        self.solid(a,b,53,16,12.37,col,STONE,top='b66948')
        self.box(a,12.41,b,54,.43,17,'fff1d2',bottom=True)
        for s in (-1,1):
            self.box(a,4.01,b+s*8,53,.43,.84,'ffe8bd')
            self.box(a,8.2,b+s*8,53,.37,.87,'f6cf9e')
            self.box(a+s*26.53,0,b,.48,12.55,16.3,'ffe6c0')
            self.box(a+s*23.15,12.8,b-1,4,2.1,4,'edd3a7')
            self.cone(a+s*23.15,14.9,b-1,3.54,4,'446478',4)
        for i in range(-6,7):
            if i==0:continue
            f=a+i*3.94
            for j in range(3):
                y=.31+j*4.05
                self.box(f,y,b+8.08,2.69,3.14,.36,'ffddad')
                self.box(f,y+.17,b+8.32,2.23,2.83,.24,'284861',GLASS)
                self.box(f,y+.16,b+8.47,.15,2.86,.13,'f2d4ac')
                self.box(f,y+2.01,b+8.48,2.23,.12,.17,'f5dab5')
                self.box(f,y+3.16,b+8.26,2.98,.19,.64,'fff1ce')
                if j==1:self.add('flowers',f,y,b+8.56)
        self.solid(a,b+7.61,11,4.21,17.1,'f3dab6',STONE)
        self.box(a,16.75,b+7.61,11.86,.52,4.84,'fff1ca')
        self.box(a,17.26,b+7.61,7.36,5.51,4.14,'d47c52',STONE)
        self.box(a,22.64,b+7.61,7.91,.54,4.64,'ffdfbb')
        self.box(a,23.14,b+7.61,4.95,2.42,3.98,'434659')
        self.cyl(a,25.46,b+7.61,4.53,5.5,'274655',4,.3,yaw=math.pi/4)
        self.cyl(a,30.81,b+7.61,.12,3.8,'313c48',6)
        self.box(a,19.92,b+9.75,4.29,2.62,.28,'355064')
        self.label(a,21.21,b+9.91,0,3.84,'19:13')
        self.box(a,.1,b+9.74,5.2,4.23,.57,'583741')
        for s in (-1,1):
            self.box(a+s*2.83,.14,b+10.14,.71,5.27,.83,'ffecd1')
            self.box(a+s*1.14,.33,b+10.08,1.96,3.26,.25,'283e54',GLASS)
        self.box(a,4.67,b+10,9.87,.63,2.76,'f1cc98',bottom=True)
        self.sign(a,7,b+9.89,0,10.48,1.91,'27637b','AYUNTAMIENTO',long=True)
        self.sign(a,13.43,b+9.91,0,10.4,2.47,'25546a','GETAFE',long=True)
        for i,c in [(-1,'385ba9'),(0,'e7b633'),(1,'b52b38')]:
            px=a+i*3.2
            self.cyl(px,8.36,b+10.49,.067,3.93,'535a5a',6)
            self.box(px+.97,10.41,b+10.49,1.9,1.47,.077,c)
            if i==0:
                for s in (10.4,11.52):self.box(px+.98,s,b+10.49,1.94,.39,.09,'c8292e')
        self.fountain(x+5,z+6,5.14)
        for i in range(4):
            for s in (-1,1):
                f=x+s*29
                g=z-17+i*11
                self.cyl(f,.13,g,1.68,.22,'faf0ce',10)
                self.disk(f,.36,g,1.56,'674f40',10)
                self.plant(f,g,self.rnd(1.05,1.38),'palm',.3)
                if s==1 or i<2:self.add('bench',f+s*2.1,.14,g+3,math.pi/2 if s==-1 else -math.pi/2)
        for i in range(4):
            px=x+11*i-4
            self.add('table',px,.14,z+25)
            self.add('planter',px-2.78,.14,z+25)
        for i in (-1,1):
            self.apartment(x+17*i,z+34,30,9,'old',[2],3,True)
        for i in range(-3,4):
            self.add('bollard',x-37,.127,z+3.15*i-.14)
        self.add('shelter',x-36,.14,z-26,-math.pi/2)
        self.label(x-37.1,2.863,z-26,-math.pi/2,4.04,'PLAZA · GETAFE')
        for i in range(4):
            self.plant(x+16+3.92*i,z+19,.94,'bush')
        self.car('sport',20,1,1.96,0)
        self.car('moto',29,-4,math.pi/2+.24,3)
        self.car('bike',11,-31,-2.36,4)
        self.car('compact',5.14,-18,0,6)
        self.points.append(('star',x+2,z-11,'Plaza de la Constitución'))

    def church(self,x,z,w,d,large=True):
        a,b=x,z
        scale=1 if large else .77
        self.solid(a,b,29*scale,47*scale,13*scale,'d59d70',BRICK)
        self.solid(a,b-8,43*scale,17*scale,12*scale,'cb9266',BRICK)
        q=13*scale+.1
        g=14.85*scale
        l=23.8*scale
        for s in (-1,1):
            self.quad((a+s*g,q,b+l),(a+s*g,q,b-l),(a,q+5,b-l),(a,q+5,b+l),'a34f36',ROOF,n=(s*.44,.9,0))
            self.tri((a-g,q,b+l*s),(a+g,q,b+l*s),(a,q+5,b+l*s),'dfaf83',BRICK,n=(0,0,s))
            for j in range(-2,3):
                self.box(a+g*s,0,b+j*7.3*scale,2.4,q,1.36,'e5b284',STONE)
                self.box(a+(g-.17)*s,q/2,b+j*7.3*scale+2.46,.31,q*.34,1.99,'453847',GLASS)
        self.solid(a-9,b+l-4,9,9,24*scale,'c58a63',BRICK)
        for i in range(3):self.box(a-9,8*(i+1)*scale,b+l-4,9.48,.61,9.48,'ffe0a6')
        for ux,uz,yaw in SIDES:
            for t in (-1,1):self.box(a-9+ux*4.52+uz*t*1.69,18.55*scale,b+l-4+uz*4.52-ux*t*1.69,
                                     2.19 if uz else .24,4.7*scale,2.19 if ux else .24,'493745')
        self.cyl(a-9,24*scale+.59,b+l-4,7.46,7.37,'3b5261',4,1.2,yaw=math.pi/4)
        self.cyl(a-9,24*scale+7.91,b+l-4,1.23,4,'284358',7,0)
        self.box(a-9,24*scale+11,b+l-4,.16,3.87,.16,'e0b548')
        self.box(a-9,24*scale+13.65,b+l-4,2.4,.15,.15,'ecbd54')
        self.box(a,0,b+l,8,7.69,1.06,'f3dfb2')
        self.box(a,.15,b+l+.55,5.54,5.6,.41,'654437')
        self.sign(a,6.65,b+l+1,0,7.73,.92,'754832','LA MAGDALENA' if large else 'PERALES DEL RÍO')
        for s in (-1,1):
            for j in range(4):self.plant(a+s*24,b-4+j*9,.99,'cypress')
        self.points.append(('star',a,b+l+4,'Catedral de la Magdalena' if large else 'Iglesia de Perales'))

    def station(self,x,z,w,d,tag):
        name={'central':'GETAFE CENTRO','industrial_station':'GETAFE INDUSTRIAL','metro':'METROSUR'}[tag]
        self.solid(x,z-5,w*.77,21,6.92,'466a7b',GLASS)
        for i in range(-5,6):self.box(x+w/15*i,.115,z+5.68,.5,6.74,.77,'cad6d8')
        self.box(x,6.64,z-3,w*.84,.84,30,'efede0',bottom=True)
        self.box(x,7.43,z-3,w*.7,2.67,19,'6193a7',RIBS)
        self.sign(x,6.14,z+12.21,0,22,2.31,'1f668f',name,long=True)
        for s in (-1,1):
            self.box(x+w*.33*s,.14,z+10,.68,6.54,.68,'b5c9cc')
            self.box(x+8*s,.14,z+14,.29,5.14,.29,'486673')
            self.sign(x+8*s,4.34,z+14,0,3.71,2.1,'d52e42','METRO')
            self.sign(x+8*s,4.31,z+14.14,0,2.91,1.11,'2458a5','METRO')
            self.add('shelter',x+w*.31*s,.14,z+23)
            self.car('taxi',x-3+s*3,z+24,math.pi,7)
        if tag!='metro':
            for j in (-1,1):
                self.rect(x,.145,z-25+j, w-1,.17,'7c8585')
            for i in range(int(w/1.53)):self.rect(x-w*.5+1+i*1.5,.136,z-25,.32,4.23,'805b4d')
            for i in range(-1,2):
                xx=x+i*17
                self.box(xx,.6,z-25,16.49,3.35,3.88,'f9efe5')
                self.box(xx,2.02,z-25,16.61,1.44,4.05,'345272',GLASS)
                self.box(xx,1.33,z-25,16.74,.39,4,'d0324a')
                for t in (-1,0,1):self.box(xx+t*4.2,1.64,z-25,.39,2.2,4.11,'df5649')
                self.block(xx,z-25,16.5,4,4)
        self.metros.append((x,z+18,area_at(x,z)))
        self.points.append(('metro',x,z+18,name.title()))
        self.car('bus',x+19,z+21,-math.pi/2,3)

    def stadium(self,x,z,w,d):
        # Open pitch, floodlights, stepped stands and striped roofs.
        self.rect(x,.128,z,w,d,'459c5b',GRASS)
        for i in range(-4,5):
            self.rect(x,.135,z+8*i,53,8,'438c59' if i%2 else '5ca663')
        for s in (-1,1):
            self.rect(x+s*26,.14,z,.18,71,WHITE)
            self.rect(x,.14,z+s*35,52,.21,WHITE)
            self.rect(x,.14,z+s*26,24,.21,WHITE)
            self.box(x,.13,z+s*35,6.25,2.4,.14,WHITE,top=WHITE)
            self.box(x,.13,z+s*35-.13*s,5.91,2.24,.15,'597179')
            for i in range(6):
                col='2655b9' if i%3 else '4583e2'
                self.solid(x+(28+i*1.47)*s,z,1.53,72,1.35+i*1.34,col)
                self.solid(x,z+(38+i*1.36)*s,72,1.42,1.37+i*1.34,col)
            self.solid(x+37*s,z,2.61,91,11.5,'b4bfce',RIBS)
            self.solid(x,z+46*s,76,2.4,11.5,'94a9bb',RIBS)
            self.box(x+33*s,12,z,13,.83,94,'edf6e9',bottom=True)
            self.box(x,12,z+42*s,78,.82,13,'2361b1',bottom=True)
            self.sign(x,8.86,z+s*47.35,0 if s==1 else math.pi,37,5.04,'1550a7','COLISEUM   /   GETAFE',long=True)
            for j in (-1,1):
                xx,zz=x+s*34,z+j*42
                self.cyl(xx,.1,zz,.58,30,'e8e4d7',7,.31)
                self.box(xx,29,zz,8.39,4.32,.81,'344e77')
                for k in range(5):self.box(xx+1.6*(k-2),29.3,zz,1.35,3.41,1,'f5f7df',LAMP)
        self.rect(x,.144,z,52,.18,WHITE)
        self.disk(x,.145,z,8,WHITE,30)
        self.disk(x,.146,z,7.73,'428b54',30)
        self.car('bus',x-31,z+51,math.pi/2,2)
        self.points.append(('star',x,z+51,'Coliseum'))

    def garage(self,x,z,w,d):
        self.rect(x,.129,z,w+3,d+3,'78757a',CEMENT)
        self.solid(x,z-9,w*.81,28,8.1,'334958',RIBS)
        self.box(x,7.52,z-9,w*.84,1.08,29,'ec5040')
        self.box(x,8.57,z-9,w*.83,.32,29,'f6be69')
        self.sign(x,6.84,z+5.21,0,27,2.18,'162d3d','TALLER   /   KILÓMETRO 13',ink='5ef7d0',long=True)
        for i in (-1,0,1):
            xx=x+12*i
            self.box(xx,.153,z+5.1,9.1,5.46,.4,'222e37',RIBS)
            self.box(xx,5.24,z+5.39,8.69,.2,.11,'88ffe3',NEON)
            for j in range(8):self.box(xx,.65+j*.54,z+5.41,8.89,.051,.056,'525d62')
            for s in (-1,1):
                self.rect(xx+s*4.36,.146,z+13,.192,14,'f1d984')
            self.add('cone',xx+5,.14,z+7)
        self.car('pickup',x-12,z+12,math.pi,4)
        self.car('moto',x+13,z+11,math.pi,5)
        self.garages.append((x,z+17))
        self.points.append(('garage',x,z+17,'Taller'))
        self.box(x+w*.34,.128,z+d*.34,.44,10,.44,'263841')
        for s in (0,math.pi):
            self.sign(x+w*.34,9.62,z+d*.34+math.cos(s)*.18,s,7.31,2.93,'116d74','K13',long=True)

    def civic(self,x,z,w,d,tag):
        name,color={'college':('UNIVERSIDAD  /  CARLOS III','35598b'),'hospital':('HOSPITAL   +   GETAFE','238986'),
            'mall':('EL BERCIAL  •  CENTRO','29644d'),'mall3':('SECTOR  3   /   OCIO','cd6541'),
            'market':('MERCADO DE GETAFE','b94a36'),'theatre':('TEATRO  /  GARCÍA LORCA','b75139'),
            'fire':('BOMBEROS','a93327'),'depot':('PLATAFORMA SUR','1b6c88'),
            'kelvinator':('KELVINATOR   /   ESPACIO CREATIVO','25665e'),
            'cla':('CLA   /   CENTRO LOGÍSTICO','32618b')}[tag]
        h=17 if tag in ('hospital','college') else 10
        a,b=x,z-d*.16
        wd,dp=w*.81,d*.46
        self.solid(a,b,wd,dp,h,'e9d8b8' if tag!='college' else 'cd7252',BRICK if tag=='college' else STONE)
        self.box(a,h-.36,b,wd+1.83,.91,dp+1,color)
        for i in range(1,int(h/3)):
            self.box(a,i*3.1,b,wd+.22,1.56,dp+.23,'3f6778',GLASS)
        for i in range(-6,7):
            self.box(a+wd*.076*i,.135,b+dp*.5,.41,h-.64,.56,'f1dfca')
        self.box(a,.11,b+dp*.5,16,h*.66,4,color)
        self.box(a,.136,b+dp*.5+2,9,4.59,.57,'2c4d61',GLASS)
        self.box(a,4.67,b+dp*.5+2,19,.49,9.3,'efe4cf',bottom=True)
        self.sign(a,h-1.11,b+dp*.5+2.6,0,min(wd-.13,38),3.11,color,name,long=True)
        if tag=='college':
            for j in (-1,1):
                self.solid(a+j*22,z+20,7.77,7.77,13.61,'c56c4b',BRICK)
                self.box(a+j*22,13.43,z+20,8.48,.77,8.48,'f5ddbc')
                self.box(a+j*22,11,z+20,5,1.1,7.99,'435778',GLASS)
                self.cyl(a+j*22,14.2,z+20,6.12,3.54,'715341',4,1.49,yaw=math.pi/4)
            self.car('bike',x+3,z+13,math.pi)
        elif tag=='hospital':
            self.car('ambulance',x-11,z+18,math.pi,7)
            self.car('ambulance',x-4,z+18,math.pi,7)
        elif tag=='fire':
            self.car('fire',x+8,z+20,math.pi)
            self.car('police',x-9,z+21,math.pi)
        elif tag in ('depot','cla'):
            self.car('truck',x-8,z+18,math.pi)
            self.car('van',x+9,z+18,math.pi)
            self.car('forklift',x+13,z+15,math.pi)
        elif tag=='kelvinator':
            for dx in [-19,18]:
                self.cyl(x+dx,.11,z-5,3.8,31,'b8623d',12,1.61,BRICK)
                for j in range(3):
                    self.cyl(x+dx,25+j*2,z-5,2.1-j*.12,1,'f9d998',12)
            self.car('bike',x+5,z+15,math.pi)
            self.car('moto',x-11,z+15,math.pi)
        else:
            for i in range(-5,6):self.rect(x+i*3.26,.14,z+24,.15,6.51,'fff1cb')
            self.car('taxi',x-5,z+24,math.pi)
            self.car('compact',x+8,z+24,math.pi)
        for i in (-1,1):
            self.plant(x+i*w*.37,z+12,1.11,'palm')
            self.add('bench',x+i*w*.31,.13,z+10)
        if tag!='depot':self.points.append(('star',x,z+14,name.title()))

    def airfield(self):
        # A fictional aviation club with an open runway and hangars.
        self.focus(176,603)
        self.rect(177,0,625,625,492,'a5b86d',GRASS)
        self.rect(206,.032,614,54,484,'404c59',ROAD)
        self.rect(206,.048,614,.22,454,'ecbf37')
        self.rect(154,.035,636,18,415,'7f8587',ROAD)
        self.rect(154,.05,636,.2,415,'ffc746')
        for s in (-1,1):
            self.rect(206+s*24,.07,614,.28,470,WHITE)
            for i in range(20):
                self.box(206+26*s,.032,385+23*i,.39,.39,.39,'7bc0f4',NEON)
            for j in range(7):
                self.rect(206+(2.9+j*3)*s,.079,397,1.75,19,WHITE)
                self.rect(206+(2.9+j*3)*s,.079,828,1.75,19,WHITE)
        for i in range(19):self.rect(206,.076,430+i*21,.65,9.88,WHITE)
        for j in (434,631,799):
            self.rect(102,.049,j,187,17,'8b8a81',ROAD)
            self.rect(102,.058,j,187,.17,'f5c84f')
        self.rect(32,.039,600,207,417,'93968e',CEMENT)
        self.rect(206,.059,376,15,51,'a3a097',CEMENT)
        self.rect(-9,.059,840,18,134,'a3a097',CEMENT)
        self.rect(38,.069,781,111,118,'a19d93',CEMENT)
        for j,z in enumerate([467,579,697]):
            x=-36
            self.focus(x,z)
            self.solid(x-21,z,2,70,19,'aab1b4',RIBS)
            for s in (-1,1):self.solid(x,z+34*s,44,2,19,'c6c7b9',RIBS)
            self.box(x,19,z,46,.72,73,'a3aeaf',bottom=True)
            self.box(x+21.53,15,z,2,4.55,70,'314b64')
            self.sign(x+22.74,17.37,z,math.pi/2,36,3.74,'314b64','HANGAR   /   0'+str(j+1),long=True)
            for i in (-1,1):self.box(x+21,.12,z+i*31,2,15,6,'789399',RIBS)
            for i in range(-3,4):
                self.rect(x+49,.08,z+i*8,43,.26,'ffe360')
            self.car(['pickup','van','truck'][j],x+34,z-17,math.pi/2)
        self.focus(78,501)
        self.solid(71,521,16,16,29,'e2ddcc',RIBS)
        self.cyl(71,28,521,12.3,4.1,'ede4ca',8,15.2)
        self.cyl(71,32,521,15.2,6,'2e556b',8,17.3,GLASS)
        self.cyl(71,38,521,17.67,1.46,'ca4333',8)
        self.cyl(71,39.46,521,8,2,'eee2cf',8)
        self.cyl(71,41,521,.4,10.33,'364654',7)
        self.cyl(71,51,521,.59,.78,'ff5f41',6,style=RED)
        self.sign(71,19,512.78,math.pi,15.8,4.09,'263e55','GETAFE',long=True)
        self.sign(71,19,529.22,0,15.8,4.09,'263e55','GETAFE',long=True)
        for i,z in enumerate([445,694]):
            self.disk(81,.085,z,18,'f4f0d7',32)
            self.disk(81,.093,z,17.27,'52646c',32)
            self.rect(81,.106,z,14,2,'edce4b')
            for j in (-1,1):self.rect(81+6*j,.106,z,2.1,17,'edce4b')
            self.car('heli',81,z,math.pi if i else 0,i+1)
        self.car('plane',206,789,0,7)
        self.car('plane',128,439,math.pi,3)
        self.car('plane',79,601,-math.pi/2,2)
        self.car('buggy',42,435,math.pi,5)
        self.points.extend([('air',81,445,'Helipuerto'),('air',206,789,'Pista de vuelo')])
        self.focus(326,517)
        self.solid(326,470,65,58,14,'ced6d1',RIBS)
        self.box(326,13,470,66,2,59,'274c6a')
        self.sign(326,9,440.7,math.pi,47,5.25,'23415b','BASE AÉREA   /   GETAFE',long=True)
        self.rect(326,.055,395,18,94,'676c75',ROAD)
        self.rect(325,.065,427,112,23,'919294',CEMENT)
        self.car('suv',335,427,0,7)
        self.car('police',316,427,0,7)
        for i in range(5):self.plant(299+i*13,526,1.2,'pine')
        self.sign(171,5,365,math.pi,35,3.41,'275374','AERÓDROMO   /   GETAFE',long=True)
        for s in (-1,1):self.box(171+s*16,0,365,.35,4.37,.35,'546474')
        for i in range(4):
            self.cyl(384,0,580+i*19,6,9,'dedacd',12)
            self.cyl(384,7,580+i*19,6.12,.99,'5b767d',12)
            self.block(384,580+i*19,10,10,9)

    def hill(self):
        x,z=1081,32
        self.focus(x,z)
        n=34
        for i in range(n):
            a=math.tau*i/n
            b=math.tau*(i+1)/n
            p=lambda r,h,t:(x+math.cos(t)*r,h,z+math.sin(t)*r)
            self.quad(p(87,-.08,b),p(87,-.08,a),p(32,18,a),p(32,18,b),'80a053',GRASS)
        self.disk(x,18,z,32,'d8bc8e',n,TILE)
        for i in range(98):
            a,r=self.rnd(0,math.tau),self.rnd(39,87)
            if abs(a-math.pi)<.49:continue
            self.plant(x+math.cos(a)*r,z+math.sin(a)*r,self.rnd(.69,1.19),'pine',18*(87-r)/55-.52)
        for i in range(5):self.cyl(x,18+i*.9,z,16-i*1.5,.9,'dac4a6',12)
        self.solid(x,z,13,13,6,'e2cab0',STONE,22.5)
        self.cyl(x,28.5,z,8.3,18,'e7d0ac',8,4.5,STONE)
        self.cyl(x,46.47,z,6,1.24,'f1ddba',8)
        self.cyl(x,47.7,z,3.61,12,'e6d3ac',9,2.01)
        self.cyl(x,59,z,1.84,3.67,'efd8b5',8,1.36)
        self.box(x,56.5,z,3.17,1.54,17.88,'eedabb')
        for s in (-1,1):self.box(x,57.66,z+s*8.46,1.43,2.09,1.38,'eadbbd')
        self.label(x-6.63,25.5,z,-math.pi/2,11,'CERRO DE LOS ÁNGELES','735244',True)
        self.points.append(('star',x-18,z,'Cerro de los Ángeles'))
        for i in range(98):
            px,pz=self.rnd(858,1239),self.rnd(-128,188)
            if self.distance_road(px,pz)<16 or math.hypot(px-x,pz-z)<96:continue
            self.plant(px,pz,self.rnd(.94,1.79),'pine',-.074)
        for j in range(4):
            self.focus(59+j*93,1153)
            for i in range(24):self.plant(59+j*93+self.rnd(-33,33),self.rnd(1099,1160),self.rnd(.78,1.34),y=-.07)

    def stunts(self):
        # A purpose-built trial area on the former freight apron.
        x,z=-96,608
        self.focus(x,z)
        self.rect(x,.026,z,128,379,'968f82',CEMENT)
        self.points.append(('jump',x,z,'Pista de saltos'))
        self.car('buggy',x,747,0,1)
        self.car('moto',x-5,747,0,3)
        for px,pz,sign in [(x,680,-1),(x,513,-1),(x-28,460,1),(x-28,651,1),(103,1120,1),(1535,-137,-1)]:
            self.focus(px,pz)
            self.ramps.append((px,pz,sign))
            for i in range(10):
                zz=pz-8*sign
                a,b=px-5.5+i*1.1,px-4.4+i*1.1
                self.quad((a,.1,zz),(b,.1,zz),(b,3.15,pz+8*sign),(a,3.15,pz+8*sign),
                          'e77835' if i in (0,9) else '504c58',n=(0,.98,-sign*.19))
            for side in (-1,1):
                self.tri((px+5.5*side,.1,pz-8*sign),(px+5.5*side,.1,pz+8*sign),(px+5.5*side,3.15,pz+8*sign),'e77a39')
            self.box(px,0,pz+8*sign,11,3.15,.22,'d49042')
            for t in range(-3,6,3):
                y=.13+(t+8)*3.05/16
                for s in (-1,1):
                    self.quad((px,y,pz+t*sign),(px+3*s,y-.39,pz+(t-2)*sign),
                              (px+3*s,y-.25,pz+(t-1.3)*sign),(px,y+.14,pz+(t+.7)*sign),'fce380',n=(0,.98,-sign*.19))

    def wayfinding(self):
        used=set()
        for area,name,x,z,_,kind in AREAS:
            if area in ('base','cerro'):continue
            industrial=kind in ('factory','tech')
            valid=[]
            for a,b,width,road in self.grid.edges:
                ax,az=self.grid.nodes[a]
                bx,bz=self.grid.nodes[b]
                if ax!=bx and az!=bz or (a,b) in used:continue
                if math.hypot(ax-bx,az-bz)<72 or ax<1300<bx:continue
                if -220<ax<565 and 360<az<880:continue
                mx,mz=(ax+bx)/2,(az+bz)/2
                if abs(mx)<65 and abs(mz)<91:continue
                distance=math.hypot(mx-x,mz-z)
                if width>8:distance*=.74
                valid.append((distance,a,b,mx,mz,ax==bx,width))
            if not valid:continue
            _,a,b,cx,cz,vertical,r=min(valid)
            used.add((a,b))
            self.focus(cx,cz,1)
            color='255e8f' if not industrial else '1d645f'
            title={'cla':'CLA  •  ABASTECIMIENTO','ampliacion':'LOS OLIVOS  II','andalucia':'A. E. ANDALUCÍA'}.get(area,name.upper())
            for side in (-1,1):
                dx,dz=(r+.46)*side,0
                if not vertical:dx,dz=dz,dx
                self.box(cx+dx,.1,cz+dz,.26,6.2,.26,'536775')
                self.box(cx+dx,.09,cz+dz,.58,.72,.58,'b3b3ab')
            w=2*r+1.24
            self.box(cx,6.21,cz,w if vertical else .38,.37,.38 if vertical else w,'77889a',bottom=True)
            yaw=0 if vertical else math.pi/2
            for side in (-1,1):
                x1=cx+.37*side*math.sin(yaw)
                z1=cz+.37*side*math.cos(yaw)
                angle=yaw+(0 if side==1 else math.pi)
                self.box(x1,5.345,z1,11.44 if vertical else .21,2.09,.21 if vertical else 11.44,'f5f0d7',bottom=True)
                self.sign(x1+.031*side*math.sin(yaw),6.39,z1+.031*side*math.cos(yaw),angle,11.22,1.9,color,title,long=True)
        # A collection of warehouses along the southern link to La Carpetania.
        self.focus(204,1147)
        for i in range(4):
            x=57+94*i
            self.solid(x,1133,66,60,8.75,'cfc5b2',RIBS,top='f0e2c7')
            self.box(x,7.63,1133,66.26,1.31,60.29,'ba513b')
            for j in range(-2,3):
                self.box(x+j*12,.08,1163.4,8.03,4.8,.46,'566378',RIBS)
                self.box(x+j*12,4.97,1164,9.12,.29,2.74,'e0c3a5',bottom=True)
            self.sign(x,6.7,1163.4,0,24,2.24,'a1463c','ARROYO CULEBRO  /  '+str(i+1),long=True)
            self.car('truck' if i%2 else 'van',x,1170,math.pi)

    def build(self):
        self.ground()
        self.riverside()
        self.roads()
        for i,j,zone,x0,z0,x1,z1,tag in land():
            x,z=(x0+x1)/2,(z0+z1)/2
            w,d=x1-x0,z1-z0
            self.focus(x,z)
            g=self.grid
            def rw(a,b):
                return g.data[g.ids[a],g.ids[b]][0]-.05
            west,east=rw((x0,z0),(x0,z1)),rw((x1,z0),(x1,z1))
            north,south=rw((x0,z0),(x1,z0)),rw((x0,z1),(x1,z1))
            self.base_tile(x+(west-east)*.5,z+(north-south)*.5,w-west-east,d-north-south)
            w,d=w-29,d-29
            if tag=='plaza':self.plaza(x,z,w,d)
            elif tag in ('church','cathedral'):self.church(x,z,w,d,tag=='cathedral')
            elif tag=='stadium':self.stadium(x,z,w,d)
            elif tag=='garage':self.garage(x,z,w,d)
            elif tag in ('park','lake','plaza_perales','plaza_sport'):self.park(x,z,w,d,tag=='lake')
            elif tag in ('metro','central','industrial_station'):self.station(x,z,w,d,tag)
            elif tag in ('college','hospital','mall','mall3','market','theatre','fire','depot','kelvinator','cla'):self.civic(x,z,w,d,tag)
            elif tag=='ruins':
                for k in range(8):
                    self.solid(x-22+5*k,z,3.2,4,self.rnd(3,10),'b67952',BRICK)
                    self.plant(x-22+6*k,z+7,1.2,'pine')
            elif tag=='apartments':self.courtyards(x,z,w,d,'brick')
            elif self.rnd(0,1)<.049 and district(zone)[5]!='factory' and math.hypot(x,z)>200:self.park(x,z,w,d)
            else:self.courtyards(x,z,w,d,district(zone)[5])
        self.airfield()
        self.hill()
        self.stunts()
        self.wayfinding()
        self.car('van',501,10,math.pi,7)
        self.serialize(ROOT/'city.k13')
        self.cat.save(ROOT)
        # Keep logic and draw geometry keyed to the same design.
        data=dict(bounds=BOUNDS,areas=AREAS,nodes=self.grid.nodes,edges=self.grid.edges,
            blocks=[(x,z,xx,zz,k) for i,j,k,x,z,xx,zz,tag in land()],bridges=BRIDGES,
            labels=self.labels,hits=self.hits,parked=self.parked,garages=self.garages,
            stations=self.metros,points=self.points,parks=self.parks,lights=self.lights,ramps=self.ramps)
        def clean(v):
            if isinstance(v,float):return round(v,4)
            if isinstance(v,(list,tuple)):return [clean(i) for i in v]
            if isinstance(v,dict):return {k:clean(i) for k,i in v.items()}
            return v
        with open(ROOT/'city.json','w',encoding='utf-8') as f:json.dump(clean(data),f,ensure_ascii=False,separators=(',',':'))
        print(f'{len(self.hits)} colliders · {len(self.labels)} signs · {len(self.parked)} parked vehicles')

if __name__=='__main__':
    City().build()
