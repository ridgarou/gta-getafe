extends "res://tests/gameplay.gd"
## Extended campaign run. Start at the plaza and keep the same car after
## completing the opening job. Read the GPS and steer using the game inputs.
const STEP=1./30.

func target_ahead(path:PackedVector2Array,p:Vector2,reach:float)->Vector2:
	if path.size()<2:return game.jobs.objective
	var closest=INF
	var ahead=1
	var spot=p
	for j in range(1,path.size()):
		var foot=Geometry2D.get_closest_point_to_segment(p,path[j-1],path[j])
		var distance=p.distance_squared_to(foot)
		if distance<closest:
			closest=distance
			ahead=j
			spot=foot
	while ahead<path.size():
		var length=spot.distance_to(path[ahead])
		if length>=reach:return spot.move_toward(path[ahead],reach)
		spot=path[ahead]
		ahead+=1
		reach-=length
	return path[-1]

func second_chapter():
	var j=game.jobs
	j.start(-1,game)
	var cash=game.cash
	var origin=game.sim_time
	var dist=0.
	var slow=0.
	var last=0
	var position=game.focus2()
	var elapsed=0.
	var recovery=0.
	var gear=0.
	var peak=0.
	var stage=-1
	for tick in 30*610:
		if !j.active:break
		var p=game.focus2()
		var v=game.vehicle
		var target=j.objective
		if stage!=j.stage:
			stage=j.stage
			print("Stage ",stage," t=",game.sim_time," ",p," -> ",target)
			game.update_route()
		if game.traffic.level!=last:
			last=game.traffic.level
			print("Traffic alert ",last," at ",p)
		var controls=Vector2.ZERO
		if j.current[0]=="foot":
			if v:
				game.interact_vehicle()
				game.camera.set_angle(0.)
				p=game.focus2()
			var delta=p.direction_to(target)
			controls=Vector2(delta.x,-delta.y)
		elif !v:break
		else:
			var final=j.current[0]=="stop" and p.distance_to(target)<22.
			var goal=target if final else target_ahead(game.route,p,clampf(v.speed*.49+3.26,5.5,12.))
			var angle=v.forward().angle_to(p.direction_to(goal))
			controls=drive_controls(goal,v,final,15.)
			if recovery>0.:
				recovery-=STEP
				controls=Vector2(gear,-.86)
			else:
				slow=slow+STEP if absf(v.speed)<1.1 else 0.
				if slow>1.3:
					recovery=1.09
					gear=-signf(angle)
					slow=0.
					print("Reverse at ",p," heading ",v.forward()," goal ",goal," t=",game.sim_time)
		game.simulate(STEP,controls,false,false,0.,false)
		var walk=p.distance_to(game.focus2())
		peak=maxf(peak,walk)
		dist+=walk
		elapsed+=STEP
		if position.distance_to(p)>14.:
			position=p
			elapsed=0.
		if elapsed>18.:
			print("Blocked at ",p," route ",game.route.slice(0,5))
			break
		if tick%900==0:print("  ",roundi(dist)," m at ",p,"  remaining ",roundi(game.route_length))
	print("Second drive · ",roundi(dist)," m in ",snapped(game.sim_time-origin,.01)," s · max step ",peak," m · story ",j.story," · cash ",game.cash-cash)
	expect(!j.active and j.story==2,"Arrive at the stadium on foot")
	expect(game.cash>=cash+690 and dist>2500. and peak<2.1,"Complete the second chapter by driving")

func start():
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	first_chapter(true)
	if game.vehicle and game.jobs.story==1:second_chapter()
	print("COMMUTE ",checks," checks, ",failures," failures")
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	quit(1 if failures>0 else 0)
