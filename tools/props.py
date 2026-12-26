"""Street furniture and vegetation. Models are shared by all city blocks."""
from mesh import *
import random
import fronts
import paseo
import crossings
import residential
import parking
import boundaries
from botany import tree, palm, conifer, bush

def foliage(m,x,y,z,rx,ry,rz,c,seed):
    rng=random.Random(seed)
    n=7
    a,b=[],[]
    for i in range(n):
        theta=math.tau*i/n
        k=rng.uniform(.78,1.14)
        a.append((x+math.cos(theta)*rx*k,y-ry*rng.uniform(.06,.41),z+math.sin(theta)*rz*k))
        k=rng.uniform(.55,.93)
        b.append((x+math.cos(theta+.28)*rx*k,y+ry*rng.uniform(.22,.6),z+math.sin(theta+.28)*rz*k))
    for i in range(n):
        j=(i+1)%n
        m.tri(a[i],a[j],(x,y-ry*.86,z),tint(c,.73))
        m.quad(a[j],a[i],b[i],b[j],tint(c,rng.uniform(.84,1.07)))
        m.tri(b[j],b[i],(x+.11,y+ry,z-.16),tint(c,rng.uniform(1,1.2)))

def bench(m):
    for x in (-.68,.68):
        m.box(x,0,0,.08,.54,.56,'233641')
        m.box(x,.45,-.23,.08,.55,.09,'233641')
    for i in range(3):
        m.box(0,.47,i*.18-.18,1.92,.1,.152,'b96d3c')
        m.box(0,.62+i*.148,-.16,1.92,.12,.064,'ad5835')

def lamp(m):
    m.cyl(0,0,0,.17,.48,'354153',6,.11)
    m.cyl(0,.44,0,.104,6.2,'414f5d',6,.072)
    m.box(0,6.59,.73,.11,.13,1.66,'555c67')
    m.box(0,6.55,1.58,.44,.17,1.23,'263843')
    m.box(0,6.52,1.62,.39,.08,1.12,'fff3b7',LAMP,bottom=True)
    m.box(0,6.47,1.61,.34,.06,1.05,'fff6d5',LAMP)

def bin_(m):
    m.cyl(0,0,0,.29,.93,'286969',8,.37)
    m.cyl(0,.91,0,.39,.07,'2c4253',8)
    m.cyl(0,.98,0,.29,.02,'142e39',8)
    m.cyl(0,.63,0,.353,.128,'e8bb53',8)

def ac(m):
    m.box(0,0,0,1,.62,.56,'e6dfc9',bottom=True)
    m.box(.12,.067,.29,.55,.48,.06,'596870')
    for i in range(4):m.box(.12,.12+.12*i,.327,.55,.025,.02,'adbec1')
    m.box(-.33,.32,.3,.144,.08,.035,'64a7c7')

def balcony(m,variant):
    m.box(0,0,.42,2.72,.15,.91,'f3e5d3',bottom=True)
    m.box(0,.93,.84,2.68,.065,.07,'293946')
    for x in (-1.29,1.29):m.box(x,.15,.42,.05,.83,.85,'49535d')
    for i in range(11):
        m.box(-1.22+i*.244,.14,.84,.034,.8,.034,'374351')
    if variant:
        m.box(-.58,.91,.895,1.22,.23,.22,'b14e36')
        m.box(-.58,1.14,.91,1.2,.18,.19,'429448')
        for i in range(5):m.box(-1+i*.215,1.31,.91,.125,.11,.125,'ef6c61' if i%2 else 'fba6ae')

def awning(m,color):
    for i in range(7):
        x=-1.42+.405*i
        c=color if i%2==0 else 'fff0cc'
        m.quad((x,-.39,1.33),(x+.407,-.39,1.33),(x+.407,0,0),(x,0,0),c)
        m.quad((x,-.59,1.33),(x+.407,-.59,1.33),(x+.407,-.39,1.33),(x,-.39,1.33),c)

