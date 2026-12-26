extends SceneTree
## Lifecycle and simulated controls for every driving seat, including transfers.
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
	var game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	game.jobs.cancel(game)
	var camera=game.camera
	var cockpit=camera.cockpit
	var seats=0
	var original=game.hero.flat()
	var tested={}
	var numbers={}
	for car in game.traffic.all:
		if !car.spec.has("plate"):continue
		var text=car.plate_text()
		expect(text.length()==8 and text.left(4).is_valid_int(),car.code+" registration format")
		expect(!numbers.has(text),"Duplicate car registration: "+text)
		numbers[text]=1
	expect(numbers.has("1313 GTF"),"Radio 13 car keeps its number")
	for v in game.traffic.all.duplicate():
		if tested.has(v.code):continue
		tested[v.code]=true
		v.display(true)
		v.detail_at(77.)
		var index=int(v.spec.index)
		if index<8:expect(v.chassis.mesh==game.fleet.meshes[index+500],v.code+" distant shape")
		if v.drive_type=="road" and !v.wheels.is_empty():expect(v.wheels[0].mesh==game.fleet.meshes[48],v.code+" distant wheel")
		game._enter(v,true)
		expect(v.chassis.mesh==game.fleet.meshes[index] and !v.low_detail,v.code+" full detail when occupied")
		camera.mode=2
		camera.tilt=.269
		game.render_frame(.09)
		if v.spec.has("seat"):
			seats+=1
			expect(cockpit.visible and !v.model.visible,v.code+" exterior hidden inside")
			expect(cockpit.frame.mesh!=null and cockpit.wheel.mesh!=null,v.code+" missing dashboard or window frame")
			expect(cockpit.body.visible==(v.spec.index<8),v.code+" bonnet")
			expect(camera.position.distance_to(cockpit.global_position)<.02,v.code+" camera anchored")
			expect((-camera.global_basis.z).dot(-v.global_basis.z)>.94,v.code+" facing forward")
			expect(v.plate_labels.size()==2 and v.plate_labels[0].text==v.plate_labels[1].text,v.code+" front and rear registration")
			v.signal_to(-1)
			v.update_signals(.1)
			expect(v.flash==Vector2(1,0),v.code+" left indicator")
			v.steer=-.44
			v.speed=6.
			v.update_signals(.19)
			v.steer=0.
			v.update_signals(.012)
			expect(v.indicator==0,v.code+" cancel after steering back")
			v.signal_to(2)
			v.update_signals(.093)
			expect(v.flash==Vector2.ONE,v.code+" hazard lights")
			v.update_signals(.43)
			expect(v.flash==Vector2.ZERO and v.indicator==2,v.code+" blink cycle")
			v.signal_to(0)
			v.speed=25.
			v.steer=.79
			game.wetness=1.
			for k in 6:game.render_frame(.042)
			expect(cockpit.speed.text=="90" and cockpit.gear.text.begins_with("D"),v.code+" speed in km/h")
			expect(cockpit.wheel.rotation.z<-.72 and cockpit.rain>0.,v.code+" turning and wipers")
			v.speed=-3.3
			game.render_frame(.046)
			expect(v.reversing and cockpit.gear.text=="R" and cockpit.speed.text=="12",v.code+" reverse")
			game.look_back=true
			game.render_frame(.09)
			expect(!cockpit.visible and v.model.visible and camera.global_basis.z.dot(-v.global_basis.z)>.94,v.code+" rear view")
			game.look_back=false
			game.wetness=0.
			game.render_frame(.09)
			game.set_state("photo")
			game.render_frame(.06)
			expect(!cockpit.visible and v.model.visible,v.code+" no interior in photos")
			game.back()
			game.render_frame(.06)
			expect(cockpit.visible and !v.model.visible,v.code+" back to cabin")
		else:
			expect(!cockpit.visible and v.model.visible,v.code+" unobstructed view")
		v.speed=0.
		game._exit(true)
		expect(!cockpit.visible and v.model.visible,v.code+" exterior restored")
		game.hero.set_xz(original)
	expect(seats==13 and tested.size()==20,"Seat and vehicle coverage")
	var test_car=game.traffic.spawn("sedan",Vector2(35.,-234.),-.656)
	game._enter(test_car,true)
	game.traffic._make_ped(test_car.flat()+test_car.forward()*4.,5)
	game.traffic._make_ped(test_car.flat()-test_car.forward(),6)
	game.traffic.clear_arrival(test_car)
	for person in game.traffic.people:
		var delta=person.flat()-test_car.flat()
		expect(absf(delta.cross(test_car.forward()))>2. or delta.dot(test_car.forward())< -3.4 or delta.dot(test_car.forward())>15.5,"Recovery clears immediate forward corridor")
	game.sfx.shutdown()
	game.queue_free()
	await process_frame
	print("DRIVER ",checks," checks, ",failures," failures")
	quit(1 if failures>0 else 0)
