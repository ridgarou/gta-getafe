shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform vec3 paint: source_color = vec3(.96,.24,.062);
uniform float night=0.0;
uniform float lamps=0.0;
uniform float brake=0.0;
uniform float beacon=0.0;
uniform float wear=0.0;
varying flat float kind;
varying vec3 offset;
varying vec3 norm_world;

void vertex(){
	kind=floor(COLOR.a*255.+.5);
	offset=VERTEX;
	norm_world=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment(){
	int k=int(kind);
	vec3 c=COLOR.rgb;
	vec3 reflection=reflect(normalize((INV_VIEW_MATRIX*vec4(-VIEW,0.)).xyz),norm_world);
	float fresnel=pow(1.0-abs(dot(NORMAL,VIEW)),3.);
	float highlight=smoothstep(.03,.24,reflection.y);
	vec3 light=mix(vec3(.154,.169,.227),vec3(.764,.848,.905),highlight);
	light=mix(light,vec3(.68,.75,.93),smoothstep(.64,.99,reflection.y));
	vec3 emission=vec3(0.);
	float shine=.59;
	float metallic=.06;
	if(k==32) {
		c=paint;
		c*=.818+.18*smoothstep(-.4,.48,norm_world.y)+.08*smoothstep(.3,1.,offset.y);
		c=mix(c,light,(.075+fresnel*.25)*(1.-night*.59));
		c*=1.0-wear*max(.08,1.-offset.y)*.5;
		shine=.28;
		metallic=.13;
		emission+=paint*night*.084;
	}else if(k==33) {
		c=mix(vec3(.039,.071,.11),vec3(.157,.268,.34),highlight);
		c+=vec3(.118,.133,.119)*fresnel;
		float horizon=sin(reflection.x*16.)*.048+sin(reflection.z*57.)*.011;
		c+=vec3(.13,.141,.15)*(1.-smoothstep(.007,.062,abs(horizon-reflection.y)));
		shine=.169;
		metallic=.39;
		emission+=c*.21;
	}else if(k==34) {
		c=mix(vec3(.17,.198,.237),vec3(.843,.867,.896),smoothstep(-.24,.386,reflection.y));
		shine=.21;
		metallic=.66;
	}else if(k==35) {
		emission=c*(lamps*.76+.12);
	}else if(k==36) {
		c*=.9;
		emission=vec3(1.,.064,.027)*(.312+.62*brake+lamps*.093);
	}else if(k==37) {
		float pulse=step(.49,fract(TIME*4.+step(0.,offset.x)*.5));
		c=vec3(.01,.179,.69);
		emission=vec3(.08,.51,1.0)*pulse*beacon*1.35;
	}else if(k==39) {
		emission=.131*c;
	}
	ALBEDO=OUTPUT_IS_SRGB?c:pow(c,vec3(2.2));
	EMISSION=emission;
	METALLIC=metallic;
	ROUGHNESS=shine;
}
