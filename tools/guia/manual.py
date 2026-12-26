"""Eight-page quick start, route maps and postcard index for Getafe 0.4.0."""
import argparse
import json
from pathlib import Path

from fontTools.ttLib import TTFont as SourceFont
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--work", type=Path, default=ROOT / "build/guia")
parser.add_argument("--out", type=Path, default=ROOT / "dist")
args = parser.parse_args()
BASE, OUT = args.work, args.out
OUT.mkdir(exist_ok=True, parents=True)
A = ROOT / "docs/capturas"
B = ROOT / "assets/fonts"

# ReportLab requires a static instance of the variable Outfit font.
for weight in (430, 625):
    face = instantiateVariableFont(SourceFont(B / "Outfit.ttf"), {"wght": weight}, inplace=True)
    for record in face["name"].names:
        if record.nameID in (1, 4, 6, 16):
            record.string = f"Outfit-{weight}".encode(record.getEncoding())
    face.save(BASE / f"O{weight}.ttf")

TARGET=OUT/'Guia-Getafe-K13-0.4.0.pdf'
nav=json.loads((BASE/'nav.json').read_text(encoding='utf-8'))
d=json.loads((ROOT/'world/city.json').read_text(encoding='utf-8'))
features=json.loads((ROOT/'world/detail.json').read_text(encoding='utf-8'))['features']
W,H=1000,626
c=canvas.Canvas(str(TARGET),pagesize=(W,H),pageCompression=1,invariant=1,lang="es-ES")
c.setTitle("Getafe · Kilómetro 13   /   Guía de juego y planos   /   0.4.0")
c.setAuthor("Getafe · Kilómetro 13")
c.setSubject("Guía de la edición 0.4.0 para Windows 11 de 64 bits. Mapas de las 32 zonas y las nueve paradas del paseo de Radio 13.")
for n,f in [('body',BASE/'O430.ttf'),('bold',BASE/'O625.ttf'),('cap',B/'BarlowCondensed-Bold.ttf'),('hero',B/'BarlowCondensed-BlackItalic.ttf')]:
    fm.registerFont(TTFont(n,str(f)))
night='#081624'; paper='#F7F6EB'; ink='#0A1721'; sea='#54E5CC'; soft='#B9D2DA';gold='#FFCF42'; stripe='#264050'; deep='#132B3A'; muted='#91AEBC'
REPO='https://github.com/ridgarou/gta-getafe'
REL=REPO+'/releases/download/v0.4.0/'
ZIP=REL+'GetafeK13-0.4.0-Windows-x64.zip'
SRC=REPO+'/blob/v0.4.0/docs/'
pages=['Inicio','Plano','Vista 3D','Vehículos','Paseo','Escapadas','32 zonas','40 postales']
def sw(s,f,z):return fm.stringWidth(s,f,z)
def box(x,y,w,h,co,r=0):
    c.setFillColor(HexColor(co))
    if r:c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
    else:c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def ln(x,y,X,Y,col=soft,w=1):
    c.setLineWidth(w); c.setStrokeColor(HexColor(col)); c.line(x,H-y,X,H-Y)
def poly(p,co,stroke=None,w=1,close=True):
    path=c.beginPath();path.moveTo(p[0][0],H-p[0][1])
    for u,v in p[1:]:path.lineTo(u,H-v)
    if close:path.close()
    if co:c.setFillColor(HexColor(co))
    if stroke:c.setStrokeColor(HexColor(stroke));c.setLineWidth(w)
    c.drawPath(path,stroke=int(bool(stroke)),fill=int(bool(co)))
def dot(x,y,r,bg):
    c.setFillColor(HexColor(bg));c.circle(x,H-y,r,stroke=0,fill=1)
def tx(x,y,s,f='body',sz=16,col=paper,align='left',maxw=None):
    if maxw and sw(s,f,sz)>maxw+0.2:raise ValueError((current,repr(s),sw(s,f,sz),maxw))
    c.setFillColor(HexColor(col));c.setFont(f,sz)
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](x,H-y,s)
    return sw(s,f,sz)
