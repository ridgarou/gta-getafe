extends RefCounted
## Compact local gazetteer. Returned points always lie on one of the source
## segments for that street or at the authored landing point for a landmark.
const GENERIC=["","Vía urbana","Zona peatonal","Vía de servicio","Camino rural","Calle sin nombre"]
# Common names should take the player to the front entrance. The two
# interior photographs remain searchable by name and by storey.
const ALIASES={
	"el carmen":"Centro Comercial El Carmen · Perales del Río",
	"carmen":"Centro Comercial El Carmen · Perales del Río",
	"cc el carmen":"Centro Comercial El Carmen · Perales del Río",
	"cc perales":"Centro Comercial El Carmen · Perales del Río",
	"centro comercial de perales":"Centro Comercial El Carmen · Perales del Río",
	"planta alta":"Galería de El Carmen",
	"el carmen planta alta":"Galería de El Carmen",
	"planta baja":"El Carmen · Planta baja",
	"lazo":"Lazo Azul · Victoria Kent",
	"base aerea":"Acceso al aeroclub"
}
var entries:=[]
var registered:={}

func normalize(value:String)->String:
	var key=value.to_lower()
	for pair in ["áa","ée","íi","óo","úu","üu","ñn","- ",". ","/ ",", "]:
		key=key.replace(pair[0],pair[1])
	key=key.replace("sector3","sector 3").replace("sector iii","sector 3").replace("sectoriii","sector 3")
	return " ".join(key.split(" ",false))

func _add(name_text:String,point:Vector2,priority:int):
	var key=normalize(name_text)
	if registered.has(key) or name_text in GENERIC:return
	registered[key]=true
	entries.append([name_text,point,key,priority])

func build(g):
	if !entries.is_empty():return
	for area in g.nav.data.areas:_add(area[1],Vector2(area[2],area[3]),0)
	for view in g.Guide.VIEWS:_add(view[0],view[1],1)
	for p in g.nav.data.points:
		var loc=Vector2(p[1],p[2])
		var label=p[3]
		if p[0]=="garage":label+=" · "+g.nav.area(loc)[1]
		_add(label,loc,2)
	var streets={}
	for edge in g.nav.data.edges:
		var street=edge[3]
		if street in GENERIC:continue
		if !streets.has(street):streets[street]=[Vector2.ZERO,0.,[]]
		var row=streets[street]
		var a=g.nav.nodes[edge[0]]
		var b=g.nav.nodes[edge[1]]
		var length=a.distance_to(b)
		row[0]+=(a+b)*(.5*length)
		row[1]+=length
		row[2].append((a+b)*.5)
	for street in streets:
		var row=streets[street]
		var average=row[0]/maxf(row[1],.001)
		var nearest=row[2][0]
		for point in row[2]:
			if point.distance_squared_to(average)<nearest.distance_squared_to(average):nearest=point
		_add(street,nearest,3)
	g.ui.chart.layer.load_places()
	for park in g.ui.chart.layer.parks:_add(park[0],Vector2(park[1],park[2]),4)

func _without_links(value:String)->String:
	var parts:=PackedStringArray()
	for word in value.split(" ",false):
		if word not in ["de","del","la","las","los"]:parts.append(word)
	return " ".join(parts)

func find_places(query:String)->Array:
	var key=normalize(query)
	if key.begins_with("cs "):key="centro de salud "+key.substr(3)
	elif key.begins_with("c s "):key="centro de salud "+key.substr(4)
	var alias=ALIASES.get(key,"")
	var compact=_without_links(key)
	var tokens=key.split(" ",false)
	if tokens.size()>2:
		for link in ["de","del","la","las","los"]:tokens.erase(link)
	var found=[]
	for item in entries:
		if key=="" and item[3]>1:continue
		var ok=true
		for token in tokens:
			if item[2].find(token)<0:
				ok=false
				break
		if !ok and item[0]!=alias:continue
		var score=item[3]
		if item[2]==key:score-=32
		elif item[0]==alias:score-=24
		# Prefer the whole name without articles over a partial match in a longer name.
		elif not compact.is_empty() and _without_links(item[2])==compact:score-=20
		elif item[2].begins_with(key):score-=12
		elif (" "+key) in item[2]:score-=5
		found.append([item[0],item[1],score,item[3]])
	found.sort_custom(func(a,b):return a[2]<b[2] if a[2]!=b[2] else a[0].naturalnocasecmp_to(b[0])<0)
	return found
