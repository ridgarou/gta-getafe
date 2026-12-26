extends RefCounted
## Versioned JSON save with atomic replacement and a last known good backup.
var root:="user://"
var path:String
var backup:String
var temp:String
const OPTIONS="user://ajustes.cfg"

func _init(folder:="user://"):
	root=folder
	path=root.path_join("partida.json")
	backup=root.path_join("partida.anterior.json")
	temp=root.path_join("partida.tmp")

func _read_file(filename:String):
	if !FileAccess.file_exists(filename):return null
	var json=JSON.new()
	if json.parse(FileAccess.get_file_as_string(filename))!=OK:return null
	return json.data

func read()->Dictionary:
	for filename in [path,backup,temp]:
		var data=_read_file(filename)
		if valid(data):return data
	return {}

func _number(value)->bool:
	return typeof(value) in [TYPE_FLOAT,TYPE_INT] and is_finite(value)

func valid(s)->bool:
	if typeof(s)!=TYPE_DICTIONARY or s.get("format",0)!=1:return false
	for k in ["cash","story","hour","outfit","x","z","yaw"]:
		if !_number(s.get(k)):return false
	for k in ["seconds","distance","health","station","weather","index","stage","counter","alert","floor_y"]:
		if s.has(k) and !_number(s[k]):return false
	for k in ["area","required_car","destination"]:
		if s.has(k) and typeof(s[k])!=TYPE_STRING:return false
	if s.has("active") and typeof(s.active)!=TYPE_BOOL:return false
	if s.has("waypoint"):
		if typeof(s.waypoint)!=TYPE_ARRAY or s.waypoint.size()!=2:return false
		if !_number(s.waypoint[0]) or !_number(s.waypoint[1]):return false
	for k in ["badges","extras","owned","tuned","outfits"]:
		if typeof(s.get(k))!=TYPE_ARRAY:return false
	if typeof(s.get("visited",[]))!=TYPE_ARRAY:return false
	for value in s.owned+s.tuned+s.badges+s.get("visited",[]):
		if typeof(value)!=TYPE_STRING:return false
	for value in s.extras+s.outfits:
		if !_number(value):return false
	for k in ["records","car","paints"]:
		if typeof(s.get(k))!=TYPE_DICTIONARY:return false
	for value in s.records.values()+s.paints.values():
		if !_number(value):return false
	if not s.car.is_empty():
		if typeof(s.car.get("code"))!=TYPE_STRING:return false
		for k in ["health","paint"]:
			if !_number(s.car.get(k)):return false
		for k in ["y","nitro","registration"]:
			if s.car.has(k) and !_number(s.car[k]):return false
		if s.car.has("owned") and typeof(s.car.owned)!=TYPE_BOOL:return false
	return true

func snapshot(game)->Dictionary:
	var v=game.vehicle
	var pos=game.focus2()
	var d={"format":1,"cash":game.cash,"health":game.health,"story":game.jobs.story,
		"badges":game.jobs.collected,"extras":game.jobs.rewards,"records":game.jobs.records,
		"hour":game.hour,"weather":game.weather,"outfit":game.hero.costume,
		"x":pos.x,"z":pos.y,"yaw":v.rotation.y if v else game.hero.rotation.y,
		"car":{},"owned":game.owned,"tuned":game.tuned,"outfits":game.outfits,
		"paints":game.paints,"station":game.sfx.channel,"seconds":game.total_time,
		"distance":game.distance_total,"visited":game.visited,"area":game.zone[1],
		"alert":game.traffic.level,"counter":game.jobs.counter,
		"active":game.jobs.active,"index":game.jobs.index,"stage":game.jobs.stage,
		"required_car":game.jobs.initial_vehicle,"saved":Time.get_datetime_string_from_system(false,true)}
	if v:
		d.car={"code":v.code,"health":v.health,"paint":v.paint,"y":v.position.y,"nitro":v.nitro,"owned":v.owned,"registration":v.registration}
	else:
		d.floor_y=game.nav.walking_ground(pos,game.hero.position.y)
	if game.waypoint!=Vector2.INF:
		d.waypoint=[game.waypoint.x,game.waypoint.y]
		d.destination=game.destination_name
	return d.duplicate(true)

func store(d:Dictionary)->bool:
	if !valid(d):return false
	var f=FileAccess.open(temp,FileAccess.WRITE)
	if f==null:return false
	f.store_string(JSON.stringify(d,"  "))
	f.flush()
	f.close()
	if !valid(_read_file(temp)):return false
	var directory=DirAccess.open(root)
	if directory==null:return false
	if valid(_read_file(path)) and directory.copy(path,backup)!=OK:return false
	return directory.rename(temp,path)==OK

func load_options(game):
	var c=ConfigFile.new()
	if c.load(OPTIONS)!=OK:return
	game.detail=clampi(c.get_value("video","quality",1),0,2)
	game.fullscreen=bool(c.get_value("video","fullscreen",false))
	game.camera.sensitivity=clampf(c.get_value("input","sensitivity",1.),.3,2.)
	game.shake=bool(c.get_value("video","shake",true))
	game.sfx.music=clampf(c.get_value("sound","music",.48),0.,1.)
	game.sfx.volume=clampf(c.get_value("sound","effects",.78),0.,1.)
	game.subtitles=bool(c.get_value("game","hints",true))
	game.density=clampi(c.get_value("game","density",1),0,2)
	game.limit_fps=clampi(c.get_value("video","fps",1),0,2)

func save_options(game):
	var c=ConfigFile.new()
	c.set_value("video","quality",game.detail)
	c.set_value("video","fullscreen",game.fullscreen)
	c.set_value("input","sensitivity",game.camera.sensitivity)
	c.set_value("video","shake",game.shake)
	c.set_value("sound","music",game.sfx.music)
	c.set_value("sound","effects",game.sfx.volume)
	c.set_value("game","hints",game.subtitles)
	c.set_value("game","density",game.density)
	c.set_value("video","fps",game.limit_fps)
	c.save(OPTIONS)
