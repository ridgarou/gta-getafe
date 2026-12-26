extends Node3D
## Getafe · Kilómetro 13
## Owns simulation time. Menus stop the world without pausing input or sound fades.
const City=preload("res://world/city.gd")
const Navigation=preload("res://game/navigation.gd")
const Fleet=preload("res://game/fleet.gd")
const Actor=preload("res://game/actor.gd")
const CameraRig=preload("res://game/camera_rig.gd")
const Driving=preload("res://game/driving.gd")
const Traffic=preload("res://game/traffic.gd")
const Missions=preload("res://game/missions.gd")
const Progress=preload("res://game/progress.gd")
const Sound=preload("res://game/sound.gd")
const Effects=preload("res://game/effects.gd")
const Interface=preload("res://game/interface.gd")
const Guide=preload("res://game/guide.gd")
const OUTFITS=["Kilómetro 13","Turquesa","Granate","Nocturna"]
const WEATHER=["Despejado","Lluvia","Variable"]
const START=Vector2(-75.91,-60.4)
const NONE=Vector2.INF

var city
var nav
var fleet
var traffic
var hero
var camera
var street_view=preload("res://game/street_view.gd").new()
var driving
var jobs
var sfx
var effects
var ui
var progress=Progress.new()
var vehicle=null
var time:=0.
var sim_time:=0.
var total_time:=0.
var distance_total:=0.
var hour:=9.21
var weather:=0
var wetness:=0.
var detail:=1
var density:=1
var limit_fps:=1
var shake:=true
var subtitles:=true
var fullscreen:=false
var state:="title"
var previous_menu:="title"
var playing:=false
var booted:=false
var closing:=false
var testing:=false
var headless:=false
var saved:={}
var cash:=650
var health:=100.
var stamina:=100.
var walk_vel:=Vector2.ZERO
var rise:=0.
var height:=0.
var aiming:=false
var look_back:=false
var attack_cooldown:=0.
var paint_time:=-1.
var invincible:=0.
var strolling:=false
var jump_queued:=false
var zone:=[]
var street:=""
var zone_timer:=0.
var music_time:=0.
var period:=0.
var save_time:=0.
var save_pulse:=0.
var route_tick:=0.
var waypoint:=Vector2.INF
var destination_name:=""
var route:=PackedVector2Array()
var route_length:=0.
var turn_hint:={}
var destination:=Vector2.INF
var garage_near:=-1
var station_near:=-1
var closest_vehicle=null
var msg:=""
var msg_kind:=""
var msg_time:=0.
var card:=[]
var card_time:=0.
var banner:=[]
var banner_time:=0.
var visited:=[]
var owned:=["sport","bike"]
var outfits:=[0]
var paints:={"sport":0}
var tuned:=[]
var pad:=false
var pad_device:=0
var last_finished:=""
var fresh_start:=true
var photo_hud:=true
var can_capture:=true
var viewpoint:=-1
var interactions:=[]
var cancel_confirmation:=false

func _ready():
	var start=Time.get_ticks_msec()
	headless=DisplayServer.get_name()=="headless"
	var verifying=headless and "--verificar" in OS.get_cmdline_user_args()
	if verifying:testing=true
	print("K13 ",ProjectSettings.get_setting("application/config/version")," · ",OS.get_name()," · Godot ",Engine.get_version_info().string)
	get_tree().auto_accept_quit=false
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/city.json"))
	nav=Navigation.new()
	nav.build(data)
	camera=CameraRig.new()
	add_child(camera)
	camera.setup()
	sfx=Sound.new()
	add_child(sfx)
	sfx.setup()
	if !testing:
		progress.load_options(self)
		saved=progress.read()
	city=City.new()
	add_child(city)
	city.setup(data)
	fleet=Fleet.new()
	fleet.setup(city)
	var skins=city._load_geometry("res://world/people.k13",true)
	hero=Actor.new()
	add_child(hero)
	hero.setup(skins,fleet,0)
	hero.position=Vector3(-73.81,nav.ground(START),-62.53)
	hero.rotation.y=-1.22
	zone=nav.area(START)
	driving=Driving.new(nav)
	traffic=Traffic.new()
	add_child(traffic)
	traffic.setup(nav,fleet,skins)
	jobs=Missions.new()
	jobs.setup(nav)
	effects=Effects.new()
	add_child(effects)
	effects.setup(self)
	ui=Interface.new()
	var layer=CanvasLayer.new()
	add_child(layer)
	layer.add_child(ui)
	ui.setup(self)
	apply_options()
	traffic.refresh(START,true)
	traffic.show_vehicles(0.,0.)
	city.update_detail(hero.position)
	city.update_sun(hour,0.)
	camera.cover(0.)
	booted=true
	set_state("title")
	print("K13 ready · ",Time.get_ticks_msec()-start," ms · ",traffic.all.size()," vehicles · ",traffic.people.size()," pedestrians")

	if verifying:call_deferred("_verify_package")

