"""Original low-poly road, air and river vehicles. Forward is local -Z."""
import json
from pathlib import Path
from mesh import *

ROOT=Path(__file__).resolve().parents[1]/'world'
BODY,WINDOW,CHROME,HEAD,TAIL,BLUE,AMBER,MARK=range(32,40)
INK='151c27'
DARK='27313d'
RUBBER='161b22'
SILVER='bfcad1'
GLINT='e5eef0'
REDLIGHT='f82c39'
GLASSBLUE='274153'
M='ffffff'
VIOLET='514488'
ROAD_INFO={
    # name, category, length, width, max m/s, acceleration, brake, turn, mass, list price
    'sport':('Furia GT','Asfalto',4.49,1.98,68,16.9,26,2.4,1.34,6800),
    'coupe':('Cóndor S','Asfalto',4.34,1.93,58,14.4,24,2.29,1.29,4900),
    'compact':('Chispa','Asfalto',3.68,1.72,43,9.23,21,2.84,.9,850),
    'sedan':('Alba 1.8','Asfalto',4.54,1.86,50,10.72,22,2.09,1.58,1650),
    'suv':('Sierra 4x4','Campo',4.73,2.03,45,11.44,20,2.06,2.1,3100),
    'pickup':('Tajo XL','Campo',5.04,2.07,46,10.3,18,1.97,2.4,3300),
    'taxi':('Taxi Sur','Servicios',4.52,1.85,49,10.8,23,2.32,1.47,1800),
    'police':('Patrulla 091','Servicios',4.59,1.92,62,15,25,2.47,1.79,5300),
    'moto':('Ciclón 800','Dos ruedas',2.2,.84,61,17,24,2.94,.37,2200),
    'bike':('Piñón 13','Dos ruedas',1.8,.58,14,6,14,2.95,.16,220),
    'van':('Reparto C15','Carga',5.46,2.12,39,9.1,18,1.8,2.44,2150),
    'truck':('Ruta 42','Carga',8.62,2.65,33,6.1,14,1.37,5.6,5450),
    'bus':('Línea 441','Servicios',10.32,2.65,31,5.6,15,1.18,6.9,7500),
    'ambulance':('Urgencias 112','Servicios',5.68,2.16,46,11.1,19,1.87,2.6,4550),
    'fire':('Autobomba','Servicios',7.77,2.64,38,7.1,17,1.53,5.1,6100),
    'forklift':('Toro E4','Carga',3.45,1.39,14,5.72,16,2.81,1.84,950),
    'buggy':('Duna RX','Campo',3.36,1.96,50,14.2,24,2.62,.92,3500),
    'heli':('Libélula','Aire',8.2,2.26,65,13.2,19,1.88,2.6,0),
    'plane':('Azor 13','Aire',7.8,2.08,94,15,19,1.35,2.17,0),
    'boat':('Ribera','Agua',5.13,2.03,40,11.45,15,2.19,1.25,0),
}

def unit(v):
    n=math.sqrt(sum(t*t for t in v))
    return tuple(t/n for t in v)
def cross(u,v):
    return u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]
def sub(u,v):
    return tuple(a-b for a,b in zip(u,v))

