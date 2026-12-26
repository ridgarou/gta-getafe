extends Node3D
## World-space markers, moving light sources, paint splashes and short-lived tyre effects.
const AMBER=Color("ffcc45")
const SEA=Color("36f5d0")
var marker=Node3D.new()
var hoop
var ground_ring
var arrow=Node3D.new()
var badge_nodes=[]
var lamps=[]
var police_light
var items=[]
var decals=[]
var flakes=[]
var drip:=0.
var ring_material
var arrow_material
var cube:=BoxMesh.new()
var atlas={}

func mat(color:Color,alpha:=false):
	if atlas.has(color):return atlas[color]
	var m=StandardMaterial3D.new()
	m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color=color
	m.cull_mode=BaseMaterial3D.CULL_DISABLED
	if alpha:m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	atlas[color]=m
	return m

func _mesh(parent,mesh,material,point:=Vector3.ZERO):
	var item=MeshInstance3D.new()
	item.mesh=mesh
	item.material_override=material
	item.position=point
	item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(item)
	return item

func _piece(parent,pos:Vector3,dim:Vector3,color):
	var b=_mesh(parent,cube,mat(color,color.a<.99),pos)
	b.scale=dim
	return b

func _ring(parent):
	var torus=TorusMesh.new()
	torus.inner_radius=.94
	torus.outer_radius=1.0
	torus.rings=46
	torus.ring_segments=6
	return _mesh(parent,torus,ring_material)

func setup(game):
	ring_material=mat(AMBER).duplicate()
	arrow_material=mat(Color("fff7db")).duplicate()
	add_child(marker)
	marker.add_child(arrow)
	ground_ring=_ring(marker)
	hoop=_ring(marker)
	hoop.rotation.x=PI*.5
	for s in [-1,1]:
		var bar=_mesh(arrow,cube,arrow_material,Vector3(.269*s,.13,0))
		bar.scale=Vector3(.778,.19,.175)
		bar.rotation.z=.65*s
		var b=_mesh(arrow,cube,ring_material,Vector3(.269*s,.427,0))
		b.scale=Vector3(.778,.19,.175)
		b.rotation.z=.65*s
	for entry in game.jobs.badges:
		var b=Node3D.new()
		add_child(b)
		var p=entry[0]
		b.position=Vector3(p.x,game.nav.ground(p)+1.2,p.y)
		_piece(b,Vector3.ZERO,Vector3(1.11,.732,.239),Color("182637"))
		_piece(b,Vector3(0,.039,0),Vector3(.975,.481,.241),Color("f45f46"))
		_piece(b,Vector3(0,.063,0),Vector3(.869,.294,.252),Color("ffc54b"))
		for s in [-1,1]:
			var roll=CylinderMesh.new()
			roll.top_radius=.091
			roll.bottom_radius=.091
			roll.height=.271
			var item=_mesh(b,roll,mat(Color("24354b")),Vector3(s*.23,.064,0))
			item.rotation.x=PI*.5
		_piece(b,Vector3(0,-.214,0),Vector3(.672,.148,.27),Color("fbf6d4"))
		badge_nodes.append(b)
	for s in [-1,1]:
		var light=SpotLight3D.new()
		light.spot_range=36.5
		light.spot_angle=28.
		light.spot_angle_attenuation=1.86
		light.light_energy=3.12
		light.light_color=Color("fff0c8")
		light.visible=false
		add_child(light)
		lamps.append(light)
	police_light=OmniLight3D.new()
	police_light.omni_range=10.
	police_light.visible=false
	add_child(police_light)
	visible=false

func burst(center:Vector3,color:Color,n:int,force:float):
	if items.size()>110:return
	for i in n:
		var item=_piece(self,center,Vector3.ONE*randf_range(.046,.115),color)
		var velocity=Vector3(randf_range(-1.,1.),randf_range(.3,1.3),randf_range(-1.,1.))*force
		items.append([item,velocity,randf_range(.25,.68),false,color])

func paint_blob(start:Vector3,end:Vector3,color:Color):
	var ball=SphereMesh.new()
	ball.radius=.14
	ball.height=.28
	ball.radial_segments=9
	ball.rings=5
	var obj=_mesh(self,ball,mat(color),start)
	var t=clampf(start.distance_to(end)/24.,.15,.62)
	var vel=(end-start)/t+Vector3.UP*t*5.96
	items.append([obj,vel,t,true,color])

func decal(point:Vector3,dim:Vector3,color:Color,yaw:float):
	var mark=_piece(self,point,dim,color)
	mark.rotation.y=yaw
	decals.append(mark)
	if decals.size()>156:
		decals.pop_front().queue_free()

