"""Geometry for the two large public arenas in Getafe Norte and Juan de la Cierva."""
import math
from landmarks import Frame
from mesh import *
from surface import tube

IVORY='f4f3e7'
CONCRETE='b4b1a6'
STEEL='707b87'
AZUL='2368ba'
DARK='244977'
PITCH='448649'

# Block letters picked out in contrasting seats, read from the pitch.
TYPE={
 'G':(15,16,16,23,17,17,15),'E':(31,16,16,30,16,16,31),
 'T':(31,4,4,4,4,4,4),'A':(14,17,17,31,17,17,17),'F':(31,16,16,30,16,16,16),
 '1':(4,12,4,4,4,4,14),'9':(14,17,17,15,1,1,14),
 '4':(2,6,10,18,31,2,2),'6':(14,16,16,30,17,17,14)
}


def playfield(f):
    """105 × 68 m. Lane, arc, penalty area and posts are separate geometry."""
    f.rect(0,.071,0,85,122,'4e8759',GRASS)
    for i in range(-7,8):
        f.rect(0,.077,i*7,68.21,7.,PITCH if i%2 else '4e9356',GRASS)
    for x in (-34.,34.):f.rect(x,.094,0,.129,105.,IVORY)
    f.rect(0,.094,0,68.1,.129,IVORY)
    def circle(x,z,r,start=0,end=math.tau):
        def p(j):
            a=start+(end-start)*j/64
            return x+math.sin(a)*r,z+math.cos(a)*r
        for i in range(64):f.strip(*p(i),*p(i+1),.093,.138,IVORY)
    circle(0,0,9.15)
    f.disk(0,.098,0,.214,IVORY)
    for s in (-1,1):
        g=Frame(f.parent,f.x,f.z,f.angle+(math.pi if s<0 else 0.))
        g.rect(0,.094,52.5,68.12,.129,IVORY)
        for w,d in [(40.32,16.5),(18.32,5.5)]:
            g.rect(0,.094,52.5-d,w,.129,IVORY)
            for x in (-w*.5,w*.5):g.rect(x,.094,52.5-d*.5,.129,d,IVORY)
        g.disk(0,.095,41.5,.181,IVORY)
        a=math.acos(5.5/9.15)
        for j in range(18):
            def arc(k):
                b=-a+2*a*k/18.
                return math.sin(b)*9.15,41.5-math.cos(b)*9.15
            g.strip(*arc(j),*arc(j+1),.093,.138,IVORY)
        for x in (-3.66,3.66):
            g.cyl(x,.08,52.5,.074,2.44,IVORY,10)
            g.cyl(x,.08,54.32,.041,2.22,IVORY,8)
            tube(g,[(x,2.52,52.5),(x,2.32,54.32)],.038,IVORY)
            g.box(9.4*x,.08,52.5,.04,1.66,.04,IVORY)
            g.tri((9.4*x,1.74,52.5),(9.4*x+.42,1.65,52.5),(9.4*x,1.36,52.5),'ffc857')
        g.box(0,2.469,52.5,7.46,.128,.13,IVORY,bottom=True)
        for i in range(29):g.box(-3.64+i*.26,.08,54.33,.012,2.23,.012,IVORY)
        for i in range(10):g.box(0,.09+i*.247,54.33,7.33,.012,.012,IVORY)
        for i in (-1,1):
            g.box(i*20.8,.05,56.12,33.94,.97,.18,'2567b0')
            g.label(i*20.8,.59,56.,math.pi,15.,'GETAFE    •    KILÓMETRO 13',IVORY)
            g.box(i*38.28,.05,5.9, .18,.97,96.4,'23549a')