func _verify_package():
	# Invoked only by the explicit headless Windows package check. Never load
	# or update a player's saved game while exercising the shipped data.
	start_game(false)
	interact_vehicle()
	var passed=vehicle!=null and vehicle.code=="sport"
	if passed:
		camera.mode=2
		vehicle.signal_to(2)
	for i in 36:simulate(1./60.,Vector2(0,1),false,false,0.,false)
	if passed:
		render_frame(.016)
		passed=camera.cockpit.visible and !vehicle.model.visible and vehicle.indicator==2
		passed=passed and vehicle.plate_text()=="1313 GTF" and camera.cockpit.speed.text.to_int()>0
		vehicle.signal_to(0)
		camera.mode=0
		render_frame(.016)
		passed=passed and vehicle.model.visible and !camera.cockpit.visible
	passed=passed and vehicle.speed>0. and jobs.active and jobs.stage>0
	set_state("map")
	ui._begin_search()
	ui._search_text("perales del rio")
	if ui.search_rows.is_empty():passed=false
	else:
		ui._pick_result(ui.search_rows[0])
		passed=passed and route.size()>2 and route_length>3000.
		var old_location=focus3()
		ui._panorama()
		render_frame(.016)
		passed=passed and street_view.active and !ui.chart.visible and !traffic.visible
		back()
		passed=passed and state=="map" and ui.chart.visible and traffic.visible and focus3()==old_location
		passed=passed and ui.directory.entries.size()>=1318
	if passed:
		# Exercise the packaged zoom file, the entrance search and the deck
		# itself. An unexported JPEG tile or missing walk surface must fail CI.
		var layer=ui.chart.layer
		layer._index_tiles()
		var decoded=false
		for tile in layer.index_tiles:
			if tile[1]!=1024 or !tile[0].has_point(Guide.VIEWS[40][1]):continue
			var image=Image.new()
			layer.tile_file.seek(tile[2])
			decoded=image.load_jpg_from_buffer(layer.tile_file.get_buffer(tile[3]))==OK and image.get_width()==tile[1]
			if decoded:break
		passed=decoded and layer.index_tiles.size()==84
		ui._begin_search()
		ui._search_text("el carmen")
		if ui.search_rows.is_empty() or ui.search_rows[0][0]!=Guide.VIEWS[40][0]:
			passed=false
		else:
			ui._pick_result(ui.search_rows[0])
			ui._panorama()
			var peak=0.
			for _i in 64:
				if !street_view.step(self,1.):break
				street_view.update(self,.4)
				var feet=camera.position.y-street_view.EYE
				peak=maxf(peak,feet)
				if absf(nav.walking_ground(street_view.location,feet)-feet)>.14:passed=false
			if peak<4.5:passed=false
			print("K13 gallery · ",street_view.tour.points.size()," stops · height ",peak," m · ",layer.index_tiles.size()," aerial tiles")
			back()
	if passed:print("K13 VERIFY OK")
	else:push_error("K13 VERIFY FAILED")
	get_tree().quit(0 if passed else 1)

func apply_options():
	city.quality(detail)
	traffic.density=density
	Engine.max_fps=[30,60,120][limit_fps]
	if !headless:
		get_viewport().msaa_3d=[Viewport.MSAA_DISABLED,Viewport.MSAA_2X,Viewport.MSAA_4X][detail]
		get_viewport().scaling_3d_scale=[.78,1.,1.][detail]
		if !testing:
			var mode=DisplayServer.window_get_mode()
			if fullscreen and mode!=DisplayServer.WINDOW_MODE_FULLSCREEN:DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
			if !fullscreen and mode==DisplayServer.WINDOW_MODE_FULLSCREEN:DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)

func focus2()->Vector2:
	return vehicle.flat() if vehicle else hero.flat()

func focus3()->Vector3:
	return vehicle.position if vehicle else hero.position

func set_state(next:String):
	if !booted:return
	if street_view.active:street_view.stop(self)
	if state=="settings" and next!=state and !testing:progress.save_options(self)
	if next in ["settings","help","confirm","credits"]:previous_menu=state
	if next=="photo":
		camera.photo_start(self)
		photo_hud=true
	if state=="photo" and next!="photo":
		camera.photo_end(self)
	state=next
	aiming=false
	jump_queued=false
	look_back=false
	if !headless and !testing:
		Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if next in ["play","photo"] else Input.MOUSE_MODE_VISIBLE
	ui.change(next)
	effects.visible=playing and state!="photo"
	if next=="map":update_route()

func back():
	if street_view.active:
		street_view.stop(self)
		return
	match state:
		"play":set_state("pause")
		"title":return
		"settings","help","credits","confirm":set_state(previous_menu)
		"shop","travel","jobs","wardrobe","dealer":set_state("phone")
		_:set_state("play" if playing else "title")
	sfx.play("click")

func start_game(resume:=false):
	if playing:
		set_state("play")
		return
	playing=true
	fresh_start=!resume
	hero.visible=true
	hero.position=Vector3(START.x,nav.ground(START),START.y)
	hero.rotation.y=1.16
	camera.set_angle(.94)
	camera.tilt=.139
	visited=["centro"]
	if resume and saved:
		_restore(saved)
	else:
		jobs.start(-1,self)
	zone=nav.area(focus2())
	zone_timer=3.54
	traffic.refresh(focus2(),false)
	city.update_sun(hour,0.,wetness)
	city.update_detail(focus3())
	_refresh_hud()
	update_route()
	set_state("play")
	camera.update(self,.016)
	sfx.play("open")

