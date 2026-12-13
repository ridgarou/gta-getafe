"""Articulated character meshes. Parts pivot around anatomical joints."""
from fleet import Fleet, ROOT, DARK, INK, M
from mesh import *

# jacket, shirt, trousers, trainers, hair, skin
OUTFITS=[
    ('ffac24','fbf1db','263445','f25836','241b2a','bd714f'),
    ('19877e','fff9e7','283653','76ebd1','241b2a','bd714f'),
    ('b43445','141926','283038','fff7de','241b2a','bd714f'),
    ('222936','b5f25a','4f5353','cff970','241b2a','bd714f'),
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

class People(Fleet):
    def profile(self,c,rows,n=10):
        prev=None
        for y,rx,rz,z in rows:
            row=[(a*rx,y,z+b*rz) for a,b in rings(n,math.pi/n)]
            if prev:
                for i in range(n):
                    j=(i+1)%n
                    self.quad(prev[j],prev[i],row[i],row[j],c)
            else:
                for i in range(1,n-1):self.tri(row[0],row[i],row[i+1],c,n=(0,-1,0))
            prev=row
        for i in range(1,n-1):self.tri(row[0],row[i+1],row[i],c,n=(0,1,0))

    def ell(self,x,y,z,rx,ry,rz,c,n=8):
        ring=rings(n,0)
        points=[]
        for i in range(1,5):
            angle=i*math.pi/5
            points.append([(x+a*rx*math.sin(angle),y-ry*math.cos(angle),z+b*rz*math.sin(angle)) for a,b in ring])
        for i in range(n):
            j=(i+1)%n
            self.tri((x,y-ry,z),points[0][i],points[0][j],c)
            for k in range(3):self.quad(points[k][j],points[k][i],points[k+1][i],points[k+1][j],c)
            self.tri((x,y+ry,z),points[-1][j],points[-1][i],c)

    def hero_number(self):
        y=.285
        z=.144
        c='fff0cc'
        self.panel(0,y,z,.249,.183,.017,'243244')
        self.panel(0,y+.092,z,.251,.015,.022,'db4c34')
        self.panel(-.056,y,z+.014,.029,.145,.013,c)
        self.panel(-.076,y+.054,z+.014,.048,.025,.013,c)
        for t in range(3):self.panel(.046,y-.058+t*.057,z+.014,.084,.023,.013,c)
        self.panel(.076,y,z+.015,.026,.132,.013,c)

    def create(self,i,colors):
        a,b,d,shoe,hair,skin=colors
        hero=i<=3
        cop=i==15
        f=hero or i in (4,6,9,12,14)
        self.focus(i,0)
        # Pelvis
        self.profile(d,[(-.097,.151,.117,.02),(.015,.185,.126,0),(.108,.158,.096,0)])
        self.profile('362b30',[(.047,.18,.126,0),(.092,.17,.121,0)])
        self.panel(.0,.075,-.12,.071,.04,.019,'d0baa0')
        # Upper body
        self.detail(1)
        self.profile(a,[(.07,.177,.122,.01),(.134,.193,.144,.006),(.24,.182 if f else .191,.14,.006),
                        (.371,.209,.144,-.015),(.451,.235,.127,-.017),(.493,.197,.115,-.009),(.546,.087,.089,0)],12)
        self.profile('252739' if hero else tint(a,.78),[(.05,.184,.128,0),(.1,.183,.133,0)])
        self.quad((-.081,.1,-.129),(.081,.1,-.129),(.076,.389,-.177),(-.076,.389,-.177),b)
        self.quad((-.076,.389,-.177),(.076,.389,-.177),(.067,.524,-.092),(-.067,.524,-.092),b)
        for s in (-1,1):
            self.pipe((s*.083,.089,-.125),(s*.083,.39,-.167),.008,INK,0,4)
            self.pipe((s*.082,.394,-.163),(s*.066,.518,-.078),.008,INK,0,4)
            if hero:
                self.pipe((s*.103,.47,-.142),(s*.141,.318,-.151),.006,'f5f1d8')
                self.panel(s*.116,.196,-.113,.069,.094,.03,tint(a,.91))
        self.cyl(0,.492,0,.063,.133,tint(skin,.9),9,.072)
        if hero:
            self.ell(0,.493,.058,.162,.065,.138,INK)
            self.ell(0,.511,.047,.142,.046,.128,tint(a,.86))
            self.cyl(0,.526,0,.084,.048,'e04b32',10)
            self.hero_number()
        if cop:
            self.panel(0,.318,.138,.239,.132,.021,'111e2c')
            for j in range(5):self.panel((j-2)*.04,.316,.158,.021,.061,.01,'e4f8d3')
        # Head
        self.detail(2)
        self.profile(skin,[(.009,.063,.082,-.034),(.063,.105,.109,-.029),(.144,.123,.119,-.011),
                           (.224,.115,.115,-.001),(.277,.078,.088,.015)],12)
        self.ell(.0,.113,-.137,.019,.026,.019,tint(skin,1.08),6)
        for s in (-1,1):
            self.ell(s*.112,.119,.001,.025,.041,.023,skin,6)
            self.ell(s*.048,.143,-.125,.013,.012,.008,'36272c',6)
            self.panel(s*.044,.17,-.124,.045,.009,.011,hair)
            if hero:
                self.ell(s*.123,.085,-.004,.012,.015,.012,'f8c751',6)
                self.panel(s*.055,.146,-.134,.099,.063,.019,'242437')
                self.panel(s*.054,.147,-.147,.083,.047,.015,'31455d')
                self.pipe((s*.102,.159,-.13),(s*.124,.154,.006),.008,'252539')
        if hero:self.panel(.0,.15,-.149,.03,.013,.009,INK)
        self.panel(.0,.073,-.139,.043,.007,.006,'743732')
        self.ell(0,.235,.012,.142,.1,.152,hair,10)
        self.ell(0,.157,.064,.13,.133,.097,hair,10)
        for j in (-1,1):
            self.ell(j*.107,.189,-.011,.036,.089,.092,hair,7)
        if hero:
            self.ell(0,.273,.114,.095,.073,.11,'e74f35',9)
            self.ell(0,.329,.14,.117,.104,.116,hair,9)
            self.ell(-.018,.342,.161,.102,.107,.081,tint(hair,1.15))
            self.ell(-.067,.226,-.093,.082,.054,.062,hair)
            self.panel(.072,.215,-.112,.077,.022,.021,'f65545')
        elif cop or i%4==0:
            self.ell(0,.264,.0,.149,.106,.157,a)
            self.panel(0,.231,-.124,.212,.031,.173,a)
        elif f:
            self.ell(0,.108,.13,.138,.196,.083,hair)
        elif i%3==1:
            self.ell(0,.049,-.059,.097,.061,.082,hair)
        # Upper arm, forearm, thigh, shin and shoe shared by the left and right limbs.
        self.detail(3)
        self.profile(a,[(-.33,.073,.077,0),(-.22,.086,.084,.01),(-.062,.096,.095,0),(.035,.082,.079,0),(.069,.033,.031,0)])
        if hero:
            self.profile('fff1da',[(-.212,.091,.088,.01),(-.179,.093,.092,.01)])
            self.profile(INK,[(-.258,.087,.087,.01),(-.215,.091,.09,.01)])
        self.detail(4)
        self.profile(a if hero or i%3 else skin,[(-.268,.056,.059,0),(-.199,.07,.07,0),(-.02,.079,.077,0),(.04,.053,.058,0)])
        self.profile(INK if hero else tint(a,.76),[(-.273,.061,.061,0),(-.22,.067,.067,0)])
        self.ell(0,-.309,-.009,.052,.086,.057,skin)
        self.ell(.031,-.301,-.044,.027,.049,.03,skin)
        self.detail(5)
        self.profile(d,[(-.451,.074,.081,-.006),(-.342,.091,.087,0),(-.131,.099,.111,0),(.031,.094,.106,.019)])
        if hero:
            self.panel(0,-.223,.071,.163,.16,.079,tint(d,1.14))
            self.panel(0,-.174,.116,.129,.054,.019,tint(d,1.45))
            self.panel(0,-.17,.128,.046,.011,.014,shoe)
        self.detail(6)
        self.profile(d,[(-.401,.062,.07,.0),(-.348,.067,.069,.0),(-.147,.081,.093,.017),(.034,.077,.085,0)])
        self.profile(tint(d,.73),[(-.404,.069,.076,0),(-.356,.068,.074,0)])
        self.profile('f4eddd',[(-.448,.061,.066,0),(-.403,.062,.067,0)])
        self.detail(7)
        self.loft([(-.213,-.089,-.017,.063,.074),(-.161,-.088,.022,.085,.081),(-.033,-.089,.065,.079,.081),
                   (.079,-.09,.06,.076,.074)],shoe,0)
        self.panel(0,-.078,-.067,.167,.04,.295,'f5ecda')
        for s in (-1,1):self.panel(s*.08,-.021,-.078,.016,.028,.12,'efe9d4')
        self.panel(0,.002,.081,.091,.038,.019,'f4e6d1')
    def build(self):
        for i,c in enumerate(OUTFITS):self.create(i,c)
        self.serialize(ROOT/'people.k13')

if __name__=='__main__':People().build()
