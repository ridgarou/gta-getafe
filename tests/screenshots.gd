extends SceneTree
# Automated visual review. Run on a graphical display, never against the user's save.
var game
var target:=""
var failures:=0
var subset=[]
func _initialize():
	call_deferred("start")
func snap(label:String):
	if subset and !subset.has(label):return
	var path=target.path_join(label+".png")
	for i in 2:
		game.render_frame(.016)
		await RenderingServer.frame_post_draw
	var buffer=root.get_texture().get_image()
	if buffer.save_png(path)!=OK:failures+=1
	print("capture ",label,"   ",buffer.get_size())

func prepare(code:String,position:Vector2,angle:float):
	if game.vehicle:game._exit(true)
	var item=null
	for c in game.traffic.all:
		if c.code==code and c.flat().distance_to(position)<8:
			item=c
			break
	if !item:item=game.traffic.spawn(code,position,angle)
	item.rotation.y=angle
	item.set_xz(position)
	game.traffic.refresh(position,true)
	game._enter(item,true)
	game.camera.set_angle(angle)
	game.city.update_detail(game.focus3())
	game.city.update_sun(game.hour,game.sim_time,game.wetness)
	game._refresh_hud()
	game.update_route()
	game.zone_timer=1.6
	game.card_time=0.
	game.msg_time=0.
	game.banner_time=0.
	game.render_frame(.05)