func _particles(dt):
	for i in range(items.size()-1,-1,-1):
		var a=items[i]
		var item=a[0]
		item.position+=a[1]*dt
		a[1].y-=11.98*dt
		a[2]-=dt
		item.rotation.x+=dt*7.
		item.rotation.z+=dt*5.24
		if a[2]<=0.:
			if a[3]:
				burst(item.position,a[4],21,4.2)
				decal(item.position+Vector3.UP*.012,Vector3(.947,.013,.78),a[4],randf()*PI)
			item.queue_free()
			items.remove_at(i)

func step(game,dt:float):
	var t=game.sim_time
	var v=game.vehicle
	var p=game.focus2()
	var towards=game.destination
	var custom=game.waypoint!=Vector2.INF
	marker.visible=towards!=Vector2.INF
	if marker.visible:
		var kind="custom" if custom else game.jobs.current[0] if game.jobs.active else ""
		var distance=towards.distance_to(p)
		var size=1.91 if kind in ["foot","vehicle","paint","custom"] else 7.24
		if kind=="gallery":size=1.16
		var fly=kind=="air"
		marker.position=Vector3(towards.x,.18 if kind=="river" else game.nav.ground(towards)+.18,towards.y)
		if kind=="gallery":marker.position.y=game.jobs.current[4]+.11
		ring_material.albedo_color=SEA if custom else AMBER
		ground_ring.scale=Vector3(size,2.1,size)
		ground_ring.visible=!fly and distance<240
		arrow.visible=!fly and distance<174 and distance>4.5
		arrow.position.y=2.36+.19*sin(t*3.93)
		arrow.rotation.y=game.camera.yaw
		arrow.scale=Vector3.ONE*clampf(distance*.066,.82,2.5)
		hoop.visible=fly or kind=="gate" or kind=="river" or kind=="alarm"
		if hoop.visible:
			var r=38. if fly else 12.2 if kind=="river" else 7.45
			hoop.position.y=game.jobs.current[4]+25.-marker.position.y if fly else -.2
			hoop.scale=Vector3(r,r*.85,r)
			hoop.rotation.y=atan2(p.x-towards.x,p.y-towards.y)
			hoop.rotation.x=PI*.5
	for i in badge_nodes.size():
		var b=badge_nodes[i]
		var record=game.jobs.badges[i]
		b.visible=p.distance_squared_to(record[0])<97*97 and !game.jobs.collected.has(record[2])
		if b.visible:
			b.rotation.y=t*1.52
			b.rotation.z=cos(t*3.)*.126
			b.position.y=game.nav.ground(record[0])+1.33+.14*sin(t*2.7)
	for i in lamps.size():
		var l=lamps[i]
		l.visible=v!=null and v.lights and v.drive_type!="boat"
		if l.visible:
			l.position=v.position+v.transform.basis*Vector3((i-.5)*v.spec.width*.63,.78,-v.spec.length*.477)
			l.rotation=Vector3(-.171,v.rotation.y+(i-.5)*.084,0)
	var patrol=v if v and v.emergency else null
	var distance=60.
	for car in game.traffic.cops:
		var d=car.flat().distance_to(p)
		if d<distance and !(v and v.emergency):
			patrol=car
			distance=d
	police_light.visible=patrol!=null
	if patrol:
		police_light.position=patrol.position+Vector3.UP*2.12
		police_light.light_energy=1.76+sin(t*16.73)*1.48
		police_light.light_color=Color("3577ff") if sin(t*21.)>0 else Color("46d8ff")
	drip-=dt
	if v and drip<0.:
		drip=.045
		if game.driving.tire_smoke and v.height<.3:
			for s in [-1,1]:
				var q=v.position+v.transform.basis*Vector3(s*v.spec.width*.391,.025,v.spec.length*.32)
				decal(q,Vector3(.18,.012,maxf(.36,absf(v.speed)*.06)),Color(.05,.074,.09,.414),v.rotation.y)
				burst(q,Color(.763,.778,.79,.43),2,1.46)
		if game.driving.boosting:
			burst(v.position+v.transform.basis.z*(v.spec.length*.51)+Vector3.UP*.31,Color("53f5df"),3,1.74)
		if v.code=="boat" and absf(v.speed)>4.:
			burst(v.position+v.transform.basis.z*1.98,Color("b1edf0"),3,2.)
		if v.health<28.:
			burst(v.position-v.transform.basis.z*1.+Vector3.UP,Color(.264,.277,.3,.38),2,2.88)
	_particles(dt)
