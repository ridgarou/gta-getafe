extends SceneTree
## Inspect the city from a parked car, through the same map commands as a player.
var failures:=0
var checks:=0

func expect(ok:bool,what:String):
	checks+=1
	if !ok:
		failures+=1
		if failures<=16:printerr("FAIL: ",what)

func _initialize():
	call_deferred("start")

func start():
	var game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	game.interact_vehicle()
	var car=game.vehicle
	var ui=game.ui
	var view=game.street_view
	var cam=game.camera
	var nav=game.nav
	cam.mode=2
	game.render_frame(.09)
	expect(cam.cockpit.visible,"Start in the driving seat")
	var start_position=game.focus3()
	var time=game.sim_time
	var old_hour=game.hour
	var pose=cam.global_transform
	game.set_state("map")
	ui._begin_search()
	ui._search_text("calle madrid")
	ui._pick_result(ui.search_rows[0])
	var center=ui.chart.center
	var zoom=ui.chart.zoom
	var route=game.route.duplicate()
	var mark=game.waypoint
	ui.handle(null,KEY_V)
	expect(view.active and !ui.chart.visible and !game.traffic.visible and !cam.cockpit.visible,"Street view overlay")
	expect(view.title=="Calle Madrid","Exact search opens authored view")
	var eye=cam.position
	view.aim(Vector2(84.,-55.),1.)
	view.change_zoom(-2.)
	game.render_frame(.014)
	expect(cam.position==eye and cam.fov<55.,"Look and zoom without moving")
	view.aim(Vector2(-105.,69.),1.)
	view.handle(game,null,KEY_W)
	for i in 30:game.render_frame(.016)
	expect(cam.position.distance_to(eye)>5. and cam.position.is_equal_approx(view.goal),"Advance along Calle Madrid")
	view.handle(game,null,KEY_ESCAPE)
	expect(!view.active and game.state=="map" and ui.chart.visible and game.traffic.visible,"Return to map")
	expect(cam.global_transform.is_equal_approx(pose),"Restore previous lens")
	expect(ui.chart.center==center and ui.chart.zoom==zoom and game.route==route and game.waypoint==mark,"Unchanged map and GPS")
	expect(game.vehicle==car and game.focus3()==start_position and game.sim_time==time and game.hour==old_hour,"Preview cannot relocate or advance a game")
	game.back()
	game.render_frame(.05)
	expect(cam.cockpit.visible and !car.model.visible,"Seat restored")
	game.set_state("map")
	ui._filter()
	for i in game.Guide.VIEWS.size():
		var entry=game.Guide.VIEWS[i]
		ui._show_view(i)
		ui._panorama()
		game.render_frame(.02)
		expect(cam.position.is_equal_approx(entry[2]) and view.location==entry[1],entry[0]+" correct separate landing point")
		expect((-cam.global_basis.z).dot(entry[2].direction_to(entry[3]))>.999,entry[0]+" initial direction")
		view.aim(Vector2(15727.,-5910.),1.)
		view.change_zoom(90.)
		game.render_frame(.02)
		expect(cam.global_transform.is_finite() and cam.fov<=83.1,entry[0]+" bounded zoom and tilt")
		game.back()
		expect(!view.active and game.state=="map" and ui.chart.preview==i and ui.browse_postcards,"Retain selected guide")
	var roads=0
	var forward=0
	for entry in ui.directory.entries:
		var p=entry[1]
		view.start(game,p,entry[0])
		var q=Vector2(cam.position.x,cam.position.z)
		expect(view.active and cam.global_transform.is_finite() and nav.roof_at(q)<cam.position.y-.28,"Unobstructed camera at "+entry[0])
		if entry[3]==3:
			roads+=1
			if view.step(game,1.) or view.step(game,-1.):
				forward+=1
				expect(nav.free_site(view.location,.4),"Navigable step on "+entry[0])
		view.stop(game)
	print("Viewpoints ",ui.directory.entries.size()," · streets ",roads," · advance from ",forward)
	expect(roads>800 and forward>roads*.91,"Most roads permit a forward or backward step")
	ui._show_view(0)
	ui._panorama()
	view.handle(game,null,KEY_ENTER)
	expect(!view.active and game.waypoint==game.Guide.VIEWS[0][1] and game.state=="map","Set a route to the Cerro and return")
	game.traffic.level=1
	ui._panorama()
	view.handle(game,null,KEY_F)
	expect(!view.active and game.focus3()==start_position and game.state=="map","Travel restrictions still apply")
	game.traffic.clear_search()
	ui._panorama()
	view.handle(game,null,KEY_F)
	expect(game.vehicle==null and game.focus2().distance_to(game.Guide.VIEWS[0][1])<.2,"Travel lands on foot")
	expect(car.position==start_position,"Vehicle stays behind")
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	print("PANORAMA ",checks," checks, ",failures," failures")
	quit(1 if failures>0 else 0)
