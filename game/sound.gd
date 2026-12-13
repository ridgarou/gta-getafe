extends Node
## Short effects and procedural loop stems, with separate radio and sound volumes.
const CHANNELS=["PULSO  91.3","SUR  104.2","NUBE  87.6","Radio apagada"]
const FX=["click","gate","reward","coin","open","alert","error","message","crash","door","step","punch","spray","splash","jump","land","horn"]
const LOOPS=["motor","moto","truck","plane","heli","siren","skid","wind","rain","surf","city","radio0","radio1","radio2"]
var bank={}
var loops={}
var samples=[]
var channel:=0
var enabled:=true
var music:=.48
var volume:=.78
var current_engine:=""
var tone:=.7

func shutdown():
	# Release streaming voices before the audio thread is torn down.
	enabled=false
	for player in samples+loops.values():
		player.stop()
		player.stream=null
	bank.clear()

func setup():
	if DisplayServer.get_name()=="headless":
		enabled=false
		return
	for key in FX+LOOPS:
		var ext="ogg" if key in ["wind","skid","rain","surf","city","radio0","radio1","radio2"] else "wav"
		var clip=load("res://assets/sound/"+key+"."+ext)
		if clip==null:continue
		bank[key]=clip
		if key in LOOPS:
			if clip is AudioStreamOggVorbis:
				clip.loop=true
			else:
				clip.loop_mode=AudioStreamWAV.LOOP_FORWARD
				clip.loop_end=roundi(clip.get_length()*clip.mix_rate)
			var node=AudioStreamPlayer.new()
			node.stream=clip
			node.volume_db=-66
			add_child(node)
			loops[key]=node
	for i in 12:
		var player=AudioStreamPlayer.new()
		add_child(player)
		samples.append(player)

func play(key:String,strength:=.68,pitch:=1.):
	if not enabled or !bank.has(key) or volume<.01:return
	for player in samples:
		if player.playing:continue
		player.stream=bank[key]
		player.pitch_scale=pitch
		player.volume_db=linear_to_db(strength*volume)
		player.play()
		return

func _mix(key:String,target:float,pitch:float,dt:float):
	if !loops.has(key):return
	var node=loops[key]
	var current=db_to_linear(node.volume_db)
	if target<.001 and current<.002:
		if node.playing:node.stop()
		return
	if !node.playing:node.play()
	node.volume_db=linear_to_db(maxf(.00012,lerpf(current,target,minf(1.,dt*7.))))
	node.pitch_scale=pitch

func update(game,dt:float):
	if !enabled:return
	var v=game.vehicle
	var state=game.state
	var menu=state=="title"
	var playing=state=="play" or state=="photo"
	var amb=volume*(1. if playing else .31)
	var speed=absf(v.speed) if v else 0.
	var engine=""
	var pitch=.76
	if v:
		match v.code:
			"plane","heli","moto":engine=v.code
			"bus","truck","fire":engine="truck"
			"bike":engine=""
			"boat":engine="motor"
			_:engine="motor"
		var percent=minf(1.,speed/v.spec.max)
		if v.drive_type=="air":pitch=.87+percent*.69
		else:
			var gears=5 if v.spec.max>=45 else 4
			var shift=minf(gears-.01,percent*gears)
			pitch=.79+percent*.48+fmod(shift,1.)*.61+absf(v.throttle)*.27
	tone=lerpf(tone,pitch,minf(1.,dt*6.))
	for k in ["motor","moto","truck","plane","heli"]:
		_mix(k,amb*(.173+absf(v.throttle)*.14) if v and k==engine else 0.,tone,dt)
	var siren=0.
	if game.traffic:
		siren=clampf(1.-game.traffic.min_cop_distance/122.,0.,1.)*.23 if game.traffic.level>0 else 0.
	if v and v.emergency:siren=.22
	_mix("siren",amb*siren,1.,dt)
	_mix("city",amb*.13 if speed<26 else .014*amb,1.,dt)
	_mix("wind",amb*minf(speed/236.,.29),.85+speed*.006,dt)
	_mix("rain",amb*game.wetness*.41,1.,dt)
	_mix("skid",amb*.26 if v and game.driving.tire_smoke else 0.,1.,dt)
	_mix("surf",amb*.31 if (v and v.code=="boat") or (game.hero and game.hero.water) else 0.,1.,dt)
	for k in 3:
		var gain=0.
		if menu and k==0:gain=music*.57
		elif channel==k and v:gain=music*(.465 if playing else .224)
		_mix("radio"+str(k),gain,1.,dt)
