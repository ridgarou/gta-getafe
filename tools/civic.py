"""Getafe civic architecture, with local axes derived from PNOA and street photos.

The entrance to the Hospitalillo is a physical passage to the patio. On the other
sites only the façades, colonnades and public forecourts are modelled.
"""
import math
from landmarks import Frame
from mesh import BRICK, STONE, GLASS, CEMENT, METAL, TILE, ROOF, WHITE, tint
from sanctuary import roof, arch, steps

# Four OSM ways. The two supplementary Catastro volumes are identified spatially.
CIVIC={413620446,401859836,34945111,1224972915}
WHEAT='f4dfb8'
IVORY='f4ead9'
ASH='b8afa0'
DARK='313039'
BLUE='344755'
RUST='bb6943'
MAROON='773825'
PAVING=29
PLASTER=24


def replaces_volume(i,poly):
    if i>=0:return False
    # Match the two simplified masses even if the source extract is re-ordered.
    for ref,area in [((21.5,-168.,74.,-122.5),1385),((-1056.,-1013.,-851.,-800.5),20854)]:
        if abs(poly.area-area)<.06*area and max(abs(a-b) for a,b in zip(poly.bounds,ref))<2.:
            return True
    return False


def sub(f,x,z,angle=0):
    return Frame(f.parent,*f.xy(x,z),f.angle+angle,f.scale,f.base)


def casement(f,x,y,z,w=1.55,h=2.,trim=IVORY):
    f.box(x,y-.13,z,w+.29,h+.26,.12,trim,STONE)
    f.box(x,y,z+.065,w,h,.064,BLUE,GLASS)
    f.box(x,y,z+.109,.047,h,.049,trim)
    f.box(x,y+h*.68,z+.107,w,.044,.058,trim)
    f.box(x,y-.116,z+.115,w+.43,.095,.25,trim,STONE,bottom=True)


def flag(f,x,y,z,h,colors):
    f.cyl(x,y,z,.043,h,'787b7c',9)
    f.cyl(x,y+h,z,.086,.146,'cb9b48',10,.05)
    for i,c in enumerate(colors):
        def p(j,k):
            return x+.235*j,y+h-.23-k*1.12/len(colors)-.136*j+.12*math.sin(1.23*j+k*.16),z+.235*math.sin(j*.92+k*.11)
        for j in range(7):
            f.quad(p(j,i),p(j,i+1),p(j+1,i+1),p(j+1,i),c)
            f.quad(p(j+1,i),p(j+1,i+1),p(j,i+1),p(j,i),c)