func _restore(d:Dictionary):
	cash=maxi(0,int(d.cash))
	health=clampf(d.get("health",100.),15.,100.)
	hour=fposmod(d.hour,24.)
	weather=clampi(d.get("weather",0),0,2)
	wetness=1. if weather==1 else 0.
	sfx.channel=clampi(d.get("station",0),0,3)
	total_time=maxf(0.,d.get("seconds",0.))
	distance_total=maxf(0.,d.get("distance",0.))
	owned=d.owned.duplicate()
	paints=d.paints.duplicate()
	tuned=d.tuned.duplicate()
	outfits=d.outfits.map(func(k):return int(k))
	hero.dress(clampi(d.outfit,0,3))
	visited=d.get("visited",["centro"]).duplicate()
	jobs.story=clampi(d.story,0,jobs.CHAPTERS.size())
	jobs.rewards=d.extras.map(func(k):return int(k))
	jobs.collected=d.badges.duplicate()
	jobs.records=d.records.duplicate()
	var p=Vector2(d.x,d.z).clamp(nav.bounds.position+Vector2.ONE*3.,nav.bounds.end-Vector2.ONE*3.)
	var y=nav.ground(p)
	if !d.car.is_empty() and fleet.types.has(d.car.code):
		var v=null
		for candidate in traffic.all:
			if candidate.code==d.car.code and candidate.flat().distance_to(p)<7.:
				v=candidate
				break
		if v==null:v=traffic.spawn(d.car.code,p,d.yaw,int(d.car.paint))
		v.set_xz(p)
		v.rotation.y=d.yaw
		v.position.y=y
		if v.drive_type=="air":
			v.position.y=clampf(d.car.get("y",y),y,232.)
			v.height=v.position.y-y
			if v.code=="plane" and v.height>1.5:v.speed=34.
		elif v.code=="boat":v.position.y=.044
		v.health=clampf(d.car.health,0.,100.)
		v.repaint(int(d.car.paint))
		if d.car.has("registration"):v.set_registration(int(d.car.registration))
		v.owned=d.car.get("owned",false)
		v.nitro=clampf(d.car.get("nitro",100.),0.,100.)
		_enter(v,true)
	else:
		y=nav.walking_ground(p,d.get("floor_y",y))
		hero.set_xz(nav.resolve(p,.31,y,true))
		hero.position.y=y
		hero.rotation.y=d.yaw
		hero.water=nav.in_water(hero.flat())
	camera.set_angle(d.yaw)
	traffic.level=clampi(d.get("alert",0),0,5)
	if traffic.level>0:traffic.delay=5.
	if d.has("waypoint"):
		waypoint=Vector2(d.waypoint[0],d.waypoint[1])
		destination_name=d.get("destination","Destino")
	if d.get("active",false):
		var id=clampi(d.get("index",-1),-1,jobs.EXTRAS.size()-1)
		var marker=waypoint
		var marker_name=destination_name
		jobs.start(id,self)
		waypoint=marker
		destination_name=marker_name
		if jobs.active and jobs.job[4]==0:
			jobs.stage=clampi(d.get("stage",0),0,jobs.job[5].size()-1)
			jobs.initial_vehicle=d.get("required_car","")
			jobs._select(self)
			jobs.counter=maxf(0.,d.get("counter",0.))
			jobs.running=jobs.stage>0
			if jobs.stage>0:card_time=0.
	notify_user("Partida recuperada","good")

func save_game(announce:=true):
	if !playing:return false
	save_time=0.
	if testing:return true
	var snapshot=progress.snapshot(self)
	var ok=progress.store(snapshot)
	if ok:
		saved=snapshot
		save_pulse=1.36
		if announce:notify_user("Partida guardada","good")
	else:notify_user("Error al guardar la partida","danger")
	return ok

func return_title():
	if closing:return
	if !save_game(false):return
	closing=true
	sfx.shutdown()
	get_tree().reload_current_scene()

func quit_game():
	if closing:return
	closing=true
	if playing:save_game(false)
	if !testing:progress.save_options(self)
	sfx.shutdown()
	if !headless:
		await get_tree().create_timer(.12).timeout
	get_tree().quit()

func _notification(what):
	if !booted:return
	if what==NOTIFICATION_WM_CLOSE_REQUEST:quit_game()
	elif what==NOTIFICATION_APPLICATION_FOCUS_OUT and !testing:
		if street_view.active:street_view.stop(self)
		elif state in ["play","photo"]:set_state("pause")

func notify_user(text:String,kind:="info"):
	msg=text
	msg_kind=kind
	msg_time=2.75

func call_card(who:String,text:String):
	card=[who,text]
	card_time=7.
	sfx.play("message",.42)

func big_banner(small:String,title:String,reward:String):
	banner=[small,title,reward]
	banner_time=5.

func bump(weight:float):
	camera.quake=maxf(weight,camera.quake)
	sfx.play("crash",clampf(.42+weight,.31,.89),randf_range(.83,1.08))
	effects.burst(focus3()+Vector3.UP*.66,Color("ffb64e"),12,4.7)

func hurt(amount:float,source:String):
	if invincible>0.:return
	invincible=.89
	health=maxf(0.,health-amount)
	hero.stagger=.36
	bump(.38)
	notify_user(source+"  ·  −"+str(roundi(amount))+" salud","danger")
	if health<=0:revive(false)

func revive(arrested:bool):
	var penalty=mini(cash,240 if arrested else 160)
	cash-=penalty
	traffic.clear_search()
	if vehicle:_exit(true)
	health=100.
	stamina=100.
	var p=Vector2(-249,-476) if arrested else Vector2(-876,-840)
	warp(p,false)
	big_banner("MÉDICO" if !arrested else "COMISARÍA","Recuperación" if !arrested else "Detención","−"+str(penalty)+" €")
	sfx.play("error")
	invincible=5.

func _refresh_hud():
	var p=focus2()
	var area=nav.area(p)
	if area[0]!=zone[0]:
		zone=area
		zone_timer=3.2
		if !visited.has(zone[0]):visited.append(zone[0])
	var q=nav.near_street(p)
	street=q.name if q.d<21. else "Getafe"
	if hero.water or vehicle and vehicle.code=="boat":
		street="Los Lagos" if nav.in_lake(p) else "Río Manzanares"
	viewpoint=Guide.nearest(p,13.) if !vehicle and !hero.water else -1
	if zone[0]=="base" and q.d>14.:street="Aeroclub"
	garage_near=-1
	for i in nav.data.garages.size():
		var pair=nav.data.garages[i]
		if p.distance_to(Vector2(pair[0],pair[1]))<16.:
			garage_near=i
			break
	station_near=-1
	for i in nav.data.stations.size():
		var pair=nav.data.stations[i]
		if p.distance_to(Vector2(pair[0],pair[1]))<12.:
			station_near=i
			break
	closest_vehicle=traffic.closest(p,hero.position.y) if !vehicle else null

