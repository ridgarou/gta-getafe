"""Health and civic buildings fitted to their actual public street footprints.

Positive IDs are OSM buildings. Negative IDs are the supplementary Catastro
volumes matched by the centre of their camera-facing wall and footprint bounds.
No medical facility interiors are represented. See docs/REFERENCIAS_05.md.
"""
import math
from landmarks import Frame
from mesh import CEMENT, METAL, TILE, BRICK, STONE, GLASS, RIBS, LAMP
from sanctuary import arch
from surface import oval
from decks import rail

WHITE='ede9df'
ASH='b8b2a7'
IVORY='e0d8c6'
DARK='343e45'
SILVER='bbbcb7'
BLUE='2d4559'
RUST='aa573c'
SAND='c6aa88'
PALE=24
# Short ID, public name, material, height, storeys, street-facing wall midpoint.
SITES={
    571457006:('perales','Centro de Salud Perales del Río','c39978',BRICK,4.35,1,(6217.4,-2121.8)),
    571448929:('julian','Centro Cultural Julián Marías','e9e9df',PALE,6.65,1,(6270.6,-1924.7)),
    696748180:('salas','',IVORY,PALE,10.94,3,None),
    696748181:('salas','',WHITE,PALE,7.88,2,None),
    428642223:('bercial','Centro de Salud El Bercial','e9e1d2',PALE,8.85,2,(-647.8,-2318.)),
    -1320:('margas','Centro de Salud Las Margaritas','e3dac7',BRICK,8.49,2,(100.48,-1325.)),
    -1420:('norte','Centro de Salud Getafe Norte','d6cdb9',STONE,8.56,2,(1249.2,-1940.)),
    380584307:('civico','Centro Cívico Getafe Norte','e5dac9',STONE,10.43,2,(1259.7,-1913.8)),
    1189868887:('sector','Centro de Salud Sector III','efe2cc',PALE,8.56,2,(-1520.4,922.)),
    -1130:('greco','Centro de Salud El Greco','a8583e',BRICK,8.62,2,(-518.8,693.5)),
    354313935:('cierva','Centro de Salud Juan de la Cierva','a9563d',BRICK,11.38,3,(466.9,-102.8)),
    544000309:('ciudades','Centro de Salud Las Ciudades','f0eadc',PALE,8.78,2,(1468.2,-1063.3)),
    124124265:('morate','Centro de Salud Sánchez Morate','d8bd94',BRICK,11.16,3,(703.9,-953.7)),
    124123013:('angeles','Centro de Especialidades Los Ángeles','ded8b9',STONE,12.41,3,(1180.,-548.1)),
    28524599:('alhondiga','Centro Cívico La Alhóndiga','b05635',BRICK,9.81,2,(-576.5,195.5)),
}


def pane(f,x,y,z,w,h,trim=SILVER,panels=2):
    f.box(x,y,z,w,h,.107,trim,METAL)
    f.box(x,y+.074,z+.062,w-.126,h-.156,.045,BLUE,GLASS)
    for j in range(1,panels):f.box(x+w*(j/panels-.5),y,z+.129,.058,h,.067,trim,METAL)
    f.box(x,y+.42*h,z+.107,w,.059,.044,trim,METAL)
    f.box(x,y-.05,z+.132,w+.096,.077,.238,trim,METAL,bottom=True)


def door(f,x=0,z=.26,w=4.2,h=3.12):
    f.box(x,.044,z-.13,w+.28,h+.14,.37,DARK)
    pane(f,x,.078,z+.022,w,h,WHITE,4)
    for s in (-1,1):
        f.box(x+s*.166,1.,z+.219,.046,.64,.068,'d3cdbf',METAL)
        f.box(x+s*w*.25,.82,z+.118,w*.47,.056,.031,'b9c9c4')
    f.box(x,.093,z+.149,w,.06,.37,ASH,METAL)


def shield(f,x,y,z,w,title):
    # Reinterpret the public white nameplate, with a generic turquoise cross.
    f.box(x,y-.53,z,w,1.08,.16,'e9e6de',PALE)
    u=x-w/2+.63
    f.box(u,y-.344,z+.119,.245,.69,.07,'158d87')
    f.box(u,y-.122,z+.122,.69,.245,.073,'158d87')
    f.label(x+.49,y,z+.094,0,w-1.42,title,'1a4053',True)