def theatre(m):
    """Auditorium on Ramón y Cajal, connected to the older Casa de Cultura."""
    f=Frame(m,-101.48,-589.62,-.016)
    cream='f4dbb8'
    band='c4bbb1'
    relief='dfc9aa'
    f.solid(0,-14.91,29.52,29.82,17.92,cream,PLASTER)
    f.solid(9.84,-20.3,9.81,19.28,21.42,cream,PLASTER)
    f.solid(9.84,-5.58,9.76,11.19,21.42,cream,PLASTER)
    f.solid(-17.48,-20.13,5.51,20.33,13.43,cream,PLASTER)
    f.box(-3.85,17.92,-15,21.81,.51,29.42,'8e5246',ROOF)
    f.box(9.84,21.39,-14.91,10.06,.31,29.99,'a95944',ROOF)
    for off,h,w in [(-4.81,17.89,20.05),(9.84,21.38,9.94)]:
        for dy,depth in [(.02,.4),(.38,.28),(.63,.39),(2.65,.42),(2.91,.37)]:
            f.box(off,h-dy,.13,w,.128,depth,relief,STONE,bottom=True)
    f.box(0,.01,0,29.53,6.26,.61,'cfc9c1',STONE)
    for i in range(9):f.box(0,.581+.672*i,.311,29.54,.085,.048,'897d75')
    # Five blind bays, recessed medallions and original cornice profiles.
    for i,x in enumerate((-11.92,-6.14,-.38,7.44,12.08)):
        w=4.42 if i<3 else 3.91
        for s in (-1,1):
            f.box(x+s*w*.5,6.34,.097,.238,8.52,.234,relief,STONE)
            f.box(x+s*w*.43,6.34,.056,.129,8.16,.22,relief,STONE)
        for y in (6.34,11.46,14.58):f.box(x,y,.086,w,.157,.23,relief,STONE)
        for j in range(32):
            def ring(a,r):
                return x+math.cos(a*math.tau/32)*r,13.+math.sin(a*math.tau/32)*r,.154
            f.quad(ring(j,.93),ring(j,1.126),ring(j+1,1.126),ring(j+1,.93),relief,STONE,n=(0,0,1))
        if i==0:casement(f,x,9.64,.177,1.7,1.41,band)
    for x in [7.46,12.06]:
        f.box(x,19.31,.08,1.35,1.25,.13,relief,STONE)
        f.box(x,19.47,.15,1.04,.93,.068,cream,STONE)
    # Semicircular ticket lobby. The lower bands continue around the curve.
    cx=8.92
    for j in range(32):
        def corner(i,y,depth=0.):
            a=math.pi*(i/32.-.5)
            return cx+(5.89+depth)*math.sin(a),y,.32+(1.95+depth)*math.cos(a)
        for y,h,depth,c in [(0,6.21,0.,'d9d4cd'),(6.21,.17,.08,IVORY)]+[(.58+.672*i,.064,.022,'786e62') for i in range(9)]:
            f.quad(corner(j,y,depth),corner(j+1,y,depth),corner(j+1,y+h,depth),corner(j,y+h,depth),c,STONE)
        f.tri((cx,6.37,0),corner(j,6.37,.14),corner(j+1,6.37,.14),IVORY,STONE,n=(0,1,0))
    f.block(cx,.92,10.8,2.4,6.37)
    for i,text in enumerate(("TEATRO AUDITORIO","FEDERICO GARCÍA LORCA")):
        f.label(cx,4.987-.779*i,2.36,0,7.29+1.53*i,text,'2b3641',True)
    for i,cols in enumerate((['ba302a'],['b31b25','ffcf30','ffcf30','b31b25'],['ac2536'])):
        flag(f,6.26+2.42*i,6.325,.67,4.76+.31*(i%2),cols)
    steps(f,-1.7,.01,.49,7.94,2.48,1.37,8)
    f.box(-1.7,1.39,.33,5.8,3.98,.17,BLUE,GLASS)
    for x in (-4.55,-3.13,-1.7,-.27,1.15):f.box(x,1.38,.46,.085,3.99,.11,DARK,METAL)
    f.box(-1.7,5.32,.56,6.43,.18,1.51,band,STONE,bottom=True)
    for x in (-10.87,-7.11):
        f.box(x,1.12,.411,2.31,3.72,.24,DARK)
        f.box(x,1.36,.544,2.02,3.23,.066,'87392e' if x<-9 else '253660')
        f.label(x,3.18,.59,0,1.57,'RADIO 13' if x<-9 else 'CONCIERTO',IVORY)
    f.point('star',-2.,4.71,'Teatro Federico García Lorca')
    a=Frame(m,-147.6,-610.6,-.015)
    a.solid(0,-3.87,51.,7.74,9.85,'b77b53',BRICK)
    a.solid(15.51,5.02,18.86,10.31,8.31,'e2b983',PLASTER)
    a.solid(-26.09,-3.14,10.32,10.52,9.86,'ba805b',BRICK)
    roof(sub(a,0,-3.81,math.pi*.5),0,9.87,0,8.42,53.01,1.85,'bb754e',3.09)
    roof(sub(a,15.51,5.02,math.pi*.5),0,8.33,0,10.87,19.69,1.77,'aa6b42',3.44)
    for i in range(7):
        for y in (1.14,4.36,7.5):casement(a,-19.09+3.8*i,y,.06,1.38,1.64,WHEAT)
    for i in range(4):
        for y in (1.54,5.41):casement(a,8.16+4.49*i,y,10.21,1.42,1.95,WHEAT)
    b=Frame(m,-180.92,-606.92,.032)
    b.solid(0,0,9.53,14.57,10.3,'b7794c',BRICK)
    roof(b,0,10.33,0,9.98,15.01,2.38,'b85532',.61)
    for j in range(3):
        for i in range(3):casement(b,(i-1)*3,1.01+3.34*j,7.31,1.23,1.94,WHEAT)
    for i in range(4):
        for y in [1.01,4.36,7.69]:casement(sub(b,-4.76,0,-math.pi*.5),(i-1.5)*3.54,y,.09,1.32,1.83,WHEAT)

