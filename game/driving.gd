extends RefCounted
## Fixed-step arcade dynamics. Velocities are world-space metres per second.
var nav
var impact := 0.0
var landed := 0.0
var drift := 0.0
var boosting := false
var stalled := false
var wetness := 0.0
var tire_smoke := false

func _init(streets):
	nav=streets

func step(v,dt:float,gas:float,turn:float,hand:bool,boost:bool,climb:float):
	impact=0.
	landed=0.
	drift=0.
	boosting=false
	stalled=false
	tire_smoke=false
	v.contact=maxf(0.,v.contact-dt)
	v.recent=maxf(0.,v.recent-dt)
	v.steer=move_toward(v.steer,turn,dt*(5.2 if absf(turn)<.01 else 3.64))
	v.throttle=gas
	v.brake=gas<-.1 or hand
	if v.drive_type=="air":
		_air(v,dt,gas,climb)
	elif v.drive_type=="boat":
		_water(v,dt,gas)
	else:
		_road(v,dt,gas,hand,boost)
	if impact>4. and v.contact<=0.:
		v.health=maxf(0.,v.health-(impact-4.)*.843)
		v.contact=.47
	else:impact=0.

func _road(v,dt,gas,hand,boost):
	var s=v.spec
	var pos:Vector2=v.flat()
	var f:Vector2=v.forward()
	var side:=Vector2(-f.y,f.x)
	var along:float=v.velocity.dot(f)
	var speed_ratio=clampf(absf(along)/s.max,.0,1.0)
	var two=v.drive_type=="two"
	var offroad=nav.ground(pos)<0.
	var grip:float=1.-wetness*.24
	if offroad and s.category!="Campo":grip*=.68
	var max_speed=s.max*(1.09 if v.tuned else 1.)*(.46 if v.health<=0. else 1.)
	if offroad and s.category!="Campo":max_speed*=.71
	var braking=(gas*along<-.15 and absf(along)>1.1)
	var acc=0.
	if absf(gas)>.02:
		if braking:acc=gas*s.brake
		else:
			acc=gas*s.accel*(1.16 if v.tuned else 1.)*(1.-speed_ratio*.33)
			if gas<0:acc*=.72
	boosting=boost and gas>.15 and v.nitro>1.8 and not (v.code in ["bike","forklift"]) and v.health>0.
	if boosting:
		acc+=s.accel*1.52
		max_speed*=1.32
		v.nitro=maxf(0.,v.nitro-dt*24.)
	else:v.nitro=minf(100.,v.nitro+dt*6.25)
	var sliding=hand and not two and absf(along)>4.8
	var friction=(.86 if not offroad else 1.36)+absf(along)*.035+along*along*.00092
	if absf(gas)<.01:friction+=1.67
	if hand:friction+=s.brake*(.48 if sliding and absf(v.steer)>.19 else 1.23)
	var grounded=v.height<.16 and v.lift<1.
	if grounded:
		along=move_toward(along+(acc-8.37*sin(v.slope.x))*dt,0.,dt*friction)
		if along>max_speed:along=move_toward(along,max_speed,dt*22.)
		along=maxf(along,-minf(max_speed*.56,13.8))
		var turn_speed=s.turn*clampf(absf(along)/5.,0.,1.)/(1.+absf(along)*.036)
		if sliding:turn_speed*=1.49
		v.rotation.y-=v.steer*turn_speed*signf(along)*dt
		var forward:Vector2=v.forward()
		var lateral:=Vector2(-forward.y,forward.x)
		var prev_vel=along*f+side*v.velocity.dot(side)
		var slip=prev_vel.dot(lateral)
		var stick=(2.18 if sliding else 11.6)*grip
		var sideways=slip*exp(-dt*stick)
		v.velocity=forward*prev_vel.dot(forward)+lateral*sideways
		if absf(sideways)>2.58 and absf(along)>6.:
			drift=absf(sideways)
			tire_smoke=true
		elif hand and absf(along)>4.:tire_smoke=true
		v.roll=lerpf(v.roll,clampf(v.steer*speed_ratio*2.7,-1.,1.)*(-.49 if two else .057),dt*6.9)
		var suspension=clampf((acc-signf(along)*friction)*.00235,-.066,.054)
		v.pitch=lerpf(v.pitch,suspension,dt*6.7)
	else:
		v.rotation.y-=v.steer*.52*dt
		v.pitch=lerpf(v.pitch,clampf(v.lift*.022,-.28,.21),dt*3.1)
	var before_ramp=nav.ramp_height(pos)
	var movement:Vector2=v.velocity*dt
	var steps=maxi(1,ceili(movement.length()/.61))
	for i in steps:
		var goal=pos+v.velocity*dt/float(steps)
		var correction=_hull(v,goal)
		if correction.length_squared()>.00001:
			var normal=correction.normalized()
			var into=v.velocity.dot(normal)
			if into<0.:
				impact=maxf(impact,-into)
				v.velocity=(v.velocity-normal*into*1.23)*.72
			goal+=correction
		pos=goal
	v.set_xz(pos)
	v.speed=v.velocity.dot(v.forward())
	var platform=nav.ground(pos)
	var ramp=nav.ramp_height(pos)
	if before_ramp>2.65 and ramp<0 and absf(v.speed)>5.:
		v.lift=maxf(3.,absf(v.speed)*.263)
	if grounded and ramp>=0:
		v.pitch=lerpf(v.pitch,.179*signf(v.speed)*signf(ramp-before_ramp),.26)
	if v.lift>.03 or v.position.y>platform+.191 and !(grounded and nav.ground_area.has_point(pos)):
		v.lift-=dt*16.23
		v.position.y+=v.lift*dt
		v.in_air+=dt
		if v.position.y<=platform:
			if v.in_air>.42:landed=v.in_air
			v.lift=0.
			v.in_air=0.
			v.position.y=platform
	else:
		v.position.y=platform
		v.lift=0.
		if v.in_air>.42:landed=v.in_air
		v.in_air=0.
	v.height=maxf(0.,v.position.y-platform)
	v.align_road(nav)

