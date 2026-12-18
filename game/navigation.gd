extends RefCounted
## Planar street graph, polygonal buildings and terrain in local metres.
const BIN := 32.0
const EDGE_BIN := 128.0
var data: Dictionary
var nodes := PackedVector2Array()
var star := AStar2D.new()
var neighbors := []
var lanes := {}
var zones := {}
var bins := {}
var roads := {}
var districts := {}
var bounds: Rect2
var ramps := []
var hill: Vector2
var ground_area: Rect2
var spacing:=5.
var columns:=0
var elevations:=PackedFloat32Array()
var plaza := Rect2(-108,-92,48,55)
var airfield: Rect2
var sport: Vector2
var spawn: Vector2
var last_normal := Vector2.ZERO
var river := Curve2D.new()
var water_bounds: Rect2
var water_cells := {}
var lakes := []
var lake_bounds := Rect2()
var bank := 19.
var docks := []
var bridges := []
var _all_roads := []
var _river_length := 0.

func vec(a:Array)->Vector2:
	return Vector2(a[0],a[1])

func box(a:Array)->Rect2:
	return Rect2(a[0],a[1],a[2]-a[0],a[3]-a[1])

func build(source:Dictionary):
	data=source
	bounds=box(data.bounds)
	airfield=box(data.airfield)
	hill=vec(data.hill)
	columns=int(data.terrain.width)
	spacing=data.terrain.spacing
	ground_area=Rect2(vec(data.terrain.origin),Vector2.ONE*spacing*(columns-1))
	elevations=PackedFloat32Array(data.terrain.cm)
	for i in elevations.size():elevations[i]*=.01
	sport=vec(data.sport)
	spawn=vec(data.spawn)
	bank=data.bank
	star.reserve_space(data.nodes.size()+4)
	for r in data.areas:zones[r[0]]=r
	for v in data.nodes:
		var p = vec(v)
		star.add_point(nodes.size(),p)
		nodes.append(p)
		neighbors.append([])
	for row in data.edges:
		var a=int(row[0])
		var z=int(row[1])
		star.connect_points(a,z)
		neighbors[a].append(z)
		neighbors[z].append(a)
		lanes[Vector2i(a,z)]=row
		lanes[Vector2i(z,a)]=row
		var r = Rect2(nodes[a],nodes[z]-nodes[a]).abs()
		_distribute(roads,r,EDGE_BIN,row)
		_all_roads.append(row)
	for h in data.polygons:
		var poly:=PackedVector2Array()
		var r:=Rect2(Vector2(h[0][0],h[0][1]),Vector2.ZERO)
		for j in range(0,h[0].size(),2):
			var q=Vector2(h[0][j],h[0][j+1])
			poly.append(q)
			r=r.expand(q)
		_distribute(bins,r.grow(7.),BIN,[r,float(h[1]),poly])
	for key in data.districts:
		var poly:=PackedVector2Array()
		for q in data.districts[key]:poly.append(vec(q))
		districts[key]=poly
	for ramp in data.ramps:ramps.append(Vector3(ramp[0],ramp[1],ramp[2]))
	for br in data.bridges:bridges.append([vec(br),Vector2(br[2],br[3]),br[4]])
	for dock in data.docks:docks.append([vec(dock[0]),vec(dock[1]),dock[2]])
	water_bounds=Rect2(vec(data.river[0]),Vector2.ZERO)
	river.bake_interval=3.
	for p in data.river:
		var point:=vec(p)
		river.add_point(point)
		water_bounds=water_bounds.expand(point)
	water_bounds=water_bounds.grow(50.)
	_river_length=river.get_baked_length()
	# Shortlist river sections for the thousands of proximity queries made by traffic.
	# Long-distance GPS searches still use the full curve.
	for i in range(1,river.point_count):
		var a=river.get_point_position(i-1)
		var b=river.get_point_position(i)
		_distribute(water_cells,Rect2(a,b-a).abs().grow(bank+2.),64.,[a,b])
	for area_data in data.get("lakes",[]):
		var shore:=PackedVector2Array()
		for q in area_data:shore.append(vec(q))
		if shore.size()<3:continue
		if lakes.is_empty():lake_bounds=Rect2(shore[0],Vector2.ZERO)
		for p in shore:lake_bounds=lake_bounds.expand(p)
		lakes.append(shore)
	lake_bounds=lake_bounds.grow(1.)

