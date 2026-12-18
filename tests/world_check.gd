extends SceneTree
## Geometry, placements, GPS, the 20 rigs and mission coordinates. No graphical display needed.
var game
var failures=0
var checks=0
func expect(ok:bool,msg:String):
	checks+=1
	if !ok:
		failures+=1
		printerr("FAIL: ",msg)

func _initialize():
	call_deferred("start")

func start():
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	var nav=game.nav
	var traffic=game.traffic
	var jobs=game.jobs
	var all_kinds=[]
	for v in traffic.all:
		if v.role!="park":continue
		if !all_kinds.has(v.code):all_kinds.append(v.code)
		if v.code!="boat":
			expect(nav.free_site(v.flat(),v.planar_radius),"Blocked parking site "+str(v.flat())+" "+v.code)
			var n=v.spec.length*.5-v.planar_radius
			for i in [-1,1]:
				var p=v.flat()+v.forward()*i*n
				expect(nav.resolve(p,v.planar_radius,v.position.y,false,true).distance_to(p)<.1,"Body intersects a building at "+str(p))
		else:expect(nav.in_water(v.flat()),"Boat out of water "+str(v.flat()))
	expect(all_kinds.size()==20,"Missing parked models "+str(all_kinds))
	print("Models found: ",all_kinds)
	var seen={0:true}
	var stack=[0]
	while stack:
		var j=stack.pop_back()
		for to in nav.star.get_point_connections(j):
			if !seen.has(to):
				seen[to]=true
				stack.append(to)
	for j in nav.nodes.size():expect(seen.has(j),"Disconnected road "+str(j))
	for e in nav.data.edges:
		var a=nav.nodes[int(e[0])]
		var b=nav.nodes[int(e[1])]
		var lane=nav.lane(e[0],e[1])
		var count=ceili(a.distance_to(b)/4.3)
		for i in range(count+1):
			for side in [-1,1]:
				var p=a.lerp(b,float(i)/float(count))+lane*side
				var ground_y=nav.ground(p)
				var result=nav.resolve(p,1.37,ground_y,false,true)
				expect(p.distance_squared_to(result)<.04,"Blocked lane at "+str(p)+" "+e[3]+" collision "+str(result))
				expect(!nav.in_water(p),"Flooded lane "+str(p))
	for area in nav.data.areas:
		var q=Vector2(area[2],area[3])
		var result=nav.area(q)
		var route=nav.path(game.START,q)
		expect(route.size()>=2,"Empty route to "+area[1])
		expect(result[0]==area[0],area[1]+" centre reports "+result[1])
	for badge in jobs.badges:
		expect(nav.free_site(badge[0],.37),"Unreachable collectible "+str(badge))
		expect(nav.area(badge[0])[0]==badge[2],"Badge for "+badge[1]+" in "+nav.area(badge[0])[1]+" "+str(badge[0]))
	for stage_data in jobs.CHAPTERS+jobs.EXTRAS:
		for st in stage_data[5]:
			var p=Vector2(st[1],st[2])
			if st[0] in ["foot","paint","gate","stop","alarm","jump","land"]:
				var radius=.392 if st[0] in ["foot","paint"] else 1.08
				var test=nav.resolve(p,radius,nav.ground(p),false,true)
				expect(test.distance_to(p)<.2,"Blocked "+st[0]+" at "+str(p)+" on "+stage_data[0])
			if st[0]=="vehicle" and st[4]!="any":
				var nearest=INF
				for v in traffic.all:
					if v.code==st[4] and v.role=="park":
						nearest=minf(nearest,v.flat().distance_to(p))
				expect(nearest<28,"Missing target "+st[4]+" by "+str(p)+" in "+stage_data[0]+" (nearest "+str(nearest)+")")
	for br in nav.data.bridges:
		var p=nav.vec(br)
		expect(nav.ground(p)>5.49,"Bridge clearance "+str(p))
	for initial in [game.START,game.nav.sport]:
		expect(nav.free_site(initial,1.08),"Initial position blocked")
	for pair in nav.data.stations+nav.data.garages:
		expect(nav.free_site(nav.vec(pair),.41),"Blocked transport or workshop "+str(pair))
	var served:={}
	for entry in nav.data.stations:
		served[entry[2]]=true
	expect(served.size()==11 and nav.data.stations.size()>=13,"Station entrances and interchanges")
	for point in nav.data.points:
		if point[0]=="star":
			var q=Vector2(point[1],point[2])
			expect(nav.path(game.START,q).size()>1,"No route to "+point[3])
	expect(nav.in_water(Vector2(-949.,34.)),"Missing water in Los Lagos")
	expect(!nav.in_water(Vector2(-999.,45.)),"Park waypoint is on dry ground")
	var wet=Vector2(-951.,5.)
	expect(!nav.in_water(nav.resolve(wet,1.3,0.,false,true)),"A car should stop at the edge of Los Lagos")
	expect(nav.resolve(wet,.36,0.,true).is_equal_approx(wet),"Pedestrians can swim in Los Lagos")
	print("WORLD ",checks," checks, ",failures," failures")
	game.queue_free()
	await process_frame
	quit(1 if failures>0 else 0)
