shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform sampler2D environment_image : filter_linear_mipmap,repeat_enable;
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
vec3 sky_glass(vec3 direction,float roughness){
	vec2 st=vec2(atan(direction.x,direction.z)/TAU+.5,acos(clamp(direction.y,-1.,1.))/PI);
	vec3 radiance=textureLod(environment_image,st,roughness).rgb;
	vec3 sky=sqrt(radiance/(radiance+.31));
	float blue=smoothstep(.15,.83,direction.y);
	return mix(sky*mix(vec3(1.),vec3(.69,.85,.98),blue),vec3(.046,.087,.163),night*.91);
}

void fragment(){
	int k=int(kind);
	vec3 c=COLOR.rgb;
	vec3 wn=normalize(norm_world);
	vec3 incident=normalize((INV_VIEW_MATRIX*vec4(-VIEW,0.)).xyz);
	vec3 reflection=reflect(incident,wn);
	float fresnel=pow(1.0-clamp(abs(dot(wn,incident)),0.,1.),3.);
	float highlight=smoothstep(.03,.24,reflection.y);
	vec3 emission=vec3(0.);
	float shine=.59;
	float metallic=.06;
	float spec=.42;
	if(k==32) {
		vec3 light=sky_glass(reflection,.92+wear*1.41);
		float facing=1.-abs(dot(incident,wn));
		float gloss=.116+.19*fresnel+.067*highlight+.094*max(wn.y,0.);
		c=paint*(.763+.165*smoothstep(-.4,.48,wn.y)+.07*smoothstep(.3,1.,offset.y));
		c*=.836+.33*light.g;
		c*=1.0-wear*max(.08,1.-offset.y)*.5;
		c=mix(c,light,.122*fresnel);
		c*=1.-facing*.157;
		emission+=light*light*gloss*(1.-wear*.5)+paint*(night*.099+.047);
		shine=.231+wear*.265;
		metallic=.177;
		spec=.46;
	}else if(k==33) {
		vec3 light=sky_glass(reflection,.63);
		float reflectivity=clamp(.538+fresnel*.213+max(wn.y,0.)*.132,.22,.85);
		c=vec3(.096,.14,.164);
		c+=vec3(.014,.034,.045)*highlight;
		emission=mix(light*light,light,.37)*reflectivity*vec3(.77,.94,1.08)+vec3(.021,.043,.076)*night;
		shine=.147;
		metallic=.55;
	}else if(k==34) {
		vec3 light=sky_glass(reflection,1.42);
		c=mix(vec3(.114,.122,.136),vec3(.714,.741,.768),smoothstep(-.26,.396,reflection.y));
		emission+=light*light*.543;
		shine=.18;
		metallic=.741;
	}else if(k==35) {
		emission=c*(lamps*.89+.267);
		shine=.21;
	}else if(k==36) {
		c*=.76;
		emission=vec3(1.,.026,.018)*(.297+.72*brake+lamps*.297);
		shine=.146;
	}else if(k==37) {
		float pulse=step(.49,fract(TIME*4.+step(0.,offset.x)*.5));
		c=vec3(.01,.179,.69);
		emission=vec3(.08,.51,1.0)*pulse*beacon*1.35;
	}else if(k==38){
		emission=c*.27;
	}else if(k==39) {
		emission=.095*c;
	}else if(k==40) {
		float az=atan(offset.y,offset.z)/TAU;
		float depth=length(offset.yz);
		float tread=smoothstep(.784,.82,fract(az*60.+abs(offset.x)*2.1));
		float channels=step(.773,fract(offset.x*4.+.346));
		if(depth>.963)c*=1.24-.526*max(tread,channels);
		else c*=.98+.24*fract(depth*54.);
		shine=.86;
		spec=.147;
		metallic=0.;
	}else if(k==0){
		c*=.89+.144*smoothstep(.041,.6,wn.y);
	}
	NORMAL=normalize(mat3(VIEW_MATRIX)*wn);
	ALBEDO=OUTPUT_IS_SRGB?c:pow(c,vec3(2.2));
	EMISSION=emission;
	METALLIC=metallic;
	ROUGHNESS=shine;
	SPECULAR=spec;
}
