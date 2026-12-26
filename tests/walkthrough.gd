extends SceneTree
## Extended integration test. Start in the plaza, approach Getafe Central
## and walk the entire 9-stop assignment using the player movement input.
## Deliberately separate from the fast suite. No repositioning or save I/O.
var game
func _initialize():
	call_deferred("start")

func start():
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	game.camera.set_angle(0.)
	var j=game.jobs
	j.start(j.WALK,game)
	var cash=game.cash
	var prev=-1
	var dist=0.
	var path
	var cursor=0
	var wait=0.
	var highest=0.
	for i in 30000:
		if !j.active:break
		var p=game.focus2()
		if j.stage!=prev:
			game.update_route()
			path=game.route
			cursor=1
			prev=j.stage
			print("walk ",prev+1," ",j.description(),"  ",p," to ",j.objective,"  ",game.sim_time)
		while cursor<path.size()-1 and p.distance_to(path[cursor])<1.6:cursor+=1
		var delta=p.direction_to(path[cursor])
		var axis=Vector2(delta.x,-delta.y)
		game.simulate(1./30.,axis,false,false,0.,false)
		var step=p.distance_to(game.focus2())
		dist+=step
		highest=maxf(step,highest)
		if step<.03:wait+=1./30.
		else:wait=0.
		if wait>2.:
			print("blocked ",p," target ",path[cursor]," cursor ",cursor)
			break
	var ok=!j.active and j.rewards.has(j.WALK) and game.cash>=cash+725 and highest<1.
	print("WALK OK " if ok else "WALK FAILED ",snapped(dist,.1)," m  max step ",highest,"  t=",game.sim_time,"  cash=",game.cash-cash,"  ",game.focus2())
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	quit(0 if ok else 1)