def para(x,y,txt,width,sz=15,leading=20,col=soft,f='body'):
    line=''
    for word in txt.split():
        trial=(line+' '+word).lstrip()
        if line and sw(trial,f,sz)>width:
            tx(x,y,line,f,sz,col,maxw=width)
            line=word;y+=leading
        else:line=trial
    if line:tx(x,y,line,f,sz,col,maxw=width)
    return y
def click(x,y,w,h,target):
    rect=(x,H-y-h,x+w,H-y)
    if type(target)==int:c.linkAbsolute('',f'p{target}',Rect=rect,thickness=0)
    else:c.linkURL(target,rect,relative=0,thickness=0)
def external(x,y,label,target,sz=14,col=sea):
    w=tx(x,y,label,'bold',sz,col)
    ln(x,y+3,x+w,y+3,col,.7);click(x-2,y-sz-2,w+5,sz+8,target)
    return w
def img(x,y,w,ref,caption='',number='',h=None):
    path=A/(ref+'.png') if type(ref)==str else ref
    i=ImageReader(str(path));iw,ih=i.getSize()
    h=h or w*ih/iw
    assert abs((w/h)/(iw/ih)-1)<.01,(path,iw,ih)
    box(x-1,y-1,w+2,h+2,stripe)
    c.drawImage(i,x,H-y-h,width=w,height=h)
    if caption:
        if number:tx(x,y+h+21,number,'cap',14,sea)
        tx(x+(32 if number else 0),y+h+21,caption,'bold',13.5,soft,maxw=w-(32 if number else 0))
    return y+h
def key(x,y,txt,fg=night,bg=gold):
    w=max(24,sw(txt,'cap',15)+14)
    box(x,y-16.5,w,22.5,bg,4)
    tx(x+w/2,y,txt,'cap',15,fg,'center')
    return w
def action(x,y,keys,label,maxwidth=315,sz=15):
    left=x
    for k in keys.split('|'):x+=key(x,y,k)+5
    tx(x+6,y,label,'bold',sz,paper,maxw=maxwidth-x-6+left)
def item(x,y,n,title,explain,w=290):
    tx(x,y,str(n).zfill(2),'cap',20,sea)
    tx(x+31,y,title,'bold',17,paper,maxw=w-31)
    return para(x+31,y+23,explain,w-31,14.7,19)
def footer():
    ln(36,581,964,581,stripe,.8)
    tx(36,603,'K13   /   0.4.0','cap',14,sea)
    s='© OpenStreetMap contributors · ODbL 1.0     /     Adaptación de PNOA y MDT05 · IGN y SCNE 2026 · CC BY 4.0     /     D. G. del Catastro'
    tx(133,602,s,'body',10.7,muted,maxw=697)
    click(133,590,194,16,'https://www.openstreetmap.org/copyright')
    click(332,590,361,16,'https://www.scne.es/')
    external(830,602,'Créditos',SRC+'licencias/FUENTES.txt',11,soft)
    tx(964,604,f'0{current}   /   08','cap',16,paper,'right')
    c.showPage()
def head(i,title,kicker,tag):
    global current
    current=i
    c.bookmarkPage('p'+str(i))
    c.addOutlineEntry(f'{i:02}  {pages[i-1]}','p'+str(i))
    box(0,0,W,H,night);box(0,0,W,46,'#0E2331')
    tx(35,30,'KILÓMETRO 13','hero',20,gold)
    click(33,8,105,30,1)
    x=163
    for j,keyname in enumerate(pages,1):
        cw=sw(keyname,'bold',13.5)
        tx(x,28,keyname,'bold',13.5,sea if i==j else soft)
        click(x-7,7,cw+15,37,j)
        if i==j:box(x-1,43,cw+2,3,sea)
        x+=cw+39
    tx(965,29,'RADIO 13','cap',15,muted,'right')
    if title:
        tx(36,101,title.upper(),'hero',48,paper,maxw=725)
        tx(38,129,kicker,'body',16.5,soft,maxw=910)
        tx(962,93,tag,'cap',19,gold,'right',215)
