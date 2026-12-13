extends "res://game/canvas.gd"
## Both the dashboard and the full map use world coordinates in metres.
const FULL=Rect2(410,144,974,593)
const MINI=Rect2(44,562,259,155)
const LAND=Color("17323b")
const CITY=Color("253e4a")
const ASPHALT=Color("708394")
const AVENUE=Color("b1bdc4")
const BLOCK_COLOUR=Color("304750")
const PARK=Color("366758")
const RIVER=Color("277b99")
const OFFSETS={"centro":Vector2(-45,-2),"alhondiga":Vector2(-16,6),"juan":Vector2(12,2),
	"margas":Vector2(-18,1),"norte":Vector2(-11,-9),"casar":Vector2(22,4),"marcos":Vector2(-12,2),
	"andalucia":Vector2(9,8),"olivos":Vector2(-4,-6),"mezquitas":Vector2(-12,2),
	"bercial":Vector2(-21,-14),"isidro":Vector2(-10,6),"buena":Vector2(-14,0),
	"sector":Vector2(5,-3),"carpet":Vector2(-18,6),"lomo":Vector2(15,-3),
	"kelvinator":Vector2(-5,5),"roson":Vector2(-43,6),"prado":Vector2(-8,-4),
	"adaro":Vector2(7,-2),"salobral":Vector2(-18,-16),"ampliacion":Vector2(12,-5)}
var full:=false
var center=Vector2.ZERO
var mag:=1.
var turn:=0.
var zoom:=1.
var selected_point=Vector2.INF
var selected_name:=""
var selected_area:=""
var show_layers:=0
var drag:=false
var moved:=false
var drag_start:Vector2
var center_start:Vector2
var previous:=Vector2.INF
var pickables=[]
var cached=[]
var animation_time:=0.

func setup(game):
	initialize(game)
	set_anchors_preset(Control.PRESET_TOP_LEFT)
	clip_contents=true
	for i in range(-1130,1441,14):cached.append(Vector2(g.nav.river(i),i))

func use(big:bool):
	full=big
	visible=true
	var rect=FULL if big else MINI
	position=rect.position
	size=rect.size
	if big:
		center=Vector2(390,140)
		mag=.217
		zoom=1.
		turn=0.
		drag=false
		show_layers=0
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
	else:mag=.217*zoom
	queue_redraw()

func project(v:Vector2)->Vector2:
	return (v-center).rotated(turn)*mag+size*Vector2(.5,.5 if full else .596)
func unproject(p:Vector2)->Vector2:
	return center+((p-size*.5)/mag).rotated(-turn)
func over_map(v:Vector2):
	return Rect2(position,size).has_point(v)
func zoom_in(factor:float,local:Vector2):
	var before=unproject(local)
	zoom=clampf(zoom*factor,1.,7.1)
	mag=zoom*.217
	center+=(before-unproject(local))
	if zoom<=1.:center=Vector2(390,140)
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

func rect_world(r:Rect2,c:Color):
	var a=project(r.position)
	var b=project(r.end)
	if full:
		var visible_rect=Rect2(a,b-a).abs()
		if visible_rect.intersects(Rect2(Vector2.ZERO,size)):
			draw_rect(visible_rect,c)
	else:
		var pts=PackedVector2Array([a,project(Vector2(r.end.x,r.position.y)),b,project(Vector2(r.position.x,r.end.y))])
		draw_colored_polygon(pts,c)

