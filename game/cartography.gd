extends Node2D
## Draw real street widths and footprints in world coordinates. CanvasItem
## retains the geometry while the camera scrolls or rotates inside the margin.
const CENTRE := Rect2(-576,-944,1280,1280)
const ASPHALT := [Color("92a6b0"),Color("6b8795"),Color("e1c298"),Color("b99777"),Color("667c69")]
const BUILDINGS := [Color("445e6f"),Color("4c687a"),Color("587689")]
const WATER := Color("3285a1")
const MARGIN := 103.
var chart
var photo:ImageTexture
# On-disk JPEG tiles in decreasing metres per pixel. The small headers live in
# memory. Decode and retain only tiles near the currently visible aerial view.
const ZOOM_PACK="res://world/zoom.k13"
var index_tiles:=[]
var tile_textures:={}
var tile_file:FileAccess
var previous := Vector2.INF
var previous_mode := -1
var previous_scale := 0.
var previous_radius := 0.
const GRID:=256.
const SURFACES:={
	"field":Color("27443e"),"plot":Color("3a4950"),"business":Color("344958"),
	"campus":Color("41505a"),"park":Color("306354"),"garden":Color("305747"),
	"carpark":Color("425963"),"square":Color("53666b"),"pitch":Color("48766b"),
	"play":Color("89755a"),"water":Color("3285a1")
}
const VECTOR_SCALE:=1.29
var layers:={}
var parks:=[]
var features:=[]
var cells:={}
var mapped:=false

func setup(owner_chart):
	chart=owner_chart
	show_behind_parent=true
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func sync():
	position=chart.project(Vector2.ZERO)
	rotation=chart.turn
	scale=Vector2.ONE*chart.mag
	var mode=0 if !chart.full else 1 if chart.aerial else 2
	var radius=chart.size.length()*(.56 if chart.full else .66)/chart.mag
	if previous_mode==mode and (previous_scale==chart.mag or !chart.full and absf(previous_scale-chart.mag)<previous_scale*.097) and previous.distance_to(chart.center)*chart.mag<MARGIN:return
	previous=chart.center
	previous_radius=radius+MARGIN/chart.mag
	if mode!=1 or chart.mag<.55:tile_textures.clear()
	previous_mode=mode
	previous_scale=chart.mag
	queue_redraw()

func load_places():
	if !layers.is_empty() or mapped:return
	layers=JSON.parse_string(FileAccess.get_file_as_string("res://world/detail.json"))
	parks=layers.parks

func _index_details():
	if mapped:return
	load_places()
	for entry in layers.features:
		var points=PackedVector2Array()
		var xy=entry[1]
		var rect=Rect2(Vector2(xy[0],xy[1]),Vector2.ZERO)
		for j in range(0,xy.size(),2):
			var p=Vector2(xy[j],xy[j+1])
			points.append(p)
			rect=rect.expand(p)
		if SURFACES.has(entry[0]) and Geometry2D.triangulate_polygon(points).is_empty():continue
		chart.g.nav._distribute(cells,rect,GRID,features.size())
		features.append([entry[0],points,rect])
	for row in chart.g.nav.data.get("boundaries",[]):
		var kind=int(row[7])
		if kind==0:continue
		var a=Vector2(row[0],row[1])
		var b=Vector2(row[2],row[3])
		var rect=Rect2(a,b-a).abs().grow(.61)
		chart.g.nav._distribute(cells,rect,GRID,features.size())
		features.append(["boundary",a,rect,b,kind])
	for row in chart.g.nav.data.get("decks",[]):
		var a=Vector2(row[0],row[2])
		var b=Vector2(row[3],row[5])
		var rect=Rect2(a,b-a).abs().grow(row[6])
		chart.g.nav._distribute(cells,rect,GRID,features.size())
		features.append(["span",a,rect,b,row[6],int(row[7])])
	for row in chart.g.nav.data.get("islands",[]):
		var c=Vector2(row[0],row[1])
		var r=float(row[2])
		var rect=Rect2(c-Vector2.ONE*r,Vector2.ONE*2.*r)
		chart.g.nav._distribute(cells,rect,GRID,features.size())
		features.append(["island",c,rect,r])
	for row in layers.stripes:
		var center=Vector2(row[0],row[1])
		var rect=Rect2(center-Vector2.ONE*9.,Vector2.ONE*18.)
		chart.g.nav._distribute(cells,rect,GRID,features.size())
		features.append(["zebra",center,rect,Vector2(row[2],row[3]),row[4]])
	layers.clear()
	mapped=true

