"""Original landmark meshes. Each local coordinate frame is placed on the city map."""
from mesh import *
from streets import TOWN

SIDES=[(0,1,0),(1,0,math.pi/2),(0,-1,math.pi),(-1,0,-math.pi/2)]


class Frame(Model):
    """Emit directly into the parent mesh buffers in a local coordinate system."""
    def __init__(self,parent,x,z,yaw=0.,scale=1.,base=0.):
        self.parent=parent
        self.base=base
        self.x=x
        self.z=z
        self.s=math.sin(yaw)
        self.c=math.cos(yaw)
        self.angle=yaw
        self.scale=scale
        self.b=self
        self.rnd=parent.rnd
        self.focus(0,0)

    def xy(self,x,z):
        return self.x+(x*self.c+z*self.s)*self.scale,self.z+(z*self.c-x*self.s)*self.scale

    def pos(self,x,y,z):
        xx,zz=self.xy(x,z)
        return xx,y*self.scale+self.base,zz

    def focus(self,x,z,level=0):
        self.active_pos=(x,z)
        self.level=level
        self.parent.focus(*self.xy(x,z),level)

    def face(self,points,c,style,uv,n=None):
        if n is not None:
            def rotate(point):
                x,y,z=point
                return (x*self.c+z*self.s,y,z*self.c-x*self.s)
            n=[rotate(point) for point in n] if isinstance(n[0],(tuple,list)) else rotate(n)
        self.parent.b.face([self.pos(*p) for p in points],c,style,uv,n)

    def block(self,x,z,w,d,height):
        p=[self.xy(x+i*w*.5,z+j*d*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.parent.collider(p,height*self.scale+self.base)

    def solid(self,x,z,w,d,h,c,style=0,y=.01,top=None):
        self.box(x,y,z,w,h,d,c,style,top=top)
        self.block(x,z,w,d,h+y)

    def label(self,x,y,z,yaw,w,title,color='fff1cc',long=False):
        self.parent.label(*self.pos(x,y,z),yaw+self.angle,w*self.scale,title,color,long)

    def sign(self,x,y,z,yaw,w,h,c,title,ink='fff6dc',long=False):
        nx,nz=math.sin(yaw),math.cos(yaw)
        self.box(x,y-h*.5,z,w*abs(nz)+.21*abs(nx),h,w*abs(nx)+.21*abs(nz),c,bottom=True)
        self.label(x+nx*.12,y,z+nz*.12,yaw,min(w*.89,h*.445*len(title)),title,ink,long)

    def plant(self,x,z,s=1,kind=None,y=.07):
        self.parent.plant(*self.xy(x,z),s*self.scale,kind,y*self.scale)

    def car(self,kind,x,z,yaw=0,color=-1):
        self.parent.car(kind,*self.xy(x,z),yaw+self.angle,color)

    def point(self,kind,x,z,name):
        self.parent.points.append((kind,*self.xy(x,z),name))

    def clock(self,x,y,z):
        self.box(x,y-2.85,z-.09,5.82,5.84,.12,'ece8db',STONE)
        for i in range(12):
            a=math.tau*i/12
            sx,sy=math.sin(a),math.cos(a)
            def corner(r,d):
                return x+sx*r+sy*d,y+sy*r-sx*d,z+.027
            self.quad(corner(1.8,-.091),corner(1.8,.091),corner(2.28,.091),corner(2.28,-.091),'292e37',n=(0,0,1))
        for a,r in ((-.62,1.3),(1.72,1.78)):
            sx,sy=math.sin(a),math.cos(a)
            self.quad((x-.1*sy,y+.1*sx,z+.045),(x+.1*sy,y-.1*sx,z+.045),
                      (x+r*sx+.046*sy,y+r*sy-.046*sx,z+.045),(x+r*sx-.046*sy,y+r*sy+.046*sx,z+.045),'2b2a25',n=(0,0,1))

    def council(self):
        # The plaza facade is set forward of the long west wing.
        limestone='f1e8db'
        ivory='e9e1d3'
        metal='443e3d'
        blue='28668e'
        self.solid(0, -11.2, 40.3,18.3,15.4,ivory,STONE,0,top='bfb4a3')
        self.box(0,15.35,-10.65,38.35,1.77,17.4,blue,GLASS)
        self.box(0,17.08,-10.65,39.12,.29,18.21,metal,bottom=True)
        self.box(0,17.32,-10.65,39.22,.13,18.31,'c6c3b9')
        self.box(.05,.06,-1.92,40.5,4.35,.61,'b7aa9c',STONE)
        for j in range(10):
            x=-17.5+j*3.9
            self.box(x,.13,-1.51,3.54,3.66,.25,'283a40',GLASS)
            self.box(x,.13,-1.35,.077,3.66,.084,'958575')
            self.box(x,3.22,-1.35,3.54,.09,.08,'a89786')
            self.box(x-1.92,0,-.8,.45,4.8,1.66,ivory,STONE)
        self.box(0,4.17,-.41,40.5,.9,3.33,'635552',bottom=True)
        self.box(0,5.,-.26,40.6,.105,3.21,'a58a7a')
        self.box(4.66,5.,-1.11,31.,10.43,2.4,limestone,STONE,bottom=True)
        self.box(-18,5.,-1.03,4.25,10.43,2.46,limestone,STONE)
        self.box(-13.35,5.,-1.46,4.99,10.43,1.96,blue,GLASS)
        self.box(-13.35,7.,.1,3.6,6.42,1.2,blue,GLASS,bottom=True)
        self.box(-13.3,4.21,.61,6.32,1.46,3.5,'604c42',bottom=True)
        self.box(-13.3,5.71,.66,6.47,.16,3.6,'a28674')
        self.box(-13.3,.01,-.63,6.6,.19,4.93,'b5a796')
        for side in (-1,1):
            self.box(-13.3+1.23*side,.22,-.92,2.35,3.9,.61,'214355',GLASS)
            self.box(-13.3+.22*side,1.2,-.54,.051,.77,.07,'dbc8a1')
        for i in range(8):
            x=-7.55+i*3.43
            for j in range(2):
                t=6.51+4.41*j
                self.box(x,t,.127,2.32,2.42,.09,'564e43')
                self.box(x,t+.04,.184,2.18,2.27,.063,'626f74',GLASS)
                if (i+3*j)%5 in (1,2,4):
                    o=.39 if (i+j)%3 else .07
                    self.quad((x-1.02,t+.11,.23+o),(x+1.02,t+.11,.23+o),
                              (x+1.02,t+2.32,.23),(x-1.02,t+2.32,.23),'849297',GLASS)
                    self.box(x,t+.093,.23+o,2.17,.084,.085,'d1d1c5')
                self.box(x,t,.233,2.4,.083,.32,'d6cbb6',bottom=True)
        for j in range(15):
            self.box(-19.1+j*2.7,15.31,-1.93,.077,1.8,.092,'254562')
        # Open steel levels beneath the clock chamber.
        x,z=-7.06,-8.56
        self.solid(x,z,5.48,5.48,32.58,'d9d2c7',STONE)
        self.box(x,17.38,z,8.52,1.73,8.55,blue,GLASS)
        for j in range(4):
            self.box(x,19.1+j*2.29,z,8.62,.19,8.66,metal,bottom=True)
            for s in (-1,1):
                for i in (-1,1):self.box(x+4.1*s,19.1,z+4.1*i,.12,7,.13,metal)
            for i in range(-4,5):self.box(x+.96*i,25.9,z+4.12,.044,1,.045,metal)
        self.box(x,26.86,z+4.1,8.41,.054,.072,metal)
        self.box(x,25.99,z,5.94,6.95,5.94,limestone,STONE)
        self.box(x,32.91,z,6,.1,6,'655849')
        for y in range(4):
            a=math.pi*.5*y
            clock=Frame(self.parent,*self.xy(x,z),self.angle+a)
            clock.clock(0,30,3.1)
        self.focus(-18,0,1)
        for j in range(3):
            f=-19.64+1.39*j
            self.cyl(f,13.3,.25,.045,5.85,'706963')
            for k in range(8):
                def flag(u,h):
                    return f+.08+.94*u,18.71-.52*u-1.66*h,.28+u*.36+.19*math.sin(5.5*u+.26*h)
                tones=[('bf3436','ad3139','bc2a32'),('c8282f','ffd34d','b22929'),('b3384d','b73855','b6335a')][j]
                for l,color in enumerate(tones):
                    a,b=[0,.25,.75,1.][l:l+2]
                    self.quad(flag(k/8,b),flag((k+1)/8,b),flag((k+1)/8,a),flag(k/8,a),color)
        self.point('star',-13.25,3.4,'Ayuntamiento de Getafe')

    def square(self):
        self.focus(0,0)
        self.disk(0,.089,0,3.54,'dbd2c3',42,CEMENT)
        self.cyl(0,.09,0,3.38,.29,'9d8771',40)
        self.cyl(0,.36,0,3.46,.136,'d5c9b8',40)
        self.disk(0,.506,0,3.12,'37898c',40,WATER)
        self.block(0,0,4.51,4.51,.61)
        for i in range(12):
            a=math.tau*i/12
            def stream(t,d):
                v=1.88*(1-t)+.25
                return v*math.cos(a)+d,.48+math.sin(t*math.pi)*1.69+t*.12,v*math.sin(a)+d*.72
            for j in range(8):
                self.quad(stream(j/8,-.03),stream(j/8,.03),stream((j+1)/8,.03),stream((j+1)/8,-.03),'c1e6e5',WATER)
        self.car('sport',TOWN[0]-self.x,TOWN[1]-self.z,-.405,0)
        self.point('star',5,-.4,'Plaza de la Constitución')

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
        self.point('star',a,b+l+4,'Catedral de la Magdalena' if large else 'Iglesia de Perales')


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
        self.point('star',x,z+51,'Coliseum')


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
        self.point('air',81,445,'Helipuerto')
        self.point('air',206,789,'Pista de vuelo')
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

    def stunts(self):
        # A purpose-built trial area on the former freight apron.
        x,z=-96,608
        self.focus(x,z)
        self.rect(x,.026,z,128,379,'968f82',CEMENT)
        self.point('jump',x,z,'Pista de saltos')
        self.car('buggy',x,747,0,1)
        self.car('moto',x-5,747,0,3)
        for px,pz,sign in [(x,680,-1),(x,513,-1),(x-28,460,1),(x-28,651,1)]:
            self.focus(px,pz)
            self.parent.ramps.append((*self.xy(px,pz),sign))
            for i in range(10):
                zz=pz-8*sign
                a,b=px-5.5+i*1.1,px-4.4+i*1.1
                self.quad((a,.1,zz),(b,.1,zz),(b,3.15,pz+8*sign),(a,3.15,pz+8*sign),
                          'e77835' if i in (0,9) else '504c58',n=(0,.98,-sign*.19))
            for side in (-1,1):
                self.tri((px+5.5*side,.1,pz-8*sign),(px+5.5*side,.1,pz+8*sign),(px+5.5*side,3.15,pz+8*sign),'e77a39')
