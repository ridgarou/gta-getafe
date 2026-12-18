extends SceneTree
## Exercise the subida, the summit, the esplanade on foot and fast travel.
var game
var failures:=0
var checks:=0
const DT=1./60.
const ACCESS=Vector2(3458.5,-369.2)
const SUMMIT=Vector2(3973.2,-451.6)

func expect(ok:bool,msg:String):
	checks+=1
	if !ok:
		failures+=1
		printerr("FAIL: ",msg)

func _initialize():
	call_deferred("start")

func drive(v,dest:Vector2):
	var nav=game.nav
	var route=nav.path(v.flat(),dest)
	var length=nav.route_length(route)
	var j=1
	var max_pitch=0.
	var max_air=0.
	var distance=0.
	var time=0.
	for i in 15000:
		var pos=v.flat()
		if pos.distance_to(dest)<4.2 and absf(v.speed)<2.33:break
		while j<route.size()-1 and pos.distance_to(route[j])<6.4:j+=1
		var goal=route[j]-pos
		var error=wrapf(atan2(-goal.x,-goal.y)-v.rotation.y,-PI,PI)
		var turn=clampf(-error*2.7-v.steer*.46,-1.,1.)
		var target=minf(14.5,4.7+12./(1.+14.*absf(error)))
		if j==route.size()-1:target=minf(target,sqrt(maxf(0.,goal.length()-2.5)*16.))
		game.driving.step(v,DT,clampf((target-v.speed)/2.,-1.,1.),turn,false,false,0.)
		max_pitch=maxf(max_pitch,absf(v.slope.x))
		max_air=maxf(max_air,v.height)
		distance+=pos.distance_to(v.flat())
		time+=DT
	print("Climb %.1f m in %.2fs, %.1f m gain, %.1f° peak pitch, %.3f m air, last %s"%
			[distance,time,v.position.y-nav.ground(ACCESS),rad_to_deg(max_pitch),max_air,v.flat()])
	expect(length>750. and distance>720.,"Drive the access road including both bends")
	expect(v.flat().distance_to(dest)<5. and absf(v.speed)<3.,"Stop by the esplanade")
	expect(v.position.y-nav.ground(ACCESS)>43.,"Climb to the actual summit")
	expect(max_pitch>.098 and max_pitch<.255,"Longitudinal inclination follows the road")
	expect(max_air<.115,"Tyres stay down")
	expect(v.health>98.,"No building in the way")

func walk(dest:Vector2):
	for k in range(2000):
		var p=game.hero.flat()
		if p.distance_to(dest)<.54:break
		var d=p.direction_to(dest)
		game.camera.yaw=atan2(-d.x,-d.y)
		game._on_foot(DT,Vector2(0,1),true,false)
		game.jobs.step(game,DT)
	expect(game.hero.flat().distance_to(dest)<1.,"Walk to "+str(dest)+" from "+str(game.hero.flat()))
	expect(absf(game.hero.position.y-46.57)<.25,"Height at "+str(dest))

func start():
	game=load("res://game/game.tscn").instantiate()
	game.testing=true
	root.add_child(game)
	await process_frame
	game.start_game(false)
	game.jobs.cancel(game)
	var v=game.traffic.spawn("sport",ACCESS,-1.45)
	game._enter(v,true)
	drive(v,SUMMIT)
	game.interact_vehicle()
	expect(game.vehicle==null,"Exit the Furia after climbing the hill")
	walk(Vector2(3941.29,-418.45))
	expect(game.jobs.collected.has("cerro"),"Pick up Radio 13 tape on the esplanade")
	walk(Vector2(3957.43,-377.38))
	walk(Vector2(3906.45,-505.13))
	walk(Vector2(3949.25,-513.68))
	var label=game.nav.zones.cerro
	game.travel(Vector2(label[2],label[3]),label[1])
	expect(game.zone[0]=="cerro" and game.hero.position.y>45.,"Direct travel to Cerro de los Ángeles")
	expect(game.camera.aim().dot(game.hero.flat().direction_to(Vector2(3969.,-348.6)))>.95,"Fast-travel framing looks towards the basilica")
	expect(game.nav.roof_at(Vector2(3969,-348.6))>94.,"Monument has a collision ceiling for the plane")
	print("CERRO ",checks," checks, ",failures," failures")
	game.queue_free()
	await process_frame
	quit(1 if failures>0 else 0)
