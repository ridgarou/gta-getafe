extends Node3D
## Static city. The same geometry files work in the editor and an exported PCK.
const URBAN = preload("res://world/city.gdshader")
const SKY_SHADER = preload("res://world/sky.gdshader")
const SIGN_FONT = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
const SURFACES = ["asphalt_02","rectangular_paving","red_bricks_04","red_brick_03",
	"grey_plaster_02","clay_roof_tiles","concrete_tile_facade","brick_pavement",
	"grass_ground","aerial_grass_rock","concrete_pavement_02","concrete_pavers_02",
	"asphalt_02_n","red_bricks_04_n","rectangular_paving_n","bark","stores","arcades"]
var city_material = ShaderMaterial.new()
var aerial:Array[Texture2D]=[]
var reflection:Texture2D
var tiles:Texture2DArray
var foliage=ShaderMaterial.new()
var cloth=ShaderMaterial.new()
var sky_mat = ShaderMaterial.new()
var sun = DirectionalLight3D.new()
var env = Environment.new()
var data: Dictionary
var tier := 1
var night := 0.0
var light_color := Color.WHITE
var clocks := []
# Static chunks are indexed once. Keep only the meshes near the player resident.
var city_file: FileAccess
var props_file: FileAccess
var props := {}
var chunks := []
var grid := {}
var active := {}
var pending := []
var placed_lights := {}
var streamed_from := Vector2.INF
var drawing := true
var streetlights := []
var roofs := []
var visible_tiles := {}
var street_nodes := {}
var last_cell := Vector2i(-200,-200)
var update_cell := true
var flight_band := 0

# Store the original photographic maps once. Rebuild mip levels in memory,
# avoiding a second (larger) compression format in the Windows download.
func _photo(path:String)->Image:
	var image:=Image.new()
	var status=image.load_jpg_from_buffer(FileAccess.get_file_as_bytes(path))
	if status!=OK:
		push_error("Missing or unreadable surface "+path)
		return Image.create_empty(1024,1024,false,Image.FORMAT_RGBA8)
	return image

func _array(paths:Array,ext:=".jpg")->Texture2DArray:
	var sheets:Array[Image]=[]
	for name0 in paths:
		var path="res://assets/materials/"+name0+ext
		var im:Image=_photo(path) if ext==".jpg" else load(path).get_image()
		if im.is_compressed():im.decompress()
		im.convert(Image.FORMAT_RGBA8)
		if not im.has_mipmaps():im.generate_mipmaps()
		sheets.append(im)
	var result=Texture2DArray.new()
	var status=result.create_from_images(sheets)
	assert(status==OK,"Invalid city material layers")
	return result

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
	env.adjustment_saturation = .924
	e.environment = env
	add_child(e)
	update_sun(17.25,0)
	drawing=DisplayServer.get_name()!="headless"
	if not drawing:return
	for page in 2:
		var photo=Image.new()
		var status=photo.load_webp_from_buffer(FileAccess.get_file_as_bytes("res://world/aerial%d.webp"%page))
		if status!=OK:
			push_error("Missing aerial page %d"%page)
			return
		photo.generate_mipmaps()
		aerial.append(ImageTexture.create_from_image(photo))
		city_material.set_shader_parameter("ortho%d"%page,aerial[page])
	tiles=_array(SURFACES)
	city_material.set_shader_parameter("surface_maps",tiles)
	reflection=load("res://assets/materials/urban_street_04.hdr")
	city_material.set_shader_parameter("environment_image",reflection)
	cloth.shader=preload("res://world/people.gdshader")
	cloth.set_shader_parameter("environment_image",reflection)
	_load_geometry("res://world/city.k13", false)
	props=_load_geometry("res://world/props.k13",true)
	foliage.shader=preload("res://world/foliage.gdshader")
	foliage.set_shader_parameter("bark_tex",ImageTexture.create_from_image(tiles.get_layer_data(SURFACES.find("bark"))))
	foliage.set_shader_parameter("crowns",_array(["crown0","crown1","crown2","crown3"],".png"))
	for k in data.foliage:props[int(k)].surface_set_material(0,foliage)
	_load_placements()
	for item in data.lights:
		var cell=Vector2i(floori(item[0]/75.),floori(item[1]/75.))
		if !placed_lights.has(cell):placed_lights[cell]=[]
		placed_lights[cell].append(item)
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
	var airborne = flight_band/5.
	sun.directional_shadow_max_distance = [60,108,165][tier]+airborne*230.
	update_cell=true

