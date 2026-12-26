extends Node3D
## Single full-scale driving cabin for the active car. The small rear camera
## shares the 3D world, without a second UI, audio listener or player simulation.
const CLOTH=preload("res://world/instruments.gdshader")
const RAIN=preload("res://world/windscreen.gdshader")
const GLASS=preload("res://world/rearview.gdshader")
const TYPE=preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
const COLORS=["f1a024","19877e","b43445","222936"]
var vehicle
var trim:=ShaderMaterial.new()
var body
var frame
var wheel
var hands=[]
var needles=[]
var repeaters=[]
var speed
var gear
var radio
var clock
var mirror
var camera
var feed
var refresh:=0.
var armature:Node3D
var seat:=Vector3.ZERO
var built:=false
var rain:=0.
var wipers=[]
var screen_glass
var shelter:=ShaderMaterial.new()

func _piece(parent,node_mesh,mat):
	var part=MeshInstance3D.new()
	part.mesh=node_mesh
	part.material_override=mat
	part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(part)
	return part

func _type(parent,point:Vector3,message:String,size:float,tone:String="f1f5e8"):
	var label=Label3D.new()
	label.font=TYPE
	label.font_size=64
	label.outline_size=0
	label.double_sided=false
	label.pixel_size=size/64.
	label.text=message
	label.modulate=Color(tone)
	label.position=point
	parent.add_child(label)
	return label

func _build(game):
	built=true
	trim.shader=CLOTH
	var lib=game.fleet.meshes
	frame=_piece(self,null,trim)
	body=_piece(self,null,null)
	var dash=_piece(self,lib[44],trim)
	dash.position=Vector3(0,.01,-.168)
	for i in 2:
		var x=.115*(i*2-1)
		var needle=_piece(dash,lib[46],trim)
		needle.position=Vector3(x,-.315,-.469)
		needles.append(needle)
		var count=8 if i==0 else 10
		for k in range(count+1):
			var a=deg_to_rad(-129.+258.*k/count)
			var pt=Vector3(x+sin(a)*.053,-.315+cos(a)*.053,-.471)
			_type(dash,pt,str(k if i==0 else k*30),.0114,"ff895c" if k>6 and !i else "dae6e9")
		repeaters.append(_type(dash,Vector3(.191*(i*2-1),-.228,-.471),"<" if !i else ">",.032,"6affa8"))
		_type(dash,Vector3(x,-.352,-.470),"× 1000" if !i else "km/h",.0123,"98b6bf")
	speed=_type(dash,Vector3(0,-.276,-.454),"0",.041)
	gear=_type(dash,Vector3(0,-.308,-.454),"N",.019,"79f3d9")
	radio=_type(dash,Vector3(.456,-.303,-.551),"RADIO 13",.03)
	clock=_type(dash,Vector3(.428,-.259,-.551),"",.019,"88f1e4")
	_type(dash,Vector3(.433,-.344,-.551),"K13   /   GETAFE",.013,"91bfc8")
	armature=Node3D.new()
	add_child(armature)
	armature.position=Vector3(0,-.342,-.508)
	armature.rotation.x=-.405
	wheel=_piece(armature,lib[45],trim)
	for s in [-1,1]:
		var grip=_piece(armature,lib[47],trim)
		grip.scale.x=s
		hands.append(grip)
	var rubber=StandardMaterial3D.new()
	rubber.albedo_color=Color("11181c")
	rubber.roughness=.92
	for i in 2:
		var pivot=Node3D.new()
		add_child(pivot)
		var stem=BoxMesh.new()
		stem.size=Vector3(.648,.01,.012)
		var blade=_piece(pivot,stem,rubber)
		blade.position=Vector3(-.351,.0,.0)
		var shaft=BoxMesh.new()
		shaft.size=Vector3(.378,.012,.012)
		var arm=_piece(pivot,shaft,rubber)
		arm.position=Vector3(-.181,-.024,.0)
		arm.rotation.z=-.12
		wipers.append(pivot)
	if !game.headless:
		_make_mirror()
		var glass=QuadMesh.new()
		glass.size=Vector2(2.04,.84)
		shelter.shader=RAIN
		screen_glass=_piece(self,glass,shelter)
		screen_glass.hide()

