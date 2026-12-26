"""Articulated character meshes. Parts pivot around anatomical joints."""
from fleet import Fleet, ROOT, INK
from mesh import *

# jacket, shirt, trousers, trainers, hair, skin
OUTFITS=[
    ('f1a024','fbf1db','273a50','d34128','382829','c07c5f'),
    ('19877e','fff9e7','283653','76ebd1','382829','c07c5f'),
    ('b43445','141926','283038','fff7de','382829','c07c5f'),
    ('222936','b5f25a','4f5353','cff970','382829','c07c5f'),
    ('eb7350','f8efe2','384561','df7865','45352f','d6956a'),
    ('348bbe','f8eee3','334253','eedfc6','261e25','87513e'),
    ('f5e1c2','222936','879599','eef0dd','9b5b3e','dda17c'),
    ('194555','dbbd77','253552','d52946','242531','7e443a'),
    ('4b9792','485777','d7bba2','372835','31202a','de9d78'),
    ('ba5a77','ffe6ed','383d4a','f7e266','352026','b46f4e'),
    ('445264','dadce1','737678','222c37','b4b1a1','d3a381'),
    ('f4c631','f5f2d5','653f38','924038','221d20','714135'),
    ('6460ba','faede6','244368','faeef5','ca803d','cd8f74'),
    ('aec4d5','e4d8b8','63605b','ededdf','2b2729','ce876f'),
    ('366a44','efe8df','c09874','413a2e','67473a','e7a681'),
    ('1e3c66','d0d6df','212d44','0d111d','52362c','ba7f58'),
]


from surface import *

SKIN, HAIR, CLOTH, DENIM, EYES, GLASS, GOLD, SOLE, KNIT, SEAM=range(51,61)
CREAM='f1eee0'
YELLOW='e8b34f'
ZIP='312e38'
RED='c63424'


