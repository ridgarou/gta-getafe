"""Street-facing homes and shop windows. Modules are instanced in world space.

Wall colours are selected by construction period and neighbourhood. Trade names
are fictional. The shop sign, canopy, arcade and window each have their own depth.
"""
import math
import random

from landmarks import Frame
from mesh import GLASS, METAL, STONE, LAMP, NEON, RIBS, BRICK, FACADE, MODERN, tint

RENDER, PLASTER, GRANITE = 23, 24, 26
WINDOW = 30
IRON = '323238'
BRASS = 'ae8954'
IVORY = 'eae2d4'

# Display picture, facing material, sign background, lettering.
STORES = [
    ('HORNO DE LEÑA',0,'b98752','79372b','ffedcd'),
    ('LUNA  MODA',1,'35363a','eee8d7','292833'),
    ('CAFÉ DEL SUR',2,'593b2e','285042','ffedc5'),
    ('FARMACIA',3,'d3d5ca','eeeae0','197749'),
    ('FRUTAS LOLA',4,'4f6541','344935','fff4d6'),
    ('LIBRERÍA  EL BÚHO',5,'614034','283b50','ffdda6'),
    ('FLORES  ANA',7,'bdb4a6','692f46','fff2e4'),
    ('LA TAHONA',0,'bca997','e0b773','4b2417'),
    ('V E R A',1,'7f7973','242328','fff2e3'),
    ('BAR  EL TRECE',2,'453332','7e2522','ffeca8'),
    ('EL HUERTO',4,'a68058','ab4132','fff5cc'),
    ('PAPELERÍA',5,'d1d1c7','293859','fff7e6'),
    ('JAZMÍN',7,'7b7869','e9d8bd','2e5346'),
    ('MESÓN CASTILLA',2,'8b553f','554235','ffefd5'),
    ('TELAS  BEA',1,'c3ac93','88382f','ffe2b7'),
    ('PAN Y CAFÉ',0,'393632','56473b','fff2d6'),
]
# Some shop types follow the extract of the pedestrian axis.
TENANTS = {405341895:2,405341896:9,405327531:13,408738720:3,408738721:2,
           405327517:5,405341893:14,405327516:7,405327518:1,405341892:8,
           405327520:12,405327521:0,405327530:4,405327532:11,405327529:15}
MASONRY = {
    'juan': ('c09a67','d4b989','a76c56','c78964','c7a576'),
    'alhondiga': ('d18a63','ce9065','cb895f','d6a573','bc734f'),
    'margas': ('ae6e55','ca8067','c59881','c07251','d1916c'),
    'norte': ('b56245','be694d','d27d59','b9644c','ce875c'),
    'molinos': ('c17a51','d4855a','ceb288','ddbc8b','c98660'),
    'bercial': ('b3674d','c17c60','d29574','c58163','d79976'),
    'sector': ('ac5a42','b56345','b97352','c07152','d49578'),
    'isidro': ('b87757','d4a384','d29270','c67c5e','c48561'),
    'centro': ('a96150','bb735b','c58264','ae7559','ce9673'),
    'perales': ('bc7151','bd825c','bc6246','db9575'),
}
LIME = ['ebdcbe','efdfc3','d8b48c','f4ecd8','e9bc6d','dab18c','ebd4bc','f2ebdd']
LIGHT = ['e1dcd4','e7e1d8','ded7c9','d7c8b1','efe9df']


def palette(key, area, period, count, house, modern, color, mat):
    rng = random.Random(key)
    if area=='sector' and house and key%3==0:
        return rng.choice(['e2be86','f2dbab','d9b685']),RENDER
    if house and (area=='buena' or area=='perales' and period==4):
        return rng.choice(LIGHT),MODERN
    if period==1 and area in ('centro','isidro','alhondiga','perales') and count<=4:
        return rng.choice(LIME),RENDER
    if area in MASONRY and not (modern and key%4==0):
        return rng.choice(MASONRY[area]),FACADE
    if period>=3 and (modern or area=='centro' and key%2):
        return rng.choice(LIGHT),MODERN
    return color,mat


def window(m, layer):
    """A unit display with recessed interior, kick rail and frame."""
    m.box(0,0,.026,1.,1.,.052,'242529')
    # The scene is sampled behind the front plane of the glass.
    m.quad((-.49,.04,.055),(.49,.04,.055),(.49,.98,.055),(-.49,.98,.055),
           'ffffff',WINDOW+layer,(0,1,1,1,1,0,0,0),(0,0,1))
    for s in (-1,1):
        m.box(s*.491,0,.086,.018,1.,.103,'413e3a',METAL)
    m.box(0,.01,.101,1.,.031,.126,'817764',METAL,bottom=True)
    m.box(0,.96,.094,1.,.05,.112,'61564b',METAL)
    if layer==6:
        m.box(0,.008,.113,.021,.975,.094,'594d3d',METAL)
        for side in (-1,1):
            m.box(side*.048,.34,.19,.016,.211,.041,BRASS,METAL)
    else:
        m.box(0,.825,.088,1.,.016,.046,'4a423b',METAL)


