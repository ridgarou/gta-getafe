shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
uniform float night : hint_range(0,1) = 0.0;
uniform float clock = 0.0;
uniform float wetness = 0.0;
varying vec3 world_pos;
varying vec3 world_n;
varying flat float kind;

float hash(vec2 p){
	vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
	p3+=dot(p3,p3.yzx+33.33);
	return fract((p3.x+p3.y)*p3.z);
}
float noise2(vec2 p) {
	vec2 i=floor(p);
	vec2 f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float grid(vec2 p, float size){
	vec2 s=abs(fract(p)-vec2(.5));
	vec2 edge=smoothstep(vec2(.5-size)-fwidth(p)*.32,vec2(.5-size)+max(vec2(.0001),fwidth(p)*.32),s);
	return max(edge.x,edge.y);
}

void vertex(){
	world_pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	world_n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	kind=floor(COLOR.a*255.+.5);
}

void fragment(){
	int k=int(kind);
	vec3 c=COLOR.rgb;
	vec3 emission=vec3(0.);
	vec3 p=world_pos;
	vec2 g=p.xz;
	vec2 wall=vec2(dot(p.xz,vec2(world_n.z,-world_n.x)),p.y);
	float far_detail=1.-smoothstep(27.,72.,-VERTEX.z);
	float base=clamp(p.y*.36+.71,.62,1.);
	if(k==1 || k==21 || k==22){
		float n=noise2(g*.8);
		c*=.935+.115*n+.027*noise2(g*5.);
		if (far_detail>.001) {
			c+=far_detail*(hash(floor(g*35.))-.5)*.043;
		}
		c=mix(c,vec3(.217,.304,.38),wetness*.68);
		// Inset road lamps 23 metres from the corner, then every 32 metres.
		// Match the street mesh UVs so the pools remain stable when driving.
		if(k>20 && night>.001){
			float width=k==22 ? 19.2 : 14.;
			float forward=mod(UV.x-7.,32.)-16.;
			float lateral=min(UV.y,width-UV.y)-1.9;
			float glow=exp(-.027*forward*forward-.041*lateral*lateral);
			emission+=night*vec3(.318,.171,.071)*glow;
			emission+=wetness*night*vec3(.44,.293,.154)*glow*glow*n;
		}
	}else if(k==2){
		vec2 f=g*1.35;
		c*=(.952+.051*hash(floor(f)))*mix(1.,1.-.19*grid(f,.022),far_detail);
		c*=1.0-wetness*.14;
	}else if(k==3 || k==4 || k==16 || k==18){
		bool facade=k==4 || k==16;
		bool modern=k==16;
		c*=base;
		if(far_detail>.001 && !modern){
			vec2 b=wall*(k==18?vec2(1.,2.15):vec2(2.94,6.37));
			b.x+=mod(floor(b.y),2.)*.5;
			c*=1.+far_detail*(.06*(hash(floor(b))-.56)+.092*grid(b,.073));
		}
		if(facade && abs(world_n.y)<.2){
			vec2 f=fract(UV);
			vec2 id=floor(UV);
			float seed=hash(id+floor(vec2(p.x*abs(world_n.x),p.z*abs(world_n.z))));
			vec2 q=vec2(abs(f.x-.5),abs(f.y-.53));
			vec2 size=modern?vec2(.365,.322):vec2(.276,.284);
			if(f.y>.94) c*=.93;
			if(q.x<size.x+.046 && f.y>.127 && f.y<.53+size.y){
				c*=.8;
			}
			if(q.x<size.x+.034 && q.y<size.y+.037){
				c=mix(c,vec3(.99,.93,.8),.9);
				if(q.x<size.x && q.y<size.y){
					float reflection=.48+.39*sin((wall.x+wall.y*.32)*.17);
					c=mix(vec3(.145,.215,.275),vec3(.31,.52,.62),.65*reflection+.35*f.y);
					c*=.83+.28*seed;
					if(seed<.32){
						c=mix(c,vec3(.93,.68,.36),night);
						emission+=night*vec3(.98,.56,.27)*(.5+seed);
					}
					if(q.x<.012 || f.y>.643 && f.y<.659){
						c=vec3(.78,.765,.71);emission*=.1;
					}
					float shutter=seed>.6?(seed-.6)*1.32:0.;
					if(f.y>.53+size.y-shutter){
						c=vec3(.87,.833,.76)*(.85+.093*step(.44,fract(f.y*29.)));
						emission=vec3(0.);
					}
				}
			}
			if(q.x<size.x+.062 && abs(f.y-(.53-size.y-.045))<.021)c=vec3(.95,.856,.71);
		}
	}else if(k==5){
		c*=.95+.075*sin(UV.x*24.)-.12*grid(UV*vec2(4,2.4),.065);
	}else if(k==6 || k==12){
		c*=.87+.2*noise2(g*.15)+.061*noise2(g*2.7);
		if(k==12)c*=.91+.1*smoothstep(-.8,.7,sin(g.x*2.3+g.y*.7));
	}else if(k==7 || k==14 || k==15){
		emission=c*(k==7?night*.89:.44+night*.54);
	}else if(k==8){
		c=mix(c,vec3(.43,.64,.74),(.27+.17*sin(wall.x*1.1))*clamp(1.-night,0.,1.));
		c*=.93+.14*fract(wall.x*.25);
		emission=c*night*.36;
	}else if(k==9){
		float wave=noise2(g*vec2(.65,3.)+vec2(clock*.64,clock*.31));
		c=mix(c,vec3(.35,.8,.786),wave*wave);
		c=mix(c,vec3(1.,.945,.84),smoothstep(.76,.87,wave)*.62);
	}else if(k==10 || k==11) {
		c*=.938+.082*noise2(g*3.2);
	}else if(k==13){
		c*=.89+.166*noise2(wall*vec2(10,1.52));
	}else if(k==17){
		c*=.86+.093*step(.3,fract(wall.x*1.5));
	}
	// Compress the brightest roofs and walls at noon.
	c-=max(c-.594,vec3(0.))*.195*(1.-night);
	ALBEDO=OUTPUT_IS_SRGB?c:pow(c,vec3(2.2));
	EMISSION=emission;
	ROUGHNESS=.94;
}
