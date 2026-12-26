shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform sampler2D environment_image:filter_linear_mipmap,repeat_enable;
uniform float night=0.0;
varying flat float kind;
varying vec3 local;
varying vec3 wn;

void vertex(){
	kind=floor(COLOR.a*255.+.5);
	local=VERTEX;
	wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment(){
	int k=int(kind);
	vec3 c=COLOR.rgb;
	vec3 normal=normalize(wn);
	vec3 direction=normalize((INV_VIEW_MATRIX*vec4(-VIEW,0.)).xyz);
	float edge=pow(1.-clamp(abs(dot(direction,normal)),0.,1.),3.);
	vec3 glow=vec3(0.);
	float shine=.765;
	float spec=.241;
	float metal=0.;
	float near_detail=1.-smoothstep(2.1,7.6,-VERTEX.z);
	// Resolve hair and twill only when the projected weave is wider than a pixel.
	vec2 footprint=fwidth(local.xy);
	float hair_aa=1.-smoothstep(.0019,.006,fwidth(UV.x));
	float fibre_aa=1.-smoothstep(.0008,.0029,max(footprint.x,footprint.y));
	if(k==51){
		c*=.89+.08*max(0.,normal.y);
		c+=vec3(.039,.015,.013)*edge;
		glow=c*vec3(.12,.066,.049)*(1.-night*.61);
		shine=.591;
		spec=.247;
	}else if(k==52){
		float strand=.5+.5*cos(UV.x*669.+sin(UV.y*26.)*3.);
		c*=.926+.27*(strand-.5)*near_detail*hair_aa;
		c+=edge*vec3(.057,.041,.039);
		shine=.499;
		spec=.25;
	}else if(k==53 || k==54 || k==59){
		vec2 p=local.xy*vec2(232.,290.);
		float twill=sin((p.x+p.y*.63)*TAU)*cos(p.y*TAU)*.074;
		float grain=sin(UV.y*26.+local.x*47.);
		c*=.91+.023*grain+near_detail*twill*fibre_aa;
		c+=edge*(k==54?.039:.061);
		if(k==54){
			float wash=smoothstep(.082,.122,abs(local.z)+.01*grain);
			c=c*1.094+vec3(.039,.042,.054)*wash;
		}
		shine=k==59?.929:.822;
		spec=.266;
	}else if(k==55){
		shine=.34;
		glow=c*.099;
	}else if(k==56 || k==57){
		vec3 r=reflect(direction,normal);
		vec2 st=vec2(atan(r.x,r.z)/TAU+.5,acos(clamp(r.y,-1.,1.))/PI);
		vec3 light=textureLod(environment_image,st,.46).rgb;
		light=sqrt(light/(light+.49));
		glow=light*light*(1.-night*.65)*(k==56?.56:.41);
		if(k==56)c=vec3(.049,.081,.099);
		metal=k==56?.36:.71;
		shine=.218;
		spec=.52;
	}else if(k==58){
		shine=.526;
		spec=.361;
	}
	ALBEDO=OUTPUT_IS_SRGB?c:pow(c,vec3(2.2));
	NORMAL=normalize(mat3(VIEW_MATRIX)*normal);
	EMISSION=glow;
	METALLIC=metal;
	ROUGHNESS=shine;
	SPECULAR=spec;
}