func waypoint_to(p:Vector2,label:String):
	waypoint=p
	destination_name=label
	update_route()
	sfx.play("gate",.49)

func update_route():
	var p=focus2()
	if waypoint!=NONE and p.distance_to(waypoint)<9.:
		waypoint=NONE
		destination_name=""
		notify_user("Has llegado al destino","good")
	destination=waypoint if waypoint!=NONE else jobs.objective
	route=PackedVector2Array()
	route_length=0.
	turn_hint={}
	if destination!=NONE:
		if vehicle and vehicle.drive_type=="boat" and destination.distance_to(nav.river_point(destination))<45:
			route=nav.river_path(p,destination)
		else:
			var free_movement=vehicle!=null and vehicle.drive_type in ["air","boat"]
			var driving_route=vehicle!=null and !free_movement and vehicle.code!="bike"
			# In the gallery follow the successive landings instead of detouring to the street.
			if vehicle==null and waypoint==NONE and jobs.active and jobs.current[0]=="gallery":
				free_movement=p.distance_to(destination)<118.
			route=nav.path(p,destination,free_movement,driving_route)
			if !free_movement:turn_hint=nav.next_turn(route)
		route_length=nav.route_length(route)
	route_tick=.53

func interact_vehicle():
	if vehicle:
		_exit(false)
		return
	var candidate=traffic.closest(hero.flat(),hero.position.y)
	if !candidate:
		notify_user("Acércate a un vehículo para subir")
		return
	if absf(candidate.speed)>18.:
		notify_user("Espera a que reduzca la velocidad")
		return
	_enter(candidate,false)

func _enter(v,quiet:bool):
	if !quiet:
		if v.role in ["traffic","patrol"]:
			traffic.vandalism(2 if v.code=="police" else 1,self,"Vehículo ocupado")
			v.velocity*=.25
			v.speed*=.25
		elif v.code in ["police","fire","ambulance"] and !v.owned and !v.entered:
			var allowed=jobs.active and jobs.current[0]=="vehicle" and jobs.current[4]==v.code
			if !allowed:traffic.vandalism(1,self,"Vehículo de servicio")
	traffic.take(v)
	vehicle=v
	v.tuned=tuned.has(v.code)
	hero.water=false
	hero.crouch=false
	hero.guard=false
	hero.visible=v.drive_type=="two"
	walk_vel=Vector2.ZERO
	height=0.
	rise=0.
	camera.set_angle(v.rotation.y)
	camera.reset=true
	closest_vehicle=null
	route_tick=0.
	if !quiet:
		sfx.play("door",.73,.92 if v.drive_type=="road" else 1.24)
		music_time=3.1
		notify_user(v.spec.name+"   ·   "+v.spec.category)
	_rider(0.)

func _exit(force:bool)->bool:
	if !vehicle:return true
	var v=vehicle
	if !force and v.height>2.42 and v.drive_type!="air":
		notify_user("Espera a tocar tierra")
		return false
	if !force and v.drive_type=="air" and v.position.y-nav.roof_at(v.flat())>2.4:
		notify_user("Aterriza antes de bajar")
		return false
	if !force and absf(v.speed)>9.7:
		notify_user("Frena para bajar del vehículo")
		return false
	var side=v.forward().rotated(PI*.5)
	var point=v.flat()
	var origin=v.flat()
	var found=false
	for offset in [side,-side,-v.forward(),v.forward()]:
		var radius=(v.spec.width*.5+.89 if absf(offset.dot(side))>.5 else v.spec.length*.5+.82)
		var dest=origin+offset*radius
		if v.code=="boat":
			var water_center=nav.river_point(origin)
			if origin.distance_to(water_center)>nav.bank*.54:
				dest=water_center+water_center.direction_to(origin)*(nav.bank+2.42)
		if v.drive_type=="air" and nav.roof_at(dest)>2. and nav.ground(dest)<2. and !force:continue
		if dest.distance_to(nav.resolve(dest,.364,nav.ground(dest),true))<.037:
			point=dest
			found=true
			break
	if !found and !force:
		notify_user("Busca espacio para abrir la puerta")
		return false
	camera.cockpit.release()
	traffic.leave(v)
	vehicle=null
	hero.visible=true
	hero.rotation=Vector3(0.,v.rotation.y,0.)
	hero.set_xz(point)
	hero.position.y=nav.ground(point)
	hero.water=nav.in_water(point)
	hero.pose(0.,0.)
	camera.set_angle(v.rotation.y)
	sfx.play("door")
	route_tick=0.
	return true

func _rider(dt:float):
	if vehicle==null:return
	if vehicle.drive_type=="two":
		hero.visible=true
		hero.position=vehicle.position+vehicle.transform.basis.z*.107
		hero.rotation=Vector3(vehicle.pitch,vehicle.rotation.y,vehicle.roll)
		hero.pose(dt,absf(vehicle.speed),false,vehicle.code)
	else:hero.visible=false