def hardware(m, family):
    """Reusable iron balcony or enclosed bay window, available on all tiers."""
    warm = family==0
    metal = '524038' if warm else '465254'
    stone = 'c0ab91' if warm else 'dbd8c8'
    m.box(0,-.074,.34,1.,.14,.795,stone,STONE,bottom=True)
    m.box(0,-.023,.724,1.016,.043,.073,IVORY,STONE)
    for x in (-.475,.475):
        m.box(x,.01,.305,.012,.936,.637,metal,METAL)
    if family==2:
        for i in (-1,1):
            m.box(i*.236,.05,.614,.47,2.38,.092,'355067',GLASS)
            m.box(i*.474,.014,.61,.038,2.47,.158,IVORY)
        for y in (.075,.825,2.39):
            m.box(0,y,.634,.993,.076,.148,IVORY)
        m.box(0,.055,.662,.023,2.37,.108,IVORY)
        for x in (-.479,.479):
            m.box(x,.09,.31,.033,2.32,.56,'44515a',GLASS)
        m.box(0,2.4,.337,1.,.13,.77,stone,bottom=True)
    else:
        m.box(0,.98,.618,.974,.052,.059,metal,METAL)
        m.box(0,.133,.62,.977,.033,.041,metal,METAL)
        for x in (-.472,.472):
            m.box(x,.968,.31,.022,.053,.635,metal,METAL)
        for j in range(15):
            x=(j-7)*.066
            m.box(x,.02,.621,.009 if j%7 else .018,.96,.025,metal,METAL)
            if warm and j%2==1:
                m.box(x,.481,.624,.026,.067,.042,BRASS,METAL)
        if warm:
            for x in (-.44,.44):
                m.box(x,-.38,.17,.041,.32,.115,metal,METAL)
                m.box(x,-.23,.23,.041,.095,.349,metal,METAL)


def pots(m):
    m.box(0,0,0,.821,.203,.203,'ad5c3c',bottom=True)
    m.box(0,.16,0,.849,.076,.232,'c17355')
    rng=random.Random(44)
    for i in range(18):
        x=rng.uniform(-.38,.38)
        z=rng.uniform(-.085,.085)
        y=rng.uniform(.25,.419)
        m.cyl(x,.202,z,.074,y-.19,rng.choice(('4f6128','586b3a','335226')),6,.095)
        m.cyl(x,y,z,.048,.067,'b22342' if i%2 else 'ef7784',6,.062)


def register(catalog):
    for i in range(8):
        catalog.register('window'+str(i),window,i)
    for i in range(3):
        catalog.register('baluster'+str(i),hardware,i)
    catalog.register('geraniums',pots)


def panel(f, x, y, z, w, h, color, mat=0):
    """Single visible face of an applied panel, local +Z looks at the road."""
    a,b=x-w*.5,x+w*.5
    f.quad((a,y,z),(b,y,z),(b,y+h,z),(a,y+h,z),color,mat,n=(0,0,1))