def hospitalillo(m):
    f=Frame(m,47.95,-146.1,2.69)
    f.rect(1,.044,0,39,33,'d2b998',PAVING)
    wood='503830'
    for x,z,w,d in [(-11.5,0,14,32),(17.65,0,5.25,32),(5.25,-12.1,19.5,7.8),(2.67,11.87,14.34,7.21)]:
        f.solid(x,z,w,d,6.42,'ffe1be',PLASTER)
        a=sub(f,x,z,math.pi/2 if w>d else 0)
        roof(a,0,6.42,0,min(w,d)+.41,max(w,d)+.44,1.58,'aa593e',2.4)
    f.box(12.42,3.54,11.95,5.18,3.,7.14,IVORY,PLASTER,bottom=True)
    roof(f,12.42,6.54,11.95,5.83,7.65,1.2,'ad654e',1.8)
    f.solid(16.48,12.12,6.81,7.91,8.52,'fce0bd',PLASTER)
    roof(f,16.48,8.53,12.12,7.06,8.12,1.74,RUST,1.53)
    for x in (13.35,19.57):
        for j in range(13):f.box(x,.65*j,16.16,.63+.64*(j%2),.63,.19,RUST,BRICK)
    arch(f,16.48,.06,16.22,2.82,3.72,'432416',RUST,.32)
    casement(f,16.48,4.14,16.19,1.74,2.61,RUST)
    f.box(16.48,4.,16.41,3.25,.18,.93,wood)
    for i in range(-9,10):f.box(16.48+.165*i,4.1,16.87,.04,1.,.04,DARK)
    f.box(16.48,5.,16.87,3.16,.06,.065,DARK)
    f.box(16.48,8.29,16.21,6.96,.21,.46,WHEAT)
    arch(f,16.48,8.63,16.25,.92,1.37,wood,RUST,.15)
    for x in (-15,-10,-6,-2,2,6):
        for y in (1.2,4.24):casement(f,x,y,16.05 if x<-4 else 15.52,1.18,1.46,RUST)
    f.label(5.1,3.21,15.63,0,6.72,'HOSPITALILLO DE SAN JOSÉ',wood,True)
    # Continuous wooden galleries around an accessible court.
    for a,w in [(sub(f,5.25,-8.2),19.5),(sub(f,-4.5,0,math.pi/2),16.4),
                (sub(f,15,0,-math.pi/2),16.4),(sub(f,5.25,8.26,math.pi),19.5)]:
        a.box(0,3.16,.94,w,.24,2.16,wood,bottom=True)
        a.box(0,6.08,.96,w,.18,2.37,wood,bottom=True)
        for k in range(6):
            x=w*(k/5-.5)
            a.cyl(x,.06,1.83,.133,3.17,ASH,12)
            a.box(x,3.28,1.83,.16,2.84,.16,wood)
            a.box(x,2.91,1.83,.78,.23,.49,wood)
            if k<5:casement(a,x+w*.1,3.54,.12,1.13,1.91,wood)
        for i in range(100):a.box(w*(i/100-.5),3.39,1.91,.039,.84,.05,wood)
        a.box(0,4.21,1.91,w,.086,.091,wood)
    f.plant(3,-1.23,.81,'tree2')
    f.point('star',12,17,'Hospitalillo de San José')


