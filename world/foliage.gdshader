shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
uniform sampler2DArray crowns : filter_linear_mipmap,repeat_disable;
uniform sampler2D bark_tex : filter_linear_mipmap,repeat_enable;
varying flat float kind;
varying vec3 world_n;
varying float height;
varying vec3 world;

void vertex(){
	kind=floor(COLOR.a*255.+.5);
	world_n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	height=VERTEX.y;
	if(kind>26.){
		float flutter=.031*(1.-UV.y)*min(1.,height*.32);
		VERTEX.xz+=flutter*vec2(sin(world.z*.81+TIME*1.65),cos(world.x*.61+TIME*.89));
	}
}
void fragment(){
	vec3 c=COLOR.rgb;
	vec3 n=world_n;
	if(kind>26.){
		vec4 spray=texture(crowns,vec3(UV,kind-27.));
		float threshold=mix(.47,.276,smoothstep(18.,119.,-VERTEX.z));
		if(spray.a<threshold)discard;
		float ambient=.76+.21*smoothstep(2.1,7.13,height)+.12*sin(world.z*.75);
		c*=spray.rgb*ambient*1.23;
		n=normalize(mix(world_n,vec3(0.,1.,0.),.36));
	}else{
		vec3 bark=texture(bark_tex,UV).rgb;
		c*=.32+1.57*bark.g;
		c*=.72+.28*smoothstep(.03,1.53,height);
	}
	NORMAL=normalize(mat3(VIEW_MATRIX)*n);
	ALBEDO=OUTPUT_IS_SRGB?c:pow(c,vec3(2.2));
	ROUGHNESS=.93;
}
