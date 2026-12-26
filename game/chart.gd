extends "res://game/canvas.gd"
## Both the dashboard and the full map use world coordinates in metres.
const FULL=Rect2(410,144,974,593)
const MINI=Rect2(44,562,259,155)
const LAND=Color("17323b")
const PAGES=[preload("res://world/atlas0.png"),preload("res://world/atlas1.png")]
const OVERVIEW=.054
const LOCAL_ZOOM=14.0
const MAX_ZOOM=78.0
var layer=preload("res://game/cartography.gd").new()
enum {ZONES,PLACES,SHOPS,TRANSIT,TAPES}
const LAYERS=["Zonas","Lugares","Talleres","Transporte","Casetes"]
var aerial:=true
var street_center=Vector2.INF
var street_scale:=0.
var names=[]
var full:=false
var center=Vector2.ZERO
var mag:=1.
var turn:=0.
var zoom:=1.
var selected_point=Vector2.INF
var selected_name:=""
var selected_area:=""
var show_layers:=0
var preview:=-1
var drag:=false
var moved:=false
var drag_start:Vector2
var center_start:Vector2
var previous:=Vector2.INF
var pickables=[]
var animation_time:=0.

func setup(game):
	initialize(game)
	set_anchors_preset(Control.PRESET_TOP_LEFT)
	clip_contents=true
	add_child(layer)
	layer.setup(self)
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func use(big:bool):
	full=big
	visible=true
	var rect=FULL if big else MINI
	position=rect.position
	size=rect.size
	if big:
		center=g.focus2()
		zoom=LOCAL_ZOOM
		mag=OVERVIEW*zoom
		turn=0.
		drag=false
		show_layers=ZONES
		preview=-1
		selected_point=g.waypoint if g.waypoint!=Vector2.INF else g.focus2()
		selected_name=g.destination_name if g.waypoint!=Vector2.INF else g.zone[1]
		selected_area=g.zone[0]
	update_view()

func update_view():
	animation_time=g.time
	if !full:
		center=g.focus2()
		turn=g.camera.yaw
		var speed=absf(g.vehicle.speed) if g.vehicle else 0.
		mag=clampf(1.11-speed*.011,.491,1.11)
		if g.vehicle and g.vehicle.drive_type=="air":mag=.359
	else:mag=OVERVIEW*zoom
	layer.sync()
	queue_redraw()

func frame_city():
	zoom=1.
	center=g.nav.bounds.get_center()
	update_view()

func follow_player():
	zoom=LOCAL_ZOOM
	center=g.focus2()
	update_view()

func project(v:Vector2)->Vector2:
	return (v-center).rotated(turn)*mag+size*Vector2(.5,.5 if full else .596)
func unproject(p:Vector2)->Vector2:
	return center+((p-size*.5)/mag).rotated(-turn)
func over_map(v:Vector2):
	return Rect2(position,size).has_point(v)
func zoom_in(factor:float,local:Vector2):
	var before=unproject(local)
	zoom=clampf(zoom*factor,1.,MAX_ZOOM)
	mag=zoom*OVERVIEW
	center+=(before-unproject(local))
	if zoom<=1.:center=g.nav.bounds.get_center()
	limit()
func limit():
	center=center.clamp(g.nav.bounds.position,g.nav.bounds.end)
func select_pos(local:Vector2):
	var best=20.
	var p=unproject(local)
	var title="Punto marcado"
	for entry in pickables:
		var distance=entry[0].distance_to(local)
		if distance<best:
			p=entry[1]
			title=entry[2]
			best=distance
	p=p.clamp(g.nav.bounds.position,g.nav.bounds.end)
	selected_point=p
	selected_area=g.nav.area(p)[0]
	selected_name=title if title!="Punto marcado" else g.nav.near_street(p).name
	g.waypoint_to(p,selected_name)

