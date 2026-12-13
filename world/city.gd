extends Node3D
## Static city. The same geometry files work in the editor and an exported PCK.
const URBAN = preload("res://world/city.gdshader")
const SKY_SHADER = preload("res://world/sky.gdshader")
const SIGN_FONT = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
var city_material = ShaderMaterial.new()
var sky_mat = ShaderMaterial.new()
var sun = DirectionalLight3D.new()
var env = Environment.new()
var data: Dictionary
var tier := 1
var night := 0.0
var light_color := Color.WHITE
var clocks := []
var static_roots := []
var streetlights := []
var roofs := []
var visible_tiles := {}
var street_nodes := {}
var last_cell := Vector2i(-200,-200)
var update_cell := true
var flight_band := 0

func setup(metadata: Dictionary):
	data = metadata
	city_material.shader = URBAN
	sky_mat.shader = SKY_SHADER
	sun.name = "Sol"
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 112
	sun.directional_shadow_split_1 = .28
	sun.shadow_bias = .062
	sun.shadow_normal_bias = 1.48
	sun.shadow_blur = .58
	add_child(sun)
	var e := WorldEnvironment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = sky_mat
	env.sky.process_mode = Sky.PROCESS_MODE_REALTIME
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_begin = 32
	env.fog_depth_end = 475
	env.fog_depth_curve = 1.64
	env.fog_sky_affect = .025
	env.fog_density = 1.0
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.025
	env.adjustment_saturation = 1.034
	e.environment = env
	add_child(e)
	update_sun(17.25,0)
	_load_geometry("res://world/city.k13", false)
	_load_placements(_load_geometry("res://world/props.k13",true))
	for label in data.labels:
		var cell = Vector2i(floori(label[0]/110.0),floori(label[2]/110.0))
		if !street_nodes.has(cell): street_nodes[cell] = []
		street_nodes[cell].append(label)
	for j in range(9):
		var spot = OmniLight3D.new()
		spot.light_color = Color(1.0,.76,.43)
		spot.omni_range = 11.6
		spot.omni_attenuation = 1.46
		spot.light_energy = 1.18
		spot.visible = false
		add_child(spot)
		streetlights.append(spot)
	quality(tier)

func quality(value: int):
	tier = value
	sun.shadow_enabled = value > 0
	_draw_distance()
	update_cell = true

func _draw_distance():
	# Only extend large meshes and tree canopies in flight. Small props can
	# stay local even when a plane can see across several neighbourhoods.
	var airborne = flight_band/5.
	var multiplier = [.68,1.,1.4][tier]
	sun.directional_shadow_max_distance = [60,108,165][tier]+airborne*230.
	for item in static_roots:
		var node = item[0]
		var distance = item[1]
		if distance < 2000:
			var extra = 0.
			if distance>400:extra = [410.,780.,1060.][tier]
			elif distance>=250:extra = [147.,250.,320.][tier]
			elif distance>=180:extra = [70.,110.,165.][tier]
			node.visibility_range_end = distance * multiplier + airborne*extra
			node.visibility_range_end_margin = 13.0
		else:
			node.visibility_range_end = 0

func _load_geometry(path: String, is_library: bool) -> Dictionary:
	var f = FileAccess.open(path,FileAccess.READ)
	assert(f != null, path)
	var magic = f.get_buffer(4).get_string_from_ascii()
	assert(magic == "K13M")
	var _tile = f.get_32()
	var count = f.get_32()
	var library = {}
	for i in count:
		var key = f.get_32()
		var _z = f.get_32()
		var level = f.get_32()
		var raw_size = f.get_32()
		var length = f.get_32()
		var buf = f.get_buffer(length).decompress(raw_size,FileAccess.COMPRESSION_DEFLATE)
		var cursor = 0
		var arr = []
		arr.resize(Mesh.ARRAY_MAX)
		for a in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:
			arr[a] = buf.decode_var(cursor,false)
			cursor += buf.decode_var_size(cursor,false)
		assert(cursor == raw_size)
		if arr[Mesh.ARRAY_VERTEX].is_empty(): continue
		var mesh = ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
		mesh.surface_set_material(0,city_material)
		if is_library:
			library[key+100*level] = mesh
		else:
			var item := MeshInstance3D.new()
			item.mesh = mesh
			if level >= 2:item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(item)
			static_roots.append([item,[535.,185.,98.,3800.][level]])
	return library

