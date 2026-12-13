"""Hand-designed, condensed Getafe. Landmarks and grid are deliberately fictional."""
import math
from collections import defaultdict

# ID, map label, district centre, map colour, urban design
AREAS=[
    ('centro','Centro',0,0,'e7a573','old'),
    ('alhondiga','La Alhóndiga',-318,84,'ec9571','brick'),
    ('isidro','San Isidro',40,235,'efa974','old'),
    ('sector','Sector 3',-571,468,'eac272','house'),
    ('buena','Buenavista',-948,475,'d7d882','modern'),
    ('bercial','El Bercial',-690,-471,'a7ce8c','modern'),
    ('margas','Las Margaritas',-199,-380,'f8c983','brick'),
    ('juan','Juan de la Cierva',252,-199,'e79463','brick'),
    ('norte','Getafe Norte',5,-739,'a2c694','modern'),
    ('molinos','Los Molinos',496,-649,'91caae','modern'),
    ('perales','Perales del Río',1670,-680,'afe1b6','village'),
    ('casar','El Casar',380,-401,'c9c78e','modern'),
    ('cerro','Cerro de los Ángeles',1070,27,'98bd73','park'),
    ('base','Base Aérea',231,586,'81a8bd','base'),
    ('angeles','Los Ángeles',593,64,'98bace','factory'),
    ('marcos','San Marcos',717,483,'83a8bf','factory'),
    ('olivos','Los Olivos',985,-411,'8fcac4','factory'),
    ('carpet','La Carpetania',631,1018,'88adca','tech'),
    ('lomo','El Lomo',961,873,'8cb3c2','factory'),
    ('tecno','TecnoGetafe',-239,1094,'6cb0c7','tech'),
    ('andalucia','Área Empresarial Andalucía',1120,568,'95b2cc','factory'),
    ('culebro','Arroyo Culebro',206,1147,'96bc89','factory'),
    ('aldea','La Aldehuela',1720,135,'b8ce8e','village'),
    ('mezquitas','Las Mezquitas',-874,-72,'a3bbce','factory'),
    ('kelvinator','Zona Kelvinator',-299,-214,'e49764','modern'),
    ('roson','El Rosón',-375,-339,'d2ab82','modern'),
    ('gavilanes','Los Gavilanes',1744,633,'98bace','factory'),
    ('salobral','El Salobral',893,-724,'83a8bf','factory'),
    ('adaro','Sur Adaro',637,279,'b0b892','factory'),
    ('ampliacion','Ampliación de Los Olivos',1160,-643,'a8c0ce','factory'),
    ('cla','Centro Logístico de Abastecimiento',895,1142,'6db295','factory'),
    ('prado','Prado Acedinos',-559,1005,'bdaf7a','factory'),
]
X=[-1180,-1050,-920,-790,-660,-540,-425,-310,-210,-106,0,100,206,316,435,565,700,844,990,1150,1260,1490,1580,1710,1840,1970]
Z=[-1040,-910,-780,-650,-520,-390,-270,-160,-70,30,130,236,350,480,620,760,900,1040,1180,1320]
# Zones can be extended without changing the route finder or the minimap.
zones=[
    ('bercial',1,6,2,6), ('margas',6,10,3,7), ('norte',7,13,0,4),
    ('molinos',13,16,1,5),('casar',12,14,4,6),
    ('mezquitas',1,4,6,10),('alhondiga',4,8,6,12),('centro',8,12,6,10),
    ('juan',10,14,5,8),('juan',12,14,8,10),('isidro',8,14,10,12),
    ('sector',3,8,11,15),('sector',4,7,10,11),('buena',0,3,10,15),
    ('angeles',14,17,6,11),('marcos',15,18,11,15),
    ('olivos',17,20,3,6),('carpet',14,17,15,18),('lomo',17,19,14,17),
    ('tecno',6,10,16,19),('andalucia',18,20,11,14),
    ('perales',21,25,1,6),('aldea',22,24,8,10),
    ('kelvinator',6,8,6,7),('roson',6,7,4,6),
    ('gavilanes',21,25,13,16),('salobral',17,18,2,4),
    ('adaro',15,17,10,11),('adaro',15,18,11,12),
    ('ampliacion',18,20,2,3),('ampliacion',19,20,3,5),
    ('cla',17,19,17,18),('cla',16,18,18,19),('prado',4,6,16,18)
]
cells={}
for area,x0,x1,z0,z1 in zones:
    for ix in range(x0,x1):
        for iz in range(z0,z1):
            cells[ix,iz]=area