func _places(occupied:Array,viewport:Rect2):
	# Reserve the focused label first so close groups remain usable at city scale.
	var order=range(g.Guide.VIEWS.size())
	if preview>=0:
		order.erase(preview)
		order.push_front(preview)
	for id in order:
		var row=g.Guide.VIEWS[id]
		var loc=project(row[1])
		if !viewport.grow(-8.).has_point(loc):continue
		var active=id==preview
		var near=false
		for other in pickables:
			if other[0].distance_to(loc)<18.:
				near=true
				break
		if near:continue
		var c=HONEY if active else PAPER
		if active:draw_arc(loc,17.,0.,TAU,36,HONEY,2.1,true)
		dot(loc,12. if active else 10.,HONEY if active else INK)
		symbol("photo",loc,7. if active else 6.1,INK if active else MINT)
		occupied.append(Rect2(loc-Vector2(11,11),Vector2(22,22)))
		pickables.append([loc,row[1],row[0]])
		var fs=17 if active else 14
		var half=text_width(row[0],bold,fs)*.5+11
		var label=Vector2(clampf(loc.x,half,size.x-half),loc.y+(-28 if loc.y>38 else 29))
		label_text(row[0],label,bold,fs,c,occupied,active)

func label_text(value:String,loc:Vector2,font_face:Font,fs:int,col:Color,occupied:Array,required:=false)->bool:
	var extent=font_face.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,fs).x
	for delta in [Vector2.ZERO,Vector2(0,-17),Vector2(0,17),Vector2(-28,0),Vector2(28,0),Vector2(-23,19),Vector2(23,-19)]:
		var candidate=loc+delta
		var r=Rect2(candidate-Vector2(extent*.5+4,fs*.57),Vector2(extent+8,fs*1.14))
		if not Rect2(Vector2(5,5),size-Vector2(10,10)).encloses(r):continue
		var free=true
		for other in occupied:
			if r.intersects(other):free=false
		if free or required:
			occupied.append(r)
			txt(value,candidate.x,candidate.y+fs*.32,fs,col,font_face,1,-1.,4.)
			return true
	return false

func _park_names(occupied:Array):
	if mag<.79:return
	layer.load_places()
	var shown=0
	for park in layer.parks:
		if park[3]*mag*mag<3210.:break
		var point=Vector2(park[1],park[2])
		var pos=project(point)
		if !Rect2(Vector2(24,22),size-Vector2(48,44)).has_point(pos):continue
		if label_text(park[0],pos,bold,14,MINT,occupied):
			pickables.append([pos,point,park[0]])
			shown+=1
			if shown>=5:break

func _road_name(entry:Array,loc:Vector2,occupied:Array)->bool:
	var label=entry[0]
	var fs=15 if mag>1.3 else 14
	if mag<1.46:return label_text(label,loc,bold,fs,Color("fff3d3"),occupied)
	var angle=entry[2]
	var width=text_width(label,bold,fs)+9.
	if width>entry[3]*mag*1.52:angle=0.
	var c=absf(cos(angle))
	var s=absf(sin(angle))
	var dimensions=Vector2(c*width+s*20.,s*width+c*20.)
	var area=Rect2(loc-dimensions*.5,dimensions)
	if !Rect2(Vector2(8,8),size-Vector2(16,16)).encloses(area):return false
	for other in occupied:
		if area.intersects(other):return false
	draw_set_transform(loc,angle)
	txt(label,0.,fs*.35,fs,Color("fff7df"),bold,1,-1.,4.)
	draw_set_transform(Vector2.ZERO,0.)
	occupied.append(area)
	return true

