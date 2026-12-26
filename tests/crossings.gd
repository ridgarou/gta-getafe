extends SceneTree
## Check route reconstruction against mapped stripes, shared red phases and AI.
var failures:=0
var checks:=0

func expect(ok:bool,what:String):
	checks+=1
	if !ok:
		failures+=1
		if failures<=14:printerr("FAIL: ",what)

func _initialize():
	call_deferred("start")

func start():
	var game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	var nav=game.nav
	var traffic=game.traffic
	var z=traffic.zebras
	var count=0
	var lights=0
	var ordinary={}
	var signalized={}
	var probe=Vector2(490.,-520.)
	for id in nav.data.crossings.size():
		var row=z.site(id)
		if row.is_empty():continue
		count+=1
		var forward=z.path(row,false)
		var backward=z.path(row,true)
		var a:Vector2=forward[1]
		var b:Vector2=forward[2]
		expect(a.lerp(b,.5).distance_to(row.p)<.003,"Route crosses the painted centre")
		expect(absf((b-a).dot(row.along))<.003,"Perpendicular to traffic")
		expect(forward[0]==backward[3] and forward[4]==backward[1],"Same two sidewalks both ways")
		expect(a.distance_to(b)>row.width*2. and nav.free_site(a,.34) and nav.free_site(b,.34),"Kerbs outside travel lanes")
		if row.phase>=0:
			lights+=1
			var start=16.-16.*row.phase
			expect(!z.green(row,start-4.),"Wait during vehicle green")
			expect(!z.green(row,start-2.),"Wait during amber")
			expect(z.green(row,start),"Start when traffic has stopped")
			expect(!z.green(row,start+15.),"Do not start just before traffic restarts")
			if signalized.is_empty() or row.p.distance_to(probe)<signalized.p.distance_to(probe):signalized=row
		elif row.p.distance_to(nav.nodes[row.a])>25. and row.p.distance_to(nav.nodes[row.b])>12.:
			if ordinary.is_empty() or row.p.distance_to(probe)<ordinary.p.distance_to(probe):ordinary=row
	print("Usable crossings ",count," · on traffic-light clock ",lights," · mapped ",nav.data.crossings.size())
	expect(count>500 and lights>15 and !ordinary.is_empty() and !signalized.is_empty(),"Coverage")
	if !ordinary.is_empty() and !signalized.is_empty():
		for w in traffic.people:
			z.forget(w)
			w.queue_free()
		traffic.people.clear()
		for v in traffic.moving.duplicate():traffic.remove(v)
		traffic.nearby.clear()
		var route=z.path(signalized,false)
		var walker=traffic._make_ped(route[1],6)
		z.assign(walker,signalized,route)
		expect(!z.advance(walker,6.-16.*signalized.phase,[]) and walker.path_i==1,"Wait on kerb for red")
		expect(z.advance(walker,16.-16.*signalized.phase,[]) and walker.path_i==2,"Walk on red")
		z.forget(walker)
		expect(z.occupied.is_empty(),"Release old crossing")
		var row=ordinary
		print("Yield test ",row.id," · ",nav.lanes[Vector2i(row.a,row.b)][3]," · ",row.p)
		route=z.path(row,false)
		walker.set_xz(route[1])
		walker.position.y=nav.ground(route[1])
		walker.wait=0.
		z.assign(walker,row,route)
		var dir=row.along
		var lane=nav.lane(row.a,row.b)
		var car=traffic.spawn("sedan",row.p+lane-dir*5.,atan2(-dir.x,-dir.y))
		car.previous=row.a
		car.target=row.b
		car.next=traffic._pick_node(row.a,row.b)
		car.role="traffic"
		car.throttle=11.
		car.speed=10.
		car.velocity=dir*10.
		traffic.nearby.append(car)
		traffic.moving.append(car)
		expect(!z.advance(walker,0.,[car]) and walker.path_i==1,"Do not walk in front of an oncoming car")
		car.set_xz(row.p+lane-dir*22.)
		expect(z.advance(walker,0.,[car]),"Safe gap")
		expect(z.speed_limit(row.p+dir*6.,dir,2.)==INF,"No braking once past the crossing")
		expect(z.speed_limit(row.p-dir*5.,dir.orthogonal(),2.)==INF,"No braking across parallel streets")
		var slowest=INF
		var smallest_gap=INF
		var steps=0
		while walker.path_i==2 and steps<890:
			game.sim_time+=1./60.
			var focus=row.p+dir.orthogonal()*17.
			traffic._vehicles(game,focus,1./60.)
			traffic._pedestrians(game,focus,1./60.)
			slowest=minf(slowest,car.speed)
			smallest_gap=minf(smallest_gap,(row.p-car.flat()).dot(dir)-car.spec.length*.5)
			steps+=1
		print("Yield · ",steps," frames · gap ",smallest_gap," · speed ",slowest)
		expect(slowest<.1 and smallest_gap>2.25,"Traffic comes to rest before the zebra crossing")
		expect(walker.flat().distance_to(route[2])<.2 and walker.path_i==3,"Cross to the opposite kerb")
		for _i in 50:traffic._vehicles(game,row.p+dir.orthogonal()*17.,1./60.)
		expect(car.speed>3.,"Traffic moves again once clear")
		car.role="park"
		expect(!traffic._path_clear(car.flat()-dir*5.,car.flat()+dir*5.),"Exclude a walk through a parked car")
		traffic.refresh(game.START,true)
		expect(!z.occupied.has(row.id),"Clean up when streaming another area")
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	print("CROSSINGS ",checks," checks, ",failures," failures")
	quit(1 if failures>0 else 0)