def note(x,y,w1,h,lines):
    box(x,y,w1,h,deep,6)
    box(x,y+4,3,h-8,sea)
    for i,st in enumerate(lines):tx(x+15,y+22+19*i,st,'bold' if i==0 else 'body',14.5,sea if i==0 else soft,maxw=w1-25)


head(1,'','','')
tx(36,88,'GUÍA DE JUEGO     /     EDICIÓN  0.4.0','cap',19,sea)
tx(29,172,'GETAFE','hero',108,paper)
poly([(39,188),(274,188),(265,224),(30,224)],gold)
tx(46,214,'K I L Ó M E T R O','cap',24,ink)
poly([(229,188),(299,188),(290,224),(220,224)],'#E74E30')
tx(256,216,'13','hero',31,paper,'center')
para(37,262,'Álex tiene once encargos para sacar adelante el concierto de Radio 13. El primero empieza en la plaza del Ayuntamiento.',288,17,23,paper)
box(36,366,281,47,gold,5)
tx(52,397,'DESCARGAR EL JUEGO','cap',23,ink)
tx(300,396,'99 MiB','bold',14,ink,'right')
click(36,366,281,47,ZIP)
tx(37,437,'Windows 11 x64   /   OpenGL 3.3','bold',14.5,soft)
tx(37,459,'Ejecutable sin firma digital.','body',14,muted)
img(346,84,618,'furia','Álex y el Furia GT en la plaza de la Constitución.','01')
ln(36,480,964,480,stripe)
item(36,510,1,'Extrae el ZIP','Usa «Extraer todo» y entra en la carpeta GetafeK13.',285)
item(340,510,2,'Abre GetafeK13.exe','Pulsa Intro para jugar. Encontrarás el deportivo junto a la fuente.',290)
item(655,510,3,'Sigue el arco amarillo','Sube con F y acelera con W. Toma la primera salida a la izquierda con A.',309)
external(785,452,'SHA-256',REL+'SHA256SUMS.txt',13.5)
external(871,452,'Publicación',REPO+'/releases/tag/v0.4.0',13.5)
footer()
head(2,'Encuentra tu calle','El callejero y la fotografía aérea del IGN cubren la misma ciudad. Puedes alternarlos sin perder la posición.','1.291 ENTRADAS')
img(36,159,609,'callejero','El Centro en el callejero. La flecha indica tu posición.','02')
action(675,178,'M|B','Abre el mapa y busca.')
para(675,208,'Escribe «Calle Madrid». Elige el resultado con las flechas y pulsa Intro para marcar el destino.',283,15.2,20.5)
action(675,284,'O','Alterna las dos vistas.')
para(675,314,'Acerca la vista con la rueda. Arrastra para moverte. Al ampliar verás los pasos de peatones y los sentidos únicos.',286,15.2,20.5)
action(675,411,'Inicio','Vuelve a tu posición.')
action(675,451,'Fin','Encuadra todo el municipio.')
action(675,491,'Supr','Recupera el GPS del encargo.')
action(675,531,'V','Mira la calle en 3D.')
note(36,537,609,33,['Un clic en el plano traza una ruta turquesa hasta el punto elegido.'])
footer()
head(3,'Mira la calle antes de ir','Pulsa V en el mapa después de elegir una calle, una postal o un punto que hayas marcado.','VISTA 3D')
img(36,157,641,'calle3d','Toldos y escaparates en la calle Madrid. La vista usa el escenario del juego.','03')
action(706,178,'Ratón','Gira la cámara.',265)
action(706,217,'Rueda','Ajusta el zoom.',265)
action(706,256,'W|S','Avanza o retrocede.',265)
para(706,285,'En un cruce, gira hacia la calle que quieras seguir y pulsa W.',256,15.1,20)
ln(706,333,963,333,stripe)
action(706,367,'Intro','Marca la ruta.',266)
action(706,406,'Esc','Regresa al plano.',266)
action(706,445,'F','Viaja a pie.',266)
para(706,475,'El viaje rápido se bloquea durante una persecución o una prueba con el reloj en marcha.',256,14.7,19)
tx(36,564,'La acción se detiene mientras miras. Verás la ciudad de día y sin tráfico.','body',15,soft)
footer()
head(4,'Al volante del Furia GT','Pulsa F junto a la puerta. Para bajar, detén el coche y vuelve a pulsar F.','13 CABINAS   /   20 TIPOS')
img(36,157,584,'inicio','Salida del primer capítulo, «Llaves del sur».','04')
action(651,177,'W|S','Acelera, frena o da marcha atrás.',315,14.4)
action(651,216,'A|D','Gira a izquierda o derecha.',317,14.4)
action(651,255,'C|C','Entra en la cabina desde el inicio.',317,14.3)
para(651,283,'El retrovisor central se activa en calidad Media y Alta. Con V puedes mirar atrás a pantalla completa.',309,14.5,19)
action(651,361,'F6','Elige Lluvia para ver las escobillas.',310,14.4)
action(651,401,'Z|X|I','Izquierda, derecha y emergencia.',317,14)
action(651,441,'G','Abre el garaje.',317)
action(651,481,'Retroceso','Recupera un vehículo atascado.',317,14)
external(652,531,'Ver la cabina',REL+'cabina.png')
external(783,531,'Con lluvia',REL+'lluvia.png')
tx(36,543,'A pie','bold',15,sea)
tx(82,543,'B alterna entre paseo y trote. Mantén Mayús para correr.','body',15,soft)
tx(36,564,'F1 muestra los controles. F5 guarda la partida en %APPDATA%\\GetafeK13.','body',14.5,soft)
footer()