func warp(p:Vector2,keep_vehicle:bool,walk_y:float=-INF):
	if vehicle and !keep_vehicle:_exit(true)
	var q=nav.near_street(p)
	var to:Vector2=p
	var yaw:=0.
	if keep_vehicle and vehicle:
		if vehicle.code=="boat":
			to=nav.river_point(p)
			var heading=nav.tangent(to)
			yaw=atan2(-heading.x,-heading.y)
		else:
			to=q.p+nav.lane(q.a,q.b)
			var dir=nav.direction(q.a,q.b)
			yaw=atan2(-dir.x,-dir.y)
		if vehicle.drive_type=="air":
			to=Vector2(786,1589) if vehicle.code=="plane" else Vector2(661,1245)
			yaw=0.
		vehicle.velocity=Vector2.ZERO
		vehicle.speed=0.
		vehicle.height=0.
		vehicle.lift=0.
		vehicle.pitch=0.
		vehicle.roll=0.
		vehicle.position=Vector3(to.x,nav.ground(to),to.y)
		vehicle.rotation.y=yaw
	else:
		var floor_y=nav.walking_ground(to,walk_y)
		if !is_finite(walk_y) or absf(walk_y-floor_y)>.18 or nav.resolve(to,.34,floor_y).distance_squared_to(to)>.002:
			if !nav.free_site(to,.49):to=q.p
			floor_y=nav.ground(to)
		hero.position=Vector3(to.x,floor_y,to.y)
		hero.rotation=Vector3.ZERO
		hero.water=nav.in_water(to)
		hero.visible=true
	height=0.
	rise=0.
	walk_vel=Vector2.ZERO
	camera.set_angle(yaw)
	traffic.refresh(to,true)
	if vehicle:traffic.clear_arrival(vehicle)
	city.update_detail(focus3())
	_refresh_hud()
	route_tick=0.
	zone_timer=3.

func reset_position():
	if vehicle:
		if vehicle.health<=0.:vehicle.health=28.
		warp(focus2(),true)
	else:warp(nav.near_street(focus2()).p,false)
	notify_user("De vuelta en ruta")
	sfx.play("open")

func travel(p:Vector2,name_text:String,walk_y:float=-INF):
	if traffic.level>0:
		notify_user("Pierde la alerta antes de viajar","danger")
		sfx.play("error")
		return
	if jobs.active and jobs.running and jobs.job[4]>0:
		notify_user("Viaje rápido bloqueado durante la contrarreloj","danger")
		sfx.play("error")
		return
	var street_point=nav.near_street(p)
	var view=Guide.nearest(p,.5)
	var to=street_point.p+nav.lane(street_point.a,street_point.b).normalized()*(street_point.width+2.)
	if nav.free_site(p,.51) and (view>=0 or p.distance_to(street_point.p)<68 or nav.airfield.has_point(p) or nav.on_pier(p)):to=p
	var on_walkway=is_finite(walk_y) and absf(nav.walking_ground(p,walk_y)-walk_y)<.18 and nav.resolve(p,.34,walk_y).distance_squared_to(p)<.002
	if on_walkway:to=p
	for v in traffic.all:
		if on_walkway and absf(v.position.y-walk_y)>1.65:continue
		if v.flat().distance_to(p)>3.:continue
		var goal=p+v.forward().rotated(PI*.5)*(v.spec.width*.5+1.02)
		if v.code=="boat":
			goal=nav.river_point(p)+nav.river_point(p).direction_to(p)*14.25
		if nav.free_site(goal,.42):to=goal
		break
	if p.distance_to(nav.hill)<2.:
		view=0
		to=Guide.VIEWS[0][1]
	warp(to,false,walk_y if to==p else -INF)
	if view>=0:
		var aim:Vector3=Guide.VIEWS[view][3]
		var toward=hero.flat().direction_to(Vector2(aim.x,aim.z))
		camera.set_angle(atan2(-toward.x,-toward.y)+(.206 if view==0 else .046))
		var dist=hero.flat().distance_to(Vector2(aim.x,aim.z))
		camera.tilt=clampf(-atan2(aim.y-hero.position.y-1.6,maxf(3.,dist))*.76,-.161,.136)
		hero.rotation.y=camera.yaw
	hour=fposmod(hour+.44,24.)
	city.update_sun(hour,sim_time,wetness)
	update_route()
	set_state("play")
	notify_user("Viaje rápido   ·   "+name_text,"good")
	sfx.play("open")

func charge(cost:int)->bool:
	if cash<cost:
		notify_user("Faltan "+str(cost-cash)+" €","danger")
		sfx.play("error")
		return false
	cash-=cost
	sfx.play("coin",.42)
	return true

func deliver(code:String):
	var spec=fleet.types[code]
	if spec.category in ["Agua","Aire"]:
		var goal=Vector2(786,1589) if code=="plane" else Vector2(661,1245) if code=="heli" else nav.docks[0][0]+nav.docks[0][1]*11.28
		for v in traffic.all:
			if v.code==code and v.flat().distance_to(goal)<12:
				goal=v.flat()
				break
		waypoint_to(goal,spec.name)
		set_state("play")
		return
	if traffic.level>0:
		notify_user("No hay entregas durante una persecución","danger")
		return
	if vehicle and (vehicle.height>1.8 or absf(vehicle.speed)>9.6):
		notify_user("Detente antes de pedir un vehículo")
		return
	var q=nav.near_street(focus2())
	var direction=nav.direction(q.a,q.b)
	var p=q.p+nav.lane(q.a,q.b)
	var free=false
	for extra in [0.,8.,-8.,16.,-16.,24.]:
		var candidate=p+direction*extra
		if !nav.free_site(candidate,1.51):continue
		var ok=true
		for other in traffic.nearby:
			if other.flat().distance_to(candidate)<(spec.length+other.spec.length)*.52+.44:
				ok=false
				break
		if ok:
			p=candidate
			free=true
			break
	if !free:
		notify_user("No hay sitio en esta calle. Prueba en otra.")
		return
	if !owned.has(code):
		if !charge(int(spec.price)):return
		owned.append(code)
	if vehicle:_exit(true)
	var old=null
	for v in traffic.all:
		if v.code==code and v.owned and v.role=="park":
			old=v
			break
	if old:traffic.remove(old)
	var car=traffic.spawn(code,p,atan2(-direction.x,-direction.y),paints.get(code,-1))
	car.owned=true
	traffic.refresh(p)
	_enter(car,true)
	traffic.clear_arrival(car)
	set_state("play")
	notify_user("Entrega   ·   "+spec.name,"good")
	sfx.play("door")
	save_game(false)

