shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, shadows_disabled, fog_disabled;

uniform float rain=1.;
uniform float dark=0.;
uniform float scale_x=1.;
uniform float upper=.745;
uniform float phase=0.;
uniform float sweep=0.;
varying vec2 point;

void vertex() {
    // Metres on the windscreen, measured from the line of the two wiper motors.
    point=VERTEX.xy+vec2(0.,.42);
}

float seed(vec2 p) {
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}

float cleared(float pivot) {
    vec2 d=vec2(pivot-point.x,point.y);
    float radius=length(d);
    float a=atan(d.y,d.x);
    float active=smoothstep(.03,.055,radius)*(1.-smoothstep(.655,.689,radius))*(1.-smoothstep(1.34,1.42,a));
    // Droplets accumulate again behind the blade in the direction of the stroke.
    float travel=(phase<PI)?sweep-a:a-sweep;
    float recent=1.-smoothstep(.0,1.8,abs(travel));
    return active*mix(.63,.98,recent*step(-.05,travel));
}

vec2 drops(vec2 pos,float size) {
    vec2 cells=pos*size;
    vec2 cell=floor(cells);
    float h=seed(cell);
    vec2 p=fract(cells)-.22-.56*vec2(seed(cell+4.71),seed(cell-cell.yx*.37));
    p.y*=.67+sin(h*72.)*.19;
    float dist=length(p);
    float r=.052+.131*h*h;
    float rim=1.-smoothstep(.001,.036,abs(dist-r));
    float inner=1.-smoothstep(.002+r,.032+r,dist);
    float bright=smoothstep(-.037,.041,p.y+p.x*.63);
    float mask=smoothstep(.27,.64,h);
    return vec2((rim*.5+inner*.16)*mask,(.27+.68*bright)*mask);
}

void fragment() {
    float border=scale_x*(.879-.19*point.y);
    float window=1.-smoothstep(border-.046,border,abs(point.x));
    window*=1.-smoothstep(upper-.074,upper,point.y);
    window*=smoothstep(.048,.119,point.y);
    float wet=rain*window*(1.-max(cleared(-.108),cleared(.552)));
    if (wet<.02) discard;
    vec2 fixed_drop=drops(point,91.);
    vec2 sliding=drops(point+vec2(0.,TIME*.054),42.);
    ALBEDO=mix(vec3(.13,.21,.25),vec3(.83,.94,1.),max(fixed_drop.y,sliding.y))*(1.-dark*.38);
    ALPHA=clamp(wet*(fixed_drop.x*.74+sliding.x*.71),0.,.61);
}
