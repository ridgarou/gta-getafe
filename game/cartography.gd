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
var previous := Vector2.INF
var previous_mode := -1
var previous_scale := 0.
var previous_radius := 0.
const GRID:=256.
const GREENS:={"park":Color("306354"),"garden":Color("305747"),"pitch":Color("48766b")}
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
		if GREENS.has(entry[0]) and Geometry2D.triangulate_polygon(points).is_empty():continue
		chart.g.nav._distribute(cells,rect,GRID,features.size())
		features.append([entry[0],points,rect])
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

func _outdoors(items:Array,mag:float):
	for item in items:
		var kind=item[0]
		if !GREENS.has(kind) or item[2].get_area()*mag*mag<41.:continue
		draw_colored_polygon(item[1],GREENS[kind])
		if kind=="pitch":
			var border=item[1].duplicate()
			border.append(border[0])
			draw_polyline(border,Color("c9e6d681"),.91/mag,true)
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
			if page==0:
				var factor=chart.PAGES[0].get_size()/area.size
				draw_texture_rect_region(chart.PAGES[0],nav.airfield,Rect2((nav.airfield.position-bounds.position)*factor,nav.airfield.size*factor),Color(1.,1.,1.,.66))
		else:draw_texture_rect(chart.PAGES[page],area,false)
	var mag=previous_scale
	if aerial and mag>.35 and CENTRE.intersects(region):
		_load_closeup()
		if photo:draw_texture_rect(photo,CENTRE,false,Color(.88,.93,.97,clampf((mag-.35)*4.,0.,1.)))
	if mag<.36:return
	var edges=nav.near_edges(previous,previous_radius)
	var details=[]
	if !aerial and mag>.73:
		if chart.full:
			details=_nearby(region)
			_outdoors(details,mag)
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
		if chart.full:_stripes(details,mag)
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
				var height=row[1]
				draw_colored_polygon(poly,BUILDINGS[2 if height>19. else 1 if height>10. else 0])
				var outline=poly.duplicate()
				outline.append(poly[0])
				draw_polyline(outline,Color("1a3043cf"),1.15/mag,mag>1.44)
	for shore in nav.lakes:
		if !Geometry2D.triangulate_polygon(shore).is_empty():draw_colored_polygon(shore,WATER)