func customize(action:String,id:=0):
	match action:
		"fix":
			if vehicle:
				if vehicle.health>=99.9:
					notify_user("El vehículo está en perfecto estado")
					return
				if !charge(80):return
				vehicle.health=100.
				notify_user("Reparación completada","good")
		"paint":
			if !vehicle or vehicle.paint==id or !charge(65):return
			vehicle.repaint(id)
			paints[vehicle.code]=id
			notify_user("Nuevo color   ·   "+fleet.NAMES[id],"good")
		"tune":
			if !vehicle or vehicle.tuned or !charge(650):return
			vehicle.tuned=true
			tuned.append(vehicle.code)
			notify_user("Mejora de motor instalada","good")
		"outfit":
			if !outfits.has(id):
				if !charge(140):return
				outfits.append(id)
			hero.dress(id)
			notify_user("Conjunto   ·   "+OUTFITS[id],"good")
	save_game(false)

func melee():
	if vehicle or attack_cooldown>0.:return
	attack_cooldown=.41
	hero.action()
	hero.rotation.y=camera.yaw
	sfx.play("punch",.6)
	var p=hero.flat()
	for actor in traffic.people:
		var diff=actor.flat()-p
		if absf(actor.position.y-hero.position.y)<1.53 and diff.length_squared()<5.7 and camera.aim().dot(diff.normalized())>-.03:
			actor.stagger=.91
			actor.flee=3.63
			actor.free_velocity=diff.normalized()
			actor.set_xz(nav.resolve(actor.flat()+diff.normalized()*.76,.31,actor.position.y))
			traffic.vandalism(1,self,"Pelea callejera")
			effects.burst(actor.position+Vector3.UP*1.3,Color("ffe5a0"),9,2.1)
			break

func paint():
	if vehicle or attack_cooldown>0.:return
	attack_cooldown=.34
	paint_time=sim_time
	hero.action()
	hero.rotation.y=camera.yaw
	var dir=camera.aim()
	var p=hero.flat()
	var endpoint=p+dir*11.4
	var color=Color.from_hsv(floorf(fposmod(time*.17,1.)*24.)/24.,.83,.98)
	for i in range(1,48):
		var q=p+dir*i*.245
		if !nav.free_site(q,.17):
			endpoint=q-dir*.26
			break
		for actor in traffic.people:
			if absf(actor.position.y-hero.position.y)<1.63 and actor.flat().distance_to(q)<.77:
				actor.flee=3.5
				actor.free_velocity=dir
				actor.stagger=.6
				traffic.vandalism(1,self,"Pintura en la calle")
				endpoint=q
				break
		if endpoint==q:break
	effects.paint_blob(hero.position+Vector3.UP*1.39,Vector3(endpoint.x,nav.walking_ground(endpoint,hero.position.y)+.08,endpoint.y),color)
	sfx.play("spray",.55)

func horn():
	if !vehicle:return
	if vehicle.code in ["police","ambulance","fire"]:vehicle.emergency=!vehicle.emergency
	else:sfx.play("horn",.57,1.44 if vehicle.drive_type=="two" else .72 if vehicle.spec.length>6 else 1.)
	for a in traffic.people:
		if absf(a.position.y-vehicle.position.y)<2.11 and a.flat().distance_to(vehicle.flat())<9.3:
			a.free_velocity=vehicle.flat().direction_to(a.flat())
			a.flee=1.6

func _on_foot(dt:float,axis:Vector2,sprint:bool,duck:bool):
	hero.rotation.x=0.
	hero.rotation.z=0.
	var old=hero.flat()
	var f=camera.aim()
	var desired=(axis.y*f+axis.x*Vector2(-f.y,f.x)).limit_length(1.)
	hero.crouch=duck and height<.13 and !hero.water
	var run=sprint and stamina>0. and !hero.crouch and desired.length()>.1
	var pace=7.85 if run else (1.47 if strolling else 4.07)
	if hero.crouch:pace=1.89
	if hero.water:pace=3.8 if run else 2.45
	if aiming:pace*=.61
	stamina=clampf(stamina+dt*(-6.7 if run else 9.7),0.,100.)
	walk_vel=walk_vel.move_toward(desired*pace,dt*(12. if height>.22 else 32.))
	if aiming:hero.rotation.y=lerp_angle(hero.rotation.y,camera.yaw,clampf(dt*16.,0.,1.))
	elif walk_vel.length()>.19 and hero.gesture<.18:
		hero.rotation.y=lerp_angle(hero.rotation.y,atan2(-walk_vel.x,-walk_vel.y),minf(dt*13.,1.))
	if jump_queued and height<.028 and !hero.water:
		rise=6.01 if run else 5.57
		sfx.play("jump",.42)
	jump_queued=false
	var p=old+walk_vel*dt
	p=traffic.avoid_parked(p,hero.position.y)
	p=nav.resolve(p,.336,hero.position.y,true)
	var floor_y=nav.walking_ground(p,hero.position.y)
	if floor_y-hero.position.y>.54:
		p=old
		floor_y=nav.walking_ground(p,hero.position.y)
	var entry=nav.in_water(p)
	if entry!=hero.water:
		hero.water=entry
		sfx.play("splash",.65)
	rise-=dt*15.3
	hero.position.y+=dt*rise
	if hero.position.y<floor_y:
		if rise< -9.:hurt((absf(rise)-8.)*2.7,"Caída")
		if rise< -5.:sfx.play("land",.37)
		hero.position.y=floor_y
		rise=0.
	hero.set_xz(p)
	height=hero.position.y-floor_y
	hero.pose(dt,minf(walk_vel.length(),p.distance_to(old)/maxf(dt,.00001)),height>.117,"",height)
	if height<.05 and hero.footfall:
		sfx.play("splash" if hero.water else "step",.19 if hero.crouch or strolling and !run else .24,randf_range(.92,1.1))