class People(Fleet):
    def profile(self,c,rows,n=16,material=CLOTH,wrinkle=0.,power=.96,deform=None):
        layers=(len(rows)-1)*(1 if self.simple else 4 if self.hero else 2)
        n=max(7,n//3) if self.simple else round(n*1.28) if self.hero else n
        def contour(t,v):
            y,rx,rz,z=spline(rows,v*(len(rows)-1))
            if self.level in (3,4):
                rx*=.799 if self.f else .883
                rz*=.821 if self.f else .92
            a=t*TAU
            r=1.+wrinkle*(.53*math.sin(5.2*a+y*66.)+.24*math.cos(10*a-y*39.)+.33*math.sin(7*a+.82*y))
            x=signed(math.sin(a),power)*rx*r
            p=z+signed(math.cos(a),power)*rz*r
            return deform(x,y,p,a,v) if deform else (x,y,p)
        points=[[contour(i/n,j/layers) for i in range(n)] for j in range(layers+1)]
        grid(self,points,c,material,closed=True)
        for i in range(1,n-1):
            self.tri(points[0][0],points[0][i+1],points[0][i],c,material,n=(0,-1,0))
            self.tri(points[-1][0],points[-1][i],points[-1][i+1],c,material,n=(0,1,0))

    def ell(self,x,y,z,rx,ry,rz,c,mat=SKIN,style=.95,tilt=0.,div=14):
        if self.simple and max(rx,ry,rz)<.047:return
        steps=7 if self.simple else round(div*1.23) if self.hero else max(9,div*4//5)
        oval(self,(x,y,z),(rx,ry,rz),c,mat,steps,max(5,steps//2+1),style,tilt)

    def thread(self,path,r,c,mat=SEAM,n=5):
        if self.simple and (r if isinstance(r,float) else max(r))<.012:return
        tube(self,path,r,c,mat,4 if self.simple else n+1 if self.hero else n)

    def head_model(self):
        hero,f=self.hero,self.f
        skin,hair=self.skin,self.hair
        s_tint=tint(skin,.91)
        def face(x,y,z,a,v):
            # Eye sockets above the cheek plane, rounded jaw and temples.
            if z<-.02:
                rx=abs(x)
                z+=.009*math.exp(-((y-.163)/.015)**2-((rx-.043)/.029)**2)
                z-=.007*math.exp(-((y-.128)/.018)**2-((rx-.057)/.024)**2)
                z-=.006*math.exp(-((y-.094)/.017)**2-(rx/.036)**2)
            return x,y,z
        self.profile(skin,[(.044,.023,.032,-.052),(.05,.037,.048,-.043),(.074,.067,.067,-.024),
                            (.105,.08,.08,-.009),(.134,.088,.091,0.),(.163,.088,.095,.0015),
                            (.184,.09,.097,-.001),(.219,.093,.1,.004),(.259,.08,.083,.012),
                            (.278,.051,.056,.011),(.286,.017,.024,.021)],28,SKIN,0,.926,face)
        if self.simple:
            self.haircut()
            return
        self.profile(skin,[(.114,.012,.007,-.092),(.12,.016,.012,-.099),(.128,.013,.013,-.106),
                          (.151,.009,.009,-.098),(.176,.007,.008,-.092)],10,SKIN)
        for s in (-1,1):
            self.ell(.014*s,.12,-.102,.008,.006,.008,s_tint,SKIN,div=9)
            self.ell(.011*s,.116,-.11,.005,.002,.003,tint(skin,.48),SKIN,div=8)
            self.ell(.087*s,.134,.003,.014,.026,.016,skin,SKIN,tilt=-.25*s)
            self.ell(.094*s,.135,-.006,.007,.017,.008,s_tint,SKIN,div=8)
            if hero or f:
                self.ell(.091*s,.111,-.002,.007,.007,.006,YELLOW,GOLD,div=8)
                if hero:
                    path=[(s*(.093+math.sin(t)*.011),.095+math.cos(t)*.017,-.004) for t in rangef(16,0,TAU)]
                    self.thread(path,.0018,'d49432',GOLD)
            # Eyelid and brow curves follow the individual head profile.
            self.ell(.038*s,.157,-.0845,.022,.008,.006,'f0dfc7',EYES,tilt=.049*s,div=12)
            self.ell(.037*s,.157,-.0902,.0079,.008,.0029,'443631',EYES,div=10)
            self.ell(.037*s,.158,-.0933,.0049,.0051,.0011,'231d21',EYES,div=8)
            self.ell(.035*s,.16,-.0943,.00179,.0018,.0012,CREAM,EYES,div=7)
            self.thread([(.014*s,.154,-.091),(.026*s,.163,-.092),(.04*s,.166,-.092),
                         (.055*s,.163,-.085),(.063*s,.159,-.075)],.0026,tint(hair,.66),HAIR)
            self.thread([(.014*s,.18,-.099),(.029*s,.182,-.097),(.043*s,.185,-.092),
                         (.053*s,.184,-.088),(.069*s,.18,-.073)],
                         [.003,.0043,.004,.0033,.0012],hair,HAIR,5)
        lips='923f39' if f else tint(skin,.74)
        self.ell(0,.093,-.098,.023,.0052,.0048,lips,SKIN,div=12)
        self.ell(0,.088,-.097,.0189,.0042,.0042,tint(lips,1.26),SKIN,div=12)
        self.thread([(-.023,.095,-.098),(-.013,.092,-.102),(0,.091,-.103),(.014,.092,-.102),(.023,.096,-.098)],.00129,'582826',SKIN)
        if hero:
            for s in (-1,1):
                def lens(u,v):
                    x=s*(.045+signed(math.cos(TAU*u),.65)*v*.043)
                    y=.16+signed(math.sin(TAU*u),.73)*v*.03+(x*s-.044)*.081
                    return (x,y,-.119+x*x*2.83+.01*v**2)
                surface(self,lens,30,[.01,.31,.67,1.],'394248',GLASS,(0,0,-1),True)
                self.thread([lens(t,1.) for t in rangef(28)],.0037,INK,HAIR,7)
                self.thread([lens(0,1.),(.098*s,.171,-.051),(.097*s,.157,.018)],.0039,YELLOW,GOLD)
                self.ell(s*.084,.169,-.094,.0058,.0026,.004,YELLOW,GOLD,div=7)
            self.thread([(-.015,.169,-.113),(0,.17,-.109),(.015,.169,-.113)],.0028,YELLOW,GOLD)
        self.haircut()

    def haircut(self):
        f,hair,i=self.f,self.hair,self.i
        if not self.f and not self.cop and i%3==1:
            self.ell(0,.064,-.037,.069,.037,.058,hair,HAIR,.97,0.,16)
            for s in [-1,1]:
                path=[(.079*s,.136,-.01),(.073*s,.099,-.023),(.06*s,.075,-.048),(.043*s,.063,-.077)]
                self.thread(path,[.007,.014,.021,.022],hair,HAIR)
        # Hair cap follows a receding hairline. Vertex normals are continuous.
        def cap(t,v):
            a=TAU*t
            limit=1.87+.82*math.cos(a)+.045*math.sin(a*7+i)
            angle=lerp(.013,limit,v)
            r=math.sin(angle)
            return (.105*r*math.sin(a),.18+.128*math.cos(angle),.011+.121*r*math.cos(a))
        surface(self,cap,10 if self.simple else 41 if self.hero else 24,
                5 if self.simple else 17 if self.hero else 11,hair,HAIR,
                 lambda p:sub(p,(0,.18,.011)),True)
        if self.hero:
            self.ell(.001,.268,.096,.076,.056,.063,'c74726',CLOTH)
            self.ell(0,.304,.101,.087,.078,.084,hair,HAIR,div=20)
            for j in range(15):
                a=j*TAU/15
                x=.061*math.cos(a)
                z=.062*math.sin(a)
                self.thread([(.66*x,.246,.096+.77*z),(x,.278,.1+z),(x,.317,.103+z),
                             (.78*x,.346,.105+.8*z),(.33*x,.371,.097+.36*z)],
                             [.015,.027,.029,.026,.014],tint(hair,1.07+.165*math.sin(j)),HAIR,9)
            for j in range(28):
                f=j/28
                path=[cap(f,v) for v in rangef(10,.12,.981)]
                self.thread(path,.0017,tint(hair,1.13+.137*math.sin(j*.52)),HAIR,4)
            self.thread([(-.08,.199,-.06),(-.059,.234,-.082),(-.023,.25,-.086),
                         (.028,.267,-.075),(.045,.274,-.055)],
                         [.014,.023,.027,.021,.014],tint(hair,1.13),HAIR,8)
            self.thread([(-.076,.221,-.067),(-.085,.193,-.061),(-.089,.152,-.047),
                         (-.081,.127,-.043),(-.078,.12,-.049)],
                         [.011,.0081,.0061,.003,.0013],tint(hair,1.21),HAIR)
        elif self.cop or i%4==0:
            self.ell(0,.259,.004,.11,.056,.126,self.a,CLOTH,.73)
            self.ell(0,.225,-.09,.106,.011,.078,self.a,CLOTH,.67)
            if self.cop:self.ell(0,.263,-.119,.022,.019,.004,YELLOW,GOLD)
        elif i==9:
            self.ell(0,.187,.109,.064,.071,.06,hair,HAIR)
            self.ell(0,.174,.144,.053,.041,.039,'69cccb',CLOTH)
            self.thread([(0,.185,.126),(.011,.171,.172),(.019,.104,.196),(.03,.046,.183),
                         (.011,-.023,.162),(.025,-.054,.155)],
                        [.044,.048,.057,.046,.046,.022],tint(hair,1.08),HAIR,13)
        elif f:
            self.ell(0,.117,.086,.117,.158,.074,hair,HAIR)
            for side in (-1,1):
                self.thread([(.06*side,.244,.045),(.089*side,.188,.021),(.096*side,.108,.031),
                             (.104*side,.044,.023),(.118*side,.003,.034)],
                             [.033,.031,.042,.037,.021],tint(hair,1.084),HAIR,8)
        elif i in (5,11):
            for j in range(11 if not self.simple else 5):
                a=j*2.39996
                self.ell(.069*math.sin(a),.249+.015*math.cos(3*a),.066*math.cos(a),.046,
                         .061,.057,tint(hair,1.+.118*math.cos(a)),HAIR,tilt=.43*math.sin(a),div=11)
        elif i%2:
            for j in range(4):self.ell(-.057+j*.033,.247,-.021,.052,.059,.089,hair,HAIR,tilt=-.39,div=12)
        if i in (7,10) and not self.simple:
            frame='3b3436' if i==10 else 'bd9b5b'
            for s in (-1,1):
                arc=[(s*(.043+.038*math.sin(t)),.157+.024*math.cos(t),-.109+.012*math.sin(t))
                     for t in rangef(24,0.,TAU)]
                self.thread(arc,.0023,frame,GOLD,6)
                self.thread([(.08*s,.164,-.098),(.1*s,.165,-.053),(.098*s,.153,.008)],.0026,frame,GOLD)
            self.thread([(-.008,.164,-.111),(0,.169,-.114),(.008,.164,-.111)],.0024,frame,GOLD)


    def torso_model(self):
        a,b,d=self.a,self.shirt_color,self.d
        self.profile(d,[(-.084,.138,.093,.017),(-.052,.172,.12,.021),(.018,.179,.122,.009),
                        (.092,.161,.101,0.)],16,DENIM,.021,.897)
        self.profile('362c2a',[(.028,.171,.104,.017),(.054,.169,.103,.015)],18,SOLE,0,.92)
        self.ell(.0,.049,-.098,.031,.018,.009,'b69b76',GOLD,.53,div=9)
        self.detail(1)
        w=.162 if self.f else .186
        rows=[(.071,.169,.128,.004),(.102,.18,.124,.006),(.13,.19,.139,.002),(.172,.181,.131,.006),
              (.239,w,.124,.002),(.288,w+.004,.132,.002),(.376,w+.031,.157,-.012),
              (.416,.195 if self.f else .217,.144,-.009),(.454,.179 if self.f else .21,.127,-.004),
              (.485,.14 if self.f else .16,.108,0),
              (.517,.097,.083,0.),(.532,.084,.071,.008)]
        self.profile(a,rows,23,CLOTH,.016,.918)
        self.profile(INK if self.hero else tint(a,.78),[(.035,.186,.139,.002),(.086,.192,.141,.005),
                      (.105,.186,.134,.009)],20,KNIT)
        self.profile(self.skin,[(.487,.073,.071,-.004),(.54,.061,.063,-.004),
                     (.597,.057,.058,-.003),(.656,.064,.067,-.02)],16,SKIN)
        if self.hero or self.cop or self.i in (6,7,10,12,14):
            # Fitted central shirt and a rounded fold on either side of the zip.
            def shirt(u,t):
                y,r,rz,z=spline(rows,t*(len(rows)-1))
                x=u*(.048+.036*math.sin(PI*t))
                return (x,y,z-rz*math.sqrt(1.-(x/r)**2)-.011-.009*(1.-t)**4)
            surface(self,shirt,rangef(3 if self.simple else 8,-1,1),10 if self.simple else 28,b,KNIT,(0,0,-1))
            for s in [-1,1]:
                path=[shirt(s,t) for t in rangef(29)]
                self.thread(path,.0092,INK,KNIT,7)
                self.thread([(x+.002*s,y,z-.007) for x,y,z in path],.0024,'b0a495',GOLD)
                self.thread([(x+.014*s,y,z+.004) for x,y,z in path],.0068,tint(a,.918),CLOTH)
                self.thread([(.093*s,.14,-.121),(.132*s,.195,-.096),(.166*s,.229,-.055)],
                            .005,tint(a,.48),CLOTH)
                if self.hero:
                    self.thread([(.106*s,.462,-.119),(.122*s,.374,-.159),(.137*s,.315,-.119)],
                                [.0036,.0032,.0042],CREAM,KNIT)
                    self.ell(.136*s,.312,-.124,.0054,.013,.0057,YELLOW,GOLD,div=8)
                    self.thread([(.082*s,.504,-.068),(.114*s,.487,-.093),(.159*s,.459,-.092),
                                 (.191*s,.407,-.074)],.009,INK,KNIT)
            self.thread([(-.061,.506,-.086),(0,.477,-.119),(.061,.506,-.086)],.007,CREAM,KNIT)
        else:
            self.profile(tint(a,.728),[(.51,.115,.096,0),(.535,.097,.094,-.004)],14,KNIT)
        if not self.hero:self.accessories()
        if self.cop:
            self.panel(-.106,.394,-.142,.081,.039,.037,'e4c867',GOLD)
        if self.hero:
            self.hero_number()
            self.profile(INK,[(.485,.137,.107,.015),(.517,.155,.14,.045),(.546,.124,.113,.054),
                             (.557,.094,.084,.045)],22,KNIT,.02)
            self.thread([(-.112,.511,.11),(-.08,.479,.146),(0,.453,.174),(.078,.48,.142),(.112,.512,.113)],
                         [.022,.033,.036,.031,.023],tint(a,.79),CLOTH,9)
            # Piping on the shoulders and lower hem.
            for s in (-1,1):
                self.thread([(.061*s,.497,.103),(.103*s,.433,.121),(.149*s,.407,.111),
                             (.18*s,.382,.078)],.0075,CREAM,KNIT)
                self.thread([(.17*s,.145,.041),(.172*s,.182,.047),(.167*s,.213,.047)],.0037,INK,KNIT)

    def accessories(self):
        # The same joint pivots carry light summer clothing, commuters' jackets,
        # messenger bags, and student backpacks. Keep the outline at distance.
        i,a,b=self.i,self.a,self.shirt_color
        if i in (4,7,11):
            canvas={4:'33445f',7:'8b5a3c',11:'143934'}[i]
            trim=tint(canvas,.72)
            self.ell(0,.274,.175,.162,.209,.092,canvas,CLOTH,.52,div=22)
            self.ell(0,.207,.255,.131,.079,.043,tint(canvas,1.15),CLOTH,.47,div=20)
            self.ell(0,.364,.266,.039,.025,.004,'cb8956',SOLE,.4,div=12)
            self.thread([(-.046,.46,.184),(-.035,.518,.153),(.028,.518,.153),(.046,.46,.184)],.012,trim,KNIT)
            self.thread([(-.121,.25,.273),(-.079,.268,.287),(0,.269,.291),
                         (.079,.268,.287),(.121,.25,.273)],.004,trim)
            self.thread([(.071,.266,.292),(.074,.236,.297)],.005,'aba492',GOLD)
            for s in (-1,1):
                self.thread([(.103*s,.423,.169),(.125*s,.474,.106),(.133*s,.482,.017),
                             (.132*s,.459,-.087),(.124*s,.39,-.142),(.132*s,.323,-.119),
                             (.162*s,.234,-.048),(.165*s,.165,.027),(.143*s,.152,.135)],
                            [.022,.022,.021,.022,.024,.021,.022,.016,.018],trim,KNIT,9)
                self.ell(s*.127,.351,-.134,.025,.023,.013,tint(canvas,1.47),SOLE,.44,div=11)
        if i in (6,10,14):
            # Two lapels turn out from the chest and break up the jacket opening.
            for s in (-1,1):
                def lapel(u,t):
                    w=.045+.027*math.sin(PI*t)+.024*t
                    x=w+u*(.029+.052*t)
                    y=.218+.267*t-.038*u*max(0.,t*5.-4.)
                    z=-.131-.039*math.sin(PI*t)+.014*t+.056*u+.024*u*t
                    return (s*x,y,z)
                surface(self,lapel,3 if self.simple else 8,8 if self.simple else 15,
                        tint(a,1.12),CLOTH,(0,0,-1))
                self.thread([lapel(.91,i/13) for i in range(14)],.0024,tint(a,.77))
                self.thread([(.064*s,.497,-.065),(.101*s,.481,-.094),(.122*s,.456,-.09)],
                            [.016,.025,.012],tint(a,.92),CLOTH,10)
            if i==10:
                self.ell(0,.462,-.132,.024,.027,.014,'603c37',KNIT,.56,div=12)
                self.thread([(0,.463,-.129),(0,.362,-.185),(0,.286,-.162),(0,.236,-.14)],
                            [.013,.019,.022,.005],'7c3838',CLOTH,9)
        if i in (5,8,13):
            for y in (.22,.258,.296):
                r=.175 if self.f else .195
                self.profile(b,[(y,r,.138,.0),(y+.013,r,.138,.0)],20,KNIT)
            self.ell(-.098,.386,-.151,.025,.026,.008,'e8e4d1',KNIT,.68)
        if i in (9,12):
            self.ell(.163,.073,-.114,.089,.092,.063,INK,SOLE,.49,div=18)
            self.ell(.164,.089,-.175,.07,.029,.008,'985d41',SOLE,.46,div=12)
            self.thread([(.184,.082,-.095),(.192,.117,.037),(.162,.185,.092),
                         (.053,.27,.15),(-.069,.388,.133),(-.136,.459,.093),
                         (-.122,.49,.01),(-.118,.466,-.097),(-.074,.391,-.163),
                         (.003,.308,-.164),(.071,.218,-.141),(.149,.111,-.12)],.016,INK,KNIT,9)
            scarf='e2c47d' if i==12 else '503a56'
            self.profile(scarf,[(.488,.118,.115,0.),(.512,.135,.117,.013),
                              (.54,.096,.105,.004),(.564,.074,.081,0.)],24,KNIT,.045)
            self.thread([(-.064,.531,-.086),(-.111,.484,-.103),(-.122,.427,-.14),
                         (-.114,.333,-.136),(-.093,.261,-.119)],
                        [.037,.04,.034,.032,.025],scarf,KNIT,11)
        if self.cop:
            self.profile(INK,[(.061,.193,.146,.006),(.113,.193,.146,.006)],20,SOLE)
            for s in (-1,1):
                self.ell(s*.164,.08,-.095,.049,.063,.029,INK,SOLE,.44)
                self.thread([(.081*s,.486,.061),(.13*s,.471,.003),(.184*s,.449,-.03)],
                            .017,INK,KNIT)
            self.ell(.126,.388,-.14,.033,.046,.026,INK,SOLE,.45)
            self.thread([(.121,.413,-.144),(.126,.482,-.129)],.005,INK,SOLE)
            self.ell(.126,.391,-.167,.013,.008,.003,'72a2a3',GLASS)

    def hero_number(self):
        # Curved twill patch sewn into the back of the jacket.
        def point(x,y,w=.0):
            return x,y,.16-.026*((y-.343)/.178)**2-1.42*x*x+w
        def strip(x0,x1,y0,y1,c,offset):
            surface(self,lambda u,v:point(u,v,offset),rangef(9,x0,x1),rangef(4,y0,y1),c,KNIT,(0,0,1))
        strip(-.111,.111,.193,.392,'222934',.0)
        strip(-.11,.11,.374,.39,'c83b28',.002)
        strip(-.058,-.034,.215,.354,CREAM,.003)
        strip(-.082,-.034,.327,.352,CREAM,.004)
        for t in range(3):strip(.003,.084,.214+t*.058,.237+t*.058,CREAM,.003)
        strip(.059,.084,.214,.351,CREAM,.004)
        for s in [-1,1]:
            self.thread([point(s*.108,t,.002) for t in rangef(8,.202,.374)],.0016,'ac8e6e',SEAM)

    def limbs(self):
        a,b,d,shoe,hair,skin=self.colors
        self.detail(3)
        sleeve=[(-.343,.062,.059,0),(-.311,.073,.08,.008),(-.275,.077,.081,.011),
                (-.249,.075,.077,.006),(-.185,.08,.08,0.),(-.116,.081,.083,.0),
                (-.04,.085,.089,-.002),(.012,.082,.086,-.007),(.041,.062,.069,-.007),
                (.056,.042,.048,-.004),(.066,.016,.018,0)]
        short=self.i in (4,5,8,11,13)
        if short:
            self.profile(skin,[(-.337,.047,.049,.004),(-.311,.062,.062,.012),
                         (-.249,.063,.062,.002),(-.151,.074,.073,0.)],14,SKIN)
            self.profile(a,sleeve[4:],17,KNIT,.016)
            self.profile(tint(a,.77),[(-.194,.082,.083,.001),(-.171,.083,.084,.001)],16,KNIT)
        else:
            self.profile(a,sleeve,20,CLOTH,.018)
        if self.hero:
            self.profile(CREAM,[(-.19,.084,.085,.001),(-.162,.084,.085,.001)],17,KNIT)
            self.profile(INK,[(-.236,.081,.081,.005),(-.187,.084,.085,.001)],17,KNIT)
            self.profile(RED,[(-.214,.082,.084,.001),(-.207,.083,.084,.001)],17,KNIT)
        self.detail(4)
        rolled=short or self.i in (6,9,12)
        self.profile(a if not rolled else skin,[(-.257,.046,.048,.004),(-.223,.057,.055,.003),
                        (-.201,.055,.053,-.003),(-.124,.072,.062,.004),(-.061,.076,.073,0),
                        (-.011,.071,.075,.0),(.027,.059,.059,.004)],16,CLOTH if not rolled else SKIN,.037 if not rolled else .0)
        if not rolled:self.profile(INK if self.hero else tint(a,.81),[(-.275,.051,.05,0),(-.231,.059,.057,.003)],16,KNIT)
        if self.i in (2,4,7,9,13,15) and not self.simple:
            self.profile(INK,[(-.249,.052,.054,.003),(-.222,.056,.055,.003)],16,SOLE)
            self.ell(.044,-.234,.002,.013,.024,.024,'b7aa8a',GOLD,.77,div=12)
            self.ell(.051,-.234,.002,.008,.02,.02,INK,GLASS,.78,div=12)
        self.ell(0,-.294,-.006,.032,.064 if not self.simple else .076,.043,skin)
        for i in range(0 if self.simple else 4):
            z=-.037+.0192*i
            t=.034-.005*abs(i-1)
            self.thread([(-.002,-.314,z),(-.013,-.349,z-.001),(-.023,-.34-t,z+.006),(-.034,-.337-t,z+.012)],
                        [.012,.011,.009,.006],skin,SKIN,7 if self.hero else 5)
        self.thread([(-.012,-.281,-.019),(-.025,-.304,-.044),(-.035,-.33,-.049)],
                    [.014,.013,.011],skin,SKIN)
        self.detail(5)
        self.profile(d,[(-.464,.066,.074,-.006),(-.427,.075,.08,.0),(-.403,.073,.076,-.001),
                        (-.371,.077,.083,0.),(-.341,.082,.079,.0),(-.263,.084,.094,-.003),
                        (-.151,.095,.102,-.007),(-.091,.102,.107,.003),(-.028,.105,.113,.013),
                        (.044,.091,.114,.019)],16,DENIM,.026,.92)
        if self.hero:
            self.ell(0,-.156,.091,.081,.093,.023,tint(d,1.08),DENIM,.45,div=12)
            self.thread([(-.066,-.188,.104),(.0,-.226,.112),(.066,-.188,.104)],.0027,'958672')
            self.thread([(-.074,-.108,.104),(.0,-.112,.123),(.074,-.108,.104)],.0031,'8d816d')
            self.panel(.04,-.131,.115,.031,.012,.007,RED)
            self.thread([(.092,-.109,.021),(.09,-.209,.011),(.086,-.292,.014),(.073,-.399,.011)],
                        .0044,tint(d,.72),DENIM)
        self.detail(6)
        self.profile(d,[(-.391,.054,.054,.005),(-.347,.062,.061,.005),(-.322,.056,.06,0.),
                        (-.291,.061,.064,0),(-.223,.068,.071,.011),(-.163,.075,.082,.018),
                        (-.089,.079,.079,.009),(-.053,.068,.076,.007),(.027,.073,.078,-.004)],16,DENIM,.038)
        self.profile(tint(d,.85),[(-.401,.062,.06,0),(-.358,.065,.063,.003)],14,DENIM,.011)
        self.profile(CREAM,[(-.448,.051,.054,0),(-.391,.05,.058,.0)],12,KNIT)
        self.detail(7)
        self.trainers(shoe)

    def trainers(self,c):
        rows=[(-.21,-.062,.019,.018),(-.189,-.046,.058,.038),(-.154,-.041,.079,.047),
              (-.105,-.027,.081,.061),(-.048,-.008,.07,.084),(.019,-.009,.069,.083),
              (.068,-.021,.067,.073),(.093,-.028,.045,.054),(.098,-.031,.02,.036)]
        def foot(u,v):
            z,y,rx,ry=spline(rows,v*(len(rows)-1))
            return signed(math.sin(TAU*u),.79)*rx,y+signed(math.cos(TAU*u),.8)*ry,z
        surface(self,foot,8 if self.simple else 25 if self.hero else 15,8 if self.simple else 24 if self.hero else 14,c,SOLE,
                lambda p:(p[0],p[1]+.027,(p[2]+.057)*.16),True)
        self.ell(0,-.079,-.054,.084,.023,.16,CREAM,SOLE,.54,div=20 if self.hero else 13)
        self.ell(0,-.095,-.054,.081,.009,.159,'3d302c',SOLE,.56,div=16)
        for s in [-1,1]:
            self.thread([(.071*s,-.033,-.124),(.075*s,-.03,-.078),(.076*s,.021,.012),
                         (.067*s,.018,.036)],.0098,CREAM,SOLE)
        self.ell(0,.031,.069,.042,.024,.021,CREAM,SOLE,.64,div=10)
        if self.hero:
            for j in range(5):
                z=-.131+j*.022
                h=.01+j*.014
                self.thread([(-.046,h-.011,z),(.0,h+.011,z+.007),(.046,h-.011,z)],.00481,CREAM)

    def create(self,i,colors,simple=False):
        self.simple=simple
        self.colors=colors
        self.a,self.shirt_color,self.d,self.shoe,self.hair,self.skin=colors
        self.i=i
        self.hero=i<4
        self.cop=i==15
        self.f=self.hero or i in (4,6,9,12,14)
        self.focus(i+50*simple,0)
        self.torso_model()
        self.detail(2)
        self.head_model()
        self.limbs()

    def build(self):
        for i,c in enumerate(OUTFITS):
            self.create(i,c)
            if i>=4:self.create(i,c,True)
        self.serialize(ROOT/'people.k13')


if __name__=='__main__':People().build()
