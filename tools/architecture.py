"""Street-facing shops, balconies, tiled roofs and facade meshes."""
from mesh import *
from streets import *
import shapely
import residential
import galeria
import facilities
import mapbox_earcut
from shapely import orient_polygons
from shapely.ops import split
from landmarks import Frame
from fronts import market, palette, WINDOW
from stations import RAIL_FOOTPRINTS
from campus import ACADEMIC
from civic import CIVIC, replaces_volume

# Materials modulate photographic surface samples rather than painting the brickwork.
SHOPS=[('CAFÉ SUR','b94136'),('LIBRERÍA','28506c'),('LAS CAÑAS','145849'),('FARMACIA +','148660'),
       ('TALLER ROJAS','c35224'),('MERCADO','28684e'),('LA TAHONA','a36432'),('BAR EL 13','bc3839'),
       ('FRUTAS LOLA','658627'),('PIZZA CLUB','c93841'),('MUEBLES','375781'),('ESTANCO','842d28'),
       ('EL COLMADO','166675'),('MADRID SUR','b73b36'),('BAZAR','4954a2'),('HELADOS','ce6170'),
       ('DISCOS 91','383763'),('TABERNA','bc492a'),('PAN Y SAL','b95a31'),('MODA VERA','16676a')]
FACTORIES=['PAQUETERÍA','SUR LOGÍSTICA','HERMANOS GIL','TALLERES RÍO','ALMACENES','TRANSPORTES 13','METAL SUR','DISTRIBUCIÓN','LA COOPERATIVA']

RENDER, PLASTER, EARTH, GRANITE, LEAF, TARMAC, FLAGSTONE=range(23,30)
CREAM=['eddabb','e6d5bd','eddbc7','dba983','edd1a8','ead9bc','c79377','e6d3bb','d9c8b7']
BRICKWALL=['da9b7c','cb7b5d','cc8a6c','c97860','e39b75','d48565','b36352','ca8c6b','dbb28b']
NEW=['d2cabc','dbd2c3','d8cfc0','cfc6ba','ce9e86','e5d7c0','cabeb2','dfdbd2']
COVER=['b0795c','a46752','ae6a55','9e614c','b36e53','aa6957']
GRAY=['aea69b','999795','928c86','b4b1a6']
UNIQUE={galeria.SITE,1033360938,839255755,384574582,380991629,571448928,571448932,288305203}|RAIL_FOOTPRINTS|ACADEMIC|CIVIC


def shapes(poly):
    if poly.geom_type=='Polygon':
        if not poly.is_empty:yield poly
    elif hasattr(poly,'geoms'):
        for p in poly.geoms:yield from shapes(p)


def fill(m,coords,h,c,mat=0,reverse=False):
    """Triangulate a simple polygon in the horizontal plane."""
    pts=coords[:-1] if coords[0]==coords[-1] else coords
    if len(pts)<3:return
    flat=[(x,h,z) for x,z in pts]
    if len(pts)==3:
        m.tri(*flat,c,mat,n=(0,1,0))
        return
    idx=mapbox_earcut.triangulate_float64(np.array(pts),np.array([len(pts)],dtype=np.uint32))
    for j in range(0,len(idx),3):
        m.tri(flat[idx[j]],flat[idx[j+2]],flat[idx[j+1]],c,mat,n=(0,1,0))


def ground_polygon(m,shape,y,c,mat):
    """Divide very large polygons so they never disappear at the cell boundary."""
    if shape.is_empty:return
    x,z,a,b=shape.bounds
    if max(a-x,b-z)<225:
        m.focus((x+a)/2,(z+b)/2)
        for part in shapes(shape):fill(m,list(part.exterior.coords),y,c,mat)
    else:
        for i in range(math.floor(x/192),math.floor(a/192)+1):
            for j in range(math.floor(z/192),math.floor(b/192)+1):
                m.focus(i*192+96,j*192+96)
                for part in shapes(shapely.clip_by_rect(shape,i*192,j*192,(i+1)*192,(j+1)*192)):
                    fill(m,list(part.exterior.coords),y,c,mat)


