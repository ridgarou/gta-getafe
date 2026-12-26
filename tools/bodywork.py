"""Original vehicle body design. Coordinates are local, with -Z forward.

The wheel cutouts share their profile with the fender lips. Windscreens and
seals share their boundary curves. No ripped models or marque-specific parts.
"""
from finishes import *
from surface import *
from mesh import tint

BLACK='111418'
TRIM='252a31'
LED='d1ecff'
DIAL='8b939c'


class Car:
    def __init__(self,m,key,L,W):
        self.m=m
        self.key=key
        self.sport=key=='sport'
        self.coupe=key in ('sport','coupe')
        self.high=key in ('suv','pickup')
        self.pickup=key=='pickup'
        self.hatch=key=='compact'
        self.l=L
        self.w=W
        self.h=.838 if self.sport else .91 if self.coupe else 1.174 if self.high else .987
        self.floor=.151 if self.coupe else .294 if self.high else .199
        self.tyre=.351 if self.coupe else .418 if self.high else .335
        self.radius=self.tyre+.038
        self.front=-L*(.642 if self.hatch else .61 if self.coupe else .606)
        self.back=L*(.642 if self.hatch or self.pickup else .594)
        self.axles=(self.front,self.back)
        self.cabin_start=-L*(.518 if self.hatch else .471 if self.coupe else .428)
        self.cabin_end=L*(.24 if self.pickup else .898 if self.hatch or self.high else .708)
        self.roof_start=-L*(.141 if self.coupe else .198)
        self.roof_end=L*(.144 if self.pickup else .674 if self.hatch or self.high else .262 if self.coupe else .397)
        self.roof_height=(1.277 if self.sport else 1.34 if self.coupe else 1.803 if self.high else 1.516 if self.hatch else 1.462)
        self.width_top=W*(.719 if self.coupe else .771)
        self.fender=.077 if self.coupe else .043
        tw=.258 if self.coupe else .287 if self.high else .211
        self.wheel_center=W-tw*.5-.007
        m.spec['wheels']=[[round(self.wheel_center*s,4),self.tyre,round(z,4),self.tyre,tw]
                           for z in self.axles for s in (-1,1)]
        self.build()

    def width(self,z):
        x=z/self.l
        flare=sum(math.exp(-((z-a)/.503)**2) for a in self.axles)
        return self.w*(.948-.067*abs(x)**8+.063*flare)

    def peak(self,z):
        t=z/self.l
        u=math.exp(-((z-self.front)/.49)**2)
        v=math.exp(-((z-self.back)/.54)**2)
        return self.h+.079*t+.049+u*.049+v*.039-(.213 if self.coupe else .112)*max(-t,0.)**6-.041*max(t,0.)**6

    def depth(self,z,ratio):
        # Wrap the bumper around the corners in plan view.
        return z-(.147 if self.coupe else .126)*(z/self.l)**9*(abs(ratio)**2+.13*abs(ratio)**7)

    def sill(self,z):
        d=min(abs(z-a) for a in self.axles)
        if d<self.radius-.00001:
            return self.tyre+math.sqrt(max(0.,self.radius*self.radius-d*d))
        return self.floor+.04*abs(z/self.l)**6

    def side(self,s,z,v,out=0.):
        w=self.width(z)
        low=self.sill(z)
        high=self.peak(z)
        # Recessed lower door, rolled shoulder and beltline crease.
        t=max(0.,min(v,1.))
        x=.971-.026*math.cos(3.35*t)-.027*math.exp(-((t-.36)/.17)**2)
        x+=.023*math.exp(-((t-.793)/.092)**2)-.075*t**17
        arch=1.-min(1.,max(0.,(low-self.floor)/.083))
        x=x*arch+(1.-arch)*(1.006-.089*t**3)
        return (s*(w*x+out),lerp(low,high,v),self.depth(z,x))

    def lid(self,z,a):
        w=self.width(z)
        high=self.peak(z)
        wing=math.exp(-((abs(a)-.81)/.18)**2)
        height=.038*(1.-a*a)+self.fender*(wing-.293)*(.46+.56*abs(z/self.l))*(1.-a*a)**.34
        if abs(a)>=1.:height=0.
        side=self.side(1,z,1.)[0]
        return side*a,high+height,self.depth(z,side*a/w)

    def sidepoint(self,s,z,h,out=.0):
        v=(h-self.sill(z))/(self.peak(z)-self.sill(z))
        return self.side(s,z,v,out)

    def shell(self):
        m=self.m
        base=self.floor
        r=self.radius
        # Independently parameterised strips prevent stretching at the arch endpoints.
        spans=[(-self.l,self.front-r),(self.front+r,self.back-r),(self.back+r,self.l)]
        path=rangef(52,-self.l,self.l)
        path+=list(self.axles)
        for axle in self.axles:
            path.extend([axle+r*math.cos(a) for a in rangef(24,0.,PI)])
            path.extend([axle-r+.00014,axle+r-.00014])
        road=sorted(set(path))
        v=[0.,.04,.082,.135,.28,.44,.61,.702,.76,.799,.832,.884,.934,.968,.99,1.]
        for s in (-1,1):
            for left,right in spans:
                points=[left]+[z for z in road if left<z<right]+[right]
                surface(m,lambda z,t:self.side(s,z,t),points,v,M,BODY,(s,0,0))
            for axle in self.axles:
                points=[axle-r+.00014]+[axle-r*math.cos(a) for a in rangef(24,0.,PI)[1:-1]]+[axle+r-.00014]
                surface(m,lambda z,t:self.side(s,z,t),points,v,M,BODY,(s,0,0))
                # Both the upper opening and the vertical returns are closed.
                for side in (-1,1):
                    a=axle+side*(r-.00014)
                    b=axle+side*r
                    surface(m,lambda u,t:blend(self.side(s,a,t),self.side(s,b,t),u),1,v,M,BODY,(s,0,0))
                a,b=points[0],points[-1]
                upper=[self.side(s,z,.0,.004) for z in points]
                upper=[self.side(s,axle-r,0.),*upper,self.side(s,axle+r,0.)]
                lower=[(s*(self.w-.32),y,z) for x,y,z in upper]
                grid(m,[upper,lower],BLACK,0,(s,0,0))
                tube(m,upper,.024 if self.high else .011,TRIM if self.high else M,0 if self.high else BODY,6)
                m.pipe((s*(self.w-.31),self.tyre,axle),(s*(self.w-.245),self.tyre,axle),r*.96,BLACK,0,30)
            # Rocker panels wrap from the lower lip into the door shut.
            coords=rangef(25,self.front+r+.026,self.back-r-.026)
            surface(m,lambda z,t:self.side(s,z,t,.019),coords,[0.,.033,.069],BLACK,0,(s,0,0))
            tube(m,[self.side(s,z,.109,.021) for z in coords],.014,M,BODY,6)
        lip=rangef(23,-1.,1.)
        lid_coords=sorted(set([*rangef(48,-self.l,self.l),*self.axles,self.cabin_start,self.cabin_end]))
        surface(m,lambda x,z:self.lid(z,x),lip,lid_coords,M,BODY,(0,1,0))
        m.panel(0,base+.029,0,self.w*1.35,.098,self.l*1.839,BLACK)
        for s in (-1,1):
            trace=[self.lid(z,s*(.42+.18*i/22)) for i,z in enumerate(rangef(22,-self.l*.98,self.cabin_start))]
            tube(m,trace,.004,TRIM,0,5)
        for f in (-1,1):
            surface(m,lambda x,v:self.end(f,x,v),rangef(32,-1.,1.),v,M,BODY,(0,0,f))

    def end(self,f,x,v,out=0.):
        z=self.l*f
        xx,y,d=self.side(1,z,v)
        w=self.width(z)
        _,hi,_=self.lid(z,x)
        y+=(hi-self.peak(z))*v**4
        return xx*x,y,self.depth(z,xx*x/w)+f*(out+.018*math.sin(v*PI))

    def mask(self,f,a,b,v0,v1,offset,c,style=0,steps=14,slope=0.,taper=.0):
        """Curved fascia inserts follow the bumper, including the corners."""
        def pt(t,v):
            x=lerp(a,b,t)
            h=lerp(v0,v1,v)
            h+=x*x*slope
            return self.end(f,x*(1.+taper*(v-.5)),h,offset)
        surface(self.m,pt,steps,3,c,style,(0,0,f))

    def front_grille(self):
        m=self.m
        self.mask(-1,-.988,.988,.013,.139,.029,INK,steps=28)
        self.mask(-1,-.979,.979,-.002,.048,.047,TRIM,steps=28)
        tube(m,[self.end(-1,x,.034,.052) for x in rangef(25,-.98,.98)],.014,TRIM,0,6)
        self.mask(-1,-.538,.538,.132,.583,.024,TRIM,taper=-.34)
        self.mask(-1,-.51,.51,.142,.562,.029,BLACK,taper=-.34)
        for i in range(7):
            a=.186+.052*i
            self.mask(-1,-.432,.432,a,a+.012,.039,'414950',steps=10)
        for s in (-1,1):
            self.mask(-1,.58*s,.927*s,.165,.508,.019,BLACK,steps=7,slope=.046,taper=.112*s)
            for i in range(3):
                t=.206+.085*i
                self.mask(-1,.64*s,.88*s,t,t+.027,.033,'374451',steps=6,slope=.09)
            # Two light guides and recessed projector lenses in a dark bezel.
            outer=.946
            inner=.411 if self.coupe else .342
            self.mask(-1,inner*s,outer*s,.614,.818,.026,'1a222e',steps=12,slope=.144)
            for j in range(2):
                k=(inner+.124+j*.167)*s
                px,py,pz=self.end(-1,k,.719+k*k*.144,.027)
                oval(m,(px,py,pz),(.062,.038,.019),'bac6c5',CHROME,12,6)
                oval(m,(px,py,pz-.021),(.051,.033,.011),'37445c',LENS,18,8)
                oval(m,(px,py,pz-.032),(.032,.024,.009),LED,HEAD,18,9)
                arc=[(px+.048*math.cos(a),py+.034*math.sin(a),pz-.032) for a in rangef(24,.197,math.tau-.28)]
                tube(m,arc,.0037,'ddeeff',HEAD,6)
            self.mask(-1,(inner+.018)*s,(outer-.018)*s,.777,.809,.048,LED,HEAD,11,.144)
            self.mask(-1,(outer-.074)*s,(outer-.02)*s,.648,.795,.048,LED,HEAD,5,.144)
            self.mask(-1,(inner+.025)*s,(outer-.031)*s,.634,.655,.038,'8fa7af',CHROME,11,.144)
            self.mask(-1,(outer-.102)*s,(outer-.014)*s,.632,.805,.059,'c17626',TURN,7,.144)
            if self.coupe:
                tube(m,[self.lid(z,s*.836) for z in rangef(10,-self.l*.98,-self.l*.77)],.012,'f2b257',AMBER,5)
        self.mask(-1,-.094,.094,.653,.796,.047,'283440',steps=4)
        self.mask(-1,-.061,.061,.69,.748,.064,SILVER,CHROME,3,taper=.42)
        m.plate(-self.l-.068,lerp(self.floor+.04,self.peak(-self.l),.373))

    def rear_lights(self):
        m=self.m
        h=self.h
        l=self.l
        w=self.w
        self.mask(1,-.981,.981,.0,.301,.032,INK,steps=27,taper=.04)
        self.mask(1,-.965,.965,.615,.907,.027,'18181d',steps=32,slope=-.042)
        self.mask(1,-.953,.953,.819,.852,.047,'9d101d',TAIL,36,-.045)
        self.mask(1,-.248,.248,.347,.607,.042,'2d2726' if self.sport else BLACK)
        for s in (-1,1):
            self.mask(1,s*.466,s*.923,.655,.873,.039,'6a1021',steps=14,slope=-.032)
            self.mask(1,s*.481,s*.916,.669,.72,.061,'bf1836',TAIL,13,-.032)
            self.mask(1,s*.883,s*.917,.677,.857,.053,'bd0d1e',TAIL,5,-.032)
            self.mask(1,s*.44,s*.939,.868,.88,.054,REDLIGHT,TAIL,12,-.033)
            for j in range(6):
                a=.537+j*.052
                self.mask(1,s*a,s*(a+.022),.735,.788,.055,'f21f32',TAIL,1,-.025)
            self.mask(1,s*.69,s*.86,.249,.293,.051,REDLIGHT,TAIL,5,.013)
            self.mask(1,s*.795,s*.877,.738,.808,.065,'aa5715',TURN,6,-.026)
            self.mask(1,s*.481,s*.542,.735,.796,.064,'d8d1c6',REVERSE,5,-.025)
            # Tapered rear diffuser with polished finishers.
            for j in range(3):
                m.panel(s*(.087+j*.121),self.floor+.027,l-.085,.023,.163,.288,BLACK)
            for j in range(2 if self.sport else 1):
                x=s*w*(.659+j*.192)
                y=self.floor+.097
                z=self.depth(l,x/w)-.049
                m.pipe((x,y,z-.076),(x,y,z+.118),.071,'bfc7d4',CHROME,18,.074)
                m.pipe((x,y,z+.112),(x,y,z+.121),.059,BLACK,0,18)
        y=lerp(self.floor+.04,self.peak(l),.468)
        m.plate(l+.086,y)
        m.panel(0,y+.112,l+.058,.677,.037,.081,TRIM)
        m.panel(0,y+.091,l+.088,.403,.016,.026,'eee4cf',HEAD)
        # The rear badge is an original stylised pair of road markings.
        for s in (-1,1):
            x,y,z=self.end(1,s*.031,.726,.062)
            tube(m,[(x-.016,y-.027,z),(x+.014,y+.026,z)],.013,GLINT,CHROME,6,True)
        if self.sport:
            for s in (-1,1):
                q=self.lid(l*.868,s*.707)
                tube(m,[q,(q[0],q[1]+.103,q[2]+.061)],.033,TRIM,0,8)
            def wing(u,v):
                return u*w*.982,h+.239+.039*u*u+math.sin(PI*v)*.014,l*(.847+v*.094-.04*u*u)
            surface(m,wing,rangef(28,-1,1),6,INK,0,(0,1,0))
            tube(m,[wing(u,.961) for u in rangef(27,-1,1)],.014,M,BODY,7)
        elif self.hatch or self.high:
            tube(m,[self.end(1,u,.97,.017) for u in rangef(21,-.79,.79)],.013,TRIM)

    def pane(self,side,u,v):
        # The lower and upper edges are curved in both elevation and plan.
        front=side<0
        low=self.cabin_start if front else self.cabin_end
        high=self.roof_start if front else self.roof_end
        w0=self.width(low)*.901
        t=math.sin(v*PI)
        w=lerp(w0,self.width_top,v)+.029*t
        base=self.peak(low)-.018+.016*(1.-u*u)
        top=self.roof_height+.048*(1.-u*u)
        y=lerp(base,top,v)+.014*t
        z=lerp(low,high,v)+side*(1.-u*u)*(.107 if front else .087)+side*t*.046
        return u*w,y,z

    def window(self,s,t,v):
        a,b=self.pane(-1,s,v),self.pane(1,s,v)
        x,y,z=blend(a,b,t)
        # Keep the weatherstrip flush with the varying body shoulder.
        return (x+s*(.024+.013*math.sin(PI*v))*math.sin(PI*t),y+.015*math.sin(PI*t),z)

    def canopy(self):
        m=self.m
        for sign in (-1,1):
            surface(m,lambda x,y:self.pane(sign,x,y),rangef(23,-1.,1.),9,GLASSBLUE,WINDOW,(0,.48,sign))
            for v in [0.,1.]:
                tube(m,[self.pane(sign,u,v) for u in rangef(24,-1,1)],.025,BLACK,0,6)
            # Structural pillars and a thin rubber surround on each side.
            for s in (-1,1):
                line=[self.pane(sign,s,v) for v in rangef(12)]
                tube(m,line,.042 if sign<0 else .058,M,BODY,10)
            bottom=[self.pane(sign,x,.0) for x in rangef(24,-1,1)]
            grid(m,[bottom,[(x,y-.059,z) for x,y,z in bottom]],INK,0,(0,1,sign))
        for s in (-1,1):

            # The rear pillar fills the narrow area behind the quarter light.
            start=.727 if self.coupe else .848 if self.pickup else .877
            surface(m,lambda t,v:self.window(s,t*(start+.119*v),v),17,9,GLASSBLUE,WINDOW,(s,0,0))
            surface(m,lambda t,v:self.window(s,lerp(start+.119*v,1,t),v),6,9,M,BODY,(s,0,0))
            tube(m,[self.window(s,start+.119*v,v) for v in rangef(9)],.012,INK,0,5)
            for v in (0.,1.):
                curve=[self.window(s,t,v) for t in rangef(22)]
                tube(m,curve,.026 if v==0 else .042,INK if v==0 else M,0 if v==0 else BODY,8)
                if v==0.:
                    # A shallow strip of painted steel under the glass.
                    low=[self.side(s,q[2],.894) for q in curve]
                    grid(m,[low,curve],M,BODY,(s,1,0))
            if not self.pickup:
                pos=.527 if not self.coupe else .657
                tube(m,[self.window(s,pos+.092*v,v) for v in rangef(7)],.038,BLACK,0,7)
            if not self.sport:
                tube(m,[self.window(s,t,.045) for t in rangef(21)],.0067,SILVER,CHROME,5)
            if self.pickup:
                m.panel(.84*s*self.w,self.h+.181,self.l*.55,.156,.168,self.l*.755,M,BODY)
            x,y,z=self.window(s,.084,.162)
            tube(m,[(x,y,z),(x+s*.161,y+.056,z-.046)],.026,INK,0,9)
            x+=s*.209
            y+=.073
            z-=.049
            oval(m,(x,y,z),(.125,.066,.094),M,BODY,15,7,.64,s*.097)
            oval(m,(x,y,z+.064),(.108,.052,.04),BLACK,0,13,7,.73,s*.097)
            oval(m,(x,y,z+.071),(.096,.048,.036),GLASSBLUE,WINDOW,16,9,.75,s*.097)
            oval(m,(x+s*.021,y-.006,z-.085),(.083,.009,.012),'d78325',TURN,13,6,.78,s*.097)
        def roof(x,t):
            a=self.pane(-1,x,1.)
            b=self.pane(1,x,1.)
            xx,h,z=blend(a,b,t)
            return xx,h+.053*math.sin(t*PI)+.012,z
        surface(m,roof,rangef(22,-1.,1.),12,M,BODY,(0,1,0))
        if self.sport or self.high and not self.pickup:
            def glass(u,v):
                x,y,z=roof(u,v)
                return x,y+.005,z
            surface(m,glass,rangef(18,-.812,.812),rangef(11,.091,.896),GLASSBLUE,WINDOW,(0,1,0))
        if self.pickup:
            m.panel(0,self.h+.193,self.l*.594,self.w*1.52,.083,self.l*.624,TRIM)
            for i in range(-5,6):m.panel(i*.136,self.h+.24,self.l*.597,.053,.019,self.l*.602,BLACK)
            m.panel(0,self.h+.176,self.l*.932,self.w*1.738,.163,.121,M,BODY)
        if self.key=='suv':
            for s in (-1,1):
                tube(m,[(s*.633,h+.094,z) for _,h,z in [roof(.76,t) for t in rangef(16)]],.026,TRIM,0,9)
                for t in (.08,.94):
                    x,h,z=roof(.76,t)
                    tube(m,[(s*.633,h,z),(s*.633,h+.085,z)],.037,BLACK)
        if self.key=='taxi':
            m.panel(0,self.roof_height+.189,.11,.646,.197,.279,'fae79b',HEAD)
            m.spec['sign']=[0,self.roof_height+.188,.252,'TAXI',.45,'192937']
        if self.key=='police':
            m.bar(self.roof_height+.134,.11,1.39)
            m.spec['sign']=[0,self.peak(self.l)+.06,self.l*.931,'POLICÍA',.558,'f0ff95']

    def doors(self):
        m=self.m
        for s in (-1,1):
            def band(start,end,y0,y1,c,style=0,tilt=0,offset=.011):
                surface(m,lambda t,v:self.side(s,lerp(start,end,t)+tilt*v,
                                               lerp(y0,y1,v),offset),10,5,c,style,(s,0,0))
            if self.key=='police':
                band(-.881,.828,.494,.806,'244a93')
                for i in range(7):
                    k=-.768+i*.229
                    band(k,k+.118,.486,.615,'dcfa68',offset=.026)
            if self.key=='taxi':
                band(-.31,-.041,.078,.953,'d43541',tilt=.451)
            if self.coupe:
                def intake(t,v):
                    return self.side(s,lerp(.103+.432*v,.76+.113*v,t),.21+.522*v,.018)
                surface(m,intake,13,6,TRIM,0,(s,0,0))
                tube(m,[intake(.985,v) for v in rangef(11)],.022,M,BODY,6)
                for t in [.69,.78,.87]:
                    tube(m,[intake(t,v) for v in rangef(6,.23,.94)],.013,BLACK,0,5)
            front=self.front+self.radius+.071
            back=self.back-self.radius-.108
            spans=[front,(front+back)*.5-.061,back] if not self.coupe and not self.pickup else [front,back-.276]
            for z in spans:
                tube(m,[self.side(s,z-.054*math.sin(PI*v),v,.002) for v in rangef(24,.094,.954)],.0046,'372e2c',0,5)
            for z in spans[1:]:
                v=.807 if self.coupe else .749
                x,y,z0=self.side(s,z-.21,v,.013)
                oval(m,(x,y,z0),(.014,.028,.113),TRIM,0,10,6,.83)
                oval(m,(x+.011*s,y+.008,z0),(.017,.017,.089),M if self.sport else SILVER,BODY if self.sport else CHROME,10,6,.78)
        # Parked blades and rubber edging follow the real windscreen curvature.
        for center in (-.457,.432):
            path=[self.pane(-1,center+t*.376,.055+.018*t) for t in rangef(14,-1.,1.)]
            tube(m,[(x,y+.006,z-.014) for x,y,z in path],.008,BLACK,TRIM_DARK,8)
            tube(m,[self.pane(-1,center+.231,.007),path[6]],.009,INK,TRIM_DARK,8)
        if self.sport:
            for i in range(7):
                x=(i-3)*.116
                a=self.pane(1,x,.029)
                b=self.pane(1,x,.124)
                tube(m,[a,b],.008,INK,0,4)

    def distant(self):
        """Keep the original silhouette and light positions at road distances."""
        m=self.m
        m.detail(5)
        sections=rangef(18,-self.l,self.l)
        for axle in self.axles:
            sections.extend(axle-self.radius*math.cos(t) for t in rangef(8,.002,PI-.002))
        sections=sorted(sections)
        for s in (-1,1):
            surface(m,lambda z,t:self.side(s,z,t),sections,[0,.56,.79,1.],M,BODY,(s,0,0))
            surface(m,lambda x,y:self.pane(s,x,y),rangef(7,-1.,1.),3,GLASSBLUE,WINDOW,(0,.38,s))
            surface(m,lambda t,v:self.window(s,t*.84,v),6,3,GLASSBLUE,WINDOW,(s,0,0))
            surface(m,lambda t,v:self.window(s,.84+t*.16,v),2,3,M,BODY,(s,0,0))
            tube(m,[self.window(s,.56,v) for v in rangef(2)],.046,BLACK,TRIM_DARK,5)
            for i in [0,1]:
                tube(m,[self.window(s,i,t) for t in rangef(3)],.041,M,BODY,6)
            self.mask(-1,s*.43,s*.935,.645,.795,.035,LED,HEAD,5,.127)
            self.mask(1,s*.452,s*.914,.66,.85,.042,REDLIGHT,TAIL,5,-.029)
            self.mask(-1,s*.864,s*.942,.643,.795,.052,'da8117',TURN,2,.127)
            self.mask(1,s*.816,s*.911,.707,.838,.055,'b86b16',TURN,2,-.028)
            self.mask(1,s*.449,s*.545,.706,.797,.055,'ecdcce',REVERSE,2,-.028)
            surface(m,lambda u,t:self.end(s,u,t),rangef(8,-1,1),[0,.62,1],M,BODY,(0,0,s))
        surface(m,lambda x,z:self.lid(z,x),rangef(8,-1.,1.),sections,M,BODY,(0,1,0))
        surface(m,lambda x,v:blend(self.pane(-1,x,1),self.pane(1,x,1),v),rangef(6,-1.,1.),3,M,BODY,(0,1,0))
        self.mask(-1,-.58,.58,.154,.558,.045,BLACK,steps=6)
        self.mask(1,-.95,.95,.04,.274,.05,BLACK,steps=9)
        for i in (-1,1):
            m.panel(0,self.h*.61,i*(self.l+.059),.542,.137,.04,'e3e1cf',MARK)
        if self.key=='taxi':
            m.panel(0,self.roof_height+.185,.11,.646,.197,.279,'fae79b',HEAD)
        elif self.key=='police':
            m.bar(self.roof_height+.134,.11,1.39)
        if self.sport:
            m.panel(0,self.h+.242,.898*self.l,1.86,.057,.184,TRIM)
            for s in (-1,1):
                m.panel(.577*s,self.h+.118,.866*self.l,.027,.221,.092,BLACK)

    def build(self):
        self.shell()
        self.canopy()
        self.front_grille()
        self.rear_lights()
        self.doors()
        from cockpit import cabin_for_car
        cabin_for_car(self)
        self.distant()