# Blocks with dedicated architecture
LANDMARKS={
    (10,8):'plaza', (9,9):'cathedral', (8,8):'central', (8,5):'college',
    (10,2):'stadium', (12,5):'metro', (12,7):'plaza_sport',
    (2,4):'mall', (4,4):'metro', (4,12):'mall3', (5,13):'metro',
    (6,9):'hospital', (5,10):'park', (6,10):'lake', (11,10):'park',
    (1,12):'park', (14,2):'park', (14,4):'metro', (7,3):'park',
    (22,3):'church', (23,4):'plaza_perales', (22,8):'ruins',
    (8,7):'park', (12,9):'park', (9,6):'market', (3,7):'depot',
    (15,8):'industrial_station',(15,11):'depot',(14,16):'depot',(18,4):'depot',
    (0,11):'garage',(2,5):'garage',(11,9):'garage',(9,3):'garage',
    (5,12):'garage',(21,4):'garage',(14,7):'garage',(17,13):'garage',
    (15,16):'garage',(8,17):'garage',(13,3):'garage',
    (7,11):'apartments',(10,11):'theatre',(13,10):'fire',
    (7,6):'kelvinator',(6,4):'park',(17,17):'cla',(23,13):'garage',
    (21,15):'depot',(24,14):'park',(16,10):'depot',
}
BOUNDS=(-1300,-1130,2080,1410)
TREES=('cypress','plane','pine','palm')
def river(z):
    return 1379 + 29*math.sin(z/158) + 35*math.sin(z/73)
BRIDGES=[-780,-390,30,480]
def district(d):
    return next(row for row in AREAS if row[0]==d)
def area_at(x,z):
    return min(AREAS,key=lambda r: (r[2]-x)**2+(r[3]-z)**2)[0]
def land():
    for (i,j),name in cells.items():
        yield i,j,name, X[i],Z[j],X[i+1],Z[j+1],LANDMARKS.get((i,j),'')
def walk_name(x,z,xx,zz):
    if x==xx:
        if x==-310 and -270<=z<-160:return 'Calle Terradas'
        return {0:'Calle Madrid',100:'Calle de la Magdalena',-106:'Calle Toledo',-210:'Paseo de la Estación',
            -310:'Av. de las Ciudades',-425:'Av. de la Libertad',-540:'Av. de la Paz',-660:'Av. del Parque',
            -790:'Av. de los Arces',206:'Av. de España',316:'Av. Juan de la Cierva',435:'Paseo de John Lennon',
            565:'Av. de los Ángeles',700:'Ctra. de Andalucía',844:'A-4 · Sur',990:'Camino del Cerro',
            1150:'Av. de las Industrias',1260:'Paseo del Manzanares',1580:'Calle del Río',1710:'Calle de la Higuera',
            1840:'Camino de Perales',-920:'Av. de la Solidaridad',-1050:'A-42 · Toledo'}.get(x,'Ronda de Getafe')
    if z==zz:
        if xx>1260:
            if x>=1490 and z>=480:return 'Av. de Los Gavilanes'
            return 'Carretera de Perales' if z in BRIDGES else 'Av. Francisco Chico Mendes'
        return {-910:'Ronda Norte',-780:'Av. Teresa de Calcuta',-650:'Av. de Don Juan de Borbón',-520:'Av. del Casar',
            -390:'Av. de la Universidad',-270:'Calle de las Margaritas',-160:'Av. de Juan Carlos I',-70:'Calle Leganés',
            30:'Calle General Pingarrón',130:'Calle Ferrocarril',236:'Calle de la Ilustración',
            350:'Paseo de la Aviación',480:'Av. de Europa',620:'Av. de los Reyes Católicos',760:'Ronda Sur',
            900:'Av. de la Industria',1040:'Camino de la Carpetania',1180:'Paseo del Culebro'}.get(z,'Circunvalación')
    return 'Ronda del Sur'

