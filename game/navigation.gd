extends RefCounted
## Planar street graph, sparse collision grid and terrain queries shared by AI, player and GPS.
const BIN := 32.0
const EDGE_BIN := 148.0
var data: Dictionary
var nodes := PackedVector2Array()
var star := AStar2D.new()
var neighbors := []
var lanes := {}
var zones := {}
var bins := {}
var roads := {}
var blocks := {}
var bounds: Rect2
var ramps := []
var hill := Vector2(1081,32)
var plaza := Rect2(7,-63,86,86)
var airfield := Rect2(-197,363,745,526)
var last_normal := Vector2.ZERO

func build(source:Dictionary):
	data=source
	var b=data.bounds
	bounds=Rect2(b[0],b[1],b[2]-b[0],b[3]-b[1])
	for r in data.areas:zones[r[0]]=r
	for v in data.nodes:
		var p = Vector2(v[0],v[1])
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
		var r = Rect2(nodes[a],nodes[z]-nodes[a]).abs().grow(56)
		_distribute(roads,r,EDGE_BIN,row)
	for h in data.hits:
		var r:=Rect2(h[0],h[1],h[2]-h[0],h[3]-h[1])
		_distribute(bins,r.grow(7.),BIN,[r,float(h[4])])
	for h in data.blocks:
		var r=Rect2(h[0],h[1],h[2]-h[0],h[3]-h[1])
		_distribute(blocks,r,EDGE_BIN,[r,h[4]])
	for ramp in data.ramps:ramps.append(Vector3(ramp[0],ramp[1],ramp[2]))

func _distribute(dict:Dictionary,r:Rect2,size:float,value):
	for x in range(floori(r.position.x/size),floori(r.end.x/size)+1):
		for z in range(floori(r.position.y/size),floori(r.end.y/size)+1):
			var k=Vector2i(x,z)
			if not dict.has(k):dict[k]=[]
			dict[k].append(value)

func area(p:Vector2)->Array:
	if airfield.has_point(p):return zones.base
	if p.distance_to(hill)<169:return zones.cerro
	for b in blocks.get(Vector2i((p/EDGE_BIN).floor()),[]):
		if b[0].has_point(p):return zones[b[1]]
	var best:float=INF
	var found=[]
	for z in data.areas:
		var ds=(p.x-z[2])**2+(p.y-z[3])**2
		if ds<best:
			best=ds
			found=z
	return found

func near_street(p:Vector2)->Dictionary:
	var best=INF
	var result={}
	var group=roads.get(Vector2i((p/EDGE_BIN).floor()),data.edges)
	for e in group:
		var a:=int(e[0])
		var b:=int(e[1])
		var q=Geometry2D.get_closest_point_to_segment(p,nodes[a],nodes[b])
		var ds=p.distance_squared_to(q)
		if ds<best:
			best=ds
			result={"p":q,"a":a,"b":b,"name":e[3],"width":e[2],"d":sqrt(ds)}
	return result

func direction(a:int,b:int)->Vector2:
	return nodes[a].direction_to(nodes[b])

func lane(a:int,b:int)->Vector2:
	var d=direction(a,b)
	return Vector2(-d.y,d.x)*(3.02 if lanes[Vector2i(a,b)][2]>8 else 2.45)

func path(p:Vector2,goal:Vector2,fly:=false)->PackedVector2Array:
	var pts:=PackedVector2Array([p])
	if fly or p.distance_to(goal)<15.:
		pts.append(goal)
		return pts
	var start=near_street(p)
	var end=near_street(goal)
	pts.append(start.p)
	if start.a!=end.a or start.b!=end.b:
		# Compare the two ends of both projected edges, avoiding a U-turn to the nearest node.
		var best=INF
		var mid=PackedVector2Array()
		for a in [start.a,start.b]:
			for b in [end.a,end.b]:
				var route=star.get_point_path(a,b)
				if route.is_empty():continue
				var length=nodes[a].distance_to(start.p)+nodes[b].distance_to(end.p)
				for i in range(1,route.size()):length+=route[i].distance_to(route[i-1])
				if length<best:
					best=length
					mid=route
		for point in mid:
			if point.distance_to(pts[-1])>.4:pts.append(point)
	if end.p.distance_to(pts[-1])>.4:pts.append(end.p)
	if goal.distance_to(pts[-1])>.4:pts.append(goal)
	return pts

func route_length(points:PackedVector2Array)->float:
	var amount=0.
	for i in range(1,points.size()):amount+=points[i-1].distance_to(points[i])
	return amount

func river(z:float)->float:
	return 1379.+29.*sin(z/158.)+35.*sin(z/73.)