func _distribute(dict:Dictionary,r:Rect2,size:float,value):
	for x in range(floori(r.position.x/size),floori(r.end.x/size)+1):
		for z in range(floori(r.position.y/size),floori(r.end.y/size)+1):
			var k=Vector2i(x,z)
			if not dict.has(k):dict[k]=[]
			dict[k].append(value)

func area(p:Vector2)->Array:
	if airfield.has_point(p):return zones.base
	if p.distance_to(hill)<251:return zones.cerro
	var best:float=INF
	var found=[]
	for z in data.areas:
		var ds=p.distance_squared_to(Vector2(z[2],z[3]))
		if ds<best:
			best=ds
			found=z
	# Some places are subdistricts inside a larger mapped neighbourhood.
	if best<222.*222. or (not districts.has(found[0]) and best<438.*438.):return found
	for key in districts:
		if Geometry2D.is_point_in_polygon(p,districts[key]):return zones[key]
	return found

func near_edges(p:Vector2,radius:float)->Array:
	var result={}
	var a=Vector2i(((p-Vector2.ONE*radius)/EDGE_BIN).floor())
	var b=Vector2i(((p+Vector2.ONE*radius)/EDGE_BIN).floor())
	for x in range(a.x,b.x+1):
		for y in range(a.y,b.y+1):
			for e in roads.get(Vector2i(x,y),[]):
				var key=Vector2i(e[0],e[1])
				if result.has(key):continue
				var q=Geometry2D.get_closest_point_to_segment(p,nodes[key.x],nodes[key.y])
				if p.distance_squared_to(q)<=radius*radius:result[key]=e
	return result.values()

func near_street(p:Vector2)->Dictionary:
	var best=INF
	var closest:Vector2
	var item:Array
	var center=Vector2i((p/EDGE_BIN).floor())
	for ring in range(64):
		for x in range(center.x-ring,center.x+ring+1):
			for y in range(center.y-ring,center.y+ring+1):
				if maxi(absi(center.x-x),absi(center.y-y))!=ring:continue
				for e in roads.get(Vector2i(x,y),[]):
					var q=Geometry2D.get_closest_point_to_segment(p,nodes[int(e[0])],nodes[int(e[1])])
					var ds=p.distance_squared_to(q)
					if ds<best:
						best=ds
						item=e
						closest=q
		if best<=(ring*EDGE_BIN)**2:break
	if item.is_empty():return {"p":nodes[0],"a":0,"b":neighbors[0][0],"name":"Getafe","width":3.,"d":INF,"kind":0}
	return {"p":closest,"a":int(item[0]),"b":int(item[1]),"name":item[3],"width":item[2],"d":sqrt(best),"kind":int(item[4])}

func direction(a:int,b:int)->Vector2:
	return nodes[a].direction_to(nodes[b])

func lane(a:int,b:int)->Vector2:
	var e=lanes[Vector2i(a,b)]
	var w=float(e[2])
	var d=direction(a,b)
	var offset=minf(w*.49,maxf(0.,w-1.42))
	if e[4]==3:offset=0.
	elif e[4] in [1.,4.]:offset=w*.31
	elif e[5]==1:offset=maxf(0.,(w-4.)*.52)
	return Vector2(-d.y,d.x)*offset

