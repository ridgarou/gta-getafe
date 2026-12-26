extends Camera3D
## Orbit camera with active obstruction checks, plus an independent photo orbit.
var yaw:=0.
var tilt:=.217
var look_idle:=0.
var mode:=0
var zoom:=1.
var sensitivity:=1.
var target_smooth:=Vector3.ZERO
var quake:=0.
var game_time:=0.
var reset:=true
var photo_yaw:=0.
var photo_tilt:=.15
var photo_zoom:=6.
var lens_origin:=Vector3.ZERO
var lens_fov:=48.
var lens_yaw:=0.
var lens_tilt:=0.
var lens:=false
var portrait:=-1
var saved_visibility:=true
var occluders:Array[Node3D]=[]
var mouse_free:=false
var recoil:=0.
var cockpit=preload("res://game/cockpit.gd").new()

func setup():
	current=true
	add_child(cockpit)
	cockpit.top_level=true
	cockpit.hide()
	far=3650
	near=.138
	fov=62.
	keep_aspect=Camera3D.KEEP_HEIGHT

func aim()->Vector2:
	return Vector2(-sin(yaw),-cos(yaw))

func switch_view():
	mode=(mode+1)%3
	reset=true

func orbit(delta:Vector2,photo:bool):
	if photo and lens:
		lens_yaw-=delta.x*.0028*sensitivity*lens_fov/48.
		lens_tilt=clampf(lens_tilt+delta.y*.0028*sensitivity*lens_fov/48.,-1.51,1.51)
	elif photo:
		photo_yaw-=delta.x*.00415*sensitivity
		photo_tilt=clampf(photo_tilt+delta.y*.003*sensitivity,-.19,1.49)
	else:
		yaw-=delta.x*.0034*sensitivity
		tilt=clampf(tilt+delta.y*.00264*sensitivity,-.192,1.24)
		look_idle=1.98

func change_zoom(n:float,photo:bool):
	if photo and lens:lens_fov=clampf(lens_fov*pow(1.095,n),14.,87.)
	elif photo:photo_zoom=clampf(photo_zoom*pow(1.13,n),1.25,85.)
	else:zoom=clampf(zoom+.095*n,.66,1.55)

func photo_start(game):
	photo_yaw=yaw
	photo_tilt=tilt
	photo_zoom=6.9
	saved_visibility=game.hero.visible
	portrait=game.Guide.nearest(game.focus2(),13.) if !game.vehicle and !game.hero.water else -1
	lens=portrait>=0 or mode==2
	if portrait>=0:
		var row=game.Guide.VIEWS[portrait]
		lens_origin=row[2]
		var dir=lens_origin.direction_to(row[3])
		lens_yaw=atan2(-dir.x,-dir.z)
		lens_tilt=-asin(dir.y)
		lens_fov=row[4]
	else:
		lens_origin=game.focus3()+Vector3.UP*(.51 if game.hero.water else 1.65)
		lens_yaw=yaw
		lens_tilt=tilt
		lens_fov=54.
		if game.vehicle:
			var radius=game.vehicle.spec.length*.51
			lens_yaw=game.vehicle.rotation.y
			var nose=Vector3(-sin(lens_yaw),0.,-cos(lens_yaw))*radius
			lens_origin=game.nav.camera_point(lens_origin,lens_origin+nose)
	_photo_visibility(game)

func _restore_traffic():
	for v in occluders:
		if is_instance_valid(v):v.visible=true
	occluders.clear()

