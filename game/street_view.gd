extends RefCounted
## A paused camera inside the actual 3D city. It owns neither the player nor
## a second simulation. Leaving the view restores the map and vehicle camera.
const EYE:=1.68
const DISTANCE:=18.
var active:=false
var location:=Vector2.ZERO
var title:=""
var district:=""
var origin:=Vector3.ZERO
var goal:=Vector3.ZERO
var yaw:=0.
var pitch:=0.
var fov:=57.
var snapshot:={}
var detail_origin:=Vector3.INF
var moving:=0.
var tour=preload("res://game/site_tour.gd").new()
var preview_hour:=11.12

func _road(game,p:Vector2):
	var nav=game.nav
	var road=nav.near_street(p)
	var to:Vector2=road.p
	if !nav.free_site(to,.49):
		var d=nav.direction(road.a,road.b)
		for offset in [2.,-2.,5.,-5.,10.,-10.]:
			var test=road.p+d*offset
			if nav.free_site(test,.49):
				to=test
				break
		if !nav.free_site(to,.49):to=nav.resolve(to,.55,nav.ground(to))
	location=to
	origin=Vector3(to.x,nav.ground(to)+EYE,to.y)
	var dir=nav.direction(road.a,road.b)
	yaw=atan2(-dir.x,-dir.y)
	pitch=-.071
	fov=57.

func start(game,mark:Vector2,name_text:String):
	if active or !mark.is_finite() or game.state!="map":return
	var cam=game.camera
	snapshot={"transform":cam.global_transform,"fov":cam.fov,"near":cam.near,
			"hero":game.hero.visible,"traffic":game.traffic.visible}
	cam.cockpit.release()
	game.hero.visible=false
	game.traffic.visible=false
	var view=game.Guide.nearest(mark,.65)
	if mark.distance_to(game.nav.hill)<2.:view=0
	if view<0:
		_road(game,mark)
		preview_hour=11.12
	else:
		var frame=game.Guide.VIEWS[view]
		location=frame[1]
		origin=frame[2]
		var dir=origin.direction_to(frame[3])
		yaw=atan2(-dir.x,-dir.z)
		pitch=asin(clampf(dir.y,-1.,1.))
		fov=frame[4]
		preview_hour=frame[5]
		name_text=frame[0]
	title=name_text if !name_text.is_empty() else game.nav.near_street(location).name
	district=game.nav.area(location)[1]
	tour.setup(game,view,location)
	goal=origin
	moving=0.
	detail_origin=Vector3.INF
	active=true
	game.ui.chart.drag=false
	game.ui.chart.hide()
	game.city.update_sun(preview_hour,game.sim_time,0.)
	if !game.headless and !game.testing:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	update(game,0.)

func stop(game):
	if !active:return
	active=false
	var cam=game.camera
	cam.global_transform=snapshot.transform
	cam.near=snapshot.near
	cam.fov=snapshot.fov
	cam.reset=true
	game.hero.visible=snapshot.hero
	game.traffic.visible=snapshot.traffic
	snapshot.clear()
	game.city.update_sun(game.hour,game.sim_time,game.wetness)
	game.city.update_detail(game.focus3())
	game.ui.chart.show()
	game.ui.chart.update_view()
	if !game.headless and !game.testing:Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func aim(delta:Vector2,sensitivity:float):
	var scale_factor=.0033*sensitivity*fov/57.
	yaw=wrapf(yaw-delta.x*scale_factor,-PI,PI)
	pitch=clampf(pitch-delta.y*scale_factor,-1.47,1.47)

func change_zoom(amount:float):
	fov=clampf(fov*pow(1.115,amount),21.,83.)

func _tour_step(game,side:float)->bool:
	var first=tour.cursor<0
	if !tour.step(side):return false
	var feet:Vector3=tour.points[tour.cursor]
	location=Vector2(feet.x,feet.z)
	goal=feet+Vector3.UP*EYE
	# An exterior postcard can be far from the ramp. Join directly on the
	# first step. Finish a corner before turning into the next span.
	if first:
		origin=goal
		moving=0.
	else:
		origin=tour.points[tour.cursor-int(signf(side))]+Vector3.UP*EYE
		moving=.36
	var facing:Vector3=tour.forward()
	yaw=atan2(-facing.x,-facing.z)
	pitch=clampf(atan2(facing.y,Vector2(facing.x,facing.z).length())-.074,-.46,.34)
	fov=64.
	district=game.nav.area(location)[1]
	return true