func _hull(v,center:Vector2)->Vector2:
	var f=v.forward()
	var offset=maxf(.0,v.spec.length*.5-v.planar_radius)
	var target=center
	var count=5 if v.spec.length>6. else 3
	for i in count:
		var p=target+f*lerpf(-offset,offset,float(i)/(count-1.))
		target+=nav.resolve(p,v.planar_radius,v.position.y,false,true)-p
	return target-center

func _air(v,dt,gas,climb):
	var plane=v.code=="plane"
	var s=v.spec
	var speed:float=v.speed
	var p:Vector2=v.flat()
	var target=gas*s.max*(.57 if gas<0 else 1.)
	var up=climb
	if plane:
		if gas>.01:speed+=s.accel*dt*gas
		elif gas<-.01:speed-=s.brake*dt*-gas
		else:speed=move_toward(speed,0.,dt*(1.21 if v.height>1. else 3.8))
		speed=clampf(speed,-7.,s.max)
		if speed<19.:
			up=-.62 if v.height>0. else 0.
			stalled=v.height>1.8
		elif climb==0 and v.height<.3 and speed>34.:up=.7
	else:
		speed=move_toward(speed,target,dt*s.accel*(1.67 if gas==0. else 1.))
	if v.health<=0.:
		up=-.39
		speed=move_toward(speed,0.,dt*12.7)
	v.lift=move_toward(v.lift,up*(19.8 if plane else 14.3),dt*17.4)
	v.rotation.y-=v.steer*s.turn*dt*(clampf(absf(speed)/9.,.04,1.) if plane else 1.)
	var f=v.forward()
	v.velocity=f*speed
	var goal=p+v.velocity*dt
	var altitude=clampf(v.position.y+v.lift*dt,-.04,232.)
	var y=maxf(nav.ground(goal),.024)
	var roof=maxf(nav.roof_at(goal),y)
	if roof>altitude+.31 and roof>y+.51:
		# Land on roofs when approaching from above, bump away from walls.
		if v.position.y<roof-.33:
			impact=absf(speed)*.83
			speed*=-.23
			goal=p
			roof=maxf(nav.roof_at(goal),.024)
	if !nav.bounds.has_point(goal):
		goal=goal.clamp(nav.bounds.position+Vector2.ONE*3.,nav.bounds.end-Vector2.ONE*3.)
		speed=0.
		impact=3.
	if altitude<=roof+.04:
		if v.lift< -8.:impact=maxf(impact,-v.lift)
		v.lift=maxf(0.,v.lift)
		altitude=roof+.035
	v.height=altitude-y
	v.position=Vector3(goal.x,altitude,goal.y)
	v.speed=speed
	v.velocity=f*speed
	v.pitch=lerpf(v.pitch,clampf(v.lift*.016,-.3,.297) if plane else -.14*speed/s.max,dt*4.)
	v.roll=lerpf(v.roll,-v.steer*(.46 if plane else .19)*clampf(v.height*.36,0.,1.),dt*4.)

func _water(v,dt,gas):
	v.speed=move_toward(v.speed,v.spec.max*gas*(.32 if gas<0 else 1.),dt*v.spec.accel)
	v.rotation.y-=v.steer*v.spec.turn*dt*maxf(.38,1.-absf(v.speed)*.014)
	var f=v.forward()
	v.velocity=f*v.speed
	var p=v.flat()+v.velocity*dt
	var center=nav.river_point(p)
	var allowed=nav.bank-1.81
	if p.distance_to(center)>allowed:
		p=center+center.direction_to(p)*allowed
		var d=nav.tangent(p)
		if d.dot(f)<0:d=-d
		v.speed*=.91
		v.rotation.y=lerp_angle(v.rotation.y,atan2(-d.x,-d.y),.16)
	v.set_xz(p)
	v.position.y=.044+.055*sin(Time.get_ticks_msec()*.002)
	v.roll=lerpf(v.roll,-v.steer*.21,dt*5.)
	v.pitch=lerpf(v.pitch,.12*v.speed/v.spec.max,dt*5.)
