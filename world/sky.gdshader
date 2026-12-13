shader_type sky;
uniform vec3 sun_dir = vec3(.3,.4,.4);
uniform float night:hint_range(0,1)=0.;
uniform float sunset:hint_range(0,1)=.76;
uniform float cloud_time=0.;
uniform float rain=0.;
float h(vec2 p){
	vec3 v=fract(p.xyx*vec3(.1031,.103,.0973));
	v+=dot(v,v.yzx+33.33);
	return fract((v.x+v.y)*v.z);
}
float nois(vec2 p){
	vec2 i=floor(p),f=fract(p);
	f=f*f*(3.-2.*f);
	return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);
}
void sky(){
	vec3 dir=EYEDIR;
	vec3 hi=mix(vec3(.15,.55,.88),vec3(.185,.395,.71),sunset);
	vec3 lo=mix(vec3(.9,.95,1.),vec3(1.,.77,.52),sunset);
	vec3 mid=mix(vec3(.42,.76,.98),vec3(.64,.64,.84),sunset);
	hi=mix(hi,vec3(.017,.036,.116),night);
	lo=mix(lo,vec3(.29,.25,.42),night);
	mid=mix(mid,vec3(.052,.109,.256),night);
	float y=clamp(dir.y,0.,1.);
	vec3 col=mix(mix(lo,mid,smoothstep(.0,.32,y)),hi,smoothstep(.15,.83,y));
	float s=max(0.,dot(dir,normalize(sun_dir)));
	col+=vec3(1.,.63,.32)*(pow(s,6.)*.3+pow(s,64.)*.31)*(1.-night);
	col+=vec3(1.,.92,.7)*(smoothstep(.99895,.9994,s)+.55*pow(s,580.))*(1.-night);
	col+=vec3(.55,.79,.96)*(smoothstep(.9994,.99967,s)+.25*pow(s,480.))*night;
	vec2 st=dir.xz/(y+.35)*328.;
	col+=night*smoothstep(.998,.9995,h(floor(st)))*smoothstep(.55,.07,distance(fract(st),vec2(.5)))*smoothstep(.01,.5,y);
	vec2 uv=dir.xz/(y+.061)*vec2(1.81,3.54)+vec2(cloud_time*.004,.42);
	float cloud=nois(uv)*.56+nois(uv*2.13)*.23+nois(uv*4.29)*.125+nois(uv*8.15)*.086;
	float alpha=smoothstep(.51-rain*.22,.77-rain*.14,cloud)*smoothstep(.011,.12,y);
	vec3 cc=mix(vec3(1.,.999,.974),vec3(1.,.843,.754),sunset);
	cc=mix(cc,vec3(.145,.198,.32),night);
	col=mix(col,cc,alpha*(.89-.6*pow(s,127.)));
	col=mix(col,mix(vec3(.425,.51,.6),vec3(.077,.095,.15),night),rain*.67);
	col=mix(col,mix(mix(vec3(.697,.799,.91),vec3(.895,.774,.68),sunset),vec3(.17,.18,.38),night),1.-smoothstep(-.01,.087,dir.y));
	COLOR=col;
}
