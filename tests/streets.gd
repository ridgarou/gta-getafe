extends SceneTree
## Climb both stairs and pass below the balconies through the same avatar physics
## the controller uses. Never teleport between sampled points within a walk.
const CENTRE=Vector2(5876.4,-2124.5)
const ANGLE=.2165
var checks:=0
var failures:=0
var game
var nav

func _initialize():
	call_deferred("start")

func expect(ok:bool,msg:String):
	checks+=1
	if ok:return
	failures+=1
	if failures<=24:printerr("FAIL: ",msg)

func mall(p:Vector2)->Vector2:
	return CENTRE+p.rotated(-ANGLE)

func walk(to:Vector2):
	# A human-paced feedback controller. Account for momentum before turning.
	for i in 1800:
		var old:Vector2=game.hero.flat()
		var delta=to-old
		if delta.length()<.068 and game.walk_vel.length()<.061:return
		var goal=delta.limit_length(.53)/.53
		var f:Vector2=game.camera.aim()
		var input=Vector2(goal.dot(Vector2(-f.y,f.x)),goal.dot(f))
		game._on_foot(1./60.,input,false,false)
		if game.jobs.active:game.jobs.step(game,1./60.)
		var dist=old.distance_to(game.hero.flat())
		expect(dist<.115,"No jump through a railing at "+str(old))
		if i>12 and dist<.0001 and delta.length()>.19:break
	expect(false,"Blocked before "+str(to)+" at "+str(game.hero.position))

func arcade():
	game.jobs.start(game.jobs.PERALES,game)
	var cash=game.cash
	game.warp(mall(Vector2(-34.63,0)),false)
	for q in [Vector2(-1,0),Vector2(-1,8),Vector2(4.49,8),Vector2(4.49,10.03)]:
		walk(mall(q))
	expect(game.hero.position.y<.16,"Entry below the west gallery")
	walk(mall(Vector2(4.49,22.49)))
	expect(absf(game.hero.position.y-4.62)<.07,"Stair ascent")
	for q in [Vector2(8.15,22.49),Vector2(8.15,46.13),Vector2(-8.15,46.13),Vector2(-8.15,-22.49),Vector2(-4.49,-22.49)]:
		walk(mall(q))
		expect(absf(game.hero.position.y-4.62)<.07,"Gallery remains at +4.62 m")
	walk(mall(Vector2(-4.49,-9.6)))
	expect(game.hero.position.y<.16,"Return to ground")
	walk(mall(Vector2(-1,-9.6)))
	walk(mall(Vector2(-1,-53.)))
	expect(game.hero.position.y<.16,"North exit under the second balcony")
	for side in [-1,1]:
		var under=mall(Vector2(side*8.15,34))
		expect(nav.walking_ground(under,.1)<.1,"Lower level doesn't snap to balcony")
		expect(nav.walking_ground(under,4.62)>4.6,"Second floor accessible")
		var rail=mall(Vector2(side*5.82,34))
		expect(nav.resolve(rail,.34,4.62).distance_to(rail)>.3,"Upper guardrail blocks walking")
		expect(nav.resolve(rail,.34,.06).distance_to(rail)<.002,"Can pass underneath")
		var outer=mall(Vector2(side*10.43,0))
		expect(nav.resolve(outer,.34,4.62).distance_to(outer)>.3,"Upper side opening has a rail")
		expect(nav.resolve(outer,.34,.06).distance_to(outer)<.002,"Ground-level side entrance stays open")
	expect(!game.jobs.active and game.jobs.rewards.has(game.jobs.PERALES),"Complete the gallery task on foot")
	expect(game.cash>=cash+825,"Perales payout")
	print("El Carmen walkthrough complete at ",game.hero.position)

func bridges():
	var routes={}
	for p in nav.data.decks:
		var id=int(p[7])
		if id==0:continue
		if !routes.has(id):routes[id]=[]
		routes[id].append(p)
	expect(routes.size()==8,"Eight pedestrian crossings")
	for id in routes:
		var path:Array=routes[id]
		var first=path[0]
		var stops=[Vector2(first[0],first[2])]
		var peak=0.
		for section in path:
			stops.append(Vector2(section[3],section[5]))
			peak=maxf(peak,section[4])
			# Directly beneath a span the two ways are separate surfaces.
			if section[1]>=5.8 and section[4]>=5.8:
				var p=Vector2((section[0]+section[3])*.5,(section[2]+section[5])*.5)
				expect(nav.walking_ground(p,.08)<.16,"Clear below "+str(id))
				expect(nav.walking_ground(p,section[1])>5.8,"Can walk above "+str(id))
				expect(nav.ground(p)<.16,"Traffic remains below "+str(id))
		expect(peak>5.8,"Clearance "+str(id))
		game.warp(stops[0],false)
		var total=0.
		for lap in 2:
			var climbed=false
			for i in range(1,stops.size()):
				total+=stops[i-1].distance_to(stops[i])
				walk(stops[i])
				if game.hero.position.y>5.72:climbed=true
			expect(climbed,"Reached midspan "+str(id))
			expect(game.hero.position.y<.2,"Back on ground "+str(id))
			stops.reverse()
		print("Walked ",id," in both directions, ",roundi(total)," m")
		if failures>22:break