func path(p:Vector2,goal:Vector2,fly:=false)->PackedVector2Array:
	var pts:=PackedVector2Array([p])
	if fly or p.distance_to(goal)<15.:
		pts.append(goal)
		return pts
	var start=near_street(p)
	var end=near_street(goal)
	# Project both endpoints onto their edges, then let A* choose the
	# best direction at both ends in a single search.
	if start.a==end.a and start.b==end.b:
		pts.append(start.p)
	else:
		var a=nodes.size()
		var b=a+1
		star.add_point(a,start.p)
		star.add_point(b,end.p)
		star.connect_points(a,start.a)
		star.connect_points(a,start.b)
		star.connect_points(b,end.a)
		star.connect_points(b,end.b)
		var mid=star.get_point_path(a,b)
		star.remove_point(b)
		star.remove_point(a)
		for point in mid:
			if point.distance_to(pts[-1])>.4:pts.append(point)
	if end.p.distance_to(pts[-1])>.4:pts.append(end.p)
	if goal.distance_to(pts[-1])>.4:pts.append(goal)
	return pts

func route_length(points:PackedVector2Array)->float:
	var amount=0.
	for i in range(1,points.size()):amount+=points[i-1].distance_to(points[i])
	return amount

func river_point(p:Vector2)->Vector2:
	return river.get_closest_point(p)

func river_path(p:Vector2,goal:Vector2)->PackedVector2Array:
	var a=river.get_closest_offset(p)
	var b=river.get_closest_offset(goal)
	var steps=ceili(absf(b-a)/17.)
	var pts=PackedVector2Array([p])
	for i in range(1,steps):
		pts.append(river.sample_baked(lerpf(a,b,float(i)/steps)))
	pts.append(goal)
	return pts

func tangent(p:Vector2)->Vector2:
	var s=river.get_closest_offset(p)
	return river.sample_baked(maxf(s-5.,0.)).direction_to(river.sample_baked(minf(s+5.,_river_length)))

func on_bridge(p:Vector2)->bool:
	return bridge_height(p)>.19

func bridge_height(p:Vector2)->float:
	if p.x<7400. or p.x>9600.:return -1.
	for br in bridges:
		var d:Vector2=p-br[0]
		var along=absf(d.dot(br[1]))
		if along<91. and absf(d.cross(br[1]))<br[2]:
			return .074+clampf((91.-along)/53.,0.,1.)*6.354
	return -1.

func on_pier(p:Vector2)->bool:
	for dock in docks:
		var d:Vector2=p-dock[0]
		var depth=d.dot(dock[1])
		if depth>=12.91 and depth<35 and absf(d.cross(dock[1]))<=2.96:return true
	return false

func in_lake(p:Vector2)->bool:
	if !lake_bounds.has_point(p):return false
	for border in lakes:
		if Geometry2D.is_point_in_polygon(p,border):return true
	return false

func in_channel(p:Vector2)->bool:
	if !water_bounds.has_point(p):return false
	var radius_squared=(bank-.37)**2
	for section in water_cells.get(Vector2i((p/64.).floor()),[]):
		if p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p,section[0],section[1]))<radius_squared:
			return true
	return false

func in_water(p:Vector2)->bool:
	if lake_bounds.has_point(p):return in_lake(p)
	return in_channel(p) and !on_bridge(p) and !on_pier(p)

func lake_contact(p:Vector2,radius:float)->Vector2:
	for border in lakes:
		if !Geometry2D.is_point_in_polygon(p,border):continue
		var point=p
		var best=INF
		for i in border.size():
			var contact=Geometry2D.get_closest_point_to_segment(p,border[i-1],border[i])
			var d=p.distance_squared_to(contact)
			if d<best:
				best=d
				point=contact
		return point+p.direction_to(point)*(radius+.01)
	return p

func ramp_height(p:Vector2)->float:
	if not airfield.has_point(p):return -1.
	for r in ramps:
		if absf(p.x-r.x)<5.51 and absf(p.y-r.y)<8.05:
			return .125+((p.y-r.y)*r.z+8.)*.191
	return -1.

func relief(p:Vector2)->float:
	if !ground_area.has_point(p):return 0.
	var q=(p-ground_area.position)/spacing
	var i=mini(columns-2,int(q.x))
	var j=mini(columns-2,int(q.y))
	var n=i+j*columns
	var u=q.x-i
	var v=q.y-j
	if u+v<=1.:
		return elevations[n]*(1.-u-v)+elevations[n+1]*u+elevations[n+columns]*v
	return elevations[n+columns+1]*(u+v-1.)+elevations[n+columns]*(1.-u)+elevations[n+1]*(1.-v)

