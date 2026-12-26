"""First-person driving meshes. All dimensions in metres from the driver's eyes."""
import math
from surface import oval, tube, surface, rangef, spline, signed

LEATHER, METAL, LCD, GLOW, COLOUR, SOFT, SKIN, JACKET = range(70, 78)
BLACK = '131920'
TRIM = '252d36'
GREY = '4a5056'
SILVER = 'a0abb3'
CREAM = 'f7f2e6'
SAND = 'cb8464'
CYAN = '7ee8e7'
RED = 'ff582c'
AMBER = 'ffc13c'


def dial(m, x, y, z, count, rpm):
    r = .081
    m.pipe((x,y,z-.027),(x,y,z-.002),r+.008,BLACK,LEATHER,56)
    m.pipe((x,y,z-.014),(x,y,z),r+.005,SILVER,METAL,56)
    m.pipe((x,y,z),(x,y,z+.003),r,'0b151e',LCD,56)
    for i in range(count+1):
        a = math.radians(-129+i*258/count)
        def point(d):
            return x+math.sin(a)*d, y+math.cos(a)*d, z+.004
        major = i%5==0
        c = RED if rpm and i>=count*.795 else CREAM if major else GREY
        m.pipe(point(r-.006),point(r-(.017 if major else .011)),.00161 if major else .00091,c,GLOW,5)
    m.pipe((x,y,z+.006),(x,y,z+.017),.008,TRIM,METAL,16)
    m.pipe((x,y,z+.017),(x,y,z+.018),.005,'181c23',LCD,16)