def flags(f,x,y,z,n=3):
    for j,col in enumerate(('981f30','d43932','244985')[:n]):
        a=x+1.24*j
        f.cyl(a,y,z,.041,2.38,'747c7c',9,style=METAL)
        f.cyl(a,y+2.35,z,.084,.08,'b3974e',9)
        for k in range(7):
            def tip(i,d):
                return a-.94*i/7,y+2.27-d-.25*i/7,z+.14*math.sin(i*1.1)+.57*i/7
            for top,bottom,paint in [(0,.21,col),(.21,.56,'e9b837' if j==1 else col),(.56,.78,col)]:
                f.quad(tip(k,top),tip(k+1,top),tip(k+1,bottom),tip(k,bottom),paint,n=(0,0,1))


def globe(f,x,z):
    f.cyl(x,.043,z,.061,2.97,'8e8982',10,style=METAL)
    f.cyl(x,2.94,z,.086,.14,'b4a07f',12,.23,METAL)
    oval(f,(x,3.33,z),(.32,.33,.32),'fff0bf',LAMP,16,9)


def frontage(f,style,w,h,floors,primary):
    if w<1.6:return
    f.box(0,.01,.054,w,.46,.122,'969087',STONE)
    f.box(0,h-.21,.06,w,.206,.23,'c9c3b4',CEMENT)
    # Continuous glazing of the curved facade and the specialty centre.
    if style=='bercial':
        if not primary:
            pane(f,0,1.05,.049,w,1.92,DARK,4)
            pane(f,0,4.44,.049,w,1.89,SILVER,4)
        return
    if style=='angeles':
        for y in (1.3,5.08,8.89):
            count=math.ceil(w/4.2)
            for i in range(count):
                x=w*((i+.5)/count-.5)
                if primary and y<5. and abs(x)<4.:continue
                pane(f,x,y,.095,w/count-.07,1.75,ASH,3)
        return
    if primary and style in ('norte','perales','civico','julian','alhondiga','greco','margas'):return
    if w<2.1:return
    n=max(1,int(w/3.62))
    for j in range(floors):
        y=j*h/floors+1.16
        for i in range(n):
            x=w*((i+.5)/n-.5)
            if primary and abs(x)<4.03 and j==0:continue
            if style=='greco':
                pane(f,x,y,.085,.73,1.89,DARK,1)
            elif style=='sector' and not primary:
                if j==0 and i%3==0:pane(f,x,.76,.103,1.47,h-1.51,DARK,2)
                if j==0 and i%3==0:f.box(x,4.13,.221,1.76,.196,.38,IVORY,STONE)
                if j==0:continue
            elif style=='ciudades':
                y0=y+.06*j
                pane(f,x,y0,.045,w/n-.45,1.52,SILVER,3)
                for k in range(5):f.box(x,y0+.17+.297*k,.29,w/n-.24,.074,.34,ASH,METAL,bottom=True)
            elif style=='morate':
                pane(f,x,y,.058,1.43,1.49,WHITE)
            elif style=='perales':
                pane(f,x,1.21,.06,2.04,1.42,DARK)
            else:
                pane(f,x,y,.066,min(w/n-.32,2.97 if style in ('norte','sector') else 1.65),1.85,WHITE)


def perales(f,name):
    f.rect(0,.044,5.1,38.2,10.68,'ba8269',TILE)
    f.rect(0,.051,3.8,29.,7.64,'d0bfa5',TILE)
    # Taller two-tone masonry tower with its characteristic small square lights.
    f.box(6.6,4.31,-5.24,14.4,4.46,10.64,'c49778',BRICK)
    f.box(6.6,8.71,-5.24,14.6,.24,10.84,'d2bca4',STONE)
    for i in range(7):
        for y in (5.02,6.99):pane(f,i*2.08+.37,y,.14,.53,.58,IVORY,1)
    for x in (-16,-12,-8,-4,4,8,12,16):pane(f,x,1.21,.055,2.4,1.52,DARK)
    door(f)
    f.box(-3.9,3.47,1.81,22.94,.34,4.41,'aaa293',METAL,bottom=True)
    for i in range(11):f.box(-4.,3.75+i*.079,4.02,22.91,.068,.14,'87472f',METAL)
    for x in (-15.,-9.,-3.,3.,7.):f.cyl(x,.08,3.76,.11,3.53,'655348',10,style=METAL)
    # Low brick boundary either side of the accessible entry.
    for i in (-1,1):
        f.solid(i*10.56,6.74,13.13,.37,1.23,'ae765b',BRICK)
        f.box(i*10.56,1.27,6.74,13.31,.1,.49,'e4cfb9',STONE)
        for j in range(4):f.parent.add('bollard',*f.pos(i*(4.4+j*2.71),.05,9.28))
    flags(f,4.6,4.13,1.82)
    shield(f,2.84,4.84,3.951,8.04,name)


