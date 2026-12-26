extends RefCounted
## Reuse the mapped paint in city.json and its traffic-light clock. Reconstruct
## the perpendicular only for a nearby crossing with room on both sidewalks.
const CELL:=128.
const WALK_SPEED:=1.47
var nav
var cells:={}
var phases:={}
var cached:={}
var local:=[]
var occupied:={}

func setup(graph):
	nav=graph
	for row in nav.data.signals:phases[Vector2(row[2],row[3])]=int(row[4])
	for i in nav.data.crossings.size():
		var p=nav.vec(nav.data.crossings[i])
		var key=Vector2i((p/CELL).floor())
		if !cells.has(key):cells[key]=[]
		cells[key].append(i)

func localize(focus:Vector2):
	local.clear()
	var key=Vector2i((focus/CELL).floor())
	for x in range(key.x-2,key.x+3):
		for z in range(key.y-2,key.y+3):
			for i in cells.get(Vector2i(x,z),[]):
				var center=nav.vec(nav.data.crossings[i])
				if center.distance_squared_to(focus)<173.*173.:local.append(i)

func site(id:int)->Dictionary:
	if cached.has(id):return cached[id]
	var center=nav.vec(nav.data.crossings[id])
	cached[id]={}
	var q=nav.near_street(center)
	var edge=nav.lanes[Vector2i(q.a,q.b)]
	if q.d>.17 or q.kind in [3,4] or edge[6] or q.width>7.72:return {}
	var a:Vector2=nav.nodes[q.a]
	var b:Vector2=nav.nodes[q.b]
	var along=a.direction_to(b)
	var radius=q.width+1.23
	var curb=along.orthogonal()*radius
	# Reject ambiguous junction nodes and intersections without a clear kerb.
	var near_a=center.distance_to(a)-2.4
	var near_b=center.distance_to(b)-2.4
	if minf(near_a,near_b)<.31 or maxf(near_a,near_b)<5.4:return {}
	var ends=[]
	for s in [-1.,1.]:
		var start=center+curb*s
		if !nav.free_site(start,.391):return {}
		var finish=start
		for option in [s,-s]:
			var span=minf(16.,near_b if option>0. else near_a)
			if span<5.4:continue
			var p=start+along*span*option
			if nav.free_site(p,.36) and nav.line_clear(start,p,nav.ground(start)+.49):
				finish=p
				break
		if start==finish:return {}
		ends.append([start,finish])
	if !nav.line_clear(ends[0][0],ends[1][0],nav.ground(center)+.49):return {}
	cached[id]={"id":id,"p":center,"along":along,"width":q.width,"curb":radius,
			"phase":phases.get(center,-1),"ends":ends,"a":q.a,"b":q.b}
	return cached[id]

func path(row:Dictionary,flip:bool)->Array:
	var a=row.ends[int(flip)]
	var b=row.ends[1-int(flip)]
	return [a[1],a[0],b[0],b[1],b[0],a[0]]

func assign(walker,row:Dictionary,sidewalk:Array):
	walker.sidewalk=sidewalk
	walker.path_i=1
	walker.goal=sidewalk[1]
	walker.crossing=row
	occupied[row.id]=walker

func forget(walker):
	if !walker.crossing.is_empty():
		occupied.erase(walker.crossing.id)
		walker.crossing={}
		walker.sidewalk=[]
		walker.path_i=0
		walker.crossing_wait=false

func green(row:Dictionary,time:float)->bool:
	if row.phase<0:return true
	var phase=fposmod(time+16.*row.phase,32.)
	# Allow the last car to clear and leave enough red for the entire walk.
	return nav.light_state(time,row.phase)==2 and phase>=15.8 and phase+row.curb*2./WALK_SPEED+.8<32.

func clear_to_step(row:Dictionary,cars:Array)->bool:
	for v in cars:
		if v.height>1.8:continue
		var delta:Vector2=row.p-v.flat()
		if delta.length_squared()>64.*64.:continue
		var axis:Vector2=row.along
		if absf(delta.cross(axis))>row.width+v.spec.width*.59:continue
		var gap=absf(delta.dot(axis))-.5*v.spec.length
		if gap<1.38:return false
		var approach=signf(delta.dot(axis))*v.velocity.dot(axis)
		if approach<=.6:continue
		if v.role=="driver" or v.role=="patrol":
			if gap<approach*2.35:return false
		elif gap<2.1+approach*.16+approach*approach/25.:return false
	return true

func advance(walker,time:float,cars:Array)->bool:
	# Two short approaches, two crossings, two exits. Only test for traffic
	# before stepping off a kerb, never freeze somebody in the live lanes.
	var i=walker.path_i
	if i in [1,4]:
		var row=walker.crossing
		walker.crossing_wait=green(row,time)
		if !walker.crossing_wait or !clear_to_step(row,cars):
			walker.wait=.22
			return false
	walker.crossing_wait=false
	walker.path_i=(i+1)%6
	walker.goal=walker.sidewalk[walker.path_i]
	if i in [0,3]:
		walker.wait=2.8
		return false
	return true

func speed_limit(pos:Vector2,forward:Vector2,front:float)->float:
	var limit=INF
	for w in occupied.values():
		if !w.crossing_wait and w.path_i not in [2,5]:continue
		var row=w.crossing
		var delta:Vector2=row.p-pos
		if delta.length_squared()>46.*46. or absf(forward.dot(row.along))<.67:continue
		if absf(delta.cross(forward))>row.width+.46:continue
		var gap=delta.dot(forward)-front-2.53
		# Let a vehicle already on the stripes clear them.
		if gap< -1.32:continue
		gap=maxf(0.,gap)
		limit=minf(limit,minf(gap*1.68,sqrt(gap*13.4)) if gap>.09 else 0.)
	return limit
