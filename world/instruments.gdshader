shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform float night = 0.;
uniform vec3 jacket : source_color = vec3(.98,.5,.1);
varying flat float kind;
varying vec3 local;

void vertex() {
    kind=floor(COLOR.a*255.+.5);
    local=VERTEX;
}

void fragment() {
    vec3 base=COLOR.rgb;
    int k=int(kind);
    vec3 glow=vec3(0.);
    float shine=.625;
    float spec=.27;
    float metal=.0;
    vec3 n=normalize(NORMAL);
    float fill=clamp(dot(n,normalize(vec3(-.43,.816,-.38))),0.,1.);
    float edge=pow(1.-clamp(abs(dot(normalize(NORMAL),normalize(VIEW))),0.,1.),2.);
    if (k==70) {
        float grain=fract(52.982*fract(dot(floor(local.xy*432.+local.z*219.),vec2(.06711,.005837))));
        base*=.98+.076*grain;
        base+=edge*.045;
        spec=.285;
        shine=.66;
    } else if (k==71) {
        base*=.72+.21*abs(NORMAL.y)+.11*abs(NORMAL.z);
        base+=edge*.061;
        spec=.55;
        shine=.38;
        metal=.34;
    } else if (k==72) {
        glow=base*.39;
        base*=.365;
        shine=.55;
        spec=.12;
    } else if (k==73) {
        glow=base*(.79+.11*night);
        base*=.42;
        shine=.8;
        spec=.1;
    } else if (k==76) {
        base*=.91;
        base*=.88+.113*fill+.071*n.y;
        glow=base*vec3(.148,.079,.065);
    } else if (k==77) {
        base=jacket*(.92+.045*sin(local.x*192.+local.y*94.));
        shine=.86;
    }
    ALBEDO=OUTPUT_IS_SRGB?base:pow(base,vec3(2.2));
    float ambient=mix(.17,.066,night)+(.35+.097*n.y)*fill*(1.-night*.7);
    EMISSION=glow+base*ambient;
    ROUGHNESS=shine;
    METALLIC=metal;
    SPECULAR=spec;
}