func _photo_visibility(game):
	_restore_traffic()
	# Authored eye positions can fall inside parked vans or passing buses.
	# Hide only vehicles in the near field of this lens. The world is paused.
	if lens and portrait>=0:
		var eye=Vector2(lens_origin.x,lens_origin.z)
		var aim:Vector3=game.Guide.VIEWS[portrait][3]
		var line=Vector2(aim.x,aim.z)-eye
		for v in game.traffic.nearby:
			if !v.visible or absf(v.position.y-lens_origin.y)>4.4:continue
			var axis=Vector2(sin(v.rotation.y),cos(v.rotation.y))*maxf(0.,(v.spec.length-v.spec.width)*.5)
			var hull=Geometry2D.get_closest_points_between_segments(eye,eye+line.limit_length(5.),v.flat()-axis,v.flat()+axis)
			if hull[0].distance_to(hull[1])<v.spec.width*.5+.71:
				occluders.append(v)
				v.visible=false
				if v.pilot and v.pilot.visible:
					occluders.append(v.pilot)
					v.pilot.visible=false
	game.hero.visible=!lens and (!game.vehicle or game.vehicle.drive_type=="two")
	game.city.update_detail(lens_origin if lens else game.focus3())

func cycle_photo(game):
	lens=!lens
	_photo_visibility(game)

func photo_end(game):
	_restore_traffic()
	game.hero.visible=saved_visibility
	game.city.update_detail(game.focus3())
	reset=true

func set_angle(angle:float):
	yaw=angle
	tilt=.216
	look_idle=0.
	reset=true

func cover(t:float):
	# A slow dolly across the square, looking past the coupé towards the town hall.
	var eye=Vector3(-70.54+sin(t*.119)*.26,1.14+sin(t*.176)*.057,-65.37+cos(t*.131)*.24)
	var to=Vector3(-77.73,1.93,-58.48)
	look_at_from_position(eye,to)
	fov=49.