def cultural(f,name):
    # The upper wings and low stucco pavilion share a continuous cornice.
    f.rect(0,.046,3.88,27.,8.34,'c3b9a2',TILE)
    f.box(-8.04,.06,.12,8.39,6.47,.38,'34444b',GLASS)
    door(f,-8.14,.36,4.97)
    for x in (-11.77,-9.6,-7.41,-5.17):f.box(x,3.25,.42,.099,3.31,.092,SILVER,METAL)
    f.box(-8.03,3.15,.42,8.13,.15,.13,ASH,METAL)
    f.box(4.44,.02,.38,16.58,6.84,.76,WHITE,PALE)
    f.box(4.44,3.68,.78,16.56,.056,.056,'afa99e',METAL)
    f.label(5.43,5.91,.82,0,10.6,'CENTRO CULTURAL','57564e',True)
    f.label(7.06,4.69,.82,0,7.36,'JULIÁN MARÍAS','57564e',True)
    for x in (4.65,8.36):
        f.box(x,1.05,.81,2.81,1.48,.142,'727169',METAL)
        for i in range(4):f.box(x+(i-1.5)*.615,1.13,.912,.52,1.32,.031,('bd8661','dbd2bf','417482','efa665')[i])
    f.parent.add('bench',*f.pos(1.,.07,1.49),f.angle)
    f.plant(-11.96,4.52,.62,'pine')


def bercial(f,name):
    pane(f,0,.12,.17,5.38,8.64,SILVER,4)
    door(f,0,.41,4.8)
    f.box(0,3.33,.79,6.03,.22,1.63,'c6c2b9',METAL,bottom=True)
    shield(f,5.36,3.36,.18,5.63,name)
    f.rect(0,.042,3.85,21.6,7.25,'c6bca9',TILE)
    for s in (-1,1):
        f.solid(7.76*s,5.92,7.12,.36,1.45,'807c77',STONE)
        f.box(7.76*s,1.45,5.92,7.2,.11,.44,'aca496',STONE)
        for j in range(4):f.plant(s*(6.21+j*1.52),5.18,.92,'bush')
        globe(f,4.53*s,5.74)
        for j in range(30):f.cyl(3.43*s,.07,1.17+.145*j,.027,2.11,'596662',6,style=METAL)
        for y in (.22,1.77,2.01):f.box(3.43*s,y,3.27,.079,.07,4.34,'56635f',METAL)
    flags(f,-7.18,1.42,5.57)


def north(f,name):
    # The entrance is in the recess between the two wings, below a glass return.
    pane(f,0,3.13,.08,8.85,5.24,'a4a79a',5)
    door(f,0,.28,5.48)
    shield(f,0,3.79,.65,6.62,name)
    f.rect(.34,.042,8.,9.67,16.31,'c6c0b0',TILE)
    f.rect(6.42,.033,11.38,8.34,6.23,'afa576',6)
    for x,z in [(4.44,9.2),(8.29,11.4),(-4.,14.1)]:f.plant(x,z,.56,'tree1')
    flags(f,4.35,1.7,12.72)
    for i in range(4):
        x=3.36+i*2.86
        f.box(x,.01,14.1,2.82,.31,.16,ASH,STONE)
        f.box(x-1.4,.01,14.1,.09,1.97,.09,'626b68',METAL)
        for y in (.33,1.15,1.81):f.box(x,y,14.1,2.86,.041,.092,'52655d')
        for k in range(18):f.box(x-1.27+k*.15,.35,14.1,.024,1.56,.03,'4e5e56')


