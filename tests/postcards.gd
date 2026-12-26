extends SceneTree
## Render authored vistas in-engine and make the selection sheet the map uses.
## godot --audio-driver Dummy --resolution 1280x720 --script res://tests/postcards.gd -- /tmp/postcards --sheet
const Guide=preload("res://game/guide.gd")

func _initialize():
	call_deferred("start")

func start():
	var args=OS.get_cmdline_user_args()
	if args.is_empty() or DisplayServer.get_name()=="headless":
		quit(2)
		return
	var dir=args[0]
	var all=args.has("--sheet")
	var refresh=args.has("--refresh")
	var picks=args.slice(1)
	DirAccess.make_dir_recursive_absolute(dir)
	var game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	game.jobs.cancel(game)
	game.ui.visible=false
	game.city.quality(2)
	root.msaa_3d=Viewport.MSAA_4X
	var count=Guide.VIEWS.size()
	var sheet=Image.create_empty(Guide.COLUMNS*Guide.TILE.x,ceili(float(count)/Guide.COLUMNS)*Guide.TILE.y,false,Image.FORMAT_RGB8)
	var failed=0
	# Allow the newest locations to be reviewed while older views render.
	var order=range(count)
	if all and args.has("--new-first"):order=order.slice(40)+order.slice(0,40)
	for i in order:
		if !all and picks and !picks.has(str(i)):
			if refresh:
				var previous=Image.load_from_file(dir.path_join("%02d.png"%i))
				if previous==null or previous.is_empty():
					printerr("No previous capture for ",i)
					failed+=1
					continue
				previous.convert(Image.FORMAT_RGB8)
				previous.resize(Guide.TILE.x,Guide.TILE.y,Image.INTERPOLATE_LANCZOS)
				sheet.blit_rect(previous,Rect2i(Vector2i.ZERO,Guide.TILE),Guide.thumbnail(i).position)
			continue
		var view=Guide.VIEWS[i]
		game.travel(view[1],view[0])
		game.hour=view[5]
		game.city.update_sun(game.hour,11.)
		game.traffic.show_vehicles(.1,game.city.night)
		game.set_state("photo")
		game.render_frame(.02)
		if game.camera.portrait!=i:
			printerr("Incorrect camera for ",view[0])
			failed+=1
		for j in 2:await RenderingServer.frame_post_draw
		var image=root.get_texture().get_image()
		if image.save_png(dir.path_join("%02d.png"%i))!=OK:failed+=1
		image.convert(Image.FORMAT_RGB8)
		image.resize(Guide.TILE.x,Guide.TILE.y,Image.INTERPOLATE_LANCZOS)
		sheet.blit_rect(image,Rect2i(Vector2i.ZERO,Guide.TILE),Guide.thumbnail(i).position)
		print("capture ",i," ",view[0])
		game.back()
	if (all or refresh) and !failed:
		if sheet.save_jpg(Guide.SHEET,.9)!=OK:failed+=1
		print("SHEET ",Guide.SHEET," ",sheet.get_size())
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	quit(1 if failed>0 else 0)