def carto(x,y,w,h,cx,cy,scale,local):
    c.saveState()
    mask=c.beginPath();mask.rect(x,H-y-h,w,h)
    c.clipPath(mask,fill=0,stroke=0)
    left=cx-w/(2*scale);right=cx+w/(2*scale)
    top=cy-h/(2*scale);bottom=cy+h/(2*scale)
    def xy(a,b):return (x+(a-left)*scale,y+(b-top)*scale)
    def nearby(a,b,m=0):return left-m<a<right+m and top-m<b<bottom+m
    box(x,y,w,h,'#142A38' if local else '#0D2130')
    poly([xy(*b) for b in d['perimeter']],'#173C40','#6DB3A5',1)
    for outline in d['districts'].values():
        poly([xy(*b) for b in outline],'#1A3343','#294655',.65)
    for kind,coords in features:
        if kind in ('garden','park','pitch') and (not local or nearby(coords[0],coords[1],270)):
            poly([xy(a,b) for a,b in zip(coords[::2],coords[1::2])],'#225856' if local else '#20534A')
    if local:
        for coords,height in d['polygons']:
            if nearby(coords[0],coords[1],140):
                poly([xy(a,b) for a,b in zip(coords[::2],coords[1::2])],'#314D5E' if height<12 else '#3A5667','#152937',.32)
    else:
        for shape in d['lakes']:poly([xy(*b) for b in shape],'#479CCB')
        poly([xy(*n) for n in d['river']],None,'#479CCB',2,False)
        a,b,v,s=d['airfield']
        poly([xy(a,b),xy(v,b),xy(v,s),xy(a,s)],'#304654')
        ln(*xy(786,710),*xy(786,2320),'#92A8B5',2.4)
    c.setLineCap(1);c.setLineJoin(1)
    roads=[]
    for a,b,width,name,k,one,circle in d['edges']:
        p=d['nodes'][a];q=d['nodes'][b]
        if local and not (nearby(*p,120) or nearby(*q,120)):continue
        if not local and k not in (0,2,4):continue
        roads.append((xy(*p),xy(*q),width,k))
    for k in (4,1,3,0,2):
        paths=c.beginPath(); has=False
        for p,q,width,kind in roads:
            if k!=kind:continue
            if local:
                ln(*p,*q,['#638096','#4C657A','#A9A494','#5D787C','#5A6D7A'][k],max(1.05,width*scale*1.6))
            else:
                paths.moveTo(p[0],H-p[1]);paths.lineTo(q[0],H-q[1]);has=True
        if has:
            c.setStrokeColor(HexColor(('#678393','#385163','#B6A88D','#506369','#395855')[k]));c.setLineWidth((.39,.3,.95,.25,.32)[k])
            c.drawPath(paths,stroke=1,fill=0)
    if local:
        for kind,coords in features:
            if kind in ('walk','bike','rail') and nearby(coords[0],coords[1],230):
                poly([xy(a,b) for a,b in zip(coords[::2],coords[1::2])],None,{'walk':'#577283','bike':'#387577','rail':'#A6AAB0'}[kind],.48 if kind=='walk' else 1.05,False)
    c.restoreState()
    # North and scale are in the same local metres as the game.
    c.saveState()
    dot(x+22,y+23,15,night)
    poly([(x+22,y+11),(x+15,y+30),(x+22,y+26),(x+29,y+30)],paper)
    poly([(x+22,y+11),(x+22,y+26),(x+29,y+30)],sea)
    tx(x+43,y+28,'N','cap',14,paper)
    bar=100 if local else 1000
    xx=x+15; yy=y+h-18
    box(xx-6,yy-14,bar*scale+57,24,night,4)
    ln(xx,yy,xx+bar*scale,yy,paper,2)
    for p in (xx,xx+bar*scale):ln(p,yy-4,p,yy+1,paper,1.5)
    tx(xx+bar*scale+7,yy+2,'100 m' if local else '1 km','cap',13,paper)
    c.restoreState()
    return xy
