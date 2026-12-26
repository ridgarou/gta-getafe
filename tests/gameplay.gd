extends SceneTree
# Black-box integration checks and controlled arrivals. No access to the user's save.
var game
var failures:=0
var checks:=0
const DT=1./60.
func expect(ok:bool,msg:String):
	checks+=1
	if !ok:
		failures+=1
		printerr("FAIL: ",msg)

func _initialize():
	call_deferred("start")

func drive_controls(goal:Vector2,v,final:bool,speed_limit:=18.)->Vector2:
	var delta=goal-v.flat()
	var error=wrapf(atan2(-delta.x,-delta.y)-v.rotation.y,-PI,PI)
	var turn=clampf(-error*2.7-v.steer*.46,-1.,1.)
	var velocity_cap=minf(speed_limit,5.9+speed_limit/(1.+13.*absf(error)))
	if final:velocity_cap=minf(velocity_cap,maxf(0.,sqrt(maxf(0.,delta.length()-6.)*24.)))
	var gas=clampf((velocity_cap-v.speed)/2.2,-1.,1.)
	return Vector2(turn,gas)

func first_chapter(stay_in_car:=false):
	var j=game.jobs
	expect(j.active and j.story==0 and j.stage==0,"First chapter assigned from a new game")
	expect(game.closest_vehicle!=null and game.closest_vehicle.code=="sport","Spawn within reach of Furia GT")
	game.interact_vehicle()
	expect(game.vehicle!=null and game.vehicle.code=="sport","Enter the nearest car")
	var starting=game.cash
	var last_stage=-1
	var distance=0.
	for i in 60*208:
		if !j.active:break
		if j.stage!=last_stage:
			print("Objective ",j.stage," from ",game.focus2()," to ",j.objective)
			last_stage=j.stage
		var axis=Vector2.ZERO
		if j.stage>0:
			var goal=j.objective
			# Follow the in-game GPS, using only the actual steering and pedals.
			if j.stage>1 and game.route.size()>1 and goal.distance_to(game.focus2())>17:
				var best=INF
				var next_i=1
				for at in range(1,game.route.size()):
					var closest=Geometry2D.get_closest_point_to_segment(game.focus2(),game.route[at-1],game.route[at])
					if closest.distance_to(game.focus2())<best:
						best=closest.distance_to(game.focus2())
						next_i=at
				var to=next_i
				while to<game.route.size()-1 and game.route[to].distance_to(game.focus2())<9.5:to+=1
				goal=game.route[to]
			axis=drive_controls(goal,game.vehicle,j.stage==j.job[5].size()-1 and game.focus2().distance_to(j.objective)<19.,16.)
		var p=game.focus2()
		game.simulate(DT,axis,false,false,0.,false)
		distance+=p.distance_to(game.focus2())
		if i%20==0:game.render_frame(.09)
		if !game.vehicle:break
	print("First drive: %.1f m in %.2fs · %s · story %s · stage %s" % [distance,game.sim_time,game.focus2(),j.story,j.stage])
	expect(!j.active and j.story==1,"Finish the first mission by steering from the plaza")
	expect(game.cash>=starting+450,"Credit the first payment")
	expect(distance>1500.,"Minimum first route distance")
	if stay_in_car:return
	if game.vehicle:
		game.vehicle.velocity=Vector2.ZERO
		game.vehicle.speed=0.
		game.interact_vehicle()
	expect(game.vehicle==null and game.hero.visible,"Exit car")
	var p=game.focus2()
	game.jump_queued=true
	var highest=0.
	for i in 90:
		game.simulate(DT,Vector2(.6,.81),false,true,0.,false)
		highest=maxf(highest,game.height)
	expect(highest>.8 and game.height<.16,"Jump and land")
	expect(p.distance_to(game.focus2())>4.5,"Move on foot")

func _common_vehicle(kind:String,p:Vector2,yaw:=0.):
	if game.vehicle:game._exit(true)
	var v=game.traffic.spawn(kind,p,yaw)
	game._enter(v,true)
	return v

