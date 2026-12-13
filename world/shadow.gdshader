shader_type spatial;
render_mode cull_disabled, unshaded, blend_mix, depth_draw_never, shadows_disabled;
void fragment(){
	vec2 q=abs(UV*2.-1.);
	float falloff=1.-smoothstep(.55,1.0,length(q*q));
	ALBEDO=vec3(.034,.024,.037);
	ALPHA=.49*falloff;
}