def shelter(m):
    m.box(0,0,-.52,4.35,2.58,.17,'3a7789',GLASS)
    m.box(-2.2,0,.1,.16,2.63,1.53,'368c94')
    m.box(2.2,0,.1,.16,2.63,1.53,'368c94')
    m.box(0,2.62,.15,4.96,.21,1.88,'dc4a3e',bottom=True)
    m.box(0,.53,.0,2.94,.18,.67,'ebc341')
    m.box(0,0,0,.19,.59,.56,'455961')
    m.box(-1.56,1.19,-.4,.74,1.1,.12,'fbecd8')
    for i in range(5):m.box(-1.56,1.3+i*.16,-.33,.61,.094,.03,'347aa3' if i%2 else 'f48246')

def crane(m):
    m.box(0,0,0,1.7,36,1.7,'cf882f',RIBS)
    m.box(0,35,0,48,1.82,1.7,'f3a332',RIBS)
    m.box(0,36,0,2.54,4.31,2.52,'faac27')
    m.box(18,34.4,0,4.2,3,2.3,'838996')
    m.box(-2,33,0,3.47,2.65,2.42,'354e69',GLASS)
    m.cyl(-19,13,0,.099,22,'263743',4)
    m.box(-19,13,0,.94,1.54,.9,'f0a238')

