extends Node3D
## An articulated pedestrian. Local -Z is forward, just like vehicles and cameras.
var skins: Dictionary
var costume := 0
var pelvis
var torso
var head
var arms=[]
var hands=[]
var thighs=[]
var shins=[]
var feet=[]
var shadow
var phase:=0.0
var pace:=0.0
var gesture:=0.
var stagger:=0.
var guard:=false
var active:=true
var second:=0.
var arm_side:=0
var body_scale:=1.
var water:=false
var crouch:=false
var goal=Vector2.ZERO
var sidewalk=[]
var path_i:=0
var flee:=0.
var wait:=0.
var free_velocity:=Vector2.ZERO
var mood:=""

func setup(library:Dictionary,fl,id:int,scale_factor:=1.0):
	skins=library
	pelvis=_bone(self,Vector3(0,.955,0))
	torso=_bone(pelvis,Vector3.ZERO)
	head=_bone(torso,Vector3(0,.567,-.016))
	head.scale=Vector3.ONE*1.042
	for s in [-1,1]:
		var a=_bone(torso,Vector3(.201*s,.424,-.006))
		arms.append(a)
		hands.append(_bone(a,Vector3(0,-.309,0)))
		hands[-1].scale.x=s
		var t=_bone(pelvis,Vector3(.094*s,-.013,0))
		thighs.append(t)
		var k=_bone(t,Vector3(0,-.427,0))
		shins.append(k)
		feet.append(_bone(k,Vector3(0,-.427,0)))
	dress(id)
	shadow=fl.add_shadow(self,.933,.747)
	body_scale=scale_factor
	scale=Vector3.ONE*body_scale
	pose(0.,0.)

func _bone(parent,point):
	var bone=MeshInstance3D.new()
	parent.add_child(bone)
	bone.position=point
	bone.visibility_range_end=102
	return bone

func dress(id:int):
	costume=id
	pelvis.mesh=skins[id]
	torso.mesh=skins[id+100]
	head.mesh=skins[id+200]
	for i in 2:
		arms[i].mesh=skins[id+300]
		hands[i].mesh=skins[id+400]
		thighs[i].mesh=skins[id+500]
		shins[i].mesh=skins[id+600]
		feet[i].mesh=skins[id+700]

func action():
	gesture=.38
	arm_side=1-arm_side

func flat()->Vector2:
	return Vector2(position.x,position.z)

func set_xz(p:Vector2):
	position.x=p.x
	position.z=p.y

func pose(dt:float,speed:float,jumping:=false,riding:="",height:=0.):
	second+=dt
	pace=lerpf(pace,clampf(speed/6.6,0.,1.0),minf(1.,dt*11.))
	var walking=clampf(pace*3.1,0.,1.)
	var running=smoothstep(.35,.91,pace)
	phase=wrapf(phase+dt*(6.34+pace*6.66)*walking,0.,TAU)
	var stride=sin(phase)
	var idle=sin(second*2.36)*.0039
	var bob=absf(sin(phase))*.048*walking
	shadow.visible=height<1.6 and riding=="" and !water
	shadow.position.y=(.036-height)/body_scale
	gesture=maxf(0.,gesture-dt)
	stagger=maxf(0.,stagger-dt)
	var kick=maxf(0.,sin(gesture*PI/.38))
	var hit=clampf(stagger*2.,0.,1.)
	var rest=1.-walking if !jumping and !crouch and !water and riding=="" else 0.
	var lean=(.024+.009*sin(second*1.12))*rest
	pelvis.position.x=lean
	pelvis.position.y=.955+bob+idle-.006*rest
	pelvis.rotation=Vector3(0.,stride*.089*walking,0.)
	torso.rotation=Vector3(-.052-pace*.231+hit*.34,-.192*stride*walking+kick*(1-arm_side*2)*.46,.03*stride*walking+lean*1.38)
	head.rotation=Vector3(.041+pace*.18+idle*2.4,-torso.rotation.y*.65+sin(second*.882)*.083*(1.-walking),.009*stride)
	if crouch:
		pelvis.position.y-=.302
		torso.rotation.x-=.33
	if jumping:
		pelvis.position.y+=.063
		torso.rotation.x=-.24
	if riding!="":
		pelvis.position.y=.933 if riding=="bike" else .89
		torso.rotation=Vector3(-.47,0,0)
		head.rotation=Vector3(.41,0,0)
		pelvis.rotation=Vector3.ZERO
	if water:
		pelvis.position.y=-.444+sin(second*3.6)*.058
		torso.rotation.x=-.435
		head.rotation.x=.39
	for i in 2:
		var s=float(i*2-1)
		var stroke=sin(phase+PI*i)
		var sweep=cos(phase+PI*i)
		var push=kick if i==arm_side else 0.
		var thigh=(stroke*(.46+.33*running)+.11+.13*running)*walking
		var knee=-(.083+maxf(0.,sweep)*(.62+running*.92))*walking
		var arm=-stride*(.39+.29*running)*walking*(1.-i*2.)-.101
		var elbow=.205+.733*running
		var swing=.087+.093*walking
		thigh+=rest*(.064-.061*s)
		knee+=rest*(-.068+.047*s)
		arm+=rest*(s*.084+idle*3.)
		elbow+=rest*(.068-s*.087)
		if gesture>0:
			arm+=push*1.52
			elbow=1.08-push*.97
		if guard:
			arm=.63
			elbow=1.63
		if crouch:
			thigh=1.04+stroke*.37*walking
			knee=-1.426
		if jumping:
			arm=.69*s
			swing=.61
			thigh=.67+.36*s
			knee=-1.25
		if riding!="":
			arm=1.314
			elbow=.477
			swing=.073
			thigh=1.287
			knee=-1.88
			if riding=="bike":
				thigh+=sin(phase+PI*i)*.42
				knee+=cos(phase+PI*i)*.47
		if water:
			arm=second*3.47+PI*i
			swing=.61
			elbow=.45
			thigh=.46*sin(phase+PI*i)
		if stagger>0:
			arm=hit*1.65
			elbow=hit*.69
		thighs[i].rotation=Vector3(thigh,(.019+.097*rest)*s,s*(.037 if riding=="" else .169)-lean*1.18)
		shins[i].rotation.x=knee
		feet[i].rotation=Vector3(-(thigh+knee)*.72,.079*rest*s,-thighs[i].rotation.z*rest)
		arms[i].rotation=Vector3(arm,s*.027,s*swing)
		hands[i].rotation=Vector3(elbow,.0,-s*.071)

func _exit_tree():
	skins={}