func _streets(occupied:Array):
	if mag!=street_scale or center.distance_to(street_center)*mag>64.:
		street_center=center
		street_scale=mag
		names.clear()
		var visited={}
		var edges=g.nav.near_edges(center,670./mag)
		edges.sort_custom(func(a,b):return g.nav.nodes[a[0]].distance_squared_to(center)<g.nav.nodes[b[0]].distance_squared_to(center))
		for e in edges:
			if visited.has(e[3]) or e[3] in ["","Vía urbana","Zona peatonal","Vía de servicio","Camino rural"]:continue
			var a=g.nav.nodes[e[0]]
			var b=g.nav.nodes[e[1]]
			if a.distance_to(b)*mag<20.:continue
			var label=e[3].replace("Calle ","C/ ").replace("Avenida ","Av. ").replace("Paseo ","P.º ")
			var angle=wrapf(a.direction_to(b).angle(),-PI*.5,PI*.5)
			names.append([label,(a+b)*.5,angle,a.distance_to(b)])
			visited[e[3]]=true
			if names.size()>=90:break
	var shown=0
	for entry in names:
		var loc=project(entry[1])
		if !Rect2(Vector2(24,16),size-Vector2(48,32)).has_point(loc):continue
		if _road_name(entry,loc,occupied):
			occupied.append(Rect2(loc-Vector2(72,29),Vector2(144,58)))
			shown+=1
			if shown>=24:break