def civic_north(f,name):
    for x in (-3.42,0.,3.42):
        arch(f,x,.18,.231,2.97,4.63,'3c3631',IVORY,.18)
        pane(f,x,5.89,.16,1.82,2.78)
    door(f,0,.32,2.56,3.31)
    for side in (-1,1):
        x=7.21*side
        f.box(x,10.4,-3.22,5.63,3.96,7.21,'ddd5c5',STONE)
        f.box(x,13.38,-3.12,6.37,.277,8.71,IVORY,CEMENT,bottom=True)
        for y in (1.54,5.84,10.72):pane(f,x,y,.414,1.27 if y<10 else 3.13,2.88 if y<10 else 1.94)
    f.box(0,9.73,.54,21.39,.38,2.3,IVORY,STONE,bottom=True)
    f.box(0,5.27,.86,10.61,.77,1.87,'ded4bf',STONE,bottom=True)
    for j in range(8):f.box((j-3.5)*1.31,5.5,1.801,.43,.36,.078,'b8a78d',STONE)
    flags(f,-1.23,5.58,1.7)
    f.sign(0,10.79,1.54,0,9.46,1.33,'e4dbc7','CENTRO CÍVICO   GETAFE NORTE','213758',True)
    f.rect(0,.043,4.44,21.,8.8,'c4b4a1',TILE)


def sector(f,name,w):
    # Two tiers held by thin steel uprights and a deep flat canopy.
    for y in (4.11,8.26):
        f.box(0,y,1.42,w+.27,.22,3.54,IVORY,STONE,bottom=True)
        f.box(0,y,3.213,w+.38,.172,.12,DARK,METAL)
    for i in range(-6,7):
        x=i*3.76
        f.box(x,.02,2.966,.176,8.35,.203,'393738',METAL)
        f.box(x,.04,2.962,.36,.25,.421,ASH,STONE)
        for y in (3.99,8.13):f.box(x,y,1.5,.161,.181,3.12,'383838',METAL)
    for y in (4.55,4.76,4.97,5.18,5.41):f.box(0,y,2.88,w,.041,.045,'686868',METAL)
    door(f,0,.26,5.81)
    shield(f,0,3.77,3.141,6.99,name)


def greco(f,name):
    f.box(0,8.59,-4.47,11.27,.93,6.37,'a55742',BRICK)
    for j in (-1,1):
        for i in range(3):pane(f,(3.49+1.45*i)*j,1.16,.11,1.12,2.24,DARK,1)
        f.solid(5.14*j,4.52,4.64,.36,1.34,'aa5b42',BRICK)
        globe(f,3.22*j,4.45)
        f.plant(6.32*j,3.34,.58,'palm')
    door(f)
    shield(f,0,4.87,.31,6.23,name)
    flags(f,1.52,5.41,.4,2)


def cierva(f,name):
    f.box(0,.06,.24,24.5,8.58,.51,'6b4634',BRICK)
    f.box(0,8.13,.4,25.44,1.61,.91,'b46145',BRICK)
    for i in range(-2,3):
        x=i*4.68
        pane(f,x,.115,.56,3.98,4.01,IVORY,4)
        f.box(x,4.26,.57,4.34,1.71,.15,'d9d4c6',PALE)
        pane(f,x,6.02,.52,3.98,2.06,IVORY,4)
    for i in range(-3,3):f.box(4.68*(i+.5),.03,.82,.86,9.34,1.42,'a86045',BRICK)
    door(f,0,.73,3.82,3.88)
    f.box(0,8.38,1.23,9.16,1.25,.78,'a45b40',BRICK,bottom=True)
    shield(f,0,9.03,1.689,8.94,name)
    flags(f,-1.23,9.71,1.08,2)


def alhondiga(f,name):
    f.box(0,.01,.095,29.,8.77,.25,'76351f',BRICK)
    for j in range(-3,4):
        for y in (1.21,5.59):pane(f,j*3.96,y,.23,2.17,2.3,IVORY)
        f.box(j*3.96,4.59,.48,3.9,.35,1.02,'af5938',BRICK,bottom=True)
    for k in range(-4,4):f.box((k+.5)*3.96,.07,.63,.74,9.,1.24,'b95633',BRICK)
    f.box(0,8.27,.59,31.,.74,1.26,RUST,BRICK,bottom=True)
    door(f,0,.43,3.22,4.18)
    pane(f,0,5.2,.39,3.2,3.05,IVORY)
    f.tri((-3.19,9.07,1.01),(3.19,9.07,1.01),(0,11.16,1.01),'699399',GLASS)
    for side in (-1,1):
        for j in range(5):
            h=2.1-.407*j
            f.box(.61*j*side,9.09,1.13,.084,h,.14,WHITE,METAL)
        f.quad((0,11.32,1.47),(side*3.22,9.12,1.47),(side*3.22,9.12,-4.),(0,11.32,-4.),WHITE,METAL,n=(.52*side,.85,0))
    f.sign(0,4.79,1.23,0,8.55,.91,'8c4128','CENTRO CÍVICO LA ALHÓNDIGA',WHITE,True)