class Catalogue:
    def __init__(self):
        self.model=Model(1)
        self.names={}
        self.instances=defaultdict(list)
        for i in range(4):self.register('tree'+str(i),tree,i)
        self.register('palm',palm)
        self.register('lantern',lantern)
        self.register('squarelight',squarelight)
        self.register('pine',conifer)
        self.register('cypress',conifer,True)
        self.register('bush',bush)
        for name,f in [('bench',bench),('lamp',lamp),('bin',bin_),('table',paseo.terrace),('planter',paseo.planter),
                       ('ac',ac),('shelter',shelter),('crane',crane)]:
            self.register(name,f)
        for i,col in enumerate(['cd4146','29917a','317bb1','e9b441']):self.register('awning'+str(i),awning,col)
        self.register('balcony',balcony,False)
        self.register('flowers',balcony,True)
        m=self.register('bollard')
        m.cyl(0,0,0,.11,.9,'283b4b',6,.07)
        m.cyl(0,.64,0,.094,.145,'ffe38e',6)
        m=self.register('container')
        m.box(0,0,0,5.82,2.53,2.41,'ce6549',RIBS)
        for i in (-1,1):
            m.box(2.915,1.86,.57*i,.04,.45,.83,'eee5d9')
            m.box(0,2.51,i*1.19,5.84,.12,.11,'863e2c')
        m=self.register('sunroof')
        m.box(0,0,0,3.92,.24,2.48,'25435b',GLASS)
        for i in range(-2,3):m.box(.94*i,.24,0,.042,.023,2.49,'adc1c6')
        m=self.register('stones')
        foliage(m,0,.05,0,1.49,.91,1.63,'a99378',13)
        m=self.register('vent')
        m.cyl(0,0,0,.57,1.6,'b8bbc0',8)
        m.cyl(0,1.52,0,.67,.29,'d2d3d4',8)
        m=self.register('antenna')
        m.box(0,0,0,.08,4.1,.08,'435865')
        m.box(0,3.81,0,.08,.07,2.52,'697781')
        for i in range(6):m.box(0,3.87,i*.4-1,.88,.04,.06,'465066')
        m=self.register('cone')
        m.box(0,0,0,.58,.12,.58,'283340')
        m.cyl(0,.12,0,.25,.61,'f85826',6,.08)
        m.cyl(0,.32,0,.203,.18,'f2eed2',6,.156)
        fronts.register(self)
        paseo.register(self)
        crossings.register(self)
        residential.register(self)
        parking.register(self)
        boundaries.register(self)
        m=self.register('fieldgrass')
        # Softly curved narrow blades of dry Mediterranean grass. A few
        # differently sized tufts share a single draw call per sector.
        for j in range(5):
            theta=2.399963*j
            cx,cz=.17*math.sqrt(j)*math.cos(theta),.17*math.sqrt(j)*math.sin(theta)
            for i in range(9):
                a=2.399963*i+theta*.42
                reach=.027+.019*i
                height=.17+.178*((i*17+j*31)%23)/23.
                dx,dz=math.cos(a)*reach,math.sin(a)*reach
                nx,nz=math.sin(a)*.009,-math.cos(a)*.009
                def blade(t,s):
                    return (cx+dx*(.21+t*t)+nx*s*(1.-t*.48),
                            t*height,cz+dz*(.21+t*t)+nz*s*(1.-t*.48))
                m.quad(blade(0,-1),blade(0,1),blade(.63,1),blade(.63,-1),
                       ('807b41','84854c','797d42')[i%3],n=(0,1,0))
                m.tri(blade(.63,-1),blade(.63,1),blade(1.,0.),
                      ('b2a25f','a79f58','979a54')[j%3],n=(0,1,0))

    def register(self,name,func=None,*args):
        i=len(self.names)
        self.names[name]=i
        self.model.focus(i,0)
        if func:func(self.model,*args)
        return self.model

    def add(self,name,x,y,z,yaw=0,s=1):
        a,b,d=s if isinstance(s,tuple) else (s,s,s)
        self.instances[self.names[name]].append((x,y,z,yaw,a,b,d))

    def save(self,path):
        self.model.serialize(path/'props.k13')
        # Batched transforms use the 3x4 row-major layout of Godot's MultiMesh.
        groups=defaultdict(list)
        for name,i in self.names.items():
            far=550 if name=='crane' else 255 if name.startswith('tree') or name in ('palm','pine','cypress') else 165 if name in ('lamp','shelter','light0','light1','yield','container') else 132
            for x,y,z,yaw,sx,sy,sz in self.instances[i]:
                c,s=math.cos(yaw),math.sin(yaw)
                group_size=124 if far<200 else 180
                key=i,int(x//group_size),int(z//group_size),far
                groups[key].extend((c*sx,0,s*sz,x, 0,sy,0,y, -s*sx,0,c*sz,z))
        with open(path/'placements.k13','wb') as f:
            f.write(b'K13P')
            f.write(struct.pack('<I',len(groups)))
            for (i,x,z,far),a in groups.items():
                f.write(struct.pack('<iiii',i,x,z,far))
                f.write(PACK(32,len(a)))
                f.write(struct.pack('<%df'%len(a),*a))
        print(f'{len(self.names)} shared models | {sum(map(len,self.instances.values()))} instances')

def lantern(m):
    """Three-globe crimson street lantern of the older pedestrian shopping streets."""
    color='853531'
    bronze='ad764e'
    for y,r,t,h in [(0,.366,.33,.23),(.22,.32,.19,.59),(.8,.21,.115,.83),
                    (1.6,.128,.077,2.52),(4.1,.12,.17,.17),(4.2,.14,.07,.5)]:
        m.cyl(0,y,0,r,h,color,12,t)
    for y,r in [(.22,.344),(.8,.24),(1.63,.151),(1.79,.154),(4.24,.184)]:
        m.cyl(0,y,0,r,.059,bronze,12)
    m.box(0,4.23,0,1.37,.084,.081,color)
    for s in (-1,0,1):
        y=4.26+(.53 if s==0 else .03)
        x=s*.581
        m.cyl(x,y-.05,0,.077,.21,color,10,.149)
        m.cyl(x,y+.14,0,.121,.22,'faf2d1',12,.231,LAMP)
        m.cyl(x,y+.36,0,.231,.19,'faf2d1',12,.154,LAMP)
        m.cyl(x,y+.54,0,.151,.078,bronze,12,.061)
        m.cyl(x,y+.61,0,.046,.15,bronze,7,0)

def squarelight(m):
    m.cyl(0,0,0,.139,9.3,'626360',12,.078)
    m.cyl(0,0,0,.242,.61,'423e3e',12,.148)
    for i in range(4):
        a=math.tau*i/4
        x,z=math.cos(a),math.sin(a)
        m.box(.46*x,8.94,.46*z,1 if x else .068,.077,1 if z else .068,'475056')
        m.cyl(.91*x,8.91,.91*z,.139,.31,'5c6061',12)
        m.cyl(.91*x,8.7,.91*z,.391,.29,'9d9c92',12,.148)
        m.cyl(.91*x,8.64,.91*z,.363,.071,'fff6d8',12,style=LAMP)