func _mesh(buf:PackedByteArray)->ArrayMesh:
	var cursor=0
	var arr=[]
	arr.resize(Mesh.ARRAY_MAX)
	for a in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_INDEX]:
		arr[a]=buf.decode_var(cursor,false)
		cursor+=buf.decode_var_size(cursor,false)
	assert(cursor==buf.size())
	if arr[Mesh.ARRAY_VERTEX].is_empty():return null
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
	mesh.surface_set_material(0,city_material)
	return mesh

func _index_chunk(point:Vector2,reach:float,key:int,offset:int,length:int,raw:int,shadow:bool):
	var cell=Vector2i((point/192.).floor())
	if !grid.has(cell):grid[cell]=[]
	grid[cell].append(chunks.size())
	chunks.append([point,reach,key,offset,length,raw,shadow])

func _signed(n:int)->int:
	return n-4294967296 if n>2147483647 else n

func _load_geometry(path: String, is_library: bool) -> Dictionary:
	var f=FileAccess.open(path,FileAccess.READ)
	assert(f!=null,path)
	var magic=f.get_buffer(4).get_string_from_ascii()
	assert(magic=="K13Z" or is_library and magic=="K13M")
	var compression=FileAccess.COMPRESSION_ZSTD if magic=="K13Z" else FileAccess.COMPRESSION_DEFLATE
	var tile=f.get_32()
	var count=f.get_32()
	var library={}
	if !is_library:city_file=f
	for i in count:
		var x=_signed(f.get_32())
		var z=_signed(f.get_32())
		var level=f.get_32()
		var raw_size=f.get_32()
		var length=f.get_32()
		if is_library:
			var surface=_mesh(f.get_buffer(length).decompress(raw_size,compression))
			if surface:
				if drawing and path.ends_with("people.k13"):surface.surface_set_material(0,cloth)
				library[x+100*level]=surface
		else:
			if raw_size>40:
				var pos=Vector2(x+.5,z+.5)*tile
				_index_chunk(pos,[538.,176.,91.,1950.][level],-1,f.get_position(),length,raw_size,level<2)
			f.seek(f.get_position()+length)
	return library

func _load_placements():
	var f=FileAccess.open("res://world/placements.k13",FileAccess.READ)
	props_file=f
	var magic=f.get_buffer(4).get_string_from_ascii()
	assert(magic=="K13P")
	var count=f.get_32()
	for i in count:
		var index=f.get_32()
		var x=_signed(f.get_32())
		var z=_signed(f.get_32())
		var dist=f.get_32()
		var _type=f.get_32()
		var length=f.get_32()
		var tile=124 if dist<200 else 180
		var point=Vector2(x+.5,z+.5)*tile
		_index_chunk(point,float(dist),index,f.get_position(),length*4,0,true)
		f.seek(f.get_position()+length*4)

func _instantiate(id:int):
	var entry=chunks[id]
	var item:GeometryInstance3D
	if entry[2]<0:
		city_file.seek(entry[3])
		var node=MeshInstance3D.new()
		node.mesh=_mesh(city_file.get_buffer(entry[4]).decompress(entry[5],FileAccess.COMPRESSION_ZSTD))
		item=node
	else:
		props_file.seek(entry[3])
		var mm=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=props[entry[2]]
		mm.instance_count=int(entry[4]/48.)
		mm.buffer=props_file.get_buffer(entry[4]).to_float32_array()
		var node=MultiMeshInstance3D.new()
		node.multimesh=mm
		item=node
	if not entry[6]:item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(item)
	active[id]=item

