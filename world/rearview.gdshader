shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
uniform sampler2D rear : source_color, filter_linear, repeat_disable;

void fragment() {
    vec2 p=abs(UV-.5);
    float d=length(max(p*vec2(4.,1.)-vec2(1.885,.385),vec2(0.)));
    if (d>.115) discard;
    vec3 scene=texture(rear,vec2(1.-UV.x,UV.y)).rgb;
    ALBEDO=mix(scene*vec3(.79,.88,.95),vec3(.054,.071,.089),.078+smoothstep(.049,.096,d));
}
