extends SceneTree
# Only a unique temporary directory is touched, never an existing save file.
const Progress=preload("res://game/progress.gd")
var failures:=0
var count:=0
func expect(value:bool,what:String):
	count+=1
	if !value:
		push_error(what)
		failures+=1

func _initialize():
	call_deferred("start")

func start():
	var base="user://prueba-%d-%d"%[OS.get_process_id(),Time.get_ticks_usec()]
	if DirAccess.make_dir_absolute(base)!=OK:
		push_error("Cannot make save test folder")
		quit(1)
		return
	var game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	var saves=Progress.new(base)
	game.start_game(false)
	expect(saves.read().is_empty(),"No data on first launch")
	game.interact_vehicle()
	game.simulate(1./60.,Vector2.ZERO,false,false,0.,false)
	game.traffic.level=2
	game.vehicle.nitro=34.
	game.vehicle.set_registration(785421)
	var plate=game.vehicle.plate_text()
	game.waypoint_to(Vector2(442,228),"Centro de radio")
	var d=saves.snapshot(game)
	var legacy=d.duplicate(true)
	legacy.car.erase("registration")
	expect(saves.valid(legacy),"Load a v0.3 vehicle without a registration")
	legacy.car.registration="broken"
	expect(!saves.valid(legacy),"Reject an invalid registration")
	expect(saves.store(d),"Save creation")
	var loaded=saves.read()
	if loaded.is_empty():
		push_error("Empty snapshot")
		quit(1)
		return
	game.cash+=325
	expect(saves.store(saves.snapshot(game)),"Replace save")
	expect(saves.read().cash==game.cash,"Read most recent save")
	expect(FileAccess.file_exists(saves.backup),"Backup was created")
	expect(!FileAccess.file_exists(saves.temp),"Temporary file renamed")
	for key in ["cash","owned","badges","records","station","visited","waypoint","outfits"]:
		var bad=d.duplicate(true)
		bad[key]=[["no válido"]]
		expect(!saves.store(bad),"Reject corrupt field "+key)
	var f=FileAccess.open(saves.path,FileAccess.WRITE)
	f.store_string("{")
	f.close()
	loaded=saves.read()
	expect(loaded.cash==d.cash,"Recover the previous valid save")
	expect(saves.store(loaded),"Replace the broken file")
	expect(saves.read().cash==d.cash,"Valid after recovery")
	game._exit(true)
	game.traffic.clear_search()
	game._restore(loaded)
	expect(game.vehicle!=null and game.vehicle.nitro==34.,"Resume driving with correct turbo")
	expect(game.traffic.level==2,"Wanted level persists")
	expect(game.vehicle.plate_text()==plate and game.vehicle.registration==785421,"Plate persists when resuming a car")
	expect(game.jobs.active and game.jobs.stage==1,"Mission checkpoint persists")
	expect(game.waypoint==Vector2(442,228) and game.destination_name=="Centro de radio","GPS persists")
	game._exit(true)
	game.warp(Vector2(5889.19,-2104.29),false)
	game.hero.position.y=4.62
	var balcony=saves.snapshot(game)
	expect(saves.store(balcony),"Save foot position upstairs")
	game.warp(game.START,false)
	game._restore(saves.read())
	expect(absf(game.hero.position.y-4.62)<.03,"Resume on the same floor")
	balcony.erase("floor_y")
	game._restore(balcony)
	expect(game.hero.position.y<.2,"A pre-0.5 save is placed on the ground")
	balcony.floor_y=INF
	expect(!saves.valid(balcony),"Reject non-finite elevation")
	for file in [saves.path,saves.temp,saves.backup]:
		if FileAccess.file_exists(file):DirAccess.remove_absolute(file)
	expect(DirAccess.remove_absolute(base)==OK,"Remove temporary test folder")
	print("SAVE ",count," checks, ",failures," failures")
	game.queue_free()
	await process_frame
	quit(1 if failures>0 else 0)