func _reach(d:float)->float:
	var extra=0.
	if d>=1900:return 2200.
	if d>400:extra=[395.,765.,1060.][tier]
	elif d>=250:extra=[132.,213.,319.][tier]
	elif d>=160:extra=84.
	return d*[.68,1.,1.26][tier]+flight_band*.2*extra

func _stream(where:Vector2,instant:bool):
	streamed_from=where
	pending.clear()
	var cell=Vector2i((where/192.).floor())
	var radius=ceili((_reach(538.)+206.)/192.)
	for j in range(cell.x-radius,cell.x+radius+1):
		for k in range(cell.y-radius,cell.y+radius+1):
			for id in grid.get(Vector2i(j,k),[]):
				var v=chunks[id]
				var d=where.distance_to(v[0])
				var reach=_reach(v[1])
				if d>reach+158.:continue
				if !active.has(id):
					if instant or d<reach+67.:_instantiate(id)
					else:pending.append(id)
				if active.has(id):
					active[id].visibility_range_end=reach
					active[id].visibility_range_end_margin=12.
	for id in active.keys():
		var v=chunks[id]
		if where.distance_to(v[0])>_reach(v[1])+241.:
			active[id].queue_free()
			active.erase(id)

func _process(_dt:float):
	if pending.is_empty():return
	var start=Time.get_ticks_usec()
	while pending and Time.get_ticks_usec()-start<1800:
		var id=pending.pop_back()
		_instantiate(id)
		active[id].visibility_range_end=_reach(chunks[id][1])
		active[id].visibility_range_end_margin=12.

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
	if not drawing:return
	var flight = smoothstep(13.,103.,p.y)
	env.fog_depth_end = [302.,453.,640.][tier] + [357.,726.,980.][tier]*flight
	var band = ceili(flight*5.)
	if band!=flight_band:
		flight_band=band
		_draw_distance()
	var here=Vector2(p.x,p.z)
	var distance=here.distance_to(streamed_from)
	if distance>42. or update_cell:_stream(here,distance>174.)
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
	if night<.22 or tier==0 or p.y>97.:return
	var available = []
	var key=Vector2i((here/75.).floor())
	for x in range(key.x-1,key.x+2):
		for z in range(key.y-1,key.y+2):
			for v in placed_lights.get(Vector2i(x,z),[]):
				var d = (v[0]-p.x)**2+(v[1]-p.z)**2
				if d<3600 and absf(p.y-v[2])<31.:available.append([d,v])
	available.sort_custom(func(a,b):return a[0]<b[0])
	for i in mini(9,available.size()):
		var spot = streetlights[i]
		var v = available[i][1]
		spot.position = Vector3(v[0],v[2]+5.21,v[1])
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
	sun.light_energy = lerpf(.437,.284,night)*(1.-wetness*.68)
	env.ambient_light_color = Color("d5e0ed").lerp(Color("829de7"),night)
	env.ambient_light_energy = lerpf(.558,.449,night)+wetness*.12
	env.fog_light_color = Color("a6c4df").lerp(Color("edd3bf"),evening*.78).lerp(Color("313768"),night)
	env.fog_light_energy = .964
	sky_mat.set_shader_parameter("sun_dir",dir)
	sky_mat.set_shader_parameter("sunset",evening)
	sky_mat.set_shader_parameter("night",night)
	sky_mat.set_shader_parameter("cloud_time",time)
	sky_mat.set_shader_parameter("rain",wetness)
	city_material.set_shader_parameter("clock",time)
	city_material.set_shader_parameter("night",night)
	if drawing:cloth.set_shader_parameter("night",night)
	city_material.set_shader_parameter("wetness",wetness)
	for c in clocks.duplicate():
		if is_instance_valid(c):c.text = "%02d:%02d" % [floori(hour),floori(fmod(hour,1.)*60)]
		else:clocks.erase(c)