func update(game,dt:float):
	game_time+=dt
	var car=game.vehicle
	var center:Vector3=game.focus3()
	var seated=mode==2 and car!=null and car.spec.has("seat") and game.state=="play" and !game.look_back
	if !seated and cockpit.visible:cockpit.release()
	near=.074 if seated else .138
	if game.state=="photo":
		if game.pad:
			var axis=Vector2(game.stick(JOY_AXIS_RIGHT_X),game.stick(JOY_AXIS_RIGHT_Y))
			if axis.length()>.1:orbit(axis*dt*810.,true)
			var scroll=game.stick(JOY_AXIS_TRIGGER_LEFT)-game.stick(JOY_AXIS_TRIGGER_RIGHT)
			if absf(scroll)>.1:change_zoom(scroll*dt*14.,true)
		if lens:
			var direction=Vector3(-sin(lens_yaw)*cos(lens_tilt),-sin(lens_tilt),-cos(lens_yaw)*cos(lens_tilt))
			look_at_from_position(lens_origin,lens_origin+direction)
			fov=lens_fov
			return
		var target=center+Vector3.UP*(.88 if car else 1.04)
		var offset=Vector3(sin(photo_yaw)*cos(photo_tilt),sin(photo_tilt),cos(photo_yaw)*cos(photo_tilt))*photo_zoom
		var point=game.nav.camera_point(target,target+offset)
		if target.distance_to(point)>.09:look_at_from_position(point,target)
		fov=48
		return
	look_idle=maxf(0.,look_idle-dt)
	var ideal_fov=62.
	var dist=4.18
	var focus_h=1.29
	var ahead=0.
	var angle=yaw
	var pitch=tilt
	var first=mode==2
	if car:
		var air=car.drive_type=="air"
		var along=absf(car.speed)
		var blend=clampf(along/car.spec.max,.0,1.2)
		if look_idle<=0. and (along>.6 or air or first):
			yaw=lerp_angle(yaw,car.rotation.y,clampf(dt*(7.8 if air else 7.1),0.,1.))
			var default_angle=.269 if !air else .232
			tilt=lerpf(tilt,default_angle,minf(1.,dt*2.35))
		angle=yaw
		pitch=tilt
		dist=clampf(car.spec.length*1.126+2.18,5.67,14.)
		dist+=blend*1.58
		ahead=clampf(along*.044,0.,2.83)
		focus_h=1.25 if car.spec.length<5 else 1.93
		if car.drive_type=="two":focus_h=1.39
		if air:
			dist=14.75 if car.code=="plane" else 13.81
			focus_h=2.19
			ahead+=1.24
		ideal_fov=57.8+blend*9.58+(6.5 if game.driving.boosting else 0.)
		if first:
			focus_h=1.26 if car.spec.length<5.2 else 2.37
			if car.drive_type=="two":focus_h=1.31
			if car.code in ["buggy","forklift","boat"]:focus_h=1.53
			angle=car.rotation.y
			pitch=clampf(tilt*.3-.049,-.09,.21)
			dist=-car.spec.length*.435
			if car.code=="plane":dist=-4.06
			if car.code=="heli":dist=-3.28
			ideal_fov=78.
	else:
		ideal_fov=62.+minf(game.walk_vel.length(),7.)*.44
		if game.hero.crouch:focus_h=1.01
		if game.hero.water:focus_h=.49
		if first:
			focus_h=1.63 if !game.hero.crouch else 1.31
			if game.hero.water:focus_h=.41
			dist=-.24
			ideal_fov=78.
		if game.aiming and !first:
			dist=2.34
			focus_h=1.54
			ideal_fov=49.
	if seated:
		cockpit.drive(game,car,dt)
		var tilt_cab=clampf(.119+(tilt-.269)*.53,-.154,.451)
		var turn_cab=clampf(wrapf(yaw-car.rotation.y,-PI,PI),-1.11,1.11)
		var bob=Vector3(clampf(car.steer*absf(car.speed)*.00057,-.017,.017),0.,0.)
		quake=move_toward(quake,0.,dt*1.67)
		if game.shake:
			bob.y=sin(game_time*104.)*quake*.047
			bob.z=cos(game_time*81.)*quake*.036
		global_transform=cockpit.global_transform*Transform3D(Basis.from_euler(Vector3(-tilt_cab,turn_cab,0.)),bob)
		fov=lerpf(fov,68.+minf(4.,absf(car.speed)*.094),minf(1.,dt*9.))
		target_smooth=center+Vector3.UP*1.4
		reset=false
		game.hero.visible=false
		return
	if first and car and game.look_back:
		angle=car.rotation.y+PI
		dist=-car.spec.length*.535
		pitch=.073
	if !first:
		dist*=zoom*(1.46 if mode==1 else 1.)
		if mode==1:pitch+=.149
	if game.look_back and !first:angle+=PI
	var forward=Vector3(-sin(angle),0,-cos(angle))
	var right=Vector3(-forward.z,0,forward.x)
	var pivot=center+Vector3.UP*focus_h
	if !first and !car:
		pivot+=right*(.482 if game.aiming else .212)
	if reset or first or target_smooth.distance_to(pivot)>12.:target_smooth=pivot
	else:
		var smoothing=1.-exp(-dt*(20. if car else 22.))
		target_smooth=target_smooth.lerp(pivot,smoothing)
	reset=false
	var want=target_smooth-forward*dist*cos(pitch)+Vector3.UP*dist*sin(pitch)
	var point=game.nav.camera_point(target_smooth,want) if !first else want
	var to=target_smooth+forward*ahead
	if first:to=point+forward*cos(pitch)-Vector3.UP*sin(pitch)
	if point.distance_to(to)<.35 or Vector2(point.x-to.x,point.z-to.z).length()<.057:
		point=target_smooth+Vector3.UP*.38
		to=point+forward
	quake=move_toward(quake,0.,dt*1.67)
	if game.shake:
		point+=right*sin(game_time*104.)*quake*.34+Vector3.UP*sin(game_time*73.)*quake*.23
	look_at_from_position(point,to)
	fov=lerpf(fov,ideal_fov,clampf(dt*6.43,0.,1.))
	if !car:game.hero.visible=!first and center.distance_to(point)>1.35
	else:game.hero.visible=car.drive_type=="two" and !first