func _draw():
	if !g or !g.booted:return
	var p=g.focus2()
	var viewport=Rect2(Vector2.ZERO,size)
	pickables.clear()
	draw_rect(viewport,LAND)
	var range_view=size.length()*.68/mag
	if full:
		for i in range(0,20):bg(i*58,0,1,size.y,Color("598f9822"))
		for i in range(0,16):bg(0,i*58,size.x,1,Color("598f9822"))
	if full or absf(center.x-1379.)<range_view+110.:
		var water_line=PackedVector2Array()
		for q in cached:water_line.append(project(q))
		draw_polyline(water_line,Color("284f49"),83*mag,true)
		draw_polyline(water_line,RIVER,64*mag,true)
	for block in g.nav.data.blocks:
		if !full and center.distance_to(Vector2(block[0],block[1]))>range_view+170:continue
		var area=Rect2(block[0],block[1],block[2]-block[0],block[3]-block[1])
		var col=Color("334651") if g.nav.zones[block[4]][5]=="factory" else CITY
		rect_world(area,col)
		if full and zoom>2. or !full:
			rect_world(area.grow(-14.),BLOCK_COLOUR)
			rect_world(area.grow(-29.),CITY)
	for pk in g.nav.data.parks:
		rect_world(Rect2(pk[0]-pk[2]*.5,pk[1]-pk[3]*.5,pk[2],pk[3]),PARK)
	dot(project(g.nav.hill),mag*113.,PARK)
	rect_world(g.nav.airfield,Color("344c50"))
	rect_world(Rect2(178,379,56,475),Color("647686"))
	rect_world(Rect2(204,389,4,451),AVENUE)
	rect_world(Rect2(18,-30,65,41),Color("645a51"))
	rect_world(Rect2(11,-764,78,94),PARK)
	var roads=[]
	for e in g.nav.data.edges:
		var a=g.nav.nodes[int(e[0])]
		var b=g.nav.nodes[int(e[1])]
		if !full and center.distance_to(a.lerp(b,.5))>range_view+a.distance_to(b)*.5:continue
		var point=project(a)
		var dest=project(b)
		var box=Rect2(point,dest-point).abs().grow(13.)
		if box.intersects(viewport):roads.append([point,dest,maxf((e[2]*1.24)*mag,1.5),e[2]>8.])
	for r in roads:line(r[0],r[1],Color("0d2832"),r[2]+2.25*mag)
	for r in roads:line(r[0],r[1],AVENUE if r[3] else ASPHALT,r[2])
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
		if full and (show_layers==1 and code!="garage" or show_layers==2 and code not in ["air","dock","metro","jump"]):continue
		if full and show_layers==0 and zoom<1.6 and code not in ["garage","air","dock"]:continue
		if full and show_layers==3:continue
		var target_color=MINT if code=="garage" else Color("8ed8fd") if code in ["air","dock","metro"] else Color("f5dabd")
		dot(loc,9 if full else 8,INK)
		symbol({"metro":"travel","dock":"pin","jump":"flag"}.get(code,code),loc,6 if full else 5.56,target_color)
		if full:
			pickables.append([loc,q,place[3]])
			if zoom>3 or show_layers in [1,2]:txt(place[3],loc.x+11,loc.y+4,13,PAPER,bold,0,-1.,3)
	for entry in g.jobs.badges:
		if g.jobs.collected.has(entry[2]) or full and show_layers!=3:continue
		var point=project(entry[0])
		if !viewport.grow(-7.).has_point(point):continue
		dot(point,9,INK)
		symbol("badge",point,6.8,CORAL)
		if full:pickables.append([point,entry[0],"Casete de "+entry[1]])
	if full:
		for z in g.nav.data.areas:
			var q=Vector2(z[2],z[3])
			var loc=project(q)+OFFSETS.get(z[0],Vector2.ZERO)
			if !viewport.grow(26.).has_point(loc):continue
			var label={"andalucia":"A. E. Andalucía","cla":"CLA","kelvinator":"Kelvinator","ampliacion":"Los Olivos II"}.get(z[0],z[1])
			var face=BLOCK if zoom<1.9 else bold
			var fs=15 if zoom<1.9 else 17
			if show_layers!=0:fs-=2
			var c=HONEY if selected_area==z[0] else PAPER if show_layers==0 else LIGHT
			txt(label.to_upper(),loc.x,loc.y+5,fs,c,face,1,-1.,4)
			if show_layers==0:pickables.append([loc,q,label])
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
		txt("GETAFE  ·  M-45",29,36,16,MINT,BLOCK)
		panel(size.x-119,size.y-48,103,34,Color("061525ce"),6)
		var len_scale=(100. if mag>.6 else 200.)*mag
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