def margaritas(f,name):
    # Magallanes. Slotted metal sunscreen above the low lime-green sills.
    f.rect(0,.043,2.14,30.,4.46,'bdb299',TILE)
    f.box(0,4.09,.36,20.06,.21,.9,SILVER,METAL)
    for i in range(-4,5):
        x=i*2.18
        f.box(x,1.02,.16,2.12,2.48,.21,'8eae46',METAL)
        pane(f,x,1.18,.27,1.87,1.98,'667068')
        pane(f,x,4.37,.11,2.06,3.54,ASH)
    for i in range(84):
        x=(i-41.5)*.24
        f.box(x,4.24,.79,.068,4.17,.239,'c4c0af',METAL)
    for y in [4.23,6.42,8.32]:f.box(0,y,.82,20.58,.087,.17,SILVER,METAL)
    door(f,-12.1,.24,3.83)
    shield(f,-10.78,3.86,.97,7.44,name)
    for x in (-5.06,6.01):f.plant(x,1.52,.83,'cypress')
    f.label(12.14,5.3,.19,0,3.66,'CENTRO DE','3c464a')
    f.label(12.14,4.48,.19,0,2.82,'SALUD','3c464a')
    f.parent.add('bench',*f.pos(12.39,.06,1.01),f.angle)


def entrance(f,style,name,w):
    if style=='perales':perales(f,name)
    elif style=='julian':cultural(f,name)
    elif style=='bercial':bercial(f,name)
    elif style=='norte':north(f,name)
    elif style=='civico':civic_north(f,name)
    elif style=='sector':sector(f,name,w)
    elif style=='margas':margaritas(f,name)
    elif style=='greco':greco(f,name)
    elif style=='cierva':cierva(f,name)
    elif style=='alhondiga':alhondiga(f,name)
    else:
        door(f,0,.26,5.15,3.16)
        reach=1.96 if style!='ciudades' else 2.67
        f.box(0,3.36,.5*reach,6.15,.22,reach,'754a42' if style=='morate' else IVORY,METAL,bottom=True)
        shield(f,0,4.16,.37,8.33,name)
        flags(f,-1.11,4.78,.44,2)
        if style=='morate':
            for j in (-1,1):
                rail(f.parent,f.pos(j*2.35,.04,.84),f.pos(j*2.35,.04,2.28),SILVER,h=.84)
        if style=='angeles':
            f.rect(0,.041,4.42,26.,8.73,'b8826d',TILE)
            f.parent.add('shelter',*f.pos(-10.,.072,6.28),f.angle)
    kind='culture' if style in ('civico','alhondiga','julian') else 'clinic'
    dist={'margas':3.51,'norte':9.,'perales':8.,'julian':4.4,'bercial':5.4,'civico':6.2,'sector':2.4,
          'greco':4.1,'cierva':2.24,'ciudades':5.,'morate':2.4,'angeles':6.81,'alhondiga':2.1}[style]
    stop=f.xy({'julian':-8.14,'margas':-12.1}.get(style,0.),dist)
    f.parent.points.append((kind,*stop,name))
    print('Fitted',style,tuple(round(q,2)for q in stop))


def build(m,k,coords,fill):
    if k not in SITES:return False
    style,name,color,mat,h,floors,target=SITES[k]
    # The known labels must land on the same edges even after a source update.
    found=False
    fill(m,coords,h,'a29989',CEMENT)
    m.collider(coords,h+.12)
    for a,b in zip(coords,coords[1:]+coords[:1]):
        d=math.dist(a,b)
        if d<.01:continue
        u,v=(b[0]-a[0])/d,(b[1]-a[1])/d
        mid=((a[0]+b[0])*.5,(a[1]+b[1])*.5)
        front=target is not None and math.dist(mid,target)<1.02
        f=Frame(m,*mid,math.atan2(-v,u))
        f.quad((-d/2,-.12,0),(d/2,-.12,0),(d/2,h,0),(-d/2,h,0),color,mat,n=(0,0,1))
        f.detail(1)
        frontage(f,style,d,h,floors,front)
        if front:
            entrance(f,style,name,d)
            found=True
    if target is not None and not found:raise ValueError(('Missing frontage',style,coords))
    return True