class Fleet(Model):
    def __init__(self):
        super().__init__(1)
        self.types={}
    def panel(self,x,y,z,w,h,d,c,style=0):
        self.box(x,y-h*.5,z,w,h,d,c,style,bottom=True)
    def pipe(self,p,q,r,c,style=0,steps=6,rt=None):
        axis=unit(sub(q,p))
        right=unit(cross(axis,(0,1,0) if abs(axis[1])<.9 else (0,0,1)))
        up=unit(cross(axis,right))
        if rt is None:rt=r
        ring=rings(steps,0)
        def vertex(a,t,radius):
            u,v=ring[t]
            return tuple(a[i]+radius*(right[i]*u+up[i]*v) for i in range(3))
        for i in range(steps):
            j=(i+1)%steps
            a,b,u,v=vertex(p,i,r),vertex(p,j,r),vertex(q,i,rt),vertex(q,j,rt)
            self.quad(a,b,v,u,c,style)
            self.tri(p,b,a,c,style,n=tuple(-t for t in axis))
            self.tri(q,u,v,c,style,n=axis)

    def loft(self,stations,col=M,style=BODY,bevel=.22):
        # z, lower height, upper height, half-width at base and at shoulder
        prev=None
        for z,lo,hi,b,t in stations:
            edge=(hi-lo)*bevel
            row=[(-b*.9,lo,z),(-b,lo+edge,z),(-t,hi-edge,z),(-t*.91,hi,z),
                 (t*.91,hi,z),(t,hi-edge,z),(b,lo+edge,z),(b*.9,lo,z)]
            if prev:
                for i in range(8):
                    j=(i+1)%8
                    self.quad(prev[i],row[i],row[j],prev[j],col,style)
            else:
                for i in range(1,7):self.tri(row[0],row[i],row[i+1],col,style,n=(0,0,-1))
            prev=row
        for i in range(1,7):self.tri(prev[0],prev[i+1],prev[i],col,style,n=(0,0,1))
    def pane(self,points,c=GLASSBLUE,kind=WINDOW):
        self.quad(*points,c,kind)
    def cabin(self,front,back,top1,top2,base1,base2,h,b,t,posts=1,roof=True):
        self.pane([(-b,base1,front),(b,base1,front),(t,h,top1),(-t,h,top1)])
        self.pane([(b,base2,back),(-b,base2,back),(-t,h,top2),(t,h,top2)])
        for s in (-1,1):
            self.pane([(b*s,base1,front),(b*s,base2,back),(t*s,h,top2),(t*s,h,top1)])
            for j in range(posts+2):
                k=j/(posts+1)
                z1=front+(back-front)*k
                z2=top1+(top2-top1)*k
                a=(b*s,base1+(base2-base1)*k,z1)
                u=(t*s,h,z2)
                self.pipe(a,u,.044 if j==0 else .058,M if j in (0,posts+1) else INK,BODY if j in (0,posts+1) else 0)
            self.pipe((b*s,base1,front),(b*s,base2,back),.031,INK,0,5)
            self.pipe((t*s,h,top1),(t*s,h,top2),.045,M,BODY,6)
        if roof:
            self.loft([(top1-.053,h-.03,h+.061,t,t*.97),(top1+.21,h-.03,h+.105,t,t),
                (top2-.16,h-.05,h+.102,t,t),(top2+.088,h-.045,h+.03,t,t*.96)])
    def lights(self,x,y,z,width,height,tail=False,depth=.065):
        for s in (-1,1):
            self.panel(x*s,y,z,width+.072,height+.069,depth,INK)
            self.panel(x*s,y,z+(.021 if tail else -.021),width,height,depth,
                       REDLIGHT if tail else 'fff6d8',TAIL if tail else HEAD)
    def bar(self,y,z,w):
        self.panel(0,y,z,w,.079,.28,INK)
        for s in (-1,1):
            self.panel(s*w*.33,y+.105,z,w*.32,.132,.264,'3295ff',BLUE)
        self.panel(0,y+.105,z,w*.29,.132,.24,'fff0c7',HEAD)
    def plate(self,z,y):
        self.spec['plate']=[0,y,z+.03]
        self.panel(0,y,z,.59,.15,.037,'f5f3d9',MARK)
        self.panel(-.271,y,z+.021,.049,.147,.011,'234bbc')
    def wheels(self,x,front,back,r,width=.225,extra=None):
        self.spec['wheels']=[]
        for z in ([front,back]+([] if extra is None else [extra])):
            for s in ((-1,1) if x else (0,)):
                self.spec['wheels'].append([x*s,r,z,r,width])
                if x:
                    self.pipe((x*s*.88,r,z),((x+.08)*s,r,z),r*1.14,INK,0,14)

    def auto(self,key,l,w):
        sport=key in ('sport','coupe')
        short=key=='compact'
        pickup=key=='pickup'
        high=key in ('suv','pickup')
        h=.81 if sport else 1.19 if high else .973
        y=.196 if sport else .33 if high else .236
        r=.371 if sport else .434 if high else .34
        front=-l*.63
        back=l*.62
        self.wheels(w-.042,front,back,r,.267 if sport or high else .213)
        self.loft([(-l,y+.025,h-.133,w*.87,w*.86),(-l*.875,y,h-.05,w*.97,w*.99),
            (front,y,h+.051,w,w),(-l*.34,y,h+.059,w,w*.96),
            (.23,y,h+.072,w*.96,w*.965),(back,y,h+.146,w*1.01,w*1.01),
            (l*.885,y,h+.105,w*.999,w*.989),(l,y+.04,h+.018,w*.915,w*.926)])
        self.panel(0,y+.024,0,w*1.77,.164,l*1.95,INK)
        self.panel(0,y+.107,-l+.032,w*1.84,.21,.18,INK)
        self.panel(0,y+.056,-l+.015,w*1.92,.064,.24,DARK)
        for t in range(4):
            self.panel(0,y+.021+.051*t,-l-.061,w*.88,.013,.024,'393f45')
        self.panel(0,h-.204,-l-.018,w*.32,.073,.06,INK)
        self.panel(0,h-.157,-l-.042,w*.17,.037,.057,SILVER,CHROME)
        if sport:
            self.lights(.611*w,h-.223,-l-.028,.438,.104)
            self.lights(.611*w,h-.121,-l+.051,.448,.04)
        else:self.lights(.581*w,h-.28,-l-.025,w*.463,.146)
        self.panel(0,y+.123,l-.038,w*1.87,.29,.221,INK)
        self.panel(0,h-.197,l+.004,w*1.82,.322,.098,DARK)
        self.lights(.60*w,h-.18,l+.059,.5*w,.105,True)
        self.plate(l+.092,h-.389 if sport else h-.458)
        for s in (-1,1):
            for i in range(3 if sport else 1):
                self.panel((.43+.164*i)*w*s,h-.211,l+.11,.026,.13,.021,'ff7160',TAIL)
            self.pipe((.68*w*s,y+.069,l-.11),(.68*w*s,y+.069,l+.141),.082,SILVER,CHROME,10)
            self.pipe((.68*w*s,y+.069,l+.14),(.68*w*s,y+.069,l+.147),.056,INK,0,10)
            self.panel(.97*w*s,y+.036,0,.138,.133,l*.86,INK)
            self.panel(.991*w*s,y+.149,0,.072,.097,l*.88,M,BODY)
            self.panel(w*.987*s,h-.073,0,.039,.037,l*1.06,INK)
            for i in [-1,1] if not sport else [1]:
                k=i*l*.303
                self.panel(w*.988*s,h-.214,k,.045,.054,.21,'494653',CHROME)
            for z in (front,back):
                for i in range(8):
                    a,b=i*math.pi/8,(i+1)*math.pi/8
                    q=r*1.125
                    self.pipe((s*(w+.025),r+math.sin(a)*q,z+math.cos(a)*q),
                              (s*(w+.025),r+math.sin(b)*q,z+math.cos(b)*q),.032,INK if high else M,0 if high else BODY,4)
        top=1.279 if sport else 1.87 if high else 1.519 if short else 1.48
        ff=-l*(.45 if sport or short else .413)
        bb=l*(.25 if pickup else .879 if short or high else .726)
        t1=-l*(.138 if sport else .184)
        t2=l*(.19 if pickup else .665 if short or high else .281 if sport else .407)
        self.cabin(ff,bb,t1,t2,h+.012,h+.112,top,w*.89,w*.758,0 if pickup else 1)
        for s in (-1,1):
            self.pipe((s*w*.86,h+.099,ff+.22),(s*(w+.073),h+.146,ff+.157),.039,INK)
            self.panel((w+.115)*s,h+.167,ff+.155,.209,.118,.185,M,BODY)
            self.panel((w+.115)*s,h+.167,ff+.254,.17,.073,.021,'829db1',WINDOW)
        if pickup:
            self.panel(0,h+.153,l*.609,w*1.59,.091,l*.62,DARK)
            for s in [-1,1]:self.panel(s*w*.83,h+.211,l*.606,.164,.17,l*.65,M,BODY)
        if key=='sport':
            self.panel(0,h+.12,l*.815,1.56,.087,.33,INK)
            for s in (-1,1):
                self.panel(s*.645,h+.242,l*.878,.065,.253,.251,DARK)
                self.panel(s*.918,h+.383,l*.887,.044,.243,.39,M,BODY)
                self.panel(s*.623,h-.112,-l*.757,.21,.058,.466,INK)
                self.pane([(s*w*1.013,y+.21,.331),(s*w*1.016,h-.105,.712),
                    (s*w*1.022,h-.153,.964),(s*w*1.009,y+.22,.77)],INK,0)
            self.panel(0,h+.362,l*.895,1.85,.074,.322,DARK)
            self.panel(0,h+.403,l*.93,1.82,.048,.077,M,BODY)
            for i in range(4):
                t=i*.186
                self.panel(0,top-.035-t*.386,l*.321+t,w*1.47,.045,.101,INK)
        if key=='suv':
            for s in (-1,1):self.panel(s*w*.607,top+.142,.48,.074,.112,2.44,DARK)
        if key=='taxi':
            self.panel(0,top+.213,.11,.68,.202,.298,'fae79b',HEAD)
            for s in (-1,1):
                self.pane([(s*w*1.013,.32,-.35),(s*w*1.013,.98,.15),(s*w*1.013,.98,.421),
                    (s*w*1.013,.32,-.067)],'d94237',0)
            self.spec['sign']=[0,top+.22,.27,'TAXI',.45,'192937']
        if key=='police':
            self.bar(top+.152,.11,1.39)
            for s in (-1,1):
                self.panel(s*w*1.01,.70,.02,.046,.289,l*.95,'2857a1')
                for i in range(7):
                    self.panel(s*w*1.039,.589,-.78+i*.252,.033,.125,.129,'def962')
            self.spec['sign']=[0,h-.128,l+.126,'POLICÍA',.558,'f0ff95']

    def heavy(self,key,l,w):
        bus=key=='bus'
        long=key in ('truck','fire','bus')
        fire=key=='fire'
        y=.355 if long else .266
        h=3.15 if long else 2.45
        r=.496 if long else .392
        self.wheels(w-.05,-l*.665,l*.626,r,.32 if long else .235,l*.372 if long and not bus else None)
        self.panel(0,y+.34,0,w*1.94,.76,l*1.964,INK)
        self.loft([(-l,y+.025,1.05,w*.92,w*.926),(-l+.33,y,1.28,w,w),
            (l-.27,y,1.28,w,w),(l,y+.08,1.25,w*.91,w*.94)])
        if bus:
            self.loft([(-l,1.,h,w*.97,w*.945),(-l+.33,.996,h+.14,w,w),
                (l-.24,.99,h+.14,w,w),(l,.99,h,w*.963,w*.963)],M,BODY,.07)
            self.panel(0,2.14,-l-.03,w*1.84,1.714,.069,GLASSBLUE,WINDOW)
            self.panel(0,2.22,l+.023,w*1.81,1.52,.083,GLASSBLUE,WINDOW)
            for s in (-1,1):
                self.panel(w*s,2.14,0,.088,1.54,2*l-.27,GLASSBLUE,WINDOW)
                for i in range(-4,5):self.panel((w+.04)*s,2.14,i,.046,1.54,.085,INK)
                self.panel(w*s,1.17,0,.084,.162,2*l-.18,'f2edbf')
                self.panel(w*s,.58,0,.094,.159,2*l-.76,'153f67')
            for z in (-l+.61,.61):
                self.panel(w+.048,1.606,z,.15,2.75,1.125,INK)
                for s in (-1,1):self.panel(w+.13,1.61,z+s*.24,.04,2.4,.385,GLASSBLUE,WINDOW)
            self.panel(0,h+.264,0,1.87,.286,6.17,'cedce3')
            self.panel(0,2.76,l+.088,1.688,.35,.08,INK)
            self.spec['sign']=[0,2.74,l+.14,'441  GETAFE',1.47,'ffcd4a']
        else:
            c=-l+2.29 if long else -l+2.07
            self.cabin(-l+.038,c,-l+(.34 if long else .73),c-.06,1.046,1.,h-.24,w*.938,w*.883,0)
            self.panel(0,h-.065,(-l+c+.35)/2,w*1.91,.224,c+l-.193,M,BODY)
            top=h+.55 if long else h+.11
            start=c+.06
            center=(start+l)*.5
            size=l-start
            self.panel(0,(top+.68)*.5,center,w*1.99,top-.68,size,'ece9db' if key=='truck' else M,0 if key=='truck' else BODY)
            self.panel(0,top+.033,center,w*2.016,.12,size+.05,'e4e6d9')
            self.panel(0,top-.13,center,w*2.036,.15,size+.05,DARK)
            self.panel(0,1.18,center,w*2.037,.182,size+.073,'ffce36' if fire else '2b6574')
            for s in (-1,1):
                self.panel(w*.436*s,(top+.75)/2,l+.069,.065,top-.88,.07,SILVER,CHROME)
                self.panel(w*s*.891,1.18,l+.079,.18,.263,.07,'f1a335')
                if key=='ambulance':
                    self.panel(w*1.01*s,1.812,center,.081,.71,.177,'c42831')
                    self.panel(w*1.01*s,1.812,center,.088,.181,.71,'c42831')
                    self.panel(w*1.019*s,1.211,center,.067,.16,size,'d23f3d')
                if fire:
                    for n in range(3):
                        self.panel(w*s,2.119,center+1.54*(n-1),.115,1.6,1.25,'959da5',CHROME)
                        for i in range(7):
                            self.panel(w*1.05*s,1.47+i*.21,center+1.54*(n-1),.019,.044,1.21,DARK)
            if fire:
                for s in (-1,1):self.panel(.5*s,top+.26,.12,.14,.192,l*1.87,SILVER,CHROME)
                for i in range(14):self.panel(0,top+.26,-l*.867+i*.52,.97,.072,.089,SILVER)
            if key=='ambulance' or fire:self.bar(h+.136,c-1,1.58)
            title={'ambulance':'112  +  URGENCIAS','fire':'BOMBEROS','truck':'GETAFE  CARGA','van':'PAQUETERÍA'}[key]
            self.panel(0,top-.5,l+.143,w*1.6,.47,.055,DARK)
            self.spec['sign']=[0,top-.492,l+.182,title,w*1.42,'ffffdb']
        for s in (-1,1):
            self.panel((w+.12)*s,1.681,-l+.25,.204,.407,.205,INK)
            self.panel(w*s,1.532,-l+.25,.35,.107,.079,INK)
        self.panel(0,y+.12,-l+.041,w*2.03,.256,.256,INK)
        self.panel(0,.824,-l-.037,w,.339,.099,DARK)
        for i in range(3):self.panel(0,.735+.095*i,-l-.102,w,.024,.044,SILVER)
        self.panel(0,y+.121,l+.062,w*2.029,.254,.222,INK)
        self.plate(l+.17,y+.174)
        self.lights(w*.723,.793,-l-.051,w*.364,.174)
        self.lights(w*.765,.836,l+.132,w*.282,.224,True)

    def bike(self,moto):
        r=.34
        z=.758 if moto else .567
        self.spec['wheels']=[[0,r,-z,r,.177 if moto else .052],[0,r,z,r,.19 if moto else .052]]
        self.spec['saddle']=[0,.856 if moto else .956,.18]
        for s in [-1,1]:
            width=(.133 if moto else .056)*s
            for a,b in [((width,r,-z),(width,1.065,-.346)),((width,r,z),(0,.91,.2)),
                        ((width,r,z),(width,.357,0)),((0,.365,0),(0,1,-.369)),
                        ((0,.91,.2),(0,.932,-.369)),((0,.3,0),(0,.91,.2))]:
                self.pipe(a,b,.048 if moto else .028,M,BODY)
            if moto:
                self.pipe((width,.481,.12),(s*.231,.695,.9),.09,SILVER,CHROME,9)
                self.pipe((width,.49,-.41),(s*.146,.353,.135),.069,'4b5864',CHROME,8)
                self.pipe((s*.286,1.086,-.36),(s*.365,1.318,-.447),.014,SILVER)
                self.panel(s*.377,1.331,-.47,.182,.098,.044,INK)
            self.panel(s*.324,1.076,-.355,.19,.052,.059,INK)
        self.pipe((-.36,1.075,-.36),(.36,1.075,-.36),.033,SILVER,CHROME)
        if moto:
            self.loft([(-.68,.78,1.074,.136,.214),(-.49,.511,1.19,.25,.32),(-.16,.286,.956,.226,.237),
                  (.22,.264,.792,.152,.219),(.54,.569,.964,.161,.215),(.912,.79,.985,.124,.133)])
            self.panel(0,.54,0,.482,.389,.39,DARK)
            self.panel(0,.925,-.675,.269,.22,.077,'fff1c8',HEAD)
            self.panel(0,.914,.912,.24,.093,.092,REDLIGHT,TAIL)
            self.panel(0,.837,.248,.42,.134,.507,INK)
            self.panel(0,1.197,-.59,.316,.25,.066,'3b596a',WINDOW)
        else:
            self.panel(0,.936,.18,.214,.077,.28,INK)
            self.pipe((-.17,.363,0),(.17,.363,0),.067,SILVER,CHROME)

    def buggy(self):
        self.wheels(.874,-1.03,1.06,.431,.331)
        self.loft([(-1.61,.474,.742,.574,.579),(-1.132,.33,.911,.611,.72),
            (.91,.283,.961,.667,.731),(1.51,.59,1.06,.635,.534)])
        self.cabin(-.63,1.12,-.231,.707,.831,.91,1.486,.63,.495,0)
        for s in (-1,1):
            self.pipe((s*.766,.418,.72),(s*.76,.281,-.71),.076,'454353')
            for t in (-1,1):
                self.panel(s*.859,.933,t*1.062,.464,.092,.592,M,BODY)
        self.lights(.396,.687,-1.57,.253,.142)
        self.lights(.389,.826,1.472,.225,.134,True)
        self.plate(1.536,.736)
    def forklift(self):
        self.wheels(.639,-.65,.73,.318,.218)
        self.panel(0,.61,.112,1.34,.83,2.153,M,BODY)
        self.panel(0,1.28,.221,1.07,.57,1.523,GLASSBLUE,WINDOW)
        for s in (-1,1):
            self.panel(.601*s,1.422,.256,.086,1.773,1.245,GLASSBLUE,WINDOW)
            self.panel(.544*s,1.43,-.92,.133,2.84,.177,INK)
            self.panel(.414*s,.212,-1.304,.136,.122,1.23,DARK)
        self.panel(0,2.33,.16,1.431,.184,1.583,INK)
        self.panel(0,1.907,.82,1.162,.818,.131,GLASSBLUE,WINDOW)
        self.lights(.434,.841,1.197,.191,.157,True)
    def boat(self):
        self.loft([(-2.61,.638,.841,.051,.041),(-2.29,.19,.83,.249,.477),
           (-1.76,-.099,.796,.61,.811),(-.76,-.19,.701,.848,1.012),
           (2.17,-.121,.689,.805,.953)],'f8f6dd',0)
        self.loft([(-2.61,.82,.914,.051,.068),(-2.29,.711,.919,.433,.505),
            (-1.77,.68,.921,.8,.886),(-.735,.601,.841,1,1.058),(2.2,.554,.821,.931,1.013)])
        self.panel(0,.817,.764,1.71,.074,2.71,INK)
        self.panel(0,1.1,-.44,1.676,.514,.335,GLASSBLUE,WINDOW)
        self.panel(0,1.091,1.232,1.618,.496,.415,'f5e1c4')
        for s in (-1,1):self.panel(.45*s,1.138,.513,.53,.586,.322,'f5e1c4')
        self.panel(0,.539,2.31,.66,.921,.56,INK)
        self.spec['sign']=[0,.68,2.603,'K-13',.44,'cfcfd0']

    def aircraft(self,plane):
        if plane:
            self.loft([(-3.48,.899,1.766,.364,.416),(-2.33,.682,1.996,.641,.681),
                    (-.225,.48,1.826,.716,.737),(1.239,.699,1.693,.6,.532),
                    (3.824,1.354,1.718,.122,.151)],'f4f0e2',0,.3)
            self.cabin(-1.79,1.52,-.827,.678,1.642,1.56,2.429,.666,.516,1)
            for s in (-1,1):
                self.quad((0,1.002,-1.41),(s*5.61,1.231,-.217),(s*5.58,1.231,.837),(0,1.002,.538),'e9ede3')
                self.pipe((0,1.043,-1.39),(s*5.608,1.259,-.216),.096,M,BODY,6,.037)
                self.panel(s*5.452,1.245,.315,.33,.094,1.16,M,BODY)
                self.pipe((s*.724,1.099,-.96),(s*.147,1.511,3.636),.078,M,BODY)
                self.pipe((s*.33,1.096,-1.216),(s*.84,.229,-1.116),.055,DARK)
            self.panel(0,1.603,3.157,3.73,.108,.792,M,BODY)
            self.pane([(0,1.54,2.283),(0,1.565,3.809),(0,3.116,3.832),(0,3.098,3.217)],M,BODY)
            self.pipe((0,1.383,-3.39),(0,1.383,-3.884),.45,M,BODY,12,.187)
            self.spec['wheels']=[[-.834,.24,-1.113,.24,.173],[.834,.24,-1.113,.24,.173],[0,.145,2.689,.145,.116]]
            self.pipe((0,1.32,2.823),(0,.15,2.683),.049,INK)
            self.spec['spin']=[0,1.382,-3.867]
            self.detail(1)
            self.panel(0,0,0,2.514,.116,.085,INK)
            for s in (-1,1):self.panel(s*1.159,0,0,.213,.12,.09,'ffe439')
        else:
            self.loft([(-3.1,.917,1.68,.36,.461),(-2.633,.645,2.023,.785,.818),
                (-1.37,.513,2.55,1.013,.947),(.755,.609,2.42,.938,.906),(1.585,1.159,1.9,.384,.42)])
            self.loft([(-3.168,1.13,1.608,.368,.449),(-2.68,1.04,2.113,.824,.856),(-1.431,1.16,2.574,1.039,.986),
                    (.23,1.17,2.519,.99,.96)],GLASSBLUE,WINDOW,.29)
            for s in (-1,1):
                self.pipe((s*.92,.174,-2.62),(s*.92,.174,1.645),.099,INK)
                for z in (-1.61,.69):
                    self.pipe((s*.917,.169,z),(s*.531,.827,z),.075,DARK)
                    self.pipe((s*1.027,1.031,z-.077),(s*.934,2.453,z+.072),.049,M,BODY)
            self.pipe((0,1.505,.511),(0,2.003,5.454),.46,M,BODY,9,.178)
            self.panel(0,2.33,5.187,.142,1.711,.57,DARK)
            self.panel(0,1.867,4.479,2.01,.066,.551,M,BODY)
            self.pipe((0,2.025,-.393),(0,3.241,-.393),.163,DARK,0,10)
            self.loft([(-1.4,2.23,2.66,.52,.591),(-.46,2.43,2.91,.69,.66),(1.16,2.01,2.641,.481,.427)])
            self.spec['spin']=[0,3.303,-.393]
            self.detail(1)
            for h in range(3):
                angle=math.tau*h/3
                p,q=math.cos(angle),math.sin(angle)
                self.pipe((p*.078,0,q*.078),(p*5.86,.13,q*5.86),.114,INK,0,5,.078)
                self.pipe((p*5.31,.119,q*5.31),(p*5.68,.126,q*5.68),.087,'ffd350',0,5)
            self.detail(2)
            self.panel(0,0,0,.06,2.151,.113,'262c39')
            self.panel(0,0,0,.06,.113,2.151,'262c39')
    def wheel(self,bike):
        self.pipe((-.49,0,0),(.49,0,0),1,RUBBER,0,18)
        for s in (-1,1):
            self.pipe((.49*s,0,0),(.524*s,0,0),.96,'232731',0,18)
            self.pipe((.524*s,0,0),(.523*s+.048*s,0,0),.755,SILVER,CHROME,18)
            self.pipe((.575*s,0,0),(.583*s,0,0),.674,INK,0,18)
            self.pipe((.581*s,0,0),(.617*s,0,0),.245,SILVER,CHROME,10)
            self.pipe((.619*s,0,0),(.623*s,0,0),.179,INK,0,9)
            spokes=10 if bike else 5
            for j in range(spokes):
                a=j*math.tau/spokes
                self.pipe((.59*s,.201*math.sin(a),.201*math.cos(a)),
                          (.58*s,.728*math.sin(a+.23),.728*math.cos(a+.23)),
                          .044 if bike else .099,'b3bfc9',CHROME,4,.034 if bike else .081)
    def build(self):
        for i,(key,data) in enumerate(ROAD_INFO.items()):
            self.spec=dict(zip(('name','category','length','width','max','accel','brake','turn','mass','price'),data))
            self.types[key]=self.spec
            self.spec['index']=i
            self.spec['wheels']=[]
            self.focus(i,0)
            l,w=data[2]/2,data[3]/2
            if i<8:self.auto(key,l,w)
            elif i<10:self.bike(key=='moto')
            elif i<15:self.heavy(key,l,w)
            elif key=='forklift':self.forklift()
            elif key=='buggy':self.buggy()
            elif key=='boat':self.boat()
            else:self.aircraft(key=='plane')
        for i in range(2):
            self.focus(42+i,0)
            self.wheel(i==1)
        self.serialize(ROOT/'fleet.k13')
        with open(ROOT/'fleet.json','w',encoding='utf-8') as f:json.dump(self.types,f,ensure_ascii=False,indent=2)

if __name__=='__main__':Fleet().build()