def roof(m,coords,h,shade,slanted,front):
    # A two-sided ridge follows the long axis of the house. For non-rectangular
    # historic blocks the edge is retained and tiles follow the actual footprint.
    if len(coords)==4 and slanted:
        pts=[(x,h,z) for x,z in coords]
        if math.dist(pts[0],pts[1])<math.dist(pts[1],pts[2]):pts=pts[1:]+pts[:1]
        a,b,c,d=pts
        w=math.dist(b,c)
        if w<24 and w>2:
            y=h+min(2.82,w*.232)
            l=((a[0]+d[0])*.5,y,(a[2]+d[2])*.5)
            r=((b[0]+c[0])*.5,y,(b[2]+c[2])*.5)
            m.quad(a,b,r,l,shade,ROOF)
            m.quad(c,d,l,r,shade,ROOF)
            m.tri(d,a,l,front,PLASTER)
            m.tri(b,c,r,front,PLASTER)
            return
    fill(m,coords,h,shade,ROOF if slanted else CEMENT)


def frontage(m,x,z,yaw,w,count,h,n,road,old,factory,house,modern,special):
    # Use a local frame for projecting the shopfront from the street side.
    b=Frame(m,x,z,yaw)
    unit=h/n
    b.detail(1)
    if factory:
        b.box(0,.15,.036,w,1.3,.113,'776e66',CEMENT,top=False)
        b.box(0,h-1.6,.062,w,1.56,.16,m.choose(['2d546c','904e43','1e5960','36475c','b2bec1']))
        for i in range(min(7,int(w/10))):
            a=-(int(min(7,w/10))-1)*4.77+i*9.54
            b.box(a,.06,.12,6.84,min(h*.59,5.),.21,'4a5152',RIBS)
            b.box(a,min(h*.59,5.),.32,7.23,.32,1.44,'b8babc',bottom=True)
        if w>16 and m.rnd(0,1)<.27:b.label(0,h-.84,.17,0,min(w*.68,14),m.choose(FACTORIES))
        return
    if house:
        b.box(0,.04,.05,w,.44,.121,'a39b92',STONE,top=False)
        b.box(w*.21,.07,.079,1.24,2.52,.15,'4e392f',RIBS)
        if w>6.1:
            b.box(-w*.208,.07,.095,3.18,2.36,.21,'60574f',RIBS)
            b.box(-w*.208,2.41,.2,3.41,.24,.68,'ddc5a6')
    elif n>1 and (old or special or m.rnd(0,1)<.23) and w>4.6:
        name,c=m.choose(SHOPS) if not special else special
        width=min(14.8,w-.33)
        b.box(0,.10,.045,width,unit-.22,.13,'978878',GRANITE,top=False)
        kind=SHOPS.index((name,c)) if (name,c) in SHOPS else -1
        layer=[2,5,2,3,-1,4,0,2,4,2,-1,-1,4,1,1,0,5,2,0,1][kind] if kind>=0 else -1
        if layer<0:
            b.box(0,.28,.15,width-.38,unit-1.03,.123,'222d30',GLASS)
        else:
            bays=max(1,round(width/4.61))
            for bay in range(bays):
                l=((bay/bays)-.5)*(width-.37)
                r=(((bay+1)/bays)-.5)*(width-.37)
                b.quad((l,.25,.212),(r,.25,.212),(r,unit-.68,.212),(l,unit-.68,.212),
                       'ffffff',WINDOW+layer,(0,1,1,1,1,0,0,0),(0,0,1))
        b.box(0,unit-.67,.25,width,.66,.29,c,bottom=True)
        b.label(0,unit-.32,.419,0,min(width*.84,.243*len(name)),name,'fff2da',bool(special))
        b.detail(2)
        panes=round(width/1.53)
        for i in range(panes+1):
            b.box((i/panes-.5)*(width-.37),.19,.25,.081,unit-.77,.104,'554e45')
        b.box(0,unit-1.205,.24,width,.063,.078,'b0a191')
        if m.rnd(0,1)<.38:
            m.add('awning'+str(m.rng.randrange(4)),x,unit-.69,z,yaw,(min(2.,width/3.2),.65,.84))
    elif not house:
        b.box(0,.042,.054,w,.65,.15,'867e79',GRANITE,top=False)
        b.box(0,.09,.08,min(w*.88,2.73),2.71,.19,'6a5e53',STONE)
        b.box(0,.11,.203,min(w*.78,2.31),2.42,.09,'263336',GLASS)
        b.box(0,.11,.26,.055,2.46,.096,'c7c2b5')
    b.detail(1)
    b.box(0,h-.15,.098,w,.29,.39,'d5c6b4',bottom=True)
    if old:
        b.box(0,unit+.021,.056,w,.146,.204,'ccb493',bottom=True)
    bal=old or m.rnd(0,1)<(.44 if not house else .15)
    for i in range(min(11,count)):
        if not old and (i+count)%3:continue
        t=(i+.5)*w/count-w*.5
        a,c=b.xy(t,.041)
        for j in range(1,min(9,n)):
            if bal:
                m.add('flowers' if m.rnd(0,1)<.127 else 'balcony',a,j*unit+.22,c,yaw,
                      (min(.82,w/count*.288) if old else min(1.34,w/count*.375),.97,.74 if old else 1.28))
            if m.rnd(0,1)<.091 and w/count>2.65:
                a2,c2=b.xy(t+w/count*.389,.08)
                m.add('ac',a2,(j+.46)*unit,c2,yaw,.86)
    if w>6.5 and road and road!='Vía urbana' and (old or m.rnd(0,1)<.094):
        b.detail(2)
        name=road.upper()
        b.sign(-w*.43+.23,3.43,.144,0,min(w*.35,2.04),.41,'233750',name,'f1f0dc')