func _load_placements(library: Dictionary):
	var f = FileAccess.open("res://world/placements.k13",FileAccess.READ)
	var magic = f.get_buffer(4).get_string_from_ascii()
	assert(magic == "K13P")
	var count = f.get_32()
	for i in count:
		var index = f.get_32()
		var _x = f.get_32()
		var _z = f.get_32()
		var dist = f.get_32()
		var _type = f.get_32()
		var length = f.get_32()
		var floats = f.get_buffer(length*4).to_float32_array()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = library[index]
		mm.instance_count = int(length/12.0)
		mm.buffer = floats
		var obj = MultiMeshInstance3D.new()
		obj.multimesh = mm
		add_child(obj)
		static_roots.append([obj,float(dist)])

func _sign(v: Array) -> Label3D:
	var text := Label3D.new()
	text.text = v[5]
	text.font = SIGN_FONT
	text.font_size = 60
	text.outline_size = 0
	text.modulate = Color(v[6])
	text.position = Vector3(v[0],v[1],v[2])
	text.rotation.y = v[3]
	text.pixel_size = v[4]/SIGN_FONT.get_string_size(v[5],HORIZONTAL_ALIGNMENT_LEFT,-1,60).x
	text.double_sided = false
	text.visibility_range_end = 192 if v[7] else 91
	if v[5]=="19:13":clocks.append(text)
	return text

func update_detail(p: Vector3):
	var flight = smoothstep(13.,103.,p.y)
	env.fog_depth_end = [302.,453.,640.][tier] + [357.,726.,980.][tier]*flight
	var band = ceili(flight*5.)
	if band!=flight_band:
		flight_band=band
		_draw_distance()
	var cell = Vector2i(floori(p.x/110.),floori(p.z/110.))
	if cell != last_cell or update_cell:
		last_cell = cell
		update_cell = false
		for key in visible_tiles.keys():
			var d = key - cell
			if maxi(absi(d.x),absi(d.y))>2:
				visible_tiles[key].queue_free()
				visible_tiles.erase(key)
		for i in range(-2,3):
			for j in range(-2,3):
				var key = cell + Vector2i(i,j)
				if visible_tiles.has(key) or !street_nodes.has(key): continue
				var group := Node3D.new()
				add_child(group)
				for v in street_nodes[key]:
					group.add_child(_sign(v))
				visible_tiles[key] = group
	for l in streetlights:l.visible = false
	if night<.22 or tier==0 or p.y>33.:return
	var available = []
	for v in data.lights:
		var d = (v[0]-p.x)**2+(v[1]-p.z)**2
		if d<3600:available.append([d,v])
	available.sort_custom(func(a,b):return a[0]<b[0])
	for i in mini(9,available.size()):
		var spot = streetlights[i]
		var v = available[i][1]
		spot.position = Vector3(v[0],5.21,v[1])
		spot.visible = true
		spot.light_energy = night*1.37

func update_sun(hour: float,time: float,wetness:=0.0):
	var angle = (hour-6.0)/24.0*TAU
	var elevation = sin(angle)
	var evening = 1.0-smoothstep(.04,.52,absf(elevation))
	night = 1.-smoothstep(-.19,.095,elevation)
	var sidereal = -1.0 if elevation < -.08 else 1.0
	var dir = Vector3(cos(angle)*sidereal, maxf(.115,absf(elevation)*.97),.48).normalized()
	sun.look_at_from_position(dir*60.0,Vector3.ZERO,Vector3.UP)
	light_color = Color("fff3dc").lerp(Color("ffb278"),evening*.86).lerp(Color("8badff"),night)
	sun.light_color = light_color
	sun.light_energy = lerpf(.684,.316,night)*(1.-wetness*.68)
	env.ambient_light_color = Color("becdee").lerp(Color("829de7"),night)
	env.ambient_light_energy = lerpf(.586,.451,night)+wetness*.12
	env.fog_light_color = Color("a6c4df").lerp(Color("edd3bf"),evening*.78).lerp(Color("313768"),night)
	env.fog_light_energy = .964
	sky_mat.set_shader_parameter("sun_dir",dir)
	sky_mat.set_shader_parameter("sunset",evening)
	sky_mat.set_shader_parameter("night",night)
	sky_mat.set_shader_parameter("cloud_time",time)
	sky_mat.set_shader_parameter("rain",wetness)
	city_material.set_shader_parameter("clock",time)
	city_material.set_shader_parameter("night",night)
	city_material.set_shader_parameter("wetness",wetness)
	for c in clocks.duplicate():
		if is_instance_valid(c):c.text = "%02d:%02d" % [floori(hour),floori(fmod(hour,1.)*60)]
		else:clocks.erase(c)