class Grid:
    def __init__(self):
        self.ids={}
        self.nodes=[]
        self.edges=[]
        self.pairs=set()
        self.neighbors=defaultdict(list)
        self.data={}
        for i,j,zone,x,z,xx,zz,tag in land():
            self.ring([(x,z),(xx,z),(xx,zz),(x,zz)])
        # The airfield is one open space, with a surrounding avenue and a taxiway.
        self.line(*[(x,350) for x in X[8:16]])
        self.line(*[(-210,z) for z in Z[12:17]])
        self.line(*[(565,z) for z in Z[12:17]])
        self.line(*[(x,900) for x in X[6:16]])
        self.line((-425,760),(-425,900))
        self.line((-540,760),(-540,852),(-425,900))
        self.line((0,1040),(102,1040),(241,1055),(375,1085),(435,1040))
        self.line((0,1180),(197,1230),(326,1220),(435,1180))
        self.line((-210,760),(-310,760))
        self.line((435,236),(435,350))
        self.line((435,760),(565,760))
        self.line((206,350),(206,399))
        self.line((0,900),(0,857))
        self.line((435,900),(435,760))
        # Radial connectors and country roads; keep the bridges continuous across the river.
        self.line((700,-650),(844,-650))
        self.line((700,-520),(844,-520))
        self.line((700,-390),(844,-390))
        self.line((700,-270),(844,-270))
        self.line((700,-780),(945,-864),(1134,-810),(1260,-780),(1490,-780))
        self.line((1260,-390),(1490,-390))
        self.line((1260,-650),(1260,-780))
        self.line((1260,-270),(1260,30),(1260,236))
        self.line((1260,30),(1580,30))
        self.line((1260,480),(1490,480),(1580,480),(1770,390),(1840,130))
        self.line((1490,900),(1544,1104),(1690,1135),(1840,1040),(1970,900))
        self.line((1840,480),(1920,363),(1985,210),(1957,87),(1840,30))
        self.line((700,-780),(844,-780))
        self.line((-660,900),(-730,830),(-790,760))
        self.line((1710,-270),(1683,-194),(1580,-70))
        self.line((1840,-270),(1840,-70))
        self.line((1490,-270),(1470,-120),(1490,30),(1580,30))
        self.line((844,-160),(970,-165),(1120,-135),(1260,30))
        self.line((844,130),(996,184),(1150,236))
        self.line((970,-165),(919,-85),(942,8),(1002,47))
        self.line((1150,236),(1202,128),(1215,0))
        self.line((990,236),(996,184))
        self.line((1150,620),(1150,760))
        self.line((-1180,130),(-1180,-260),(-1050,-390))
        self.line((-425,-780),(-310,-910))
        self.line((-310,-780),(-425,-780))
        self.line((-425,-650),(-310,-650))
        self.line((-425,-520),(-310,-520))
        self.line((-790,236),(-790,350))
        self.line((-790,130),(-790,236))
        self.line((-310,760),(-310,900))
        self.line((-310,480),(-210,480))
        self.line((-310,620),(-210,620))
        self.line((-310,350),(-210,350))
        self.line((316,-1040),(454,-1015),(565,-910))
        self.line((-920,-780),(-920,-948),(-670,-1030),(-310,-1040))
        self.line((-310,1320),(-93,1365),(69,1330),(197,1230))
        self.line((1150,1040),(1268,835),(1260,620))
        # Split long straight runs wherever another road touches one.
        self._split()
        self._validate()

    def node(self,p):
        if p not in self.ids:
            self.ids[p]=len(self.nodes)
            self.nodes.append(p)
        return self.ids[p]

    def ring(self,p):
        self.line(*p,p[0])
    def line(self,*points):
        for a,b in zip(points,points[1:]):
            self.edge(a,b)
    def edge(self,a,b):
        if a==b:return
        if b<a:a,b=b,a
        u,v=self.node(a),self.node(b)
        if (u,v) in self.pairs:return
        self.pairs.add((u,v))
        x,z=a
        xx,zz=b
        major=(x==xx and x in [-1050,-425,-210,316,565,844,1260,1710]) or (z==zz and z in [-780,-390,130,350,900])
        width=9.6 if major else 7
        name=walk_name(x,z,xx,zz)
        self.edges.append((u,v,width,name))
        self.neighbors[u].append(v)
        self.neighbors[v].append(u)
        self.data[u,v]=self.data[v,u]=(width,name)
    def _split(self):
        old=self.edges
        self.edges=[]
        self.neighbors.clear()
        self.pairs.clear()
        for u,v,_,_ in old:
            a,b=self.nodes[u],self.nodes[v]
            if a[0]==b[0] or a[1]==b[1]:
                points=sorted(p for p in self.nodes if a[0]<=p[0]<=b[0] and a[1]<=p[1]<=b[1])
                self.line(*points)
            else:self.line(a,b)
    def _validate(self):
        reached={0}
        queue=[0]
        while queue:
            for n in self.neighbors[queue.pop()]:
                if n not in reached:
                    reached.add(n)
                    queue.append(n)
        assert len(reached)==len(self.nodes),set(self.nodes)-set(self.nodes[i] for i in reached)
        print(f'{len(cells)} blocks · {len(self.nodes)} road nodes · {len(self.edges)} street segments · {sum(math.dist(self.nodes[a],self.nodes[b]) for a,b,_,_ in self.edges)/1000:.1f} road km')