def split_roofs(m, hull, profile, n, h, color, mat):
    """Emit the upper volumes only where they fit the final clipped footprint."""
    if len(profile)!=4 or profile[0]!=n:
        return None
    podium,parts=profile[2:]
    ledge=podium*h/n
    top=[]
    for ring in parts:
        for face in shapes(hull.intersection(Polygon(ring)).simplify(.197)):
            if face.area>29. and not face.interiors:
                top.append(orient_polygons(face,exterior_cw=True))
    if not top:return None
    for face in top:
        coords=[pair(pt) for pt in list(face.exterior.coords)[:-1]]
        m.focus(*face.centroid.coords[0])
        m.collider(coords,h+.12)
        for a,b in zip(coords,coords[1:]+coords[:1]):
            length=math.dist(a,b)
            if length<.08:continue
            u,v=(b[0]-a[0])/length,(b[1]-a[1])/length
            m.quad((a[0],ledge-.01,a[1]),(b[0],ledge-.01,b[1]),
                   (b[0],h,b[1]),(a[0],h,a[1]),color,mat if length>2 else PLASTER,
                   quad_uv(max(1,round(length/3)),n-podium),(-v,0,u))
        roof(m,coords,h,'a3644e' if profile[1]<3 else '9e9488',profile[1]<3,color)
    return podium,ledge