def sector(m):
    # Circular library and the two wings of the civic complex.
    f=Frame(m,-1073.85,1014.3,.52)
    f.cyl(0,.01,0,16.62,9.7,'b4623f',64,style=BRICK)
    m.collider([f.xy(16.62*math.cos(i*math.pi/32),16.62*math.sin(i*math.pi/32)) for i in range(64)],9.72)
    f.cyl(0,9.71,0,16.76,.32,IVORY,64)
    for i in range(48):
        a=sub(f,0,0,i*math.pi/24)
        if i%2==0:casement(a,0,6.71,16.63,.81,.76,MAROON)
        if i<9 or i>40:casement(a,0,.81,16.63,1.81,3.74,ASH)
    f.box(0,.04,16.75,5.1,4.72,.47,BLUE,GLASS)
    f.sign(0,4.53,17.04,0,7.4,.75,DARK,'BIBLIOTECA JORGE LUIS BORGES')
    f.point('star',0,20,'Biblioteca Jorge Luis Borges')
    a=Frame(m,-996.,1067.2,-1.185)
    for s in (-1,1):
        wing=sub(a,s*21.1,-10.51,s*.857)
        wing.solid(28.3*s,-12.3,56.6,24.6,8.87,'dbab83',BRICK)
        wing.box(28.3*s,8.88,-12.3,57.02,.41,25.17,ASH,STONE)
        for j in range(16):
            for y in (1.21,5.21):casement(wing,s*(j+.5)*3.54,y,.11,1.83,2.41,IVORY)
    a.solid(0,-27.5,42,34,10.43,'e1c4a4',STONE)
    a.solid(0,-33.,22,65.,12.43,'d5b991',PLASTER)
    a.box(0,12.45,-33.,23,.58,66.1,IVORY,STONE)
    a.box(0,.11,-.44,13,5.01,.22,BLUE,GLASS)
    for x in [-10,-8,-3.3,3.3,8,10]:a.cyl(x,.07,2.35,.27,7.55,IVORY,16)
    a.box(0,7.54,.97,23.33,1.26,4.52,'e7e2db',STONE,bottom=True)
    a.box(0,8.92,-.44,16.41,1.34,.13,BLUE,GLASS)
    a.label(0,8.13,3.33,0,15.54,'CONSERVATORIO PROFESIONAL DE MÚSICA',DARK,True)
    steps(a,0,.06,.11,21.,3.45,.43,4)
    a.point('star',0,7,'Conservatorio de Getafe')


def hospital(m):
    f=Frame(m,-953.8,-907.55,.732)
    wall='ddcfba'
    for z in (-55,-6,48):
        f.solid(2.5,z,160,19,19.1,wall,CEMENT)
        f.box(2.5,19.11,z,160.3,.54,19.42,IVORY)
        for s in (-1,1):
            for y in (2.,5.72,9.44,13.16,16.88):
                f.box(2.5,y,z+s*9.51,159,1.25,.14,BLUE,GLASS)
                for i in range(40):f.box(-76+i*4,y,z+s*9.62,.161,1.26,.14,IVORY)
    for x in (-70,-25,19,62):
        f.solid(x,-3.,14.1,122.,20.,wall,STONE)
        f.solid(x,55.,12.,10.,23.1,wall,STONE)
        f.box(x,19.91,-3.,14.31,.45,122.4,ASH)
        for z in (-31.,23.):f.box(x,20.36,z,7.2,2.4,8.6,'858989',METAL)
    f.box(0,.04,58.4,29.,4.,.88,BLUE,GLASS)
    f.box(0,4.22,61.,36.,.58,8.,IVORY,bottom=True)
    f.sign(0,5.32,64.99,0,23.,1.16,'28578a','HOSPITAL UNIVERSITARIO DE GETAFE')
    for x in (-16,-10,10,16):f.cyl(x,0,63.4,.23,4.27,IVORY,12)


def civic_landmarks(m):
    theatre(m)
    sector(m)
    hospitalillo(m)
    hospital(m)
    a=Frame(m,-228.2,423.3,2.69)
    a.solid(0,0,7.32,11.34,5.26,'efd7b9',PLASTER)
    roof(a,0,5.28,0,7.82,11.86,2.06,'b46843',1.04)
    arch(a,0,.06,5.75,2.35,3.58,'4d332a',RUST,.34)
    for x in (-3.47,3.47):a.box(x,0,5.69,.44,5.31,.29,RUST,BRICK)
    a.box(0,6.73,5.51,.094,1.56,.087,DARK)
    a.box(0,7.86,5.51,.86,.084,.085,DARK)
    a.point('star',0,8,'Ermita de San Isidro')