def bowl(f):
    """Continuous lower tier with curved corners. The open ends connect to the plaza."""
    def side(q,half,outward,turn):
        # q indexes a straight stand. turn=0 faces the south goal.
        a=Frame(f.parent,f.x,f.z,f.angle+turn)
        width=2*half
        for i in range(9):
            y=.45+(i+1)*.39
            v=1.53*i
            a.box(0,0,outward+v+.765,width,y,1.53,CONCRETE,CEMENT)
            a.box(0,y-.11,outward+v+.887,width,.38,1.06,AZUL if i%3 else '4382bf')
        # A concrete passage separates the two banks of seating.
        a.box(0,.01,outward+14.52,width,3.96,2.42,CONCRETE,CEMENT)
        a.block(0,outward+7.82,width,15.64,4.27)
        for i in range(round(width/10.6)+1):
            x=-half+width*i/round(width/10.6)
            a.quad((x-.69,.99,outward),(x+.69,.99,outward),(x+.69,4.62,outward+13.8),
                   (x-.69,4.62,outward+13.8),'dfd9c9',CEMENT,n=(0,.97,-.24))
        a.box(0,4.13,outward+15.36,width,.33,.13,'5d6770')
        # Upper tier is bowed in plan. The lateral terraces project more than the ends.
        n=8 if q%2 else 6
        span=width+(18.9 if q%2 else 16.9)
        def outside(x):return (25.76 if q%2 else 22.95)-(15.1 if q%2 else 10.)*(x/(span*.5))**2
        def deck(x,t,yshift=0):
            return x,4.78+t*outside(x)*.446+yshift,outward+16.02+outside(x)*t
        def fascia(x,t,y):
            u,v,z=deck(x,t)
            return u,y,z
        for j in range(n):
            x0=span*(j/n-.5)
            x1=span*((j+1)/n-.5)
            c=.58
            for i in range(14):
                t=i/14
                t2=(i+1)/14
                color=['2967af','26589a','2a5da4','2c67b0'][i%4]
                def p(x,t,v):return x,deck(x,v)[1],deck(x,t)[2]
                a.quad(p(x0,t,t2),p(x1,t,t2),p(x1,t2,t2),p(x0,t2,t2),color,n=(0,1,0))
                a.quad(p(x0,t,t),p(x0,t,t2),p(x1,t,t2),p(x1,t,t),DARK,n=(0,0,-1))
            for x in (x0+c*.8,x1-c*.8):
                a.quad(deck(x-c,0,1.08),deck(x+c,0,1.08),deck(x+c,1,1.02),deck(x-c,1,1.02),
                       'cdc6b6',CEMENT,n=(0,.92,-.39))
            a.quad(fascia(x0,1,0),fascia(x1,1,0),deck(x1,1),deck(x0,1),CONCRETE,RIBS,n=(0,0,1))
            a.quad(fascia(x0,1,2.37),fascia(x1,1,2.37),fascia(x1,1,3.61),fascia(x0,1,3.61),AZUL)
            a.quad(deck(x0,1,-.28),deck(x1,1,-.28),deck(x1,1,.62),deck(x0,1,.62),'e9e9de')
            z=deck(x0,1)[2]
            a.box(x0,.02,z,.93,deck(x0,1)[1],1.61,STEEL,CEMENT)
            a.box(x0+2.67,.01,z,3.78,2.84,.61,'3c4954',RIBS)
            hull=[a.xy(x0,outward+15.44),a.xy(x1,outward+15.44),a.xy(x1,deck(x1,1)[2]),a.xy(x0,z)]
            a.parent.collider(hull,max(deck(x0,1)[1],deck(x1,1)[1]))
            if j in (0,n-1):
                x=x0 if not j else x1
                a.quad(fascia(x,0,0),fascia(x,1,0),deck(x,1),deck(x,0),CONCRETE,CEMENT,n=(1 if j else -1,0,0))
            if q==1 and j>0 and j<7 or q==0 and 1<=j<=4:
                # The local horizontal direction of a terrace is reversed from the spectator.
                letter=('GETAFE'[6-j] if q==1 else '1946'[4-j])
                for row,bits in enumerate(TYPE[letter]):
                    for k in range(5):
                        if not bits & (1<<k):continue
                        x=(x0+x1)*.5+(k-2)*.95
                        t=.654-row*.049
                        a.quad(deck(x-.477,t-.025,1.29),deck(x+.477,t-.025,1.29),
                               deck(x+.477,t+.025,1.29),deck(x-.477,t+.025,1.29),IVORY,n=(0,.91,-.41))
            if q%2 and j in [2,6]:
                z=outward+16.1+outside(x0)
                a.box(x0,11.4,z,.32,10.75,.34,STEEL)
                a.box(x0,20.47,z,6.59,2.54,.48,STEEL,bottom=True)
                for k in range(9):
                    for row in (0,1):a.box(x0+(k-4)*.69,20.71+row*1.14,z-.27,.56,.81,.19,IVORY,LAMP)
        return a
    for q in range(4):side(q,47.79 if q%2 else 27.77,39.16 if q%2 else 58.74,q*math.pi*.5)
    for sx in (-1,1):
        for sz in (-1,1):
            x,z=sx*27.77,sz*47.79
            def p(u,v,h):
                t=u*math.pi*.5
                return x+sx*(11.39+v)*math.sin(t),h,z+sz*(10.95+v)*math.cos(t)
            # One broad opening under each corner for free exploration on foot or by car.
            for j in range(8):
                a,b=j/8,(j+1)/8
                if j in (3,4):
                    f.quad(p(a,0,3.98),p(b,0,3.98),p(b,15.71,3.98),p(a,15.71,3.98),CONCRETE,n=(0,1,0))
                    f.quad(p(a,0,3.51),p(b,0,3.51),p(b,15.71,3.51),p(a,15.71,3.51),'88847d',CEMENT,n=(0,-1,0))
                    f.quad(p(a,15.72,3.51),p(b,15.72,3.51),p(b,15.72,4.44),p(a,15.72,4.44),AZUL)
                    f.quad(p(a,0,3.51),p(b,0,3.51),p(b,0,4.31),p(a,0,4.31),AZUL)
                    edge=a if j==3 else b
                    f.quad(p(edge,0,0),p(edge,15.71,0),p(edge,15.71,3.98),p(edge,0,3.98),CONCRETE,CEMENT)
                    f.quad(p(a,0,.086),p(b,0,.086),p(b,18.75,.086),p(a,18.75,.086),'8a8b86',CEMENT,n=(0,1,0))
                    continue
                for i in range(9):
                    d=i*1.53
                    h=.45+(i+1)*.39
                    f.quad(p(a,d,h),p(b,d,h),p(b,d+1.53,h),p(a,d+1.53,h),AZUL if j%4 else CONCRETE,n=(0,1,0))
                    f.quad(p(a,d,h-.39),p(b,d,h-.39),p(b,d,h),p(a,d,h),DARK)
                f.quad(p(a,13.77,3.96),p(b,13.77,3.96),p(b,15.7,3.96),p(a,15.7,3.96),CONCRETE,n=(0,1,0))
                f.quad(p(a,15.71,0),p(b,15.71,0),p(b,15.71,4.01),p(a,15.71,4.01),'9b9997',RIBS)
                f.quad(p(a,15.71,3.81),p(b,15.71,3.81),p(b,15.71,4.44),p(a,15.71,4.44),AZUL)
                f.parent.collider([f.xy(xx,zz) for xx,y,zz in [p(a,0,0),p(b,0,0),p(b,15.7,0),p(a,15.7,0)]],4.19)