def buildings(m):
    plan=m.g
    profiles={key:settings for key,*settings in unpack('skyline.json.gz')}
    m.terraces=m.galleries=0
    m.front_count=0
    m.profile_count=0
    m.step_count=0
    exclusions=[Point(HILL).buffer(490),box(*AIRFIELD),Point(STADIUM).buffer(99),Point(1632.,-1127.9).buffer(41.55)]
    specials={413620446:('TEATRO FEDERICO GARCÍA LORCA','954535'),
              401859836:('ERMITA DE SAN ISIDRO','7b4b3b')}
    polys=[]
    # Remove footprints that encroach on the playable carriageway. The margin
    # protects two-way traffic through the narrowest bends.
    clearance=[f.buffer(2.26 if e[4]==3 else e[2]*.32+1.68 if e[4] in [1,4] else e[2]*.49+1.71,quad_segs=5)
                for f,e in zip(plan.lines,plan.edges)]
    clear=STRtree(clearance)
    excl=shapely.union_all(exclusions)
    shapely.prepare(excl)
    values=[(i,t,p) for i,t,p in plan.ways if 'building' in t]
    values.extend((-i-1,{'building':'local','building:levels':str(n)},p)
                  for i,(n,p) in enumerate(unpack('volumes.json.gz')))
    # Side and rear walls occluded by an adjacent block should not get displays.
    walls=STRtree([Polygon(p).buffer(0) for i,t,p in values if len(p)>=3])
    for k,t,p in values:
        kind=t.get('building','')
        if k in UNIQUE or len(p)<3 or kind in ['no','roof','greenhouse','canopy','construction','ruins']:continue
        poly=Polygon(p)
        if replaces_volume(k,poly):continue
        if not poly.is_valid:poly=poly.buffer(0)
        if poly.area<10 or poly.area>89000 or not CROP.intersects(poly):continue
        poly=poly.simplify(.271)
        if excl.intersects(poly):poly=poly.difference(excl)
        near=clear.query(poly,predicate='intersects')
        if len(near):poly=poly.difference(shapely.union_all([clearance[item] for item in near]))
        for shp in shapes(poly):
            if shp.area<10 or shp.area/shp.length<.682:continue
            hull=orient_polygons(shp.simplify(.113),exterior_cw=True)
            coords=[pair(q) for q in list(hull.exterior.coords)[:-1]]
            if len(coords)<3:continue
            c=hull.representative_point()
            x,z=c.coords[0]
            m.focus(x,z)
            if facilities.build(m,k,coords,fill):
                polys.append(Polygon(coords))
                continue
            area=area_at(x,z)
            family=area[5]
            try:n=int(float(t.get('building:levels','0')))
            except ValueError:n=0
            factory=(kind in ['industrial','warehouse','hangar','factory','storage_tank'] or
                     family in ['factory','tech'] and shp.area>367 and kind in ['yes','local','retail','commercial'])
            center=math.dist((x,z),TOWN)<515
            campus=(x>207 and x<642 and -2000<z<-1308 and shp.area>300)
            house=(kind in ['house','terrace','detached','semidetached_house'] or
                   family in ['house','village'] and n<=3 and shp.area<250)
            modern=(family in ['modern','tech','base'] and not house and not campus) or kind in ['hospital','office']
            profile=profiles.get(k,[0,0])
            period=profile[1]
            if not n and not factory and profile[0]:
                n=profile[0]
                m.profile_count+=1
            if not n:
                if factory:n=1
                elif shp.area<43 or kind in ['shed','garage','garages']:n=1
                elif house:n=2
                elif center:n=m.choose([2,2,2,3,3,4])
                elif kind in ['school','church','sports_hall','commercial','retail']:n=3
                elif campus:n=3
                elif shp.area>330:n=m.choose([4,5,5,6,6,7,8])
                else:n=m.choose([2,3,3,4,4,5])
            n=max(1,min(n,18))
            old=center and n<5 and not house and period<3
            if period>=3 and not house and n>=3:modern=modern or k%4==0
            h=(m.rnd(8.7,14.4) if factory else (3.15 if not house else 2.92)*n+.29)
            if t.get('height','').replace('.','',1).isdigit():h=max(2.68,min(65.,float(t['height'])))
            slant=not factory and not modern and (house or old or t.get('roof:shape')=='gabled' or n<5 and m.rnd(0,1)<.61)
            color=m.choose(CREAM if old else NEW if modern or factory else BRICKWALL)
            mat=RIBS if factory else RENDER if old else MODERN if modern else FACADE
            if not (factory or campus) and n>=2:
                color,mat=palette(k,area[0],period,n,house,modern,color,mat)
            if n==1 and not factory:mat=PLASTER if old or modern else BRICK
            if campus:color='c6795a'
            if kind=='hospital':color='efddd0'
            stepped=split_roofs(m,hull,profile,n,h,color,mat) if n>1 and not (house or factory or campus) else None
            if stepped:
                n,h=stepped
                m.step_count+=1
                m.focus(x,z)
                slant=False
            if len(coords)>2:
                m.collider(coords,h+.12)
                polys.append(Polygon(coords))
            roof(m,coords,h,m.choose(COVER if slant else GRAY),slant,color)
            if not stepped and n>=2 and not slant and m.rnd(0,1)<.51:m.add(m.choose(['vent','antenna','sunroof']),x,h+.01,z,m.rnd(0,math.tau))
            if n>1 and slant and m.rnd(0,1)<.18:m.add('antenna',x,h+.07,z)
            # Facade detail is concentrated on walls actually facing a nearby street.
            roadpoint,ri=plan.nearest((x,z))
            street=plan.edges[ri][3]
            detail=math.dist((x,z),roadpoint)<(111 if factory else 51)
            for a,b in zip(coords,coords[1:]+coords[:1]):
                length=math.dist(a,b)
                if length<.01:continue
                dx,dz=(b[0]-a[0])/length,(b[1]-a[1])/length
                mid=((b[0]+a[0])*.5,(b[1]+a[1])*.5)
                yaw=math.atan2(-dz,dx)
                count=max(1,round(length/(2.94 if old else 3.2)))
                solid=length<2.06
                layer=(PLASTER if old or modern else BRICK) if solid and not factory else mat
                m.focus(*mid)
                m.quad((a[0],-.15,a[1]),(b[0],-.15,b[1]),(b[0],h,b[1]),(a[0],h,a[1]),
                       color,layer,quad_uv(count,n),(-dz,0,dx))
                if not detail or length<3.12:continue
                if not factory and not campus and kind not in ('school','office','hospital','church','industrial','commercial') and residential.placement(
                        m,walls,k,mid,yaw,length,h,n,area[0],house,period):
                    continue
                if (not factory and not house and not campus and -337<mid[0]<523
                        and -748<mid[1]<168 and 3.94<length<42.):
                    # Find the street from *this wall*, not the block centroid.
                    # At a corner both visible sides can carry a shop entrance.
                    nx,nz=-dz,dx
                    out=Point(mid[0]+nx*.78,mid[1]+nz*.78)
                    q,index=plan.nearest((mid[0]+nx*3.1,mid[1]+nz*3.1))
                    vx,vz=q[0]-mid[0],q[1]-mid[1]
                    road=plan.edges[index][3]
                    d=nx*vx+nz*vz
                    principal=(road in ('Calle Madrid','Plaza de la Constitución','Plaza del General Palacio',
                              'Calle de la Magdalena','Plaza Escuelas Pías','Calle de Toledo','Calle Ramón y Cajal',
                              'Calle de Ramón y Cajal','Plaza de la Magdalena','Calle de Ricardo de la Vega',
                              'Calle de las Escuelas Pías','Calle del Ferrocarril','Calle Hospital de San José',
                              'Calle de los Jardines','Plaza del Reloj','Calle de la Iglesia','Calle de las Eras',
                              'Calle de San José de Calasanz') or plan.edges[index][4]==3)
                    if (principal and 1.8<d<16.6 and abs(dx*vx+dz*vz)<max(3.,length*.35)
                            and len(walls.query(LineString([out,q]),predicate='intersects'))==0):
                        market(m,k,mid,yaw,length,count,h,n,road,period,color)
                        continue
                    if len(walls.query(out,predicate='intersects')):continue
                rx,rz=roadpoint[0]-mid[0],roadpoint[1]-mid[1]
                if -dz*rx+dx*rz<1.46 or abs(dx*rx+dz*rz)>length*.58+4.3:continue
                special=specials.get(k,None)
                if not special and campus and length>19 and street=='Calle Madrid':
                    special=('UNIVERSIDAD CARLOS III DE MADRID','29477c')
                frontage(m,*mid,yaw,length,count,h,n,street,old,factory,house,modern,special)
    print(m.terraces,'terraced house fronts,',m.galleries,'apartment elevations')
    print(len(polys),'individual volumes,',m.profile_count,'fitted,',m.step_count,'stepped,',m.front_count,'detailed street fronts')
    galeria.build(m,polys)
    m.footprints=polys
    m.walls=STRtree(polys)