func on_bridge(p:Vector2)->bool:
	for z in data.bridges:
		if absf(p.y-z)<(11.25 if z in [-780.,-390.] else 8.55):return true
	return false

func bridge_height(p:Vector2)->float:
	if p.x<1260. or p.x>1490.:return -1.
	for z in data.bridges:
		var end=1490.
		var width=11.6 if z in [-780.,-390.] else 8.88
		if absf(p.y-z)<=width and p.x<=end:
			return .071+clampf(minf((p.x-1272.)/44.,(end-p.x-12.)/44.),0.,1.)*6.4
	return -1.

func in_water(p:Vector2)->bool:
	if p.x<1255 or p.x>1490:return false
	if absf(p.x-river(p.y))>32.2 or on_bridge(p):return false
	for dock in [-604.,181.,710.]:
		if absf(p.y-dock)<3.54 and absf(p.x-river(dock))>=23.:return false
	return true

func ramp_height(p:Vector2)->float:
	for r in ramps:
		if absf(p.x-r.x)<5.51 and absf(p.y-r.y)<8.05:
			return .125+((p.y-r.y)*r.z+8.)*.191
	return -1.

func ground(p:Vector2)->float:
	var h=ramp_height(p)
	if h>0:return h
	var radius=p.distance_to(hill)
	if radius<87:return clampf((87.-radius)*18./55.,0.,18.)+.027
	if plaza.has_point(p):return .147
	var deck=bridge_height(p)
	if deck>=0:return deck
	if p.x>1270. and p.x<1490. and absf(p.x-river(p.y))<34.:
		if on_bridge(p):return .07
		return -.024 if in_water(p) else .14
	if airfield.has_point(p):return .109
	# Street beds and pavements have slightly different elevations.
	var cell=Vector2i((p/EDGE_BIN).floor())
	for row in roads.get(cell,[]):
		var q=Geometry2D.get_closest_point_to_segment(p,nodes[int(row[0])],nodes[int(row[1])])
		if q.distance_squared_to(p)<row[2]*row[2]:return .056
	for block in blocks.get(cell,[]):
		if block[0].has_point(p):return .145
	return -.055

func roof_at(p:Vector2)->float:
	var h=ground(p)
	for row in bins.get(Vector2i((p/BIN).floor()),[]):
		if row[0].has_point(p):h=maxf(h,row[1])
	return h

func resolve(p:Vector2,radius:float,bottom:float,allow_water:=false,car:=false)->Vector2:
	var start=p
	p=p.clamp(bounds.position+Vector2.ONE*radius,bounds.end-Vector2.ONE*radius)
	for item in bins.get(Vector2i((p/BIN).floor()),[]):
		if item[1]<=bottom+.26:continue
		var rect:Rect2=item[0]
		var side=rect.end
		if rect.position.x>p.x+radius or rect.position.y>p.y+radius or side.x<p.x-radius or side.y<p.y-radius:continue
		if car and rect.size.x<.49 and rect.size.y<.49:continue
		var delta=p-p.clamp(rect.position,side)
		var d=delta.length_squared()
		if d>=radius*radius:continue
		if d>.000001:
			p+=delta*(radius/sqrt(d)-1.)
		else:
			var diff=[absf(p.x-rect.position.x),absf(p.x-side.x),absf(p.y-rect.position.y),absf(p.y-side.y)]
			match diff.find(diff.min()):
				0:p.x=rect.position.x-radius
				1:p.x=side.x+radius
				2:p.y=rect.position.y-radius
				3:p.y=side.y+radius
	if not allow_water and bottom<2. and in_water(p):
		var river_x=river(p.y)
		p.x=river_x+signf(p.x-river_x)*(32.46+radius)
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
	var steps=ceili(d/.33)
	var valid=pivot
	for step in range(1,steps+1):
		var q=pivot.lerp(wanted,float(step)/steps)
		var v=Vector2(q.x,q.z)
		var bad=false
		for row in bins.get(Vector2i((v/BIN).floor()),[]):
			if row[1]<q.y-.2:continue
			var rect:Rect2=row[0]
			if rect.size.x<.55 and rect.size.y<.55:continue
			if rect.grow(.29).has_point(v):
				bad=true
				break
		if bad:break
		valid=q
	var p2=Vector2(pivot.x,pivot.z)
	var below=absf(p2.x-river(p2.y))<34. and pivot.y<5.4
	var edge=Vector2(valid.x,valid.z)
	if below and bridge_height(edge)>1.:
		valid.y=clampf(valid.y,.4,bridge_height(edge)-1.2)
	else:valid.y=maxf(valid.y,ground(edge)+.39)
	return valid