func simulate(dt:float,axis:Vector2,hand:bool,sprint:bool,climb:float,duck:bool):
	sim_time+=dt
	total_time+=dt
	hour=fposmod(hour+dt/83.,24.)
	wetness=move_toward(wetness,1. if weather==1 or (weather==2 and fmod(total_time,285.)>197.) else 0.,dt*.45)
	invincible=maxf(0.,invincible-dt)
	attack_cooldown=maxf(0.,attack_cooldown-dt)
	music_time=maxf(0.,music_time-dt)
	zone_timer=maxf(0.,zone_timer-dt)
	card_time=maxf(0.,card_time-dt)
	banner_time=maxf(0.,banner_time-dt)
	var old=focus2()
	if vehicle:
		driving.wetness=wetness
		driving.step(vehicle,dt,axis.y,axis.x,hand,sprint,climb)
		if driving.impact>4.:
			bump(clampf(driving.impact*.013,.12,.76))
			if driving.impact>25.:
				hurt((driving.impact-25.)*.62,"Colisión")
			if vehicle and vehicle.health<=0.:notify_user("Avería   ·   Lleva el vehículo a un taller","danger")
		if driving.landed>.51:
			cash+=mini(120,int(driving.landed*42.))
			sfx.play("land",.84)
			notify_user("Salto   %.1f s   ·   +%d €" % [driving.landed,mini(120,int(driving.landed*42.))],"good")
		_rider(dt)
		stamina=minf(100.,stamina+dt*11.)
	else:
		driving.boosting=false
		driving.drift=0.
		driving.landed=0.
		_on_foot(dt,axis,sprint,duck)
	if health<100. and traffic.level==0 and invincible<=0:health=minf(100.,health+dt*.88)
	distance_total+=minf(4.,old.distance_to(focus2()))
	traffic.step(self,dt)
	jobs.step(self,dt)
	period-=dt
	route_tick-=dt
	save_time+=dt
	if period<=0.:
		period=.155
		_refresh_hud()
		city.update_detail(focus3())
		city.update_sun(hour,sim_time,wetness)
	if route_tick<=0.:update_route()
	if save_time>=48.:save_game(false)

func held(key:Key)->bool:
	return Input.is_physical_key_pressed(key) or Input.is_key_pressed(key)

func joy(button:JoyButton)->bool:
	return pad and Input.is_joy_button_pressed(pad_device,button)

func stick(axis:JoyAxis)->float:
	var v=Input.get_joy_axis(pad_device,axis)
	return v if absf(v)>.154 else 0.

func _physics_process(dt:float):
	if !booted or testing or closing:return
	if state!="play":
		if state=="title":
			hero.pose(dt,0.)
		return
	var drive=Vector2(float(held(KEY_D) or held(KEY_RIGHT))-float(held(KEY_A) or held(KEY_LEFT)),
			float(held(KEY_W) or held(KEY_UP))-float(held(KEY_S) or held(KEY_DOWN)))
	var climb=float(held(KEY_SPACE) or held(KEY_Q))-float(held(KEY_CTRL) or held(KEY_E))
	var hand=held(KEY_SPACE)
	var sprint=held(KEY_SHIFT)
	look_back=held(KEY_V)
	aiming=Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and vehicle==null
	if pad:
		drive.x+=stick(JOY_AXIS_LEFT_X)
		drive.y+=stick(JOY_AXIS_TRIGGER_RIGHT)-stick(JOY_AXIS_TRIGGER_LEFT) if vehicle else -stick(JOY_AXIS_LEFT_Y)
		var aim=Vector2(stick(JOY_AXIS_RIGHT_X),stick(JOY_AXIS_RIGHT_Y))
		if aim.length()>.1:camera.orbit(aim*dt*810.,false)
		hand=hand or joy(JOY_BUTTON_A)
		sprint=sprint or joy(JOY_BUTTON_LEFT_SHOULDER)
		climb+=float(joy(JOY_BUTTON_A))-float(joy(JOY_BUTTON_B))
		look_back=joy(JOY_BUTTON_RIGHT_STICK)
		aiming=!vehicle and stick(JOY_AXIS_TRIGGER_LEFT)>.4
	simulate(dt,drive.clamp(Vector2(-1,-1),Vector2.ONE),hand,sprint,clampf(climb,-1.,1.),held(KEY_CTRL))

func _process(dt:float):
	if !booted or testing or closing:return
	render_frame(minf(dt,.12))

func render_frame(dt:float):
	time+=dt
	msg_time=maxf(0.,msg_time-dt)
	save_pulse=maxf(0.,save_pulse-dt)
	if state=="title" or !playing:camera.cover(time)
	elif street_view.active:street_view.update(self,dt)
	elif state in ["play","photo"]:
		camera.update(self,dt)
	if state=="play":
		fleet.wetness=wetness
		traffic.show_vehicles(dt,city.night)
		effects.step(self,dt)
	sfx.update(self,dt)
	ui.redraw(self,dt)

func next_radio():
	sfx.channel=(sfx.channel+1)%sfx.CHANNELS.size()
	music_time=3.3
	sfx.play("click")