def dashboard(m):
    m.focus(44,0)
    # Padded brow with a continuous double stitched seam.
    def pad(x,v):
        bulge=math.exp(-((x/.234)**4))
        return x, -.315+.035*math.cos(v*1.83)-.049*v**3+.041*bulge-.105*(1.-v)**3, -1.013+.429*v+.029*math.cos(3.1*x)
    surface(m,pad,rangef(52,-.712,1.64),rangef(14),TRIM,LEATHER,(0,1,0))
    def fascia(x,v):
        px,y,z=pad(x,1.)
        return px,y-v*.533,z+.017*math.sin(v*math.pi)+.062*v
    surface(m,fascia,rangef(52,-.712,1.64),12,BLACK,LEATHER,(0,0,1))
    for v in (.87,.887):
        tube(m,[pad(x,v) for x in rangef(68,-.712,1.64)],.00129,'b28d6e',SOFT,5)
    for y,c in [(-.42,SILVER),(-.427,TRIM),(-.431,'8e6e2a')]:
        tube(m,[(x,y,-.55+.03*math.cos(x*3.1)) for x in rangef(44,-.7,1.5)],.004,c,METAL,7)
    # Twin instrument cluster. Separate needle meshes rotate on their own hubs.
    oval(m,(0,-.331,-.613),(.256,.131,.118),BLACK,LEATHER,40,18,.58)
    oval(m,(0,-.331,-.534),(.231,.114,.032),'080e16',LCD,44,18,.52)
    for s in (-1,1):
        dial(m,s*.115,-.315,-.479,40 if s<0 else 50,s<0)
    m.panel(0,-.291,-.467,.081,.077,.016,'0c1922',LCD)
    for s in (-1,1):
        m.panel(s*.043,-.291,-.46,.0017,.063,.003,'789499',SOFT)
    # Centre stack, air vents and in-dash radio.
    for x in (-.35,.391,.574,1.116):
        oval(m,(x,-.388,-.543),(.083,.039,.028),GREY,METAL,14,9,.35)
        oval(m,(x,-.388,-.522),(.079,.036,.023),BLACK,LEATHER,14,9,.32)
        for j in range(-2,3):
            m.panel(x,-.389+j*.011,-.499,.138,.005,.006,'48505a',METAL)
        m.panel(x+.009,-.389,-.49,.029,.009,.009,SILVER,METAL)
    oval(m,(.473,-.302,-.613),(.187,.087,.039),'262c32',LEATHER,22,10,.21)
    m.panel(.473,-.30,-.566,.341,.144,.012,BLACK,LCD)
    m.panel(.331,-.3,-.558,.003,.117,.002,CYAN,GLOW)
    for j in range(5):
        h=.009+(j%3)*.008
        m.panel(.554+j*.011,-.334+h*.5,-.555,.006,h,.002,CYAN,GLOW)
    # Climate controls sit shallow in a soft-sided trim panel.
    oval(m,(.473,-.471,-.566),(.174,.049,.048),TRIM,LEATHER,38,19,.44)
    for x in (.359,.473,.587):
        m.pipe((x,-.471,-.54),(x,-.471,-.511),.032,SILVER,METAL,44)
        m.pipe((x,-.471,-.511),(x,-.471,-.507),.029,BLACK,LEATHER,44)
        for i in range(-9,10):
            angle=math.radians(14*i)
            px=x+.035*math.sin(angle)
            py=-.471+.035*math.cos(angle)
            col=CYAN if i<0 else RED if i>0 else CREAM
            m.panel(px,py,-.515,.0028,.0031,.001,col,GLOW)
        m.panel(x,-.45,-.506,.0028,.008,.0018,CREAM,GLOW)
    # The upper fascia is stitched all the way to the passenger door.
    tube(m,[(x,-.355,-.55+.03*math.cos(x*3.1)) for x in rangef(50,.736,1.42)],.0033,'a56c49',SOFT)
    for x in (-.35,.392,.574):
        m.panel(x-.022,-.388,-.492,.013,.008,.003,'b0bfce',METAL)
    # Window sills and armrests.
    for x in (-.516,1.324):
        m.panel(x,-.562,-.161,.105,.577,1.636,TRIM,LEATHER)
        tube(m,[(x,-.276,z) for z in rangef(20,-.94,.571)],.027,BLACK,LEATHER,9)
        tube(m,[(x+(.064 if x<0 else -.064),-.325,z) for z in rangef(12,-.64,.54)],.005,SILVER,METAL,7)
    m.pipe((0,-.41,-.49),(0,-.359,-.289),.069,TRIM,LEATHER,20)
    for s in (-1,1):
        m.pipe((s*.062,-.357,-.401),(s*.232,-.331,-.412),.012,BLACK,SOFT)
        m.pipe((s*.18,-.34,-.41),(s*.236,-.331,-.412),.018,TRIM,LEATHER)


def steering(m):
    m.focus(45,0)
    radius=.185
    def rim(t):
        return radius*math.sin(t),max(-.167,radius*math.cos(t)),0
    tube(m,[rim(t) for t in rangef(96,0,math.tau)],.0185,'1c2026',LEATHER,12)
    tube(m,[rim(t) for t in rangef(6,-.032,.032)],.0196,'fab830',COLOUR,12)
    for side in (-1,1):
        grip=[rim(side*t) for t in rangef(21,.818,2.266)]
        tube(m,grip,.021,TRIM,LEATHER,13)
        tube(m,[(x-side*.01,y,z+.019) for x,y,z in grip],.00145,'b77442',SOFT,6)
        for x,y in [(.158,-.037),(.046,-.158)]:
            m.pipe((0,-.025,0),(x*side,y,-.018),.033,'303840',LEATHER,12,.022)
            m.pipe((.048*side,-.036,.016),(x*side,y-.013,.003),.005,SILVER,METAL,9)
        oval(m,(.115*side,-.027,.007),(.046,.025,.014),BLACK,LCD,16,8,.35)
        for j in range(3):
            m.panel(side*(.091+j*.022),-.025,.022,.015,.013,.004,'393e44',SOFT)
            m.panel(side*(.091+j*.022),-.025,.025,.006,.0014,.002,CREAM,GLOW)
    oval(m,(0,-.01,.018),(.081,.068,.025),'22252c',LEATHER,22,14,.63)
    m.pipe((0,-.006,.035),(0,-.006,.043),.027,SILVER,METAL,30)
    m.pipe((0,-.006,.043),(0,-.006,.046),.023,BLACK,LCD,30)
    for s in (-1,1):
        tube(m,[(s*.006-.006,-.019,.047),(s*.006+.006,.006,.047)],.003,SILVER,METAL,7)
    m.focus(46,0)
    m.pipe((0,-.012,0),(0,.068,0),.003,RED,GLOW,7,.0013)


