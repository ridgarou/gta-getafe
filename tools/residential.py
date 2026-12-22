"""Shared Spanish terraced-house fronts, gates and projecting apartment bays.

The authored modules are fitted to exposed footprint edges. They do not add
colliders or alter the measured block layout.
"""
import math
import random

from shapely import Point, LineString
from mesh import STONE, METAL, BRICK, ROOF, GLASS, LAMP, RIBS
from landmarks import Frame
from surface import tube

IVORY='e0ded1'
IRON='363a36'
ALU='a49c93'
MARBLE='c0b49f'
BRASS='b58644'
DEEP='21262a'
PALE='d8ccb8'
ROLLER=39
FLAG=29
MOULDING=24


def pane(m,x,y,z,w,h,trim,drape,grille=False):
    m.box(x,y,z,w,h,.119,trim,top=False)
    m.box(x,y+.068,z+.064,w-.127,h-.15,.035,'364250',GLASS)
    m.box(x,y+.03,z+.097,.051,h-.072,.042,trim)
    m.box(x,y-.02,z+.048,w+.175,.065,.247,PALE,STONE,bottom=True)
    m.box(x,y+h-.035,z+.041,w+.094,.09,.215,trim,bottom=True)
    if drape:
        m.box(x,y+h-drape,z+.116,w-.078,drape,.057,IVORY,ROLLER)
    if grille:
        for i in range(10):
            m.box(x+(i/9-.5)*w,y,z+.25,.023,.827,.035,IRON,METAL)
        m.box(x,y+.809,z+.25,w+.104,.051,.056,IRON,METAL)
        m.box(x,y+.084,z+.25,w+.104,.047,.046,IRON,METAL)


def townhouse(m,style):
    # Nominal 7.6 m wide and 6.0 m tall. Bottom left is a roller door.
    recent=style>=3
    render=['a55743','b6764d','daa362','e4ddce','d6c6ad'][style]
    wall=MOULDING if style>1 else BRICK
    trim='5a4d42' if style in (0,2,4) else 'e8e4d7'
    gate=['4e4235','7d5942','463f36','4e514f','58493b'][style]
    m.box(0,.01,.047,7.596,5.927,.133,render,wall,top=False)
    m.box(0,.04,.113,7.598,.452,.13,'a4937d',STONE,top=False)
    m.box(0,5.888,.269,7.641,.137,.713,IVORY if recent else '87503a',STONE,bottom=True)
    m.box(0,6.016,.36,7.655,.134,.67,IVORY if recent else '9c4632',STONE if recent else ROOF)
    # Downpipe, cornice and a rain gutter with return.
    tube(m,[(-3.59,.05,.255),(-3.59,5.442,.255),(-3.59,5.78,.537),
            (-3.59,5.912,.537)],.06,'5c5955',METAL,7)
    m.box(0,5.852,.601,7.624,.112,.156,ALU,METAL,bottom=True)
    m.box(-1.743,.058,.187,3.349,2.526,.185,'655747',STONE)
    m.box(-1.743,.078,.297,3.146,2.367,.083,gate,ROLLER)
    for i in range(4):m.box(-1.743,.12+.59*i,.347,3.127,.039,.037,IRON,METAL)
    for i in range(3):m.box(-1.743+(i-1)*.86,1.896,.353,.651,.152,.036,'31424c',GLASS)
    m.box(-1.743,1.01,.359,.271,.039,.082,ALU,METAL)
    m.box(1.09,.076,.24,1.538,2.552,.246,PALE,STONE)
    m.box(1.09,.15,.384,1.233,2.368,.076,gate,RIBS)
    m.box(1.09,2.117,.431,1.1,.263,.053,'3c4950',GLASS)
    m.box(.707,.931,.448,.041,.356,.072,BRASS,METAL)
    m.box(1.09,.071,.568,1.66,.102,.858,'9e907e',STONE)
    m.box(1.99,1.288,.191,.162,.291,.119,IRON,METAL)
    m.box(1.095,2.64,.507,1.989,.126,1.027,IVORY,STONE,bottom=True)
    m.box(1.095,2.564,.473,.284,.078,.18,'ffeec5',LAMP,bottom=True)
    pane(m,2.884,.948,.213,1.294,1.389,trim,.29,True)
    if recent:
        m.box(0.,2.941,.271,7.602,.246,.576,'a69c8f',STONE,bottom=True)
        for x in (-1.88,1.88):
            m.box(x,3.173,.199,2.574,2.741,.256,'625852',STONE)
            pane(m,x,3.453,.391,2.21,1.986,IVORY,.506,True)
    else:
        pane(m,-1.874,3.635,.211,2.102,1.595,trim,.24+style*.364)
        pane(m,1.433,3.132,.214,2.24,2.141,trim,.31)
        m.box(1.433,3.027,.503,2.647,.122,1.014,'bdac98',STONE,bottom=True)
        for j in range(14):m.box(.166+j*.194,3.144,.972,.031,.913,.034,IRON,METAL)
        m.box(1.433,4.039,.972,2.684,.057,.055,IRON,METAL)
        for x in (.184,2.682):m.box(x,4.042,.554,.061,.047,.921,IRON,METAL)
        for x in (-3.731,3.731):
            m.box(x,2.919,.183,.118,2.937,.137,PALE,STONE)
        m.box(-2.154,5.91,-.862,.527,1.042,.54,render,BRICK)
        m.box(-2.154,6.935,-.862,.638,.101,.651,IRON,METAL)
        m.box(-2.154,7.035,-.862,.459,.228,.484,'b07952',BRICK)
        m.box(-2.154,7.26,-.862,.66,.093,.642,'874735',ROOF)