func capture_photo():
	if !can_capture or headless or state!="photo":return
	can_capture=false
	ui.queue_redraw()
	await RenderingServer.frame_post_draw
	if state!="photo":
		can_capture=true
		return
	var stem="Getafe_"+Time.get_datetime_string_from_system(false,true).replace(":","-").replace(" ","_")
	var filename=stem+".png"
	var suffix=1
	while FileAccess.file_exists("user://"+filename):
		suffix+=1
		filename=stem+"_%02d.png"%suffix
	var ok=get_viewport().get_texture().get_image().save_png("user://"+filename)==OK
	can_capture=true
	if ok:notify_user("Foto guardada en GetafeK13   ·   "+filename,"good")
	else:notify_user("Error al guardar la foto","danger")
	sfx.play("click")

func _input(event):
	if !booted or testing or closing:return
	if state=="map" and ui.search_key(event):return
	if event is InputEventJoypadMotion or event is InputEventJoypadButton:
		if event is InputEventJoypadButton or absf(event.axis_value)>.23:
			pad=true
			pad_device=event.device
	elif event is InputEventKey or event is InputEventMouseButton:pad=false
	if event is InputEventMouseMotion and state in ["play","photo"]:
		camera.orbit(event.screen_relative,state=="photo")
		return
	if event is InputEventMouseButton and event.pressed and state in ["play","photo"]:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP:camera.change_zoom(-1,state=="photo")
			MOUSE_BUTTON_WHEEL_DOWN:camera.change_zoom(1,state=="photo")
			MOUSE_BUTTON_LEFT:
				if state=="play":
					if vehicle:horn()
					else:paint()
		return
	var key=0
	if event is InputEventKey and event.pressed and !event.echo:key=event.keycode
	if event is InputEventJoypadButton and event.pressed:
		if state in ["play","photo"]:
			key={JOY_BUTTON_START:KEY_ESCAPE,JOY_BUTTON_BACK:KEY_M,JOY_BUTTON_Y:KEY_F,JOY_BUTTON_A:KEY_SPACE,
				JOY_BUTTON_X:KEY_X,JOY_BUTTON_RIGHT_SHOULDER:KEY_R,JOY_BUTTON_B:KEY_E,JOY_BUTTON_DPAD_UP:KEY_TAB,
				JOY_BUTTON_DPAD_DOWN:KEY_C,JOY_BUTTON_DPAD_LEFT:KEY_H,JOY_BUTTON_DPAD_RIGHT:KEY_L}.get(event.button_index,0)
		else:
			key={JOY_BUTTON_START:KEY_ESCAPE,JOY_BUTTON_B:KEY_ESCAPE,JOY_BUTTON_A:KEY_ENTER,JOY_BUTTON_Y:KEY_F,
				JOY_BUTTON_DPAD_UP:KEY_UP,JOY_BUTTON_DPAD_DOWN:KEY_DOWN,JOY_BUTTON_DPAD_LEFT:KEY_LEFT,
				JOY_BUTTON_DPAD_RIGHT:KEY_RIGHT,JOY_BUTTON_BACK:KEY_M}.get(event.button_index,0)
		if state=="map" and event.button_index==JOY_BUTTON_RIGHT_SHOULDER:key=KEY_TAB
		if state=="map" and event.button_index==JOY_BUTTON_X:key=KEY_V
		if state=="photo" and event.button_index==JOY_BUTTON_B:key=KEY_ESCAPE
	if key==KEY_F11:
		fullscreen=!fullscreen
		apply_options()
		return
	if street_view.active:
		street_view.handle(self,event,key)
		return
	if key==KEY_ESCAPE:
		back()
		return
	if state=="photo":
		if key in [KEY_P,KEY_M]:back()
		elif key in [KEY_SPACE,KEY_ENTER,KEY_F12]:capture_photo()
		elif key==KEY_H:photo_hud=!photo_hud
		elif key==KEY_C:camera.cycle_photo(self)
		return
	if state!="play":
		ui.handle(event,key)
		return
	match key:
		KEY_B:
			if !vehicle:
				strolling=!strolling
				notify_user("Paseo  ·  Mayús para correr" if strolling else "Trote")
		KEY_M:set_state("map")
		KEY_TAB,KEY_T:set_state("phone")
		KEY_J:set_state("jobs")
		KEY_P:set_state("photo")
		KEY_F:interact_vehicle()
		KEY_E:
			if vehicle and vehicle.drive_type=="air":return
			if garage_near>=0:set_state("shop")
			elif station_near>=0:set_state("travel")
			elif !vehicle:interact_vehicle()
		KEY_SPACE:
			if !vehicle:jump_queued=true
		KEY_Z,KEY_X,KEY_I:
			if vehicle and vehicle.supports_signals():
				var setting=-1 if key==KEY_Z else 1 if key==KEY_X else 2
				vehicle.signal_to(0 if vehicle.indicator==setting else setting)
				sfx.play("click",.47)
			elif key==KEY_X:
				if vehicle:horn()
				else:melee()
		KEY_G:
			if garage_near>=0:set_state("shop")
			else:set_state("dealer")
		KEY_H:horn()
		KEY_R:
			if pad and !vehicle:paint()
			else:next_radio()
		KEY_L:
			if vehicle:
				vehicle.lamp_override=(vehicle.lamp_override+1)%3
				notify_user(["Luces automáticas","Luces encendidas","Luces apagadas"][vehicle.lamp_override])
		KEY_C:
			camera.switch_view()
			notify_user(["Cámara de seguimiento","Cámara amplia","Primera persona"][camera.mode])
		KEY_BACKSPACE:reset_position()
		KEY_F5:save_game()
		KEY_F1:set_state("help")
		KEY_F6:
			weather=(weather+1)%3
			notify_user(WEATHER[weather])
		KEY_N:
			hour=fposmod(hour+4.,24.)
			notify_user("Hora   %02d:%02d" % [floori(hour),floori(fmod(hour,1.)*60.)])