def hand(m):
    # Right hand on the wheel. The left hand is reflected about its local X.
    m.focus(47,0)
    # Sweep one continuous wrist and palm up to the knuckles. The cross
    # section is flattened across the back of the hand and narrows at the cuff.
    wrist=[(.223,-.071,.087,.033,.036),(.219,-.054,.067,.032,.033),
           (.215,-.04,.049,.031,.03),(.211,-.025,.036,.032,.031),
           (.208,-.008,.024,.034,.034),(.206,.008,.011,.033,.035),
           (.206,.022,.003,.031,.031),(.207,.034,-.006,.025,.023),
           (.207,.043,-.012,.018,.016),(.207,.047,-.014,.011,.01),
           (.207,.05,-.015,.002,.001)]
    def palm(u,t):
        x,y,z,rx,rz=spline(wrist,t*(len(wrist)-1))
        a=-math.tau*u
        d=signed(math.sin(a),.84)*rz
        x+=signed(math.cos(a),.89)*rx
        # A gentle ridge for each metacarpal, visible at grazing angles.
        x+=.00134*max(0.,math.cos(a))**3*math.sin(y*284.)*math.exp(-((y-.01)/.032)**2)
        return x,y+.583*d,z+.812*d
    surface(m,palm,32,38,SAND,SKIN,closed=True)
    def finger(rows):
        knots=[spline(rows,t) for t in rangef((len(rows)-1)*4,0,len(rows)-1)]
        tube(m,[v[:3] for v in knots],[v[3] for v in knots],SAND,SKIN,15,True)
    for i in range(4):
        y=.036-.0192*i
        r=[.0101,.0103,.0099,.0086][i]
        inset=[.003,.0,.001,.005][i]
        finger([(.219,y,.011,r+.001),(.219,y,-.007,r*1.12),(.207,y-.002,-.024,r),
                (.187,y-.002,-.031,r),(.169+inset,y,-.026,r*.96),
                (.161+inset,y+.003,-.012,r*.87),(.16+inset,y+.006,-.003,r*.78),
                (.162+inset,y+.007,.001,r*.51),(.164+inset,y+.007,.003,.0015)])
    finger([(.21,-.022,.03,.021),(.202,-.003,.031,.019),(.19,.012,.034,.016),
            (.174,.025,.037,.014),(.159,.033,.03,.012),(.15,.041,.016,.010),
            (.149,.045,.009,.009),(.15,.048,.005,.005),(.15,.049,.004,.001)])
    oval(m,(.153,.041,.026),(.0062,.008,.0037),'df9c7e',SKIN,16,10,.89,-.58)
    def sleeve(t0,t1,radius,c,style):
        path=[(.214+.075*t,-.04-.245*t,.051+.287*t) for t in (t0,t1)]
        tube(m,path,radius,c,style,22,True)
    sleeve(.034,.118,[.037,.044],BLACK,SOFT)
    sleeve(.115,.139,[.044,.045],TRIM,LEATHER)
    sleeve(.134,.216,[.044,.048],BLACK,SOFT)
    sleeve(.174,.272,[.053,.061],'ffffff',JACKET)
    sleeve(.269,.325,[.061,.059],CREAM,SOFT)
    sleeve(.321,.996,[.059,.083],'ffffff',JACKET)


