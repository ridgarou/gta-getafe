extends Node3D
## Visual rig and driving state. Only nearby vehicles need visible mesh instances.
const SIGN_FONT = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
var model: Node3D
var chassis:MeshInstance3D
var blob: MeshInstance3D
var wheels = []
var rotor
var tail
var pilot
var finish: ShaderMaterial
var fleet
var spec: Dictionary
var code: String
var paint: int
# Fictional registrations generated from the local spawn, independent of colour.
const LETTERS="BCDFGHJKLMNPRSTVWXYZ"
var registration:=1
var plate_labels:=[]
var indicator:=0
var signal_phase:=0.
var signal_turned:=false
var flash:=Vector2.ZERO
var reversing:=false
var velocity := Vector2.ZERO
var speed := 0.0
var lift := 0.0
var steer := 0.0
var throttle := 0.0
var spin := 0.0
var pitch := 0.0
var slope := Vector2.ZERO
var roll := 0.0
var height := 0.0
var health := 100.0
var nitro := 100.0
var brake := false
var emergency := false
var lights := false
var lamp_override := 0
var owned := false
var tuned := false
var locked := false
var airborne := false
var in_air := 0.0
var route := []
var previous := -1
var target := -1
var next := -1
var wait := 0.
var role := "park"
var curb_index := -1
var stuck := 0.0
var contact := 0.0
var siren_time := 0.0
var tire_angle := 0.0
var planar_radius := 1.0
var turn_time := 0.0
var drive_type := "road"
var auto_goal := Vector2.ZERO
var patrol_id := 0
var patrol_replan := 0.0
var recent := 0.0
var entered := false
var low_detail := false

func setup(lib,id:String,p:Vector3,yaw:float,color_id:int):
	fleet=lib
	code=id
	spec=lib.types[id]
	position=p
	rotation.y=yaw
	paint=color_id
	registration=1+absi(hash(Vector3i(roundi(p.x*8.),roundi(p.z*8.),int(spec.index))))%79999999
	planar_radius=spec.width*.46
	match code:
		"moto","bike":drive_type="two"
		"plane","heli":drive_type="air"
		"boat":drive_type="boat"
	name=id

func forward() -> Vector2:
	return Vector2(-sin(rotation.y),-cos(rotation.y))

func flat() -> Vector2:
	return Vector2(position.x,position.z)

func set_xz(p:Vector2):
	position.x=p.x
	position.z=p.y

func _part(index:int,parent,material:ShaderMaterial):
	var part := MeshInstance3D.new()
	part.mesh=fleet.meshes[index]
	part.material_override=material
	parent.add_child(part)
	return part

func plate_text()->String:
	if registration==0:return "1313 GTF"
	var serial=floori(registration/10000.)
	var series=""
	for j in 3:
		series=LETTERS[serial%LETTERS.length()]+series
		serial=floori(float(serial)/LETTERS.length())
	return "%04d %s"%[registration%10000,series]

func set_registration(number:int):
	registration=clampi(number,0,79999999)
	for label in plate_labels:label.text=plate_text()

func supports_signals()->bool:
	return spec.has("seat")

func signal_to(which:int):
	if indicator==which:return
	indicator=which
	signal_phase=0.
	signal_turned=false
	flash=Vector2.ZERO

func update_signals(dt:float):
	if indicator!=0:
		if role=="driver" and indicator!=2:
			if steer*indicator>.38:signal_turned=true
			if signal_turned and steer*indicator<.092 and absf(speed)>1.21:
				signal_to(0)
		signal_phase=fmod(signal_phase+dt,.727)
	var on=indicator!=0 and signal_phase<.376
	flash=Vector2(1. if on and indicator in [-1,2] else 0.,1. if on and indicator in [1,2] else 0.)
	reversing=speed<-.42 and role=="driver"

func _letter(p:Array,txt:String,w:float,c:String):
	var t := Label3D.new()
	t.font=SIGN_FONT
	t.font_size=52
	t.text=txt
	t.pixel_size=w/SIGN_FONT.get_string_size(txt,HORIZONTAL_ALIGNMENT_LEFT,-1,52).x
	t.position=Vector3(p[0],p[1],p[2])
	t.outline_size=0
	t.double_sided=false
	t.modulate=Color(c)
	t.visibility_range_end=28
	model.add_child(t)
	return t

