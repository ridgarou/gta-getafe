extends SceneTree
## Use the same map travel, photo and camera code paths as the player.
var game
var failures:=0
var checks:=0
func expect(ok:bool,what:String):
	checks+=1
	if !ok:
		failures+=1
		printerr("FAIL: ",what)

func _initialize():
	call_deferred("start")

func start():
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	var nav=game.nav
	var ui=game.ui
	var camera=game.camera
	var title_set={}
	for id in game.Guide.VIEWS.size():
		var view=game.Guide.VIEWS[id]
		var name_text=view[0]
		var stop=view[1]
		var eye=view[2]
		expect(!title_set.has(name_text),"Unique name "+name_text)
		title_set[name_text]=true
		expect(nav.free_site(stop,.51),name_text+" clear landing site "+str(stop))
		expect(nav.roof_at(Vector2(eye.x,eye.z))+.22<eye.y,name_text+" clear camera "+str(eye))
		game.set_state("map")
		ui._filter()
		ui._show_view(id)
		expect(ui._map_rows()[id][0]==name_text,"Map row "+name_text)
		expect(ui.chart.show_layers==ui.Chart.PLACES,"Places filter")
		ui._map_travel()
		var p=game.focus2()
		print(id," ",name_text," ",p," · ",game.zone[1]," · ",game.street)
		expect(game.state=="play" and game.vehicle==null,"Arrive on foot "+name_text)
		expect(p.distance_to(stop)<4.0,"Arrive within walking distance "+name_text)
		expect(game.viewpoint==id,"Show photo prompt for "+name_text)
		expect(!game.hero.water and nav.free_site(p,.3),"Safe arrival "+name_text)
		var originally=game.hero.visible
		var test_van=null
		if id==43:
			test_van=game.traffic.spawn("van",Vector2(eye.x,eye.z),0.)
			game.traffic.nearby.append(test_van)
		game.set_state("photo")
		game.render_frame(.02)
		expect(!game.hero.visible and !game.effects.visible,"Clean shot "+name_text)
		expect(camera.lens and camera.portrait==id and camera.position.distance_to(eye)<.08,"Photo location "+name_text)
		expect(-camera.global_basis.z.dot(eye.direction_to(view[3]))>.999,"Photo aim "+name_text)
		camera.orbit(Vector2(1.,5.),true)
		camera.change_zoom(-1,true)
		game.render_frame(.02)
		if test_van:expect(!test_van.visible,"Van at the eye obscures the front")
		expect(camera.fov<view[4],"Lens zoom "+name_text)
		camera.cycle_photo(game)
		game.render_frame(.02)
		if test_van:
			expect(test_van.visible,"Restore van during orbit")
			camera.cycle_photo(game)
			expect(!test_van.visible,"Hide again during portrait")
			game.back()
			expect(test_van.visible and camera.occluders.is_empty(),"Van restored after leaving photo")
			game.traffic.remove(test_van)
			continue
		expect(!camera.lens and game.hero.visible,"Orbit includes hero "+name_text)
		game.back()
		expect(game.state=="play" and game.hero.visible==originally,"Leave photo "+name_text)
	game.set_state("map")
	var sizes=[]
	for k in ui.Chart.LAYERS.size():
		sizes.append(ui._map_rows().size())
		ui._filter()
	expect(sizes==[32,game.Guide.VIEWS.size(),9,17,32],"Map layer counts "+str(sizes))
	expect(ui.map_filter==ui.Chart.ZONES,"Map layers wrap")
	game.set_state("play")
	game.warp(Vector2(-990,-5),false)
	for q in nav.lakes:
		var candidate=Geometry2D.triangulate_polygon(q)
		if candidate.size()<3:continue
		game.hero.set_xz((q[candidate[0]]+q[candidate[1]]+q[candidate[2]])/3.)
		game.hero.water=true
		game._refresh_hud()
		expect(game.street=="Los Lagos","Swimming at Los Lagos")
		break
	game.set_state("map")
	ui._filter()
	game.traffic.level=1
	ui._map_travel()
	expect(game.state=="map","Cannot use a postcard to travel while wanted")
	game.traffic.clear_search()
	game.set_state("play")
	game.warp(game.START,false)
	game.interact_vehicle()
	expect(game.vehicle!=null,"Test vehicle available")
	game.set_state("photo")
	expect(!camera.lens,"Start in orbit when driving")
	camera.cycle_photo(game)
	game.render_frame(.02)
	expect(camera.lens and camera.portrait<0,"Free lens while driving")
	game.back()
	expect(game.state=="play" and !game.hero.visible,"Restore visibility in vehicle")
	print("GUIDE ",checks," checks, ",failures," failures")
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	quit(1 if failures>0 else 0)
