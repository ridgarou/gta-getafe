extends SceneTree
## Optional offline guide. Export the same search entries, destinations
## and paths as the executable. No physical input or access to saved games.
const Guide=preload("res://game/guide.gd")
const DP=[Vector3.FORWARD,Vector3.RIGHT,Vector3.BACK,Vector3.LEFT,Vector3.UP,Vector3.DOWN]
var target:String
var game
var failures:=0
var count:=0

func _initialize():
	call_deferred("start")

func store_json(name_text:String,content):
	var output=FileAccess.open(target.path_join(name_text+".json"),FileAccess.WRITE)
	if output==null:
		printerr("Cannot open ",name_text)
		failures+=1
		return
	output.store_string(JSON.stringify(content))
	output.close()

func export_index():
	var nav=game.nav
	var missions=preload("res://game/missions.gd")
	var data={"places":[],"missions":[]}
	for v in Guide.VIEWS:data.places.append([v[0],v[1].x,v[1].y])
	for m in [missions.EXTRAS[missions.WALK], missions.CHAPTERS[0]]:
		var stops=m[5]
		var mission={"name":m[0],"stops":[],"legs":[]}
		var total=0.
		for i in stops.size():
			mission.stops.append([stops[i][1],stops[i][2],stops[i][3]])
			if i>0:
				var leg=nav.path(Vector2(stops[i-1][1],stops[i-1][2]),Vector2(stops[i][1],stops[i][2]),false,stops[i][0]!="foot")
				total+=nav.route_length(leg)
				var points=[]
				for pt in leg:points.append([pt.x,pt.y])
				mission.legs.append(points)
		mission["km"]=total/1000.
		data.missions.append(mission)
	store_json("nav",data)
	game.ui._begin_search()
	var entries=[]
	var streets=0
	for v in game.ui.directory.entries:
		entries.append([v[0],snapped(v[1].x,.1),snapped(v[1].y,.1),v[3]])
		if v[3]==3:streets+=1
	print("INDEX ",entries.size()," streets ",streets)
	store_json("search",entries)
	game.ui._end_search()

func capture(i:int):
	var vi=Guide.VIEWS[i]
	var cam=game.camera
	game.street_view.start(game,vi[1],vi[0])
	game.ui.visible=false
	game.ui.chart.hide()
	if game.street_view.origin.distance_to(vi[2])>.01:
		printerr("Mismatch ",vi[0])
		failures+=1
	var origin=vi[2]
	var dir=origin.direction_to(vi[3])
	var meta={"name":vi[0],"location":[vi[1].x,vi[1].y],"district":game.nav.area(vi[1])[1],
		"camera":[origin.x,origin.y,origin.z],"yaw":rad_to_deg(atan2(dir.x,-dir.z)),
		"pitch":rad_to_deg(asin(dir.y)),"fov":vi[4],"time":vi[5]}
	store_json("cube/%02d"%(i+1),meta)
	cam.fov=90.
	cam.keep_aspect=Camera3D.KEEP_HEIGHT
	for face in DP.size():
		var up=Vector3.UP if face<4 else (Vector3.BACK if face==4 else Vector3.FORWARD)
		cam.look_at_from_position(origin,origin+DP[face],up)
		if face==0:await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var buffer=root.get_texture().get_image()
		if buffer.get_width()!=buffer.get_height():
			printerr("Use a square window for the six sides. Got ",buffer.get_size())
			quit(3)
			return
		buffer.convert(Image.FORMAT_RGB8)
		if buffer.save_webp(target.path_join("cube/%02d-%d.webp"%[i+1,face]),true,.88)!=OK:failures+=1
		count+=1
	game.street_view.stop(game)
	print("PANORAMA ",i+1,"  ",vi[0],"  ",count," frames")

func start():
	var args=OS.get_cmdline_user_args()
	if args.is_empty() or (args.size()>1 and DisplayServer.get_name()=="headless"):
		printerr("Specify the output directory. Rendering also needs a display.")
		quit(2)
		return
	target=args[0]
	DirAccess.make_dir_recursive_absolute(target.path_join("cube"))
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
	root.content_scale_size=Vector2i.ZERO
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	game.jobs.cancel(game)
	game.ui.visible=false
	game.city.quality(2)
	root.msaa_3d=Viewport.MSAA_4X
	game.set_state("map")
	game.ui.visible=false
	game.effects.visible=false
	if args.size()==1:export_index()
	elif args[1]=="all":
		for i in Guide.VIEWS.size():await capture(i)
	else:
		for num in args.slice(1):
			if !num.is_valid_int() or int(num)<1 or int(num)>Guide.VIEWS.size():
				printerr("Unknown postcard ",num)
				failures+=1
				continue
			await capture(int(num)-1)
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	print("CUBES ",count," frames ",failures," failures")
	quit(1 if failures>0 else 0)