def distant_wheel(m):
    m.focus(48,0)
    def spin(profile,col,style):
        grid(m,[[(x,y*r,z*r) for y,z in rings(16,0.)] for x,r in profile],col,style,closed=True)
    spin([(-.51,.7),(-.49,.944),(-.288,1),(.288,1),(.49,.944),(.51,.7)],'202124',0)
    for s in (-1,1):
        spin([(.52*s,.64),(.548*s,.72),(.49*s,.76)],'7d858e',CHROME)
        m.pipe((.37*s,0,0),(.46*s,0,0),.671,'464b51',0,14)
        for i in range(5):
            a=TAU*i/5
            m.pipe((.48*s,0,0),(.533*s,.662*math.cos(a),.662*math.sin(a)),.067,SILVER,CHROME,5)


def wheel(m,bike=False):
    """Rounded radial tyre, recessed barrel, split spokes and hub."""
    count=42 if bike else 56
    def spin(profile,col,style):
        pts=[[(x,y*r,z*r) for y,z in rings(count,0.)] for x,r in profile]
        grid(m,pts,col,style,closed=True)
    spin([(-.48,.716),(-.512,.781),(-.53,.877),(-.476,.949),(-.39,.988),(-.316,.999),
          (.316,.999),(.39,.988),(.476,.949),(.53,.877),(.512,.781),(.48,.716)],'1b1c20',40)
    for s in (-1,1):
        for r in (.794,.819,.916):spin([(.51*s,r-.007),(.527*s,r),(.515*s,r+.009)],'33343a',40)
        spin([(.388*s,.675),(.494*s,.676),(.558*s,.702),(.558*s,.747),(.462*s,.767)],SILVER,CHROME)
        if not bike:
            m.pipe((.424*s,0,0),(.431*s,0,0),.64,'494b4e',0,count)
            m.pipe((.436*s,0,0),(.446*s,0,0),.55,'81878a',BRAKE_DISK,count)
            m.pipe((.444*s,0,0),(.452*s,0,0),.449,'474b50',0,count)
            for i in range(24):
                a=i*TAU/24
                y,z=.504*math.sin(a),.504*math.cos(a)
                m.pipe((.446*s,y,z),(.448*s,y,z),.015,BLACK,0,5)
        for i in range(11 if bike else 6):
            a=i*TAU/(11 if bike else 6)
            def point(r,angle,x):
                return x*s,r*math.sin(a+angle),r*math.cos(a+angle)
            if bike:
                tube(m,[point(.13,0,.37),point(.709,.16,.51)],.024,SILVER,CHROME,5)
            else:
                for j in (-1.,1.):
                    def spoke(t,v):
                        rad=lerp(.139,.712,t)
                        return point(rad,.149*t+j*(.059+.129*t)+v*lerp(.278,.05,t),
                                     .51+.068*t-.023*v*v+.027*math.sin(PI*t))
                    surface(m,spoke,4,rangef(4,-1.,1.),SILVER,CHROME,(s,0,0))
                    tube(m,[spoke(t,-1.) for t in rangef(5)],.026,TRIM,0,5)
                y,z=.153*math.sin(a),.153*math.cos(a)
                m.pipe((s*.53,y,z),(s*.588,y,z),.026,SILVER,CHROME,6)
        m.pipe((.36*s,0,0),(.559*s,0,0),.212,DARK,0,22)
        m.pipe((.55*s,0,0),(.582*s,0,0),.112,SILVER,CHROME,23)
        m.pipe((.581*s,0,0),(.586*s,0,0),.091,BLACK,0,18)