func _nearby(region:Rect2)->Array:
	_index_details()
	var visible_items=[]
	var seen={}
	var lo=Vector2i((region.position/GRID).floor())
	var hi=Vector2i((region.end/GRID).floor())
	for x in range(lo.x,hi.x+1):
		for z in range(lo.y,hi.y+1):
			for i in cells.get(Vector2i(x,z),[]):
				if seen.has(i):continue
				seen[i]=true
				if region.intersects(features[i][2]):visible_items.append(features[i])
	return visible_items

# Replace the coarse overview at block scale. Paint parcels before paths and
# buildings, with small sports, play and water areas above their parent park.
func _outdoors(items:Array,mag:float,region:Rect2):
	var nav=chart.g.nav
	var groups:={}
	for item in items:
		var kind=item[0]
		if !SURFACES.has(kind) or item[2].get_area()*mag*mag<41.:continue
		if !groups.has(kind):groups[kind]=[]
		groups[kind].append(item[1])
	for kind in SURFACES:
		if !groups.has(kind):continue
		for polygon in groups[kind]:
			draw_colored_polygon(polygon,SURFACES[kind])
			if kind not in ["pitch","play","square","carpark","campus","plot"]:continue
			var border=polygon.duplicate()
			border.append(border[0])
			draw_polyline(border,Color("c9e6d681") if kind=="pitch" else Color("b0c1bf44"),.91/mag,true)
	if mag>=VECTOR_SCALE:
		if region.intersects(nav.water_bounds):
			var river=PackedVector2Array()
			for i in nav.river.point_count:river.append(nav.river.get_point_position(i))
			draw_polyline(river,Color("316359"),78.,true)
			draw_polyline(river,WATER,nav.bank*2.,true)
		if region.intersects(nav.airfield):
			draw_rect(nav.airfield,Color("324d52"))
			draw_rect(Rect2(758,690,56,1660),Color("657781"))
			draw_rect(Rect2(490,1126,238,565),Color("405765"))
			draw_dashed_line(Vector2(786,703),Vector2(786,2334),Color("d0d6da"),1.8,14.)
	for item in items:
		var line=item[1]
		match item[0]:
			"rail":
				draw_polyline(line,Color("162833"),maxf(2.61,2.4/mag),true)
				draw_polyline(line,Color("9cb5bd"),maxf(1.05,1./mag),true)
				if mag>1.3:
					for i in range(1,line.size()):draw_dashed_line(line[i-1],line[i],Color("162833"),1.46,3.8)
			"bike":
				if mag>.84:draw_polyline(line,Color("5de4c8ae"),maxf(.78,1.39/mag),true)
			"walk":
				if mag>.84:draw_polyline(line,Color("cad3b38d"),maxf(.56,.92/mag),true)

# Mark elevated paths on top of through lanes. Preserve thin entrances when
# outlining fenced gardens, including the walk-in gaps in the collision data.
func _structures(items:Array,mag:float):
	for item in items:
		match item[0]:
			"island":
				var r=item[3]
				draw_circle(item[1],r,Color("98a59d"))
				draw_circle(item[1],maxf(.75,r-.76),Color("426958"))
			"boundary":
				if mag<1.46:continue
				var kind=item[4]
				var col=Color("759989") if kind in [3,4] else Color("82979e") if kind==5 else Color("798992")
				draw_line(item[1],item[3],col,maxf(.35,1.14/mag),true)
	for outline in [true,false]:
		for item in items:
			if item[0]!="span":continue
			var w=maxf(item[4],2.42/mag)
			var col=Color("18313a") if outline else Color("f6dc9e") if item[5] else Color("bfada1")
			if outline:w+=1.75/mag
			draw_line(item[1],item[3],col,w,true)
			draw_circle(item[1],w*.5,col)
			draw_circle(item[3],w*.5,col)

func _stripes(items:Array,mag:float):
	if mag<2.39:return
	for item in items:
		if item[0]!="zebra":continue
		var center=item[1]
		var along=item[3].normalized()*1.45
		var width=item[3].orthogonal()
		var n=maxi(4,roundi(width.length()*1.65))
		for j in range(n):
			var at=center+width*((2.*j+1.)/n-1.)
			draw_line(at-along,at+along,Color("f7f5ebc7"),.56,true)
		if item[4]:
			var p=center+width*1.17+along*1.35
			draw_circle(p,3.7/mag,Color("17323b"))
			draw_circle(p,2.19/mag,Color("ffd676"))