def coliseum(m):
    f=Frame(m,1364.,-2335.,.126)
    f.rect(0,.066,0,169,192,'b6aea2',CEMENT)
    playfield(f)
    bowl(f)
    # Main stand with a white cantilever roof on the western side only.
    def canopy(t,inner,h):
        return (-55.57 if inner else -83.7+23.4*t*t,18.87+h-3.8*t*t,58.4*t)
    for i in range(40):
        a,b=i*.05-1,(i+1)*.05-1
        f.quad(canopy(a,0,0),canopy(a,1,0),canopy(b,1,0),canopy(b,0,0),IVORY,METAL,n=(0,1,0))
        f.quad(canopy(a,1,-.28),canopy(a,0,-.28),canopy(b,0,-.28),canopy(b,1,-.28),'9da5ad',n=(0,-1,0))
        for inner in (0,1):
            f.quad(canopy(a,inner,-.53),canopy(b,inner,-.53),canopy(b,inner,.16),canopy(a,inner,.16),IVORY)
        if i%2==0:
            tube(f,[canopy(a,0,.04),canopy(a,1,.04)],.063,'b5c3cc',0,6)
            tube(f,[canopy(a,0,-.4),canopy(a,1,-.4)],.134,STEEL,0,6)
    for i in range(-5,6):
        x,y,z=canopy(i/5,0,0)
        f.cyl(x,.05,z,.233,y-.29,CONCRETE,10)
    # Forecourt and blue entry by the street used by the campaign.
    entrance=Frame(m,1302.,-2257.,-.726)
    entrance.rect(0,.074,-1.7,26.8,11.1,'b1a99c',CEMENT)
    for x in (-9.8,-4.8,4.8,9.8):
        entrance.box(x,0,-2.36,.42,5.86,.42,'495764')
    entrance.box(0,4.04,-2.24,21.2,.43,3.46,'d6dee6',bottom=True)
    entrance.sign(0,5.4,-.78,0,21.3,1.88,'164992','COLISEUM    •    GETAFE',IVORY,True)
    entrance.point('star',0,2.1,'Coliseum')
    for j in range(11):
        f.plant(-86.9+j*2.39,-55.-j*2.96,1.04,'palm')


