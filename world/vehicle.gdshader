shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform sampler2D environment_image : filter_linear_mipmap,repeat_enable;
uniform vec3 paint: source_color = vec3(.96,.24,.062);
uniform float night=0.0;
uniform float lamps=0.0;
uniform float brake=0.0;
uniform float beacon=0.0;
uniform float wear=0.0;
uniform float water_film=0.0;
uniform vec2 indicators=vec2(0.);
uniform float reverse_light=0.;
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
		float gloss=.117+.225*fresnel+.074*highlight+.101*max(wn.y,0.);
		float shell=pow(max(0.,1.-abs(reflection.y-.092)),14.);
		float pearl=pow(1.-clamp(abs(dot(wn,incident)),0.,1.),1.81);
		c=paint*(.763+.165*smoothstep(-.4,.48,wn.y)+.07*smoothstep(.3,1.,offset.y));
		c*=.836+.33*light.g;
		c*=1.0-wear*max(.08,1.-offset.y)*.5;
		c=mix(c,light,.122*fresnel);
		c*=1.-facing*.157;
		float shadow=smoothstep(.096,.739,offset.y);
		c*=.77+.23*shadow;
		c*=mix(vec3(1.),vec3(.88,.97,1.08),.5*pearl);
		gloss+=.097*water_film+.05*shell;
		emission+=light*light*gloss*(1.-wear*.5)+paint*(night*.114+.039);
		emission+=vec3(.092,.124,.198)*shell*(1.-night*.74)*(.3+.7*shadow);
		shine=.208+wear*.237-water_film*.085;
		metallic=.177;
		spec=.46;
	}else if(k==33) {
		vec3 light=sky_glass(reflection,.63);
		float reflectivity=clamp(.538+fresnel*.213+max(wn.y,0.)*.132,.22,.85);
		c=vec3(.096,.14,.164);
		c+=vec3(.014,.034,.045)*highlight;
		float tint=smoothstep(.08,.38,wn.y);
		float edge=smoothstep(0.,.068,min(min(UV.x,1.-UV.x),min(UV.y,1.-UV.y)));
		emission=mix(light*light,light,.382)*reflectivity*vec3(.77,.94,1.08)*(.7+.3*edge);
		emission+=vec3(.021,.043,.076)*night+vec3(.02,.037,.046)*tint;
		if(water_film>.05) {
			float gleam=pow(max(0.,sin(UV.x*297.+sin(UV.y*26.)*.24)),21.);
			emission+=light*gleam*water_film*.041;
		}
		shine=.147;
		metallic=.55;
	}else if(k==34) {
		vec3 light=sky_glass(reflection,1.42);
		c=mix(vec3(.114,.122,.136),vec3(.714,.741,.768),smoothstep(-.26,.396,reflection.y));
		emission+=light*light*.543;
		shine=.18;
		metallic=.741;
	}else if(k==35) {
		emission=c*(lamps*1.14+.086);
		c*=.562+lamps*.438;
		shine=.159;
	}else if(k==36) {
		c*=.76;
		float diode=.88+.12*smoothstep(.35,.52,fract(UV.x*27.));
		emission=vec3(1.,.028,.01)*(.124+1.07*brake+lamps*.426)*diode;
		c*=mix(.67,1.,brake);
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
	}else if(k==41){
		float on=offset.x<0.?indicators.x:indicators.y;
		c=mix(vec3(.44,.195,.037),vec3(.98,.48,.034),on);
		emission=vec3(1.,.445,.012)*on*1.57;
		shine=.136;
	}else if(k==42){
		c=vec3(.51,.523,.547);
		emission=vec3(.9,.973,1.)*reverse_light*1.32;
		shine=.185;
	}else if(k==43){
		c*=.31;
		emission=vec3(.49,.733,.93)*(.127+lamps*.691)+sky_glass(reflection,.22)*.301;
		metallic=.47;
		shine=.1;
	}else if(k==44){
		c*=.74;
		spec=.214;
		shine=.85;
	}else if(k==45){
		float groove=.45+.55*fract(length(offset.yz)*89.);
		c=mix(c*groove,c,.5);
		metallic=.58;
		shine=.43;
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