func display(active:bool):
	if active==(model!=null):return
	if not active:
		model.queue_free()
		blob.queue_free()
		model=null
		chassis=null
		low_detail=false
		blob=null
		finish=null
		rotor=null
		tail=null
		wheels.clear()
		plate_labels.clear()
		return
	finish=fleet.fixed.duplicate()
	model=Node3D.new()
	add_child(model)
	chassis=_part(int(spec.index),model,finish)
	blob=fleet.add_shadow(self,spec.width*1.42,spec.length*1.17)
	blob.visible=code!="boat"
	for v in spec.wheels:
		var wheel=_part(43 if drive_type=="two" else 42,model,finish)
		wheel.scale=Vector3(v[4],v[3],v[3])
		wheel.position=Vector3(v[0],v[1],v[2])
		wheel.visibility_range_end=184
		wheels.append(wheel)
	if spec.has("spin"):
		rotor=_part(int(spec.index)+100,model,finish)
		rotor.position=Vector3(spec.spin[0],spec.spin[1],spec.spin[2])
		if code=="heli":
			tail=_part(int(spec.index)+200,model,finish)
			tail.position=Vector3(.126,2.25,5.183)
	if spec.has("sign"):_letter(spec.sign,spec.sign[3],spec.sign[4],spec.sign[5])
	for slot in ["plate","front_plate"]:
		if !spec.has(slot):continue
		var label=_letter(spec[slot],plate_text(),.401,"101a26")
		if slot=="front_plate":label.rotation.y=PI
		plate_labels.append(label)
	repaint(paint)
	animate(0.,0.)

func detail_at(distance:float):
	if !model:return
	var far=role!="driver" and distance>(39. if low_detail else 47.)
	if far==low_detail:return
	low_detail=far
	var index=int(spec.index)
	chassis.mesh=fleet.meshes[index+500 if far and index+500 in fleet.meshes else index]
	if drive_type=="road":
		for wheel in wheels:wheel.mesh=fleet.meshes[48 if far else 42]

func repaint(id:int):
	paint=clampi(id,0,fleet.PALETTE.size()-1)
	if finish:finish.set_shader_parameter("paint",Color(fleet.PALETTE[paint]))

func align_road(nav):
	var p=flat()
	slope=Vector2.ZERO
	if height>.25 or drive_type in ["air","boat"] or not nav.ground_area.has_point(p):return
	var f=forward()
	slope.x=nav.grade(p,f,maxf(1.,spec.length*.61))
	slope.y=nav.grade(p,Vector2(-f.y,f.x),maxf(.75,spec.width*.79))

func animate(dt:float,night:float):
	if !model:return
	lights=lamp_override==1 or (lamp_override==0 and night>.26 and role!="park")
	finish.set_shader_parameter("lamps",1. if lights else 0.)
	finish.set_shader_parameter("night",night)
	if supports_signals():
		update_signals(dt)
		finish.set_shader_parameter("indicators",flash)
		finish.set_shader_parameter("reverse_light",1. if reversing else 0.)
	finish.set_shader_parameter("water_film",fleet.wetness)
	finish.set_shader_parameter("brake",1. if brake and !reversing else 0.)
	finish.set_shader_parameter("beacon",1. if emergency else 0.)
	finish.set_shader_parameter("wear",1.0-health/100.)
	model.rotation.x=pitch+slope.x
	model.rotation.z=roll+slope.y
	blob.rotation.x=slope.x
	blob.rotation.z=slope.y
	blob.visible=height<1.5 and code!="boat"
	if blob.visible:blob.position.y=.115-height
	if rotor:
		spin=fmod(spin+dt*(minf(43.,absf(speed)*.77+14.) if role=="driver" else 0.),TAU)
		if code=="heli":
			rotor.rotation.y=spin
			tail.rotation.x=-spin*3.
		else:rotor.rotation.z=spin
	if wheels:
		tire_angle=wrapf(tire_angle-speed*dt/spec.wheels[0][3],-PI,PI)
		for i in wheels.size():
			var wheel=wheels[i]
			wheel.rotation=Vector3(tire_angle,-steer*.48 if spec.wheels[i][2]<0 else 0.,0.)

func _exit_tree():
	fleet=null