func test_driving():
	var nav=game.nav
	for kind in game.fleet.types:
		var air=kind in ["plane","heli"]
		var point=Vector2(844,1747)
		if kind=="boat":point=nav.docks[0][0]
		var v=_common_vehicle(kind,point,4.1982 if kind=="boat" else 0.)
		var y=0.
		for i in 180:
			game.driving.step(v,DT,1.,0.,false,false,1. if air else 0.)
			v.animate(DT,0.)
			y=maxf(y,v.position.y)
		expect(v.speed>1.5 and v.flat().distance_to(point)>6.,"Drive "+kind)
		expect(v.flat().is_finite() and v.velocity.is_finite(),"Finite movement "+kind)
		if air:
			expect(y>10.,"Takeoff "+kind)
			for i in 300:game.driving.step(v,DT,-1.,0.,false,false,-1.)
			expect(v.height<.31,"Land "+kind)
		elif kind!="boat":
			var before=v.speed
			for i in 30:game.driving.step(v,DT,-1.,.34,true,false,0.)
			expect(v.speed<before,"Brake "+kind)
		print("Drive ",kind,": ",v.position," top altitude ",snappedf(y,.1))
		game._exit(true)
		game.traffic.remove(v)
	var v=_common_vehicle("buggy",Vector2(484,1547))
	var airtime=0.
	for i in 420:
		game.driving.step(v,DT,1.,0.,false,false,0.)
		airtime=maxf(airtime,game.driving.landed)
	expect(airtime>.44,"Jump across real test ramp")
	print("Stunt airtime ",airtime)
	game._exit(true)
	game.traffic.remove(v)
	v=_common_vehicle("sport",Vector2(844,1740))
	var drift=0.
	for i in 230:
		game.driving.step(v,DT,1.,1. if i>110 else 0.,i>=115,false,0.)
		drift=maxf(drift,game.driving.drift)
	expect(drift>2.65,"Drift with handbrake")
	game._exit(true)
	game.traffic.remove(v)
	for span in nav.bridges:
		var origin=span[0]
		var direction=span[1]
		v=_common_vehicle("compact",origin-direction*100.,atan2(-direction.x,-direction.y))
		var top=0.
		for i in 530:
			game.driving.step(v,DT,1.,0.,false,false,0.)
			top=maxf(top,v.position.y)
			if (v.flat()-origin).dot(direction)>99.:break
		print("Bridge ",origin," peak ",top," end ",v.position)
		expect(top>5.9 and (v.flat()-origin).dot(direction)>=96. and v.position.y<.2,"Drive across bridge at "+str(origin))
		game._exit(true)
		game.traffic.remove(v)

func check_jobs():
	game.traffic.clear_search()
	var j=game.jobs
	var original_story=j.story
	for id in range(j.CHAPTERS.size()+j.EXTRAS.size()):
		var campaign=id<j.CHAPTERS.size()
		if campaign:j.story=id
		j.start(-1 if campaign else id-j.CHAPTERS.size(),game)
		var job=j.job
		var stage_count=job[5].size()
		var wallet=game.cash
		var spec="sport"
		var v=_common_vehicle("sport",Vector2(925,1623))
		for k in stage_count:
			if !j.active or j.stage!=k:
				expect(false,job[0]+" did not advance to stage "+str(k))
				break
			game.sim_time+=1.2
			var action=j.current[0]
			var p=j.objective
			if action=="vehicle":
				spec="sport" if j.current[4]=="any" else j.current[4]
				v=_common_vehicle(spec,p)
			elif action in ["foot","paint","gallery"]:
				game._exit(true)
				game.hero.set_xz(p)
				game.hero.position.y=game.nav.ground(p)
				if action=="gallery":
					if j.current[4]>4.:
						j.step(game,DT)
						expect(j.stage==k,"A lower floor cannot collect the upstairs tape")
					game.hero.position.y=j.current[4]
				if action=="paint":
					game.attack_cooldown=0.
					game.paint()
			elif action=="escape":
				game.traffic.clear_search()
			elif action=="jump":
				game.driving.landed=.71
			elif action=="drift":
				v.speed=23.2
				game.driving.drift=7.
				for i in 390:
					j.step(game,DT)
					if !j.active:break
				continue
			else:
				if !game.vehicle:v=_common_vehicle(spec,p)
				v.set_xz(p)
				v.speed=0.
				v.height=0.
				v.position.y=game.nav.ground(p)
				if action=="air":v.position.y=j.current[4]+25.
			j.step(game,DT)
			game.update_route()
		print("Campaign" if campaign else "Activity"," ",job[0]," — ",stage_count," stages")
		expect(!j.active,job[0]+" finished")
		expect(game.cash>=wallet+job[3],job[0]+" paid")
		if campaign:expect(j.story==id+1,job[0]+" progress advanced")
		game.traffic.clear_search()
		game._exit(true)
	expect(j.story==j.CHAPTERS.size(),"All chapters")
	expect(j.rewards.size()==j.EXTRAS.size(),"All extra jobs")
	j.story=original_story