func step(game,side:float)->bool:
	if !tour.points.is_empty():return _tour_step(game,side)
	var nav=game.nav
	var dir=Vector2(-sin(yaw),-cos(yaw))*side
	var wanted=location+dir*DISTANCE
	var best=INF
	var point=Vector2.INF
	var street=""
	for edge in nav.near_edges(wanted,26.):
		var a=nav.nodes[edge[0]]
		var b=nav.nodes[edge[1]]
		var q=Geometry2D.get_closest_point_to_segment(wanted,a,b)
		var offset=q-location
		if offset.dot(dir)<3. or offset.length()>31.:continue
		var score=wanted.distance_to(q)+(1.-absf(a.direction_to(b).dot(dir)))*2.
		if score>=best or !nav.free_site(q,.46):continue
		if !nav.line_clear(location,q,maxf(nav.ground(location),nav.ground(q))+1.2):continue
		best=score
		point=q
		street=edge[3]
	if point==Vector2.INF:return false
	# Aerial postcard cameras drop to their walkable stop before proceeding.
	if moving>0.:origin=game.camera.position
	if origin.y-nav.ground(location)>5. or Vector2(origin.x,origin.z).distance_to(location)>11.:
		origin=Vector3(location.x,nav.ground(location)+EYE,location.y)
		pitch=-.071
	location=point
	goal=Vector3(point.x,nav.ground(point)+EYE,point.y)
	moving=.36
	title=street
	district=nav.area(point)[1]
	return true

func update(game,dt:float):
	var turn=Vector2.ZERO
	if !game.testing:
		turn.x=float(game.held(KEY_D) or game.held(KEY_RIGHT))-float(game.held(KEY_A) or game.held(KEY_LEFT))
		if game.pad:
			turn+=Vector2(game.stick(JOY_AXIS_RIGHT_X),game.stick(JOY_AXIS_RIGHT_Y))
			change_zoom(dt*10.*(game.stick(JOY_AXIS_TRIGGER_LEFT)-game.stick(JOY_AXIS_TRIGGER_RIGHT)))
		if turn!=Vector2.ZERO:aim(turn*dt*677.,game.camera.sensitivity)
	moving=maxf(0.,moving-dt)
	var p=origin.lerp(goal,smoothstep(.0,.36,.36-moving))
	if moving==0.:origin=goal
	if p.distance_to(detail_origin)>16.:
		game.city.update_detail(p)
		detail_origin=p
	var camera=game.camera
	camera.near=.1
	camera.position=p
	camera.rotation=Vector3(pitch,yaw,0.)
	camera.fov=fov

func handle(game,event,key:int):
	if event is InputEventMouseMotion:
		aim(event.screen_relative,game.camera.sensitivity)
		return
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_WHEEL_UP:change_zoom(-1.)
			MOUSE_BUTTON_WHEEL_DOWN:change_zoom(1.)
			MOUSE_BUTTON_RIGHT:stop(game)
			MOUSE_BUTTON_LEFT:key=KEY_W
	match key:
		KEY_ESCAPE,KEY_M,KEY_V:stop(game)
		KEY_W,KEY_UP,KEY_S,KEY_DOWN:
			var direction=1. if key in [KEY_W,KEY_UP] else -1.
			if !step(game,direction):
				if tour.points.is_empty():game.notify_user("Gira hacia la calle para seguir")
				else:game.notify_user("Fin del recorrido" if direction>0 else "Inicio del recorrido")
		KEY_F:
			stop(game)
			game.travel(location,title,tour.points[tour.cursor].y if tour.cursor>=0 else -INF)
		KEY_ENTER,KEY_KP_ENTER,KEY_SPACE:
			stop(game)
			game.ui.map_filter=game.ui.Chart.ZONES
			game.ui.chart.show_layers=game.ui.Chart.ZONES
			game.ui._pick_result([title,location,0,3])