def indexdot(x,y,n,r=11,color=gold,fs=15):
    dot(x,y,r+1.6,night)
    dot(x,y,r,color)
    tx(x,y+fs*.32,str(n),'cap',fs,night,'center')


tour=nav['missions'][0]
assert len(tour['stops'])==9 and round(tour['km'],1)==2.3
head(5,'A pie de calle','Pulsa J, elige «A pie de calle» y confirma con Intro. Baja del coche para registrar cada parada.','9 PARADAS    /    2,3 KM')
xf=carto(36,155,536,410,111,-265,.514,True)
for width,col in [(6.6,night),(3.8,sea)]:
    for pts in tour['legs']:
        poly([xf(*p) for p in pts],None,col,width,False)
stopnames=['Getafe Central','Teatro Federico García Lorca','La Cibelina','Escuelas Pías','Calle Madrid','Plaza de la Constitución','Catedral de la Magdalena','Hospitalillo de San José','Plaza de las Eras']
sights=['Empieza frente a la entrada de la estación.','Busca el teatro al este de la estación.','Fíjate en los leones que tiran del carro.','Detente frente a la portada.','Pasa bajo los toldos de colores.','Cruza la plaza del Ayuntamiento.','Mira hacia el chapitel de la torre.','Acércate a la entrada del antiguo hospital.','Termina la grabación para Radio 13.']
for j,((a,b,label),st,hint) in enumerate(zip(tour['stops'],stopnames,sights)):
    col=gold if j!=8 else sea
    u,v=xf(a,b)
    indexdot(u,v,j+1,11.3,col)
    yy=169+45.35*j
    indexdot(610,yy-4,j+1,10.8,col,14)
    tx(634,yy,st,'bold',16.6,paper,maxw=331)
    tx(634,yy+17.5,hint,'body',14.3,soft,maxw=330)
tx(552,550,'GPS DE RADIO 13','cap',15,paper,'right')
footer()