func _make_mirror():
	feed=SubViewport.new()
	feed.size=Vector2i(424,106)
	feed.render_target_update_mode=SubViewport.UPDATE_DISABLED
	feed.world_3d=get_viewport().world_3d
	feed.gui_disable_input=true
	feed.positional_shadow_atlas_size=0
	add_child(feed)
	camera=Camera3D.new()
	camera.fov=27.
	camera.far=235.
	camera.near=.23
	feed.add_child(camera)
	camera.make_current()
	var screen=QuadMesh.new()
	screen.size=Vector2(.247,.062)
	var material=ShaderMaterial.new()
	material.shader=GLASS
	material.set_shader_parameter("rear",feed.get_texture())
	mirror=_piece(self,screen,material)
	mirror.position=Vector3(.326,.092,-.54)
	mirror.rotation.y=-.198

func release():
	if is_instance_valid(vehicle) and vehicle.model:vehicle.model.visible=true
	vehicle=null
	visible=false
	if body:body.material_override=null
	if feed:feed.render_target_update_mode=SubViewport.UPDATE_DISABLED

func drive(game,v,dt:float):
	if !built:_build(game)
	if vehicle!=v:
		release()
		vehicle=v
		var index=int(v.spec.index)
		var dimensions=v.spec.seat
		seat=Vector3(dimensions[0],dimensions[1],dimensions[2])
		frame.mesh=game.fleet.meshes[index+400]
		body.mesh=game.fleet.meshes.get(index+300)
		body.visible=body.mesh!=null
		body.material_override=v.finish
		visible=true
		refresh=0.
		rain=0.
	v.model.visible=false
	var mount=Basis.from_euler(Vector3(v.pitch+v.slope.x,v.rotation.y,v.roll+v.slope.y))
	global_transform=Transform3D(mount,v.position+mount*seat)
	trim.set_shader_parameter("night",game.city.night)
	trim.set_shader_parameter("jacket",Color(COLORS[clampi(game.hero.costume,0,3)]))
	var kmh=absf(v.speed)*3.6
	var ratio=absf(v.speed)/v.spec.max
	var selected=clampi(1+floori(ratio*6.),1,6)
	var revs=clampf(.119+.338*ratio+.43*(ratio*6.-selected+1.)+.084*maxf(0.,v.throttle),.094,1.)
	needles[0].rotation.z=deg_to_rad(129.-revs*258.)
	needles[1].rotation.z=deg_to_rad(129.-minf(1.,kmh/300.)*258.)
	repeaters[0].visible=v.flash.x>0.
	repeaters[1].visible=v.flash.y>0.
	speed.text=str(roundi(kmh))
	gear.text="R" if v.speed<-.5 else "N" if kmh<2. else "D"+str(selected)
	radio.text=game.sfx.CHANNELS[game.sfx.channel]
	clock.text="%02d:%02d    ·    RADIO 13"%[int(game.hour),int(game.hour*60.)%60]
	wheel.rotation.z=-v.steer*1.225
	for hand in hands:
		# Keep both hands on the rim while the wheel turns beneath them.
		var sign_x=signf(hand.scale.x)
		hand.basis=Basis(Vector3.BACK,-v.steer*.54).scaled_local(Vector3(sign_x,1,1))
	if game.wetness>.095 or rain>0.:
		rain+=dt*(2.94+game.wetness*2.83)
		if rain>=TAU:rain=0.
	var heavy=v.spec.index>7
	var a=.034+(1.-cos(rain))*.681
	var angle=.29 if heavy else .923
	var base=Vector3(-seat.x,-.334,-1.03 if heavy else -.978)
	for i in 2:
		var reach=.552 if i else -.108
		wipers[i].position=base+Vector3.RIGHT*reach
		wipers[i].basis=Basis(Vector3.RIGHT,angle)*Basis(Vector3.BACK,-a)
	if screen_glass:
		screen_glass.visible=game.wetness>.01
		if screen_glass.visible:
			screen_glass.rotation.x=angle
			screen_glass.position=base+Vector3(0.,cos(angle)*.42,sin(angle)*.42-.014)
			shelter.set_shader_parameter("scale_x",v.spec.width*.5)
			shelter.set_shader_parameter("upper",.84 if heavy else .742)
			shelter.set_shader_parameter("rain",game.wetness)
			shelter.set_shader_parameter("sweep",a)
			shelter.set_shader_parameter("phase",rain)
			shelter.set_shader_parameter("dark",game.city.night)
	if !feed:return
	mirror.visible=game.detail>0
	if !mirror.visible:return
	refresh-=dt
	if refresh<=0.:
		var facing=Vector3(0,-.081,1.)
		var origin=v.position+mount*Vector3(0,seat.y+.06,v.spec.length*.5+.129)
		camera.look_at_from_position(origin,origin+mount*facing,mount.y)
		feed.render_target_update_mode=SubViewport.UPDATE_ONCE
		refresh=1./(18. if game.detail==2 else 11.)

func _exit_tree():
	release()
	if feed:feed.world_3d=null