func _index_tiles():
	if tile_file or !index_tiles.is_empty():return
	tile_file=FileAccess.open(ZOOM_PACK,FileAccess.READ)
	if !tile_file or tile_file.get_buffer(4).get_string_from_ascii()!="K13A":
		push_error("Missing or invalid aerial zoom pack")
		return
	var count=tile_file.get_32()
	if count<32 or count>512:
		push_error("Invalid aerial tile count")
		return
	for i in count:
		var region=Rect2(tile_file.get_float(),tile_file.get_float(),tile_file.get_float(),tile_file.get_float())
		var pixels=tile_file.get_32()
		var offset=tile_file.get_32()
		var length=tile_file.get_32()
		if pixels<256 or length<=0 or offset+length>tile_file.get_length():
			push_error("Invalid aerial tile header")
			continue
		index_tiles.append([region,pixels,offset,length])

func _centre_tile(region:Rect2,mag:float):
	if mag<=.35 or !CENTRE.intersects(region):return
	_load_closeup()
	if photo:draw_texture_rect(photo,CENTRE,false,Color(.88,.93,.97,clampf((mag-.35)*4.,0.,1.)))

func _zoom_tiles(region:Rect2,mag:float):
	if mag<.55:
		_centre_tile(region,mag)
		return
	_index_tiles()
	var visible_tiles:={}
	# The central photo is 0.3125 m/px. Keep the finer tiles on top of it.
	var centre_done=false
	for tile in index_tiles:
		var bounds:Rect2=tile[0]
		if !centre_done and bounds.size.x/tile[1]<.3125:
			_centre_tile(region,mag)
			centre_done=true
		if !bounds.intersects(region):continue
		if tile[1]<2048 and mag<1.11:continue
		var offset=tile[2]
		if !tile_textures.has(offset):
			var raster=Image.new()
			tile_file.seek(offset)
			if raster.load_jpg_from_buffer(tile_file.get_buffer(tile[3]))!=OK:
				push_error("Cannot decode aerial tile at "+str(offset))
				continue
			raster.generate_mipmaps()
			tile_textures[offset]=ImageTexture.create_from_image(raster)
		visible_tiles[offset]=tile_textures[offset]
		var strength=clampf((mag-(.55 if tile[1]==2048 else 1.11))*3.6,0.,1.)
		draw_texture_rect(visible_tiles[offset],bounds,false,Color(.88,.93,.97,strength))
	if !centre_done:_centre_tile(region,mag)
	tile_textures=visible_tiles

func _load_closeup():
	if photo:return
	var picture=Image.new()
	if picture.load_webp_from_buffer(FileAccess.get_file_as_bytes("res://world/aerial_centre.webp"))==OK:
		picture.generate_mipmaps()
		photo=ImageTexture.create_from_image(picture)
	else:push_error("Missing aerial view of central Getafe")

func _draw():
	if !chart or !chart.g.booted:return
	var game=chart.g
	var nav=game.nav
	var bounds=nav.bounds
	var region=Rect2(previous-Vector2.ONE*previous_radius,Vector2.ONE*previous_radius*2.)
	draw_rect(region.grow(180.),chart.LAND)
	var half=Vector2(bounds.size.x*.5,bounds.size.y)
	var aerial=previous_mode==1 and game.city.aerial.size()==2
	for page in 2:
		var area=Rect2(bounds.position+Vector2.RIGHT*half.x*page,half)
		if !area.intersects(region):continue
		if aerial:
			draw_texture_rect(game.city.aerial[page],area,false,Color(.86,.91,.94))
			draw_texture_rect(chart.PAGES[page],area,false,Color(1.,1.,1.,.092))
		elif !chart.full or previous_scale<VECTOR_SCALE:draw_texture_rect(chart.PAGES[page],area,false)
		else:draw_rect(area,Color("273f4a"))
	var mag=previous_scale
	if aerial:_zoom_tiles(region,mag)
	if aerial and region.intersects(nav.airfield):
		var factor=chart.PAGES[0].get_size()/half
		draw_texture_rect_region(chart.PAGES[0],nav.airfield,Rect2((nav.airfield.position-bounds.position)*factor,nav.airfield.size*factor))
	if mag<.36:return
	var edges=nav.near_edges(previous,previous_radius)
	var details=[]
	if !aerial and mag>.73:
		if chart.full:
			details=_nearby(region)
			_outdoors(details,mag,region)
		_buildings(nav,region,mag)
	if aerial:
		# Fine, translucent lines identify traversable streets without filling
		# the photographic surface. Suppress them at house-level magnification.
		var strength=clampf(.62-mag*.26,.036,.365)
		for edge in edges:
			var a=nav.nodes[edge[0]]
			var b=nav.nodes[edge[1]]
			var w=(2.7 if edge[4]==2 else 1.53)/mag
			var col=Color("f9d99d") if edge[4]==2 else Color("f6f5e5")
			draw_line(a,b,Color(col,strength),w,true)
	else:
		_roads(nav,edges,mag)
		if chart.full:
			_stripes(details,mag)
			_structures(details,mag)
	if mag>1.17:
		for edge in edges:
			if edge[5]!=1 or edge[4] in [3.,4.]:continue
			var a=nav.nodes[edge[0]]
			var b=nav.nodes[edge[1]]
			if a.distance_to(b)*mag<39.:continue
			var at=a.lerp(b,.39)
			var dir=a.direction_to(b)/mag
			var right=dir.orthogonal()
			var c=Color("fcf4ddce") if aerial else Color("263b4ac6")
			if aerial:draw_line(at-dir*5,at+dir*6,Color("141f2777"),3.8/mag,true)
			draw_line(at-dir*5,at+dir*6,c,1.52/mag,true)
			for s in [-1,1]:draw_line(at+dir*6,at+dir+right*3.1*s,c,1.86/mag,true)