func _draw():
	if !g or !g.booted:return
	var p=g.focus2()
	var viewport=Rect2(Vector2.ZERO,size)
	pickables.clear()
	var occupied=[Rect2(10,size.y-45,658,41),Rect2(10,10,148,38),Rect2(size.x-124,size.y-52,109,38),Rect2(size.x-57,4,50,53)]
	if full:
		for pin in [p,g.destination,selected_point]:
			if pin.is_finite():occupied.append(Rect2(project(pin)-Vector2.ONE*15.,Vector2.ONE*30.))
	if g.route.size()>1:
		var path=PackedVector2Array()
		path.append(project(p))
		for i in range(1,g.route.size()):path.append(project(g.route[i]))
		draw_polyline(path,INK,7. if full else 6.7,true)
		draw_polyline(path,MINT if g.waypoint!=Vector2.INF else HONEY,4.7 if full else 3.8,true)
	for place in g.nav.data.points:
		var q=Vector2(place[1],place[2])
		var loc=project(q)
		if !viewport.grow(-7.).has_point(loc):continue
		var code=place[0]
		if full and (show_layers==SHOPS and code!="garage" or show_layers==TRANSIT and code not in ["air","dock","metro","jump"]):continue
		if full and show_layers==ZONES and zoom<3.12 and code not in ["garage","air","dock"]:continue
		if full and show_layers==ZONES and zoom<1.82 and code=="garage":continue
		if full and show_layers in [TAPES,PLACES]:continue
		var target_color=MINT if code=="garage" else Color("8ed8fd") if code in ["air","dock","metro"] else Color("f5dabd")
		if code=="clinic":target_color=Color("78e6c6")
		elif code=="retail":target_color=HONEY
		elif code=="bridge":target_color=Color("a8d7f0")
		dot(loc,9 if full else 8,INK)
		symbol({"metro":"travel","dock":"pin","jump":"flag"}.get(code,code),loc,6 if full else 5.56,target_color)
		if full:
			pickables.append([loc,q,place[3]])
			occupied.append(Rect2(loc-Vector2(9,9),Vector2(18,18)))
			if zoom>6 or show_layers in [SHOPS,TRANSIT]:
				label_text(place[3],loc+Vector2(0,-20),bold,13,PAPER,occupied)
	if full and show_layers==PLACES:_places(occupied,viewport)
	for entry in g.jobs.badges:
		if g.jobs.collected.has(entry[2]) or full and show_layers!=TAPES:continue
		var point=project(entry[0])
		if !viewport.grow(-7.).has_point(point):continue
		dot(point,9,INK)
		symbol("badge",point,6.8,CORAL)
		if full:pickables.append([point,entry[0],"Casete de "+entry[1]])
	if full:
		var titles=g.nav.data.areas.duplicate()
		if g.nav.zones.has(selected_area):titles.push_front(g.nav.zones[selected_area])
		for j in titles.size():
			if show_layers==PLACES:break
			var z=titles[j]
			if j>0 and z[0]==selected_area:continue
			if zoom<=1.55 and j>0 and z[0] in ["kelvinator","adaro","roson","mezquitas","ampliacion","casar"]:continue
			var q=Vector2(z[2],z[3])
			var loc=project(q)
			if not viewport.grow(20.).has_point(loc):continue
			if show_layers!=0 and j!=0 and zoom<2.8:continue
			var label={"andalucia":"A. E. Andalucía","cla":"CLA","kelvinator":"Kelvinator","ampliacion":"Los Olivos II"}.get(z[0],z[1])
			var face=BLOCK if zoom<3.2 else bold
			var fs=14 if zoom<1.65 else 16 if zoom<3.2 else 17
			if show_layers!=0:fs-=2
			var c=HONEY if selected_area==z[0] else PAPER if show_layers==0 else LIGHT
			if j==0 or loc.distance_to(project(p))<15.:loc.y-=42 if zoom>5.5 else 23
			if label_text(label.to_upper(),loc,face,fs,c,occupied,j==0 and zoom<5.5) and show_layers==0:
				pickables.append([loc,q,label])
		if show_layers==ZONES:_park_names(occupied)
		if zoom>5.5:_streets(occupied)
		if selected_point!=Vector2.INF:
			var q=project(selected_point)
			draw_arc(q,14.,0.,TAU,32,MINT,2.,true)
			dot(q,4,MINT)
	else:
		for v in g.traffic.nearby:
			if v==g.vehicle:continue
			var pos=project(v.flat())
			if !viewport.grow(-4.).has_point(pos):continue
			if v.role=="patrol":dot(pos,4.,CORAL if sin(g.time*11.)>0 else BLUE)
			elif v.owned:dot(pos,3.,MINT)
			elif v.role=="traffic":dot(pos,1.98,Color("d9e3ea"))
	if g.destination!=Vector2.INF:
		var q=project(g.destination)
		if !full:q=q.clamp(Vector2.ONE*9.,size-Vector2.ONE*9.)
		var col=MINT if g.waypoint!=Vector2.INF else HONEY
		dot(q,9,INK)
		dot(q,6,col)
		dot(q,2,INK)
		if full:pickables.append([q,g.destination,marker_title()])
	var avatar=project(p)
	var heading=turn-(g.vehicle.rotation.y if g.vehicle else g.camera.yaw)
	draw_arc(avatar,14.+sin(animation_time*3.),0.,TAU,32,ink(MINT,.37),1.75,true)
	triangle(avatar,13.7,heading,INK)
	triangle(avatar,10.64,heading,PAPER)
	triangle(avatar,5.53,heading,MINT)
	if full:
		panel(15,14,144,32,Color("061525dc"),6.)
		txt("VISTA AÉREA" if aerial else "CALLEJERO",29,36,16,MINT,BLOCK)
		panel(size.x-119,size.y-48,103,34,Color("061525ce"),6)
		panel(15,size.y-33,633 if aerial else 358,23,Color("061525dc"),4)
		txt("© OpenStreetMap contributors  ·  openstreetmap.org/copyright"+("   /   Obra derivada de PNOA 2026 · CC BY 4.0 scne.es" if aerial else ""),23,size.y-17,12,PAPER,bold)
		var len_scale=10.*mag
		for metres in [1000.,500.,250.,100.,50.,25.,20.]:
			if metres*mag<=82.:
				len_scale=metres*mag
				break
		line(Vector2(size.x-108,size.y-25),Vector2(size.x-108+minf(len_scale,82.),size.y-25),PAPER,2.)
		txt(fmt_dist(minf(len_scale,82.)/mag),size.x-26,size.y-29,13,PAPER,BLOCK,2)
		dot(Vector2(size.x-30,29),18.,INK)
		triangle(Vector2(size.x-30,28),12.,0.,PAPER)
	else:
		draw_rect(viewport,Color("cbe4ed49"),false,2.)
		var north=Vector2.UP.rotated(turn)
		var where=size*.5+north*Vector2(size.x*.44,size.y*.41)
		dot(where,10.,NIGHT)
		txt("N",where.x,where.y+4.4,13,PAPER,BLOCK,1)