head(6,'Tres escapadas por Getafe','En el mapa, pulsa Tab y busca la postal por su nombre. Intro marca la ruta y F te lleva a pie.','LUGARES    /    M Y TAB')
spots=[('cerro3d','Cerro de los Ángeles','01   /   LA EXPLANADA','Sigue la carretera que sube por el pinar. En la explanada, busca el casete entre la basílica y el monumento antiguo. La ermita queda junto al convento.'),
       ('perales3d','Perales del Río','37   /   EL AVIÓN','Busca la postal del C-212 de la glorieta. Para ver el Caserío elige la postal 26. Para navegar, busca una lancha junto al Manzanares y pulsa F para subir.'),
       (A/'vuelo.png','Base Aérea','24   /   EL AEROCLUB','Abre el garaje con G y marca la avioneta. Al sur de la pista, acelera con W. Cuando pases de 70 km/h pulsa Espacio para ganar altura. Usa Ctrl para descender.')]
for j,(im,title,tag,desc) in enumerate(spots):
    x=36+315*j
    img(x,156,298,im)
    tx(x,352,tag,'cap',15.8,sea)
    tx(x,382,title,'bold',22,paper,maxw=295)
    para(x,410,desc,292,15.1,19.5)
note(36,520,927,49,['Llévate una foto del recorrido','Al llegar, abre P, cambia de cámara con C y pulsa Espacio para guardar una imagen sin los indicadores del juego.'])
footer()


head(7,'Las 32 zonas del GPS','Pulsa M y selecciona una zona con las flechas. En cada zona hay un casete de Radio 13.','PLANO DEL JUEGO')
xf=carto(219,155,541,409,4180,500,.037,False)
offsets={1:(5,-2),2:(-7,1),3:(2,8),9:(-2,-2),12:(1,1),17:(-3,1),24:(-14,-2),25:(9,9),26:(-6,-6),30:(2,0)}
industrial={15,16,17,18,19,20,21,22,24,27,28,29,30,31,32}
for i,(k,name,a,b,*rest) in enumerate(d['areas'],1):
    x=45 if i<17 else 785
    y=170.5+25.62*((i-1)%16)
    color=sea if i in industrial else gold
    label={21:'A. E. Andalucía',31:'C. Logístico (CLA)'}.get(i,name)
    tx(x+8,y,f'{i:02}','cap',15.8,color,'right')
    tx(x+17,y,label,'body',13.7 if len(label)>20 else 14.3,paper,maxw=164 if i>16 else 148)
    u,v=xf(a,b)
    dx,dy=offsets.get(i,(0,0))
    if dx or dy:ln(u,v,u+dx,v+dy,soft,1.2);dot(u,v,1.8,paper)
    indexdot(u+dx,v+dy,i,9.05,color,12.4)
tx(742,533,'Barrios y otros destinos','bold',13.2,gold,'right')
tx(742,550,'Industria y empresas','bold',13.2,sea,'right')
tx(742,176,'14   Aeroclub ficticio','body',12.3,soft,'right')
tx(742,192,'21   Área Empresarial Andalucía','body',12.3,soft,'right')
tx(742,208,'31   Centro Logístico de Abastecimiento','body',12.3,soft,'right')
footer()

head(8,'Las 40 postales','Se leen por filas, de izquierda a derecha. Pulsa M y después Tab para encontrarlas en el juego.','ÍNDICE DE LUGARES')
assert len(nav['places'])==40
img(36,152,457,ROOT/'assets/postales.jpg')
for i,(label,_u,_v) in enumerate(nav['places']):
    x=515 if i<20 else 745
    y=165+20.75*(i%20)
    if i%5==0:
        ln(x-2,y-14.4,x+214,y-14.4,stripe,.55)
    tx(x,y,f'{i+1:02}','cap',14.7,sea if i%5 else gold)
    tx(x+24,y,label,'body',14.2,paper,maxw=198)
footer()

c.save()

print(TARGET, TARGET.stat().st_size, "bytes")