func _roads(nav,edges:Array,mag:float):
	var detailed=mag>.75
	edges.sort_custom(func(a,b):return a[2]<b[2])
	if chart.full and mag>=VECTOR_SCALE:
		# A narrow curb follows each carriageway at its physical width, so it
		# stays sharp even at maximum zoom and joins through intersections.
		for e in edges:
			if e[4] in [3.,4.]:continue
			var a=nav.nodes[e[0]]
			var b=nav.nodes[e[1]]
			var w=e[2]*2.+2.23
			var curb=Color("657d88")
			draw_line(a,b,curb,w,true)
			draw_circle(a,w*.5,curb)
			draw_circle(b,w*.5,curb)
	for pass_id in 2:
		for e in edges:
			var a=nav.nodes[e[0]]
			var b=nav.nodes[e[1]]
			var k=int(e[4])
			var w=maxf(e[2]*2.,(3.35 if k==2 else 1.64)/mag)
			var color=ASPHALT[k] if pass_id else Color("20394a")
			if !pass_id:w+=1.82/mag
			draw_line(a,b,color,w,detailed)
			if detailed or k==2:
				draw_circle(a,w*.5,color)
				draw_circle(b,w*.5,color)
	if mag>1.48:
		for e in edges:
			if e[4] not in [2.,3.]:continue
			var a=nav.nodes[e[0]]
			var b=nav.nodes[e[1]]
			draw_dashed_line(a,b,Color("f9f2d89a"),1.12/mag,4.27 if e[4]==2 else 1.33)

func _buildings(nav,region:Rect2,mag:float):
	var seen={}
	var footprints=[]
	var detailed=chart.full and mag>=VECTOR_SCALE
	var lo=Vector2i((region.position/nav.BIN).floor())
	var hi=Vector2i((region.end/nav.BIN).floor())
	for x in range(lo.x,hi.x+1):
		for z in range(lo.y,hi.y+1):
			for row in nav.bins.get(Vector2i(x,z),[]):
				var r:Rect2=row[0]
				if seen.has(r) or !region.intersects(r) or r.get_area()*mag*mag<16.:continue
				seen[r]=true
				var poly:PackedVector2Array=row[2]
				if poly.size()<3 or Geometry2D.triangulate_polygon(poly).is_empty():continue
				footprints.append(row)
				if detailed:
					var offset=Vector2(1.,1.24)*clampf(row[1]*.134,.25,3.)
					draw_colored_polygon(Transform2D(0.,offset)*poly,Color("0c1a2877"))
	for row in footprints:
		var poly:PackedVector2Array=row[2]
		var height=row[1]
		var paint=BUILDINGS[2 if height>19. else 1 if height>10. else 0]
		if detailed:paint=paint.lightened(.058 if height>4. else .017)
		draw_colored_polygon(poly,paint)
		var outline=poly.duplicate()
		outline.append(poly[0])
		draw_polyline(outline,Color("192e40cc"),1.22/mag,mag>1.44)
		if detailed and height>3. and row[0].get_area()>45.:
			var sun=Vector2(-1.,-1.).normalized()
			var sign_dir=1. if Geometry2D.is_polygon_clockwise(poly) else -1.
			for i in poly.size():
				var a=poly[i-1]
				var b=poly[i]
				var n=a.direction_to(b).orthogonal()*sign_dir
				if n.dot(sun)<.42:continue
				var inset=n*(.81/mag)
				draw_line(a-inset,b-inset,Color("bbd4dc79"),.8/mag,true)
	for shore in nav.lakes:
		if !Geometry2D.triangulate_polygon(shore).is_empty():draw_colored_polygon(shore,WATER)
