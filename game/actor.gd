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
var crossing:={}
var crossing_wait:=false
var path_i:=0
var promenade:=-1
var flee:=0.
var wait:=0.
var free_velocity:=Vector2.ZERO
var mood:=""
var footfall:=false
var look:=0.
var distant:=false

func setup(library:Dictionary,fl,id:int,scale_factor:=1.0):
	skins=library
	pelvis=_bone(self,Vector3(0,.955,0))
	torso=_bone(pelvis,Vector3.ZERO)
	head=_bone(torso,Vector3(0,.567,-.016))
	head.scale=Vector3.ONE*1.042
	for s in [-1,1]:
		var a=_bone(torso,Vector3(.187*s,.412,-.006))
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

func detail_at(distance:float):
	var far=costume>=4 and distance>(19. if distant else 24.)
	if far!=distant:
		distant=far
		dress(costume)

func dress(id:int):
	costume=id
	if id<4:distant=false
	var narrow=id in [0,1,2,3,4,6,9,12,14]
	var width=.179 if narrow else .202
	width+=.005 if id in [6,10,14,15] else 0.
	for i in 2:arms[i].position.x=width*(2.*i-1.)
	if distant:id+=50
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

# One stride is one complete cycle of the SAME foot. During support the
# ankle travels back exactly as fast as the body travels forward. A Hermite
# return preserves velocity through toe-off and heel strike.
const LEG:=.854
const HIP_DROP:=.013
const SOLE:=.105

func _ankle(t:float,span:float,contact:float,run:float,walk:float,side:float)->Vector3:
	var z:float
	var y:=SOLE
	var pitch:=0.
	if t<=contact:
		z=span*(t/contact-.5)
	else:
		var u=(t-contact)/(1.-contact)
		var dip=sin(PI*u)
		z=span*(.5-smoothstep(0.,1.,u)+(1.-contact)/contact*u*(1.-u)*(1.-2.*u))
		pitch=-sin(TAU*u)*dip*(.32+.54*run)*walk
		y=SOLE*cos(pitch)+maxf(-.212*sin(pitch),.1*sin(pitch))
		y+=dip*dip*(.081+.308*run)*walk*(1.+.45*cos(PI*u))
	z+=.065*side*(1.-walk)
	return Vector3(z,y,pitch)

func _target(side:float,walk:float,step:Vector3)->Vector3:
	var width=lerpf(.127,.079,walk)+(.046 if crouch else 0.)
	return Vector3(width*side,step.y,step.x)

func _limit(i:int,target:Vector3)->float:
	var offset:Vector3=pelvis.basis*thighs[i].position+pelvis.position-target
	# Stop just short of a straight knee to avoid a snap at full extension.
	return target.y+HIP_DROP+sqrt(maxf(0.,.852*.852-offset.x*offset.x-offset.z*offset.z))

func _plant(i:int,target:Vector3,pitch:float,walk:float):
	var diff:Vector3=pelvis.basis.transposed()*(target-pelvis.position)-thighs[i].position
	var bend=acos(clampf(diff.length()/LEG,.01,.99999))
	var flex=atan2(-diff.z,Vector2(diff.x,diff.y).length())+bend
	var lateral=atan2(diff.x,-diff.y)
	thighs[i].basis=Basis(Vector3.BACK,lateral)*Basis(Vector3.RIGHT,flex)
	shins[i].rotation.x=-2.*bend
	var chain:Basis=pelvis.basis*thighs[i].basis*shins[i].basis
	var toe_out=(1.-i*2.)*lerpf(.157,.038,walk)
	feet[i].basis=chain.transposed()*Basis(Vector3.UP,toe_out)*Basis(Vector3.RIGHT,pitch)

func pose(dt:float,speed:float,jumping:=false,riding:="",height:=0.):
	second+=dt
	var velocity=clampf(speed/body_scale,0.,8.4)
	pace=lerpf(pace,clampf(velocity/6.6,0.,1.0),minf(1.,dt*11.)) if dt>0. else 0.
	var walking=clampf(velocity/1.06,0.,1.)
	var running=smoothstep(1.82,4.1,velocity) if !crouch else 0.
	var dash=smoothstep(4.3,7.85,velocity)
	var contact=.59-.257*running-.082*dash
	var span=(.607+.169*running+.046*dash)*walking
	if crouch:span*=.788
	var cadence=velocity*contact/maxf(span,.032)
	if riding!="":cadence=clampf(speed*.169,0.,1.79)
	var before=phase
	phase=wrapf(phase+dt*TAU*cadence,0.,TAU)
	var grounded=!jumping and riding=="" and !water
	footfall=(grounded or water) and walking>.18 and (phase<before or (before<PI and phase>=PI))
	var stride=sin(PI*contact-phase)*walking
	var weight=cos(PI*contact-phase)*walking
	var idle=sin(second*2.36)*.0039
	shadow.visible=height<1.6 and riding=="" and !water
	shadow.position.y=(.036-height)/body_scale
	gesture=maxf(0.,gesture-dt)
	stagger=maxf(0.,stagger-dt)
	var kick=maxf(0.,sin(gesture*PI/.38))
	var hit=clampf(stagger*2.,0.,1.)
	var rest=1.-walking if grounded and !crouch else 0.
	var lean=(.016+.012*sin(second*1.12))*rest
	var bob=cos(2.*(PI*contact-phase))*walking*(.025-.059*running)
	pelvis.position.x=lean-weight*(.031-.019*running)
	pelvis.position.y=.924+bob+idle*rest+.022*rest-.017*running
	pelvis.rotation=Vector3(0.,-stride*(.094+.061*running),0.)
	torso.rotation=Vector3(-.052-pace*.231+hit*.34,.203*stride+kick*(1-arm_side*2)*.46,.036*weight+lean*1.38)
	head.rotation=Vector3(.041+pace*.18+idle*2.4,-torso.rotation.y*.53+sin(second*.882)*.083*rest+look,.013*stride)
	if crouch:
		pelvis.position.y-=.271
		torso.rotation.x-=.33
	if grounded:
		var left=_ankle(phase/TAU,span,contact,running,walking,-1.)
		var right=_ankle(fposmod(phase/TAU+.5,1.),span,contact,running,walking,1.)
		var l=_target(-1.,walking,left)
		var r=_target(1.,walking,right)
		pelvis.position.y=minf(pelvis.position.y,minf(_limit(0,l),_limit(1,r)))
		_plant(0,l,left.z,walking)
		_plant(1,r,right.z,walking)
	elif jumping:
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
		var push=kick if i==arm_side else 0.
		var thigh=0.
		var knee=0.
		var arm=stride*(.398+.346*running)*s-.159-.282*running
		var elbow=.329+.806*running
		var swing=.103+.053*walking
		arm+=rest*(s*.095+idle*3.)
		elbow+=rest*(.023-s*.104)
		if gesture>0:
			arm+=push*1.52
			elbow=1.08-push*.97
		if guard:
			arm=.63
			elbow=1.63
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
			knee=-.55+.42*cos(phase+PI*i)
		if stagger>0:
			arm=hit*1.65
			elbow=hit*.69
		if !grounded:
			thighs[i].rotation=Vector3(thigh,.019*s,s*(.037 if riding=="" else .169))
			shins[i].rotation.x=knee
			feet[i].rotation=Vector3(-(thigh+knee)*.72,0.,0.)
		arms[i].rotation=Vector3(arm,s*(.027+.196*running),s*swing)
		hands[i].rotation=Vector3(elbow,.0,-s*.071)

func _exit_tree():
	skins={}