def front_wall(m,recent):
    iron='433d3a' if recent else IRON
    c='d4c8b9' if recent else 'aa6449'
    style=MOULDING if recent else BRICK
    for x in [-3.65,.18,1.86,3.654]:
        m.box(x,.01,0,.298,1.713,.371,c,style)
        m.box(x,1.707,0,.38,.081,.423,PALE,STONE)
    for x,width in [(-1.743,3.486),(1.022,1.386),(2.767,1.463)]:
        if recent:
            m.box(x,.108,0,width,1.536,.113,iron,RIBS)
            for i in range(3):m.box(x,.113+i*.738,.091,width,.047,.049,'353437',METAL)
        else:
            m.box(x,.107,0,width,.433,.117,iron,METAL)
            m.box(x,1.432,0,width,.064,.073,iron,METAL)
            count=round(width/.145)
            for i in range(count):
                m.box(x+(i-(count-1)*.5)*width/count,.54,0,.027,1.003,.036,iron,METAL)
    m.box(1.804,1.198,.205,.425,.303,.124,'604232',METAL)
    m.box(1.804,1.392,.27,.325,.052,.02,DEEP)


def projecting_bay(m,variant):
    frame=IVORY if variant==0 else '766554'
    m.box(0,.04,.377,3.196,.173,.979,PALE,STONE,bottom=True)
    m.box(0,2.864,.377,3.196,.119,.982,frame,bottom=True)
    for side in (-1,1):
        m.box(side*1.497,.197,.409,.084,2.682,.823,'435366',GLASS)
        m.box(side*1.504,.185,.807,.145,2.695,.123,frame)
        m.box(side*.76,.207,.739,1.434,2.66,.113,'405466',GLASS)
    m.box(0,.155,.827,.072,2.713,.087,frame)
    for y in (.212,1.076,2.161,2.802):m.box(0,y,.837,3.086,.075,.078,frame)
    if variant==0:
        m.box(0,.264,.836,3.036,.706,.041,'c2b9ae',RIBS)
    else:
        m.box(.764,1.688,.917,1.366,1.135,.038,'ddcfb3',ROLLER)


def register(catalog):
    for i in range(3):catalog.register('living'+str(i),pane,0,.754,.271,1.976,1.768,IVORY,.278+.256*i,True)
    for i in range(5):catalog.register('villa'+str(i),townhouse,i)
    for i in range(2):
        catalog.register('verja'+str(i),front_wall,i)
        catalog.register('mirador'+str(i),projecting_bay,i)