func grade(p:Vector2,d:Vector2,span:float)->float:
	var f=d*(span*.5)
	return atan((relief(p+f)-relief(p-f))/span)

func ground(p:Vector2)->float:
	if airfield.has_point(p):return maxf(.109,ramp_height(p))
	if ground_area.has_point(p):return relief(p)+.067
	if plaza.has_point(p):return .082
	if water_bounds.has_point(p):
		var deck=bridge_height(p)
		if deck>=0:return deck
		if on_pier(p):return .36
		if in_channel(p):return .034
	if lake_bounds.has_point(p) and in_lake(p):return .034
	return .062

func roof_at(p:Vector2)->float:
	var h=ground(p)
	for row in bins.get(Vector2i((p/BIN).floor()),[]):
		if row[0].has_point(p) and Geometry2D.is_point_in_polygon(p,row[2]):h=maxf(h,row[1])
	return h

func resolve(p:Vector2,radius:float,bottom:float,allow_water:=false,_car:=false)->Vector2:
	var start=p
	p=p.clamp(bounds.position+Vector2.ONE*radius,bounds.end-Vector2.ONE*radius)
	for item in bins.get(Vector2i((p/BIN).floor()),[]):
		if item[1]<=bottom+.26:continue
		var rect:Rect2=item[0]
		if not rect.grow(radius).has_point(p):continue
		var poly:PackedVector2Array=item[2]
		var inside=Geometry2D.is_point_in_polygon(p,poly)
		var d=INF
		var contact:Vector2
		for i in poly.size():
			var q=Geometry2D.get_closest_point_to_segment(p,poly[i-1],poly[i])
			var ds=q.distance_squared_to(p)
			if ds<d:
				d=ds
				contact=q
		if not inside and d>=radius*radius:continue
		var axis=contact.direction_to(p)
		if d<.0000001:axis=rect.get_center().direction_to(contact)
		elif inside:axis=-axis
		p=contact+axis*(radius+.001)
	if not allow_water and bottom<2. and lake_bounds.has_point(p):
		p=lake_contact(p,radius)
	elif not allow_water and bottom<2. and in_water(p):
		var center=river_point(p)
		var normal=center.direction_to(p)
		if normal.is_zero_approx():normal=tangent(p).orthogonal()
		p=center+normal*(bank+radius)
	last_normal=start.direction_to(p)
	return p

func free_site(p:Vector2,radius:=1.4)->bool:
	return p.distance_squared_to(resolve(p,radius,ground(p)))<.001

func line_clear(a:Vector2,b:Vector2,y:float=1.5)->bool:
	var count=ceili(a.distance_to(b)/2.)
	for i in range(1,count):
		var p=a.lerp(b,float(i)/float(count))
		if roof_at(p)>y:return false
	return true

func camera_point(pivot:Vector3,wanted:Vector3)->Vector3:
	var d = pivot.distance_to(wanted)
	var steps=ceili(d/.25)
	var valid=pivot
	for step in range(1,steps+1):
		var q=pivot.lerp(wanted,float(step)/steps)
		var v=Vector2(q.x,q.z)
		var bad=false
		for row in bins.get(Vector2i((v/BIN).floor()),[]):
			if row[1]<q.y-.2:continue
			if row[0].has_point(v) and Geometry2D.is_point_in_polygon(v,row[2]):
				bad=true
				break
		if bad:break
		valid=q
	var p2=Vector2(pivot.x,pivot.z)
	var below=pivot.y<5.4 and in_channel(p2)
	var edge=Vector2(valid.x,valid.z)
	if below and bridge_height(edge)>1.:
		valid.y=clampf(valid.y,.4,bridge_height(edge)-1.2)
	else:valid.y=maxf(valid.y,ground(edge)+.39)
	return valid