func shoppers():
	game.warp(mall(Vector2(-2,2)),false)
	var traffic=game.traffic
	var original={}
	var upper=0
	var lower=0
	traffic.refresh(game.focus2(),true)
	for person in traffic.people:
		if person.promenade<0:continue
		if person.position.y>4.:upper+=1
		else:lower+=1
		original[person]=person.position
	expect(upper==4 and lower==4,"Shoppers on both floors without duplicates")
	for i in 155:traffic._pedestrians(game,game.focus2(),1./60.)
	for person in original:
		expect(original[person].distance_to(person.position)>.87,"Walk the arcade")
		expect(absf(original[person].y-person.position.y)<.06,"Remain on the correct level")
	print("Shoppers · ",upper," upstairs, ",lower," downstairs")

func underpass():
	# Aim a moving car directly under a stationary player. Both are exactly on
	# the same line in the plan view but separated by the upper deck in 3D.
	var road=nav.near_street(Vector2(-654.19,290.43))
	var line=nav.direction(road.a,road.b)
	var lane=nav.lane(road.a,road.b)
	var position=road.p+lane
	var height=nav.walking_ground(position,6.1)
	expect(height>5.9,"Player stands directly over the A-42")
	game.warp(position,false)
	game.hero.position=Vector3(position.x,height,position.y)
	game.invincible=0.
	var traffic=game.traffic
	for vehicle in traffic.moving.duplicate():traffic.remove(vehicle)
	traffic.nearby.clear()
	traffic.zebras.occupied.clear()
	var car=traffic.spawn("sedan",position-line*16.,atan2(-line.x,-line.y))
	car.previous=road.a
	car.target=road.b
	car.next=traffic._pick_node(road.a,road.b)
	car.role="traffic"
	car.throttle=10.
	car.speed=10.
	car.velocity=line*10.
	traffic.nearby.append(car)
	traffic.moving.append(car)
	var hp=game.health
	var min_speed=INF
	var gap=INF
	for i in 142:
		traffic._vehicles(game,position,1./60.)
		min_speed=minf(min_speed,car.speed)
		gap=minf(gap,car.flat().distance_to(position))
	expect(gap<.15 and (car.flat()-position).dot(line)>6.,"Drive directly below the walker")
	expect(game.health==hp and min_speed>9.9,"No phantom damage or braking from a bridge")
	print("Underpass · horizontal gap ",gap," m · minimum speed ",min_speed," m/s · health ",game.health)
	traffic.remove(car)

func surroundings():
	var samples={}
	var lengths={}
	for row in nav.data.boundaries:
		var a=Vector2(row[0],row[1])
		var b=Vector2(row[2],row[3])
		var kind=int(row[7])
		if kind==0:continue
		lengths[kind]=lengths.get(kind,0.)+a.distance_to(b)
		var p=a.lerp(b,.5)
		if a.distance_to(b)<4. or samples.has(kind):continue
		var q=p+a.direction_to(b).orthogonal()*.09
		expect(q.distance_to(nav.resolve(q,.336,.062))>.22,"Blocked on foot "+str(kind))
		expect(q.distance_to(nav.resolve(q,1.3,.062,false,true))>1.1,"Blocked in car "+str(kind))
		expect(q.distance_to(nav._fence_contact(q,.32,9.))<.001,"Flying over "+str(kind))
		samples[kind]=true
	print("Enclosures ",lengths)
	expect(samples.size()>=4 and lengths.get(5,0.)>3900.,"Street, park and club barriers")
	expect(nav.data.islands.size()>=110,"Raised islands")
	for circle in nav.data.islands:
		var c=Vector2(circle[0],circle[1])
		var q=nav.near_street(c)
		expect(c.distance_to(q.p)>=circle[2]+q.width-.04,"Roundabout lane clearance at "+str(c))

func start():
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	nav=game.nav
	var count=0
	for point in nav.data.points:
		if point[0] in ["clinic","culture","retail"]:
			count+=1
			var p=Vector2(point[1],point[2])
			expect(nav.free_site(p,.51),point[3]+" has a clear forecourt")
			expect(game.Guide.nearest(p,.22)>=0,point[3]+" has a photo view")
	expect(count==15,"All distinct venues and arcade")
	arcade()
	shoppers()
	bridges()
	underpass()
	surroundings()
	print("STREETS ",checks," checks, ",failures," failures")
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	quit(1 if failures>0 else 0)
