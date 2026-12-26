extends RefCounted
const Vehicle = preload("res://game/vehicle.gd")
const VEHICLE_SHADER = preload("res://world/vehicle.gdshader")
const SHADOW = preload("res://world/shadow.gdshader")
const PALETTE = ["ee4716","ffd34a","1461a6","17c2b5","c3313a","7348ac","232c38","f1eee5","53a64d","5298d9","727e8b","ff71a3"]
const NAMES = ["Mandarina","Sol","Azul sur","Menta","Cereza","Uva","Grafito","Marfil","Lima","Celeste","Acero","Chicle"]
const DEFAULTS = {"taxi":7,"ambulance":7,"bus":2,"police":7,"fire":4,"forklift":1}
var types: Dictionary
var meshes: Dictionary
var shade: PlaneMesh
var wetness:=0.
var fixed: ShaderMaterial
var rng := RandomNumberGenerator.new()

func setup(city):
	types=JSON.parse_string(FileAccess.get_file_as_string("res://world/fleet.json"))
	meshes=city._load_geometry("res://world/fleet.k13",true)
	shade=PlaneMesh.new()
	shade.size=Vector2(1,1)
	var mat=ShaderMaterial.new()
	mat.shader=SHADOW
	shade.material=mat
	fixed=ShaderMaterial.new()
	fixed.shader=VEHICLE_SHADER
	if city.reflection:fixed.set_shader_parameter("environment_image",city.reflection)
	rng.seed=130913

func add_shadow(parent: Node3D,w: float,d:float):
	var blob := MeshInstance3D.new()
	blob.mesh = shade
	blob.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	blob.scale=Vector3(w,1,d)
	blob.position.y=.110
	parent.add_child(blob)
	return blob

func spawn(parent: Node,code:String,pos:Vector3,yaw:float,color_id:=-1):
	var v=Vehicle.new()
	parent.add_child(v)
	v.setup(self,code,pos,yaw,DEFAULTS.get(code,rng.randi_range(0,PALETTE.size()-1)) if color_id<0 else color_id)
	return v