def cab_frame(m,x,z0,depth,half,low,high):
    """Dark padded pillars, windscreen rubbers, roof lining and mirror bracket."""
    for side in (-1,1):
        a,b=side*half+ x,side*half*.86+x
        # The pillars connect to the doors but never cut through the steering rack.
        line=[(a,low-.04,z0),(a+(b-a)*.52,(low+high)*.5,z0+depth*.46),(b,high,z0+depth)]
        tube(m,line,.046,'242732',LEATHER,12)
        tube(m,[(xx-.038*side,y,z-.014) for xx,y,z in line],.01,'0c1218',SOFT,8)
        tube(m,[(b,high,z0+depth),(a,high+.022,.392)],.068,TRIM,LEATHER,12)
        tube(m,[(a,low-.021,z0),(a,low-.039,.21)],.024,BLACK,LEATHER,8)
        m.panel(a,low-.227,-.25,.077,.45,1.34,TRIM,LEATHER)
        # Wing mirror with a mounting and an inlaid glass surface.
        px=a+side*.155
        tube(m,[(a,low+.014,z0+.127),(px,low+.047,z0+.101)],.021,BLACK,SOFT)
        oval(m,(px,low+.109,z0+.131),(.125,.064,.039),BLACK,LEATHER,20,10,.64)
        oval(m,(px,low+.11,z0+.144),(.116,.055,.034),'617989',METAL,20,10,.64)
    tube(m,[(x+u*half*.872,high+.029*(1.-u*u),z0+depth-.045*(1.-u*u)) for u in rangef(32,-1,1)],.057,TRIM,LEATHER,12)
    m.panel(x,high+.092,z0+depth+.49,half*1.82,.142,1.24,BLACK,SOFT)
    # A short stem joins the interior rear-view mirror to the windscreen header.
    tube(m,[(.326,.105,-.574),(.326,.169,-.589),(x,high+.03,z0+depth-.045)],
         [.011,.014,.017],TRIM,LEATHER,10,True)
    # Continuous sill under the edge of the glass, tapered into the top of the dash.
    tube(m,[(x+u*half,low-.027,z0-.04*(1.-u*u)) for u in rangef(36,-1.,1.)],.037,BLACK,LEATHER,9)
    m.panel(x,low-.329,z0+.14,half*2,.569,.49,TRIM,LEATHER)


def cabin_for_car(car):
    m=car.m
    # Extra meshes are only drawn from the driving seat, with the enclosed
    # exterior replaced by the corresponding full-scale bonnet and A-pillars.
    eye=(-car.w*.386,car.roof_height-.144,.052 if car.coupe else .013)
    m.spec['seat']=[round(i,4) for i in eye]
    m.detail(3)
    def bonnet(x,z):
        px,y,pz=car.lid(z,x)
        return px-eye[0],y-eye[1],pz-eye[2]
    surface(m,bonnet,rangef(42,-1,1),rangef(24,-car.l,car.cabin_start+.041),'ffffff',32,(0,1,0))
    for sign in (-1,1):
        def seam(z):
            return bonnet(sign*(.42+.18*(z+car.l)/(car.l+car.cabin_start)),z)
        tube(m,[seam(z) for z in rangef(29,-car.l,car.cabin_start)],.004,BLACK,SOFT,6)
    m.detail(4)
    cab_frame(m,-eye[0],car.cabin_start-eye[2]-.033,car.roof_start-car.cabin_start,
              car.width(car.cabin_start)*.91,max(-.359,car.peak(car.cabin_start)-eye[1]),.155)


def cabin_for_van(m,key,l,w):
    high=key in ('bus','truck','fire')
    m.spec['seat']=[-.436*w,2.127 if high else 1.94,-l+(1.085 if high else 1.535)]
    m.detail(4)
    cab_frame(m,.436*w,-1.092 if high else -1.226,.202 if high else .53,
              w*.931,-.377 if high else -.331,.511 if high else .284)


def build(m):
    dashboard(m)
    steering(m)
    hand(m)