def placement(m,obstacles,key,point,yaw,width,h,n,district,house,period):
    """Match the wall against its own nearest street, rejecting shared edges."""
    if width<4.76 or n<2 or n>12:return False
    terraces=district in ('sector','perales') and n==2 and (house or width>=10.)
    flats=district in ('bercial','norte','buena','molinos','casar','juan','margas','alhondiga','isidro') and n>=3 and width>=9.
    if not terraces and not flats:return False
    x,z=point
    nx,nz=math.sin(yaw),math.cos(yaw)
    near,k=m.g.nearest((x+nx*3.1,z+nz*3.1))
    e=m.g.edges[k]
    vx,vz=near[0]-x,near[1]-z
    depth=vx*nx+vz*nz
    if not 2.98<depth<(28. if terraces else 24.) or abs(vx*nz-vz*nx)>.44*width+2.56:return False
    out=(x+nx*.531,z+nz*.531)
    if len(obstacles.query(LineString([out,near]),predicate='intersects')):return False
    f=Frame(m,x,z,yaw)
    rng=random.Random(key+round(x+z))
    if terraces:
        count=max(1,round(width/7.87))
        ww=width/count
        if not 4.76<ww<11.63 or not 5<h<7.6:return False
        for j in range(count):
            center=ww*(j+.5)-width*.5
            new=district=='perales' and (period>=4 or x>6492 or z<-2262)
            style=rng.randrange(3,5) if new else rng.randrange(3)
            m.add('villa'+str(style),*f.pos(center,.035,0),yaw,((ww-.025)/7.60,(h-.043)/6.,1.))
            m.terraces+=1
            gap=min(4.54,depth-e[2]-1.267)
            if gap<2.136:continue
            u,v=f.xy(center,gap)
            contact,i=m.g.nearest((u,v))
            if math.dist((u,v),contact)<m.g.edges[i][2]+.693:continue
            if len(obstacles.query(Point(u,v),predicate='dwithin',distance=.497)):continue
            f.focus(center,gap,1)
            f.rect(center,.065,gap*.51,ww,gap,'ab9880',FLAG)
            m.add('verja'+str(int(new)),*f.pos(center,.067,gap),yaw,(ww/7.6,1.,1.))
            m.add('bush',*f.pos(center+ww*.347,.066,gap-.685),yaw,(.74,.918,.499))
            if gap>3.32 and j%2==0:
                m.add('tree_pruned',*f.pos(center+ww*.29,.067,gap-1.11),rng.random()*6.,.734)
        return True
    # Vertical glazed galleries alternate with open balconies and pale lintels.
    bays=max(1,round(width/3.2))
    ww=width/bays
    height=h/n
    variant=int(district in ('molinos','buena','norte'))
    for i in range(bays):
        if i%4 in (0,3) and i not in (0,bays-1):continue
        origin=ww*(i+.5)-width*.5
        for j in range(1,n):
            u,v=f.xy(origin,.064)
            if i%4 in (0,1):
                m.add('mirador'+str(variant),u,j*height,v,yaw,(ww*.296,height*.327,1.08))
            else:
                m.add('baluster0' if variant else 'baluster1',u,j*height+.117,v,yaw,(ww*.836,1.,1.064))
                if rng.random()<.233:m.add('geraniums',u,j*height+.21,v,yaw,.895)
    f.focus(0,0,1)
    f.box(0,.07,.092,width,.51,.22,'9c9688',STONE)
    f.box(0,.08,.173,width,2.751,.119,'ae8664' if variant else 'b59473',BRICK)
    f.box(0,2.861,.238,width,.281,.712,'c4bcb0',STONE,bottom=True)
    for i in range(bays):
        origin=ww*(i+.5)-width*.5
        if i==bays//2:
            m.add('window6',*f.pos(origin,.094,.223),yaw,(ww*.754,2.657,1.))
            f.box(origin,2.826,.586,ww*.96,.149,1.216,IRON,METAL,bottom=True)
        else:m.add("living"+str(rng.randrange(3)),*f.pos(origin,.0,0),yaw,(ww*.29,1.,1.))
    if width>13 and e[3] not in ('Vía urbana','Vía de servicio','Zona peatonal'):
        f.sign(-width*.435,3.453,.233,0,1.53,.39,'20415e',e[3].upper())
    m.galleries+=1
    return True