def market(m, key, mid, yaw, width, count, h, n, road, period, color):
    """Fit a full elevation to an exposed edge of a shopping street."""
    rng = random.Random(key*169 + round(mid[0]*12 + mid[1]*.38))
    f = Frame(m,*mid,yaw)
    f.detail(1)
    w=width-.144
    storey=h/n
    cap=storey-.145
    classic=period==1
    trade=TENANTS.get(key,rng.randrange(len(STORES)))
    title,image,wood,fascia,ink=STORES[trade]
    shop=road in ('Calle Madrid','Plaza de la Constitución','Plaza del General Palacio') or rng.random()<.54
    frame=IRON if classic else rng.choice([IVORY,'8b877d','544039'])
    surround=rng.choice(['b9a182','d4c7b1','978c78','cbc4b4'])
    panel(f,0,.03,.044,w,cap,surround,GRANITE)
    f.box(0,.01,.067,w,.269,.163,'615b55',STONE)
    f.box(0,cap,.089,w,.161,.312,surround,STONE,bottom=True)

    def put(name,u,y,d,s=1.):
        x,z=f.xy(u,d)
        m.add(name,x,y,z,yaw,s)

    # The portal and the display occupy separate bays.
    entrance=1.864 if w>7.512 or not shop else 0.
    if entrance:
        cx=-w*.5+entrance*.5+.132
        put('window6',cx,.09,.062,(entrance-.21,cap-.32,1.))
        f.box(cx+entrance*.5,.05,.077,.202,cap-.059,.271,surround,STONE)
        f.box(cx-entrance*.49,1.173,.171,.172,.34,.086,'63605b',METAL)
        panel(f,cx-entrance*.49,1.34,.216,.121,.11,'d1be8f',METAL)
        f.box(cx,cap-.36,.133,.331,.24,.14,'264463')
        f.label(cx,cap-.234,.212,0,.214,str(key%73+1))
    else:
        f.box(-w*.5+.075,.054,.123,.165,cap-.05,.231,wood)
    if shop:
        left=-w*.5+entrance+.206
        right=w*.5-.105
        shop_w=right-left
        center=(left+right)*.5
        head=.574 if classic else .713
        if w>8. and rng.random()<.26:head=.848
        glass_h=cap-head-.09
        bays=max(1,round(shop_w/3.88))
        for j in range(bays):
            u=left+shop_w*(j+.5)/bays
            ww=shop_w/bays
            put('window'+str(image),u,.081,.078,(ww,glass_h,.79))
            f.box(u-ww*.5,.06,.153,.104,glass_h+.073,.184,wood)
        f.box(right,.06,.148,.118,glass_h+.098,.202,wood)
        # Recessed door and handles at one end of the larger shops.
        if shop_w>4.18:
            u=left+min(1.38,shop_w*.311)
            f.box(u,.085,.195,.057,glass_h,.064,wood)
            f.box(u-.114,.813,.236,.038,.552,.081,BRASS,METAL)
        f.box(center,cap-head,.163,shop_w+.17,head,.339,fascia,bottom=True)
        for y in [cap-head+.031,cap-.052]:
            panel(f,center,y,.338,shop_w+.154,.028,tint(ink,.76),METAL)
        f.label(center,cap-head*.49,.357,0,min(shop_w*.821,head*.413*len(title)),title,ink)
        if shop_w>3.1 and rng.random()<.47:
            # Thin metal projecting signs, facing both walking directions.
            a=Frame(m,*f.xy(right-.37,.69),yaw+math.pi*.5)
            a.detail(1)
            if image==3:
                for width0,height0 in [(.74,.254),(.254,.74)]:
                    a.box(0,cap-.503-height0*.5,0,width0,height0,.177,'25df75',NEON,bottom=True)
            else:
                a.box(0,cap-.776,0,.832,.637,.142,fascia,bottom=True)
                name=title.split()[0][:8]
                for sign in (-1,1):
                    a.label(0,cap-.462,sign*.08,0 if sign==1 else math.pi,.62,name,ink)
            a.box(.306,cap-.14,0,.786,.054,.059,IRON,METAL)
            f.detail(1)
            # Frame objects share a parent buffer. Restore after a nested frame.
            f.focus(0,0,1)
        if image in (2,4,7) or rng.random()<.18:
            for j in range(bays):
                u=left+shop_w*(j+.5)/bays
                put('awning'+str(1 if image in (2,4,7) else trade%4),u,cap-head+.085,.301,
                    (shop_w/bays/2.864,.679,.72))
    else:
        rest=w-entrance-.34
        panel(f,entrance*.5+.069,.122,.121,rest,cap-.356,'605c54',39)
        f.box(entrance*.5+.069,cap-.291,.133,rest+.11,.185,.341,'605f57',bottom=True)
    # Continuous horizontal gallery on twentieth-century blocks, separate
    # wrought iron balconies on the lower town houses and enclosed miradores.
    continuous=not classic and (key%3==0 or key in (405341893,405341892))
    bay=not classic and (key%4==1 or key in (405327516,405327518))
    for j in range(1,n):
        y=j*storey
        if continuous:
            f.box(0,y+.021,.452,w+.06,.189,1.01,IVORY,STONE,bottom=True)
            f.box(0,y+.214,.912,w,.57,.091,'938576' if period==2 else 'bcb9ac',RIBS)
            f.box(0,y+1.116,.912,w,.062,.068,frame,METAL)
            for i in range(count+1):
                f.box((i/count-.5)*(w-.067),y+.751,.914,.046,.362,.044,frame,METAL)
        else:
            f.box(0,y+.036,.055,w,.083,.192,surround,STONE,bottom=True)
        for i in range(count):
            u=((i+.5)/count-.5)*width
            spacing=width/count
            if continuous:
                if rng.random()<.401:
                    put('awning'+str(key%4),u,y+storey-.45,.083,(spacing*.332,.985,.79))
                continue
            if classic or i%2==0 or count<3:
                mod=2 if bay and i%3==0 else 0 if classic else 1
                ww=min(spacing*.846,1.82 if classic else 2.64)
                put('baluster'+str(mod),u,y+.26,.069,(ww,.939 if mod!=2 else storey*.351,.89))
                if mod!=2 and rng.random()<.288:
                    put('geraniums',u-.213,y+1.079,.669,.821)
            if spacing>2.42 and i==count-1 and rng.random()<.269:
                put('ac',u+spacing*.354,y+.918,.216,.533)
            if classic:
                f.box(u,y+storey-.355,.101,spacing*.521,.142,.286,IVORY,STONE,bottom=True)
    for offset in [-1,1]:
        f.box(offset*(w*.5-.047),.129,.085,.087,h-.394,.122,'605449',METAL)
    f.box(0,h-.196,.105,w+.161,.221,.47,IVORY,STONE,bottom=True)
    f.box(0,h-.005,.109,w+.226,.083,.633,'714a3a' if classic else '736961',bottom=True)
    if w>6.04 and key%3==0:
        name=road.upper()
        sign_w=min(2.42,len(name)*.127)
        f.sign(-w*.5+sign_w*.54+.12,storey+.472,.192,0,sign_w,.379,'203857',name,'f1f0dc')
    m.front_count+=1