def ring(m):
    """Circular terraced arena beside Parque de Andalucía."""
    f=Frame(m,1632.,-1127.9,.05)
    f.disk(0,.063,0,44.08,'bfafa3',80,CEMENT)
    f.disk(0,.077,0,23.91,'d6b179',72,25)
    def p(i,r,y):return math.sin(i*math.tau/72)*r,y,math.cos(i*math.tau/72)*r
    for i in range(72):
        a=Frame(m,f.x,f.z,f.angle+(i+.5)*math.tau/72)
        if i%36 in (35,0):
            a.box(0,5.14,31.9,3.56,1.08,18.,'b5543e',BRICK,bottom=True)
            a.box(0,6.16,31.9,3.38,.29,18.,CONCRETE,CEMENT)
            continue
        def wall(r,y,h,c,mat=0,out=True):
            f.quad(p(i,r,y),p(i+1,r,y),p(i+1,r,y+h),p(i,r,y+h),c,mat,
                   n=(math.sin((i+.5)*math.tau/72)*(1 if out else -1),0,math.cos((i+.5)*math.tau/72)*(1 if out else -1)))
        def deck(r,t,h,c):
            f.quad(p(i,r,h),p(i+1,r,h),p(i+1,t,h),p(i,t,h),c,CEMENT,n=(0,1,0))
        wall(33.94,.041,6.96,'5c6060',RIBS)
        wall(34.11,0,1.9,'bb593e',BRICK)
        wall(40.11,6.13,3.54,'91a2ae',METAL)
        for j in range(7):wall(40.22,6.16+j*.52,.14,IVORY)
        f.quad(p(i,34.,3.21),p(i+1,34.,3.21),p(i+1,40.31,6.14),p(i,40.31,6.14),CONCRETE,CEMENT)
        a.box(0,.01,34.61,.408,6.24,.68,CONCRETE,CEMENT)
        tube(a,[(0,1.1,34.4),(0,5.95,39.8)],.211,'c6beb0',CEMENT,7)
        for t in (-1.,1.):a.box(.867*t,6.02,40.2,.154,3.92,.38,'dedfda')
        wall(22.54,.07,1.41,'9f4133',0,False)
        wall(22.49,1.3,.14,'e6c997',0,False)
        wall(24.55,.07,1.63,'cda67e',BRICK,False)
        deck(22.43,22.94,1.465,'cd7864')
        for j in range(13):
            r=24.44+j*1.04
            y=1.69+j*.384
            wall(r,y-.385,.395,'a8947e',CEMENT,False)
            deck(r,r+1.04,y,CONCRETE if i%6 else 'd7c9b8')
        deck(37.96,40.39,6.98,CONCRETE)
        deck(39.81,40.32,9.67,IVORY)
        if i%3==0:a.box(0,.087,34.33,2.52,2.05,.47,'ad3226',RIBS)
        f.parent.collider([f.xy(xx,zz) for xx,y,zz in [p(i,22.49,0),p(i+1,22.49,0),p(i+1,40.15,0),p(i,40.15,0)]],7.04)
    f.sign(0,5.76,41.18,0,9.52,1.26,'924534','PLAZA DE TOROS',IVORY,True)
    f.point('star',0,43.89,'Plaza de Toros')