func test_encounters():
	var t=game.traffic
	var j=game.jobs
	game.jobs.cancel(game)
	game.warp(game.START,false)
	game.hero.rotation.y=0.
	game.camera.set_angle(0.)
	var a=t._make_ped(game.focus2()+Vector2(0,-1.12))
	t.crime_wait=0.
	game.attack_cooldown=0.
	game.melee()
	expect(a.stagger>0. and t.level>0,"Fight and receive a wanted level")
	var count=0
	for i in 330:
		game.simulate(DT,Vector2.ZERO,false,false,0.,false)
		count=maxi(count,t.cops.size())
	expect(count>0,"Spawn patrols")
	game.warp(Vector2(1920,-340),false)
	for c in t.cops.duplicate():t.remove(c)
	t.police_spawn=50
	for i in 910:game.simulate(DT,Vector2.ZERO,false,false,0.,false)
	expect(t.level==0,"Escape after breaking contact")
	var wallet=game.cash
	t.crime_wait=0.
	t.vandalism(1,game,"Test")
	var patrol=t.spawn("police",game.focus2()+Vector2(3,0),0.)
	patrol.role="patrol"
	t.cops.append(patrol)
	t.moving.append(patrol)
	t.police_spawn=40
	for i in 224:game.simulate(DT,Vector2.ZERO,false,false,0.,false)
	expect(t.level==0 and game.cash<wallet,"Arrest and fine")
	print("Patrols ",count," · arrest cash delta ",wallet-game.cash)
	game.warp(Vector2(1670,-680),false)
	game.health=12.
	game.invincible=0.
	game.hurt(20.,"Test")
	expect(game.health>=99. and game.focus2().distance_to(Vector2(-876,-840))<46.,"Hospital return")
	for item in j.badges:
		game.hero.set_xz(item[0])
		game.hero.position.y=game.nav.ground(item[0])
		j.step(game,DT)
	expect(j.collected.size()==j.badges.size(),"Collect all cassettes")
	var cash=game.cash
	j.step(game,DT)
	expect(cash==game.cash,"Cannot collect a cassette twice")
	game.warp(game.START,false)
	game.deliver("sport")
	expect(game.vehicle and game.vehicle.code=="sport","Garage delivery")
	game.vehicle.health=58.
	cash=game.cash
	game.customize("fix")
	game.customize("paint",1)
	game.customize("tune")
	expect(game.cash==cash-795 and game.vehicle.health==100. and game.vehicle.tuned and game.vehicle.paint==1,"Repair, paint, tune and charge")
	game.customize("outfit",2)
	var state=game.progress.snapshot(game)
	expect(game.progress.valid(state),"Valid save schema")
	expect(!game.progress.valid({"format":1,"car":{}}),"Reject incomplete save")
	var prev_money=game.cash
	game._exit(true)
	game.cash=0
	game._restore(JSON.parse_string(JSON.stringify(state)))
	expect(game.cash==prev_money and game.vehicle and game.vehicle.paint==1 and game.hero.costume==2,"Restore car, wallet and outfit")
	game._exit(true)

func start():
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	first_chapter()
	test_driving()
	check_jobs()
	test_encounters()
	print("GAMEPLAY ",checks," checks, ",failures," failures")
	game.queue_free()
	await process_frame
	quit(1 if failures>0 else 0)