func start():
	var args=OS.get_cmdline_user_args()
	if args.is_empty():quit(2);return
	target=args[0]
	subset=args.slice(1)
	DirAccess.make_dir_recursive_absolute(target)
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	await snap("menu")
	game.saved={"area":"Juan de la Cierva","cash":3470,"story":6}
	await snap("continuar")
	game.saved={}
	game.start_game(false)
	await snap("inicio")
	game.interact_vehicle()
	for i in 9:game.simulate(1./60.,Vector2(0,1),false,false,0.,false)
	await snap("coche")
	for view in ["pause","settings","help","credits","map","phone","travel","wardrobe","dealer","shop","jobs","photo"]:
		game.set_state(view)
		game.msg_time=0.
		await snap(view)
		if view=="jobs":
			game.ui.selected=1
			await snap("paseo")
		if view=="map":
			game.ui.chart.center=Vector2(-45,-270)
			game.ui.chart.zoom=16.
			await snap("centro")
			game.ui.chart.center=Vector2(70,-156)
			game.ui.chart.zoom=46.
			await snap("magdalena")
			# Select the actual neighbourhood in the zone list before panning.
			var district=game.nav.zones.perales
			var idx=game.nav.data.areas.find(district)
			game.ui.scroll=clampi(idx-3,0,game.nav.data.areas.size()-9)
			game.ui.selected=idx-game.ui.scroll
			game.ui.chart.selected_area=district[0]
			game.ui.chart.selected_name=district[1]
			game.ui.chart.selected_point=Vector2(district[2],district[3])
			game.ui.chart.center=Vector2(6364,-2111)
			game.ui.chart.zoom=60.
			await snap("peraleszoom")
			if !subset or subset.has("peralesplano"):
				game.ui.chart.aerial=false
				await snap("peralesplano")
				game.ui.chart.aerial=true
			game.ui.chart.center=Vector2(5876,-2124)
			game.ui.chart.zoom=56.
			await snap("carmenzoom")
			game.ui.chart.aerial=false
			await snap("carmenplano")
			game.ui.chart.use(true)
			game.ui.scroll=0
			game.ui.selected=0
			game.ui.chart.center=Vector2(70,-156)
			game.ui.chart.zoom=46.
			game.ui.chart.aerial=false
			await snap("plano")
			game.ui.chart.center=Vector2(500.,-560.)
			game.ui.chart.zoom=65.
			await snap("pasos")
			game.ui.chart.center=Vector2(-961.,-124.)
			game.ui.chart.zoom=35.
			await snap("parques")
			game.ui.chart.center=Vector2(1817,-1822)
			game.ui.chart.zoom=49.
			await snap("mapapuente")
			game.ui.chart.frame_city()
			await snap("termino")
			game.ui.chart.follow_player()
			game.ui._begin_search()
			game.ui._search_text("Madrid")
			await snap("buscar")
			game.ui._pick_result(game.ui.search_rows[0])
			game.ui.chart.zoom=36.
			await snap("rutamadrid")
			game.ui._clear_gps()
			game.ui.chart.use(true)
			game.ui.chart.aerial=true
			game.ui._filter()
			await snap("lugares")
			for shot in [["calle3d",5],["cerro3d",0],["perales3d",36],["bercial3d",33],["carmen",40],["galeria",41],["salud",42],["lazo",55],["molinos3d",60],["mercado",67],["paseocarmen",40,18],["crucealto",60,12],["julián",43],["margaritas",54]]:
				if subset and shot[0] not in subset:continue
				game.ui._show_view(shot[1])
				game.ui._panorama()
				if shot.size()>2:
					for k in shot[2]:
						if !game.street_view.step(game,1.):failures+=1
						game.street_view.update(game,.4)
				game.msg_time=0.
				await snap(shot[0])
				game.street_view.stop(game)
	game.set_state("play")
	game.warp(Vector2(35,-234),true)
	game.vehicle.rotation.y=-.656
	game.camera.set_angle(-.656)
	game.camera.tilt=.246
	game.sim_time=32.
	game.card_time=0.
	game.zone_timer=2.
	game.vehicle.speed=6.9
	game.vehicle.velocity=game.vehicle.forward()*game.vehicle.speed
	game.traffic.clear_arrival(game.vehicle)
	game.jobs.stage=3
	game.jobs._select(game)
	game.update_route()
	game.traffic.refresh(game.focus2())
	game._refresh_hud()
	game.render_frame(.016)
	await snap("conduccion")
	if subset.is_empty() or "cabina" in subset or "lluvia" in subset or "espejo" in subset or "nocturna" in subset:
		game.camera.mode=2
		game.camera.tilt=.269
		game.camera.fov=68
		game.vehicle.steer=0.
		game.render_frame(.09)
		await snap("cabina")
		game.vehicle.steer=-.44
		game.wetness=1.
		game.city.update_sun(18.36,game.sim_time,1.)
		game.camera.cockpit.rain=2.58
		await snap("lluvia")
		game.hour=23.18
		game.city.update_sun(game.hour,game.sim_time,1.)
		game.camera.cockpit.rain=3.41
		game.vehicle.steer=0.
		await snap("nocturna")
		game.look_back=true
		await snap("espejo")
		game.look_back=false
		game.camera.mode=0
		game.camera.fov=60.
		game.vehicle.steer=0.
		game.wetness=0.
		game.render_frame(.06)
	game.hour=22.3
	game.city.update_sun(game.hour,2.)
	game.traffic.vandalism(2,game,"Alerta")
	game.msg_time=0.
	game.city.update_detail(game.focus3())
	await snap("noche")
	game.traffic.clear_search()
	game.hour=16.3
	game.jobs.start(8,game)
	prepare("plane",Vector2(786,1589),0.)
	game.jobs.stage=1
	game.jobs._select(game)
	game.update_route()
	await snap("pista")
	game.vehicle.position=Vector3(-42,103,221)
	game.vehicle.height=103.
	game.vehicle.speed=55.
	game.camera.tilt=.456
	game.camera.reset=true
	game.city.update_detail(game.focus3())
	game.traffic.refresh(game.focus2(),true)
	game._refresh_hud()
	game.update_route()
	await snap("vuelo")
	game.jobs.start(7,game)
	prepare("boat",Vector2(6262.83,-2505.1),4.1982)
	game.jobs.stage=1
	game.jobs._select(game)
	game.update_route()
	await snap("rio")
	game.jobs.cancel(game)
	prepare("moto",Vector2(-1755.16,1101.36),-1.06)
	await snap("moto")
	prepare("heli",Vector2(661,1245),0.)
	await snap("heli")
	game._exit(true)
	game.hour=16.09
	game.travel(Vector2(3956.,-414.),"Cerro de los Ángeles")
	game.set_state("photo")
	game.msg_time=0.
	await snap("postal")
	game.back()
	game.city.update_sun(game.hour,game.sim_time)
	game.traffic.refresh(game.focus2(),true)
	game._refresh_hud()
	game.update_route()
	await snap("llegada")
	for code in ["bus","truck","van","suv","compact","sport"]:
		var label="puesto_"+code
		if subset and label not in subset:continue
		if game.vehicle:game._exit(true)
		var launch=Vector2(35.,-234.)
		# Every comparison uses the same camera. Clear only test-scene traffic.
		for item in game.traffic.all.duplicate():
			if item.flat().distance_to(launch)<13.:game.traffic.remove(item)
		game.wetness=0.
		game.hour=14.32
		game.jobs.cancel(game)
		game.traffic.clear_search()
		game.camera.mode=2
		game.camera.tilt=.269
		game.camera.fov=68
		prepare(code,launch,-.656)
		game.music_time=0.
		game.traffic.clear_arrival(game.vehicle)
		game.vehicle.speed=6.9
		game.vehicle.steer=.084
		game.render_frame(.09)
		await snap(label)
	if !subset or "cinta" in subset or "encargos" in subset:
		game.traffic.clear_search()
		game.wetness=0.
		game.camera.mode=0
		game.hour=12.4
		game.set_state("jobs")
		game.ui.selected=2
		await snap("encargos")
		game.set_state("play")
		game.jobs.start(game.jobs.PERALES,game)
		game.travel(game.Guide.VIEWS[40][1],game.Guide.VIEWS[40][0])
		# Stand at information, after actually triggering the entrance.
		game.jobs.step(game,.016)
		game.warp(game.Guide.VIEWS[67][1],false)
		game.jobs.step(game,.016)
		game.camera.set_angle(-PI+.2165)
		game.camera.tilt=.117
		game.msg_time=0.
		game.card_time=0.
		game.banner_time=0.
		game.zone_timer=0.
		game.update_route()
		game._refresh_hud()
		await snap("cinta")
	game.sfx.shutdown()
	await create_timer(.14).timeout
	game.queue_free()
	await process_frame
	quit(failures)
