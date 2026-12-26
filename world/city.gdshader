shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2DArray surface_maps : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D environment_image : filter_linear_mipmap, repeat_enable;
uniform sampler2D ortho0 : filter_linear_mipmap, repeat_disable;
uniform sampler2D ortho1 : filter_linear_mipmap, repeat_disable;
vec3 survey(vec2 p){
	vec2 uv=(p-vec2(-2830.,-3510.))/vec2(8335.,8070.);
	return uv.x<1.? texture(ortho0,uv).rgb : texture(ortho1,uv-vec2(1.,0.)).rgb;
}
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

vec3 material(vec2 p,float index){
	return texture(surface_maps,vec3(p,index)).rgb;
}

vec3 sky_glass(vec3 direction,float roughness){
	vec2 uv=vec2(atan(direction.x,direction.z)/TAU+.5,acos(clamp(direction.y,-1.,1.))/PI);
	vec3 radiance=textureLod(environment_image,uv,roughness).rgb;
	radiance=sqrt(radiance/(radiance+.72));
	return mix(radiance,vec3(.033,.07,.155),night*.92);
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
	vec3 wn=normalize(world_n);
	vec3 n=wn;
	vec2 g=p.xz;
	vec2 tangent=vec2(wn.z,-wn.x);
	vec2 wall=vec2(dot(g,tangent),-p.y);
	float far_detail=1.-smoothstep(28.,80.,-VERTEX.z);
	float base=clamp(p.y*.133+.645,.57,1.);
	float polish=.85;
	vec3 incident=normalize((INV_VIEW_MATRIX*vec4(-VIEW,0.)).xyz);
	if(k==1 || k==21 || k==22){
		vec2 st=g/3.15;
		float grain=material(st,0.).g;
		float variation=noise2(g*.054);
		c*=.32+grain*1.67+.157*variation;
		vec2 b=material(st,12.).rg*2.-1.;
		n=normalize(wn+vec3(b.x,0.,b.y)*.37);
		polish=.86-wetness*.63;
		if (wetness>.01){
			float puddle=smoothstep(.22,.77,variation)*wetness;
			c*=1.-wetness*.31;
			emission+=puddle*sky_glass(reflect(incident,n),2.65)*.32;
		}
		if(k>20 && night>.001){
			float forward=mod(UV.x-7.,32.)-16.;
			float lateral=min(UV.y,abs((k==22?11.:7.4)-UV.y))-1.9;
			float glow=exp(-.027*forward*forward-.041*lateral*lateral);
			emission+=night*vec3(.298,.171,.071)*glow;
			emission+=wetness*night*vec3(.44,.293,.154)*glow*glow*grain;
		}
	}else if(k==2 || k==29){
		vec2 st=mat2(vec2(.975,-.222),vec2(.222,.975))*g / (k==29?3.14:2.08);
		float sample_g=k==2 ? material(st,7.).g/.227 : material(st,1.).g/.424;
		c*=mix(.26+sample_g*.72,.8+sample_g*.16,smoothstep(28.,130.,-VERTEX.z));
		if(k==29){
			vec2 b=material(st,14.).rg*2.-1.;
			n=normalize(wn+vec3(b.x,0.,b.y)*.88);
			c*=.788-.101*grid(st*vec2(1.0,1.0),.011);
		}
		polish=.72-wetness*.45;
		c*=1.0-wetness*.18;
		if(wetness>.02)emission+=sky_glass(reflect(incident,n),3.)*wetness*.2;
	}else if(k==3 || k==4 || k==16 || k==18 || k==23 || k==24 || k==26){
		bool facade=k==4 || k==16 || k==23;
		bool modern=k==16;
		bool old=k==23;
		vec2 surf=abs(wn.y)>.75?g:wall;
		c*=base;
		if (k==3 || k==4){
			vec3 rgb=material(surf/2.5,2.);
			vec3 brick2=material(surf/1.26,3.);
			float val=mix(rgb.r/.376,brick2.g/.325,.17);
			c*=.296+.72*val;
			c+=.067*(rgb.g-(rgb.r*.64));
			vec2 b=material(surf/2.5,13.).rg*2.-1.;
			n=normalize(wn+.54*vec3(tangent.x*b.x,-b.y,tangent.y*b.x));
		}else if(k==18 || k==26){
			vec2 st=surf/3.6;
			c*=.45+material(st,6.).g*1.73;
			c*=1.-.094*grid(st*vec2(3.,4.),.005);
			polish=.57;
		}else{
			c*=.592+.621*material(surf/2.91,4.).g;
			if(modern)c*=1.-.082*grid(surf/2.5,.009);
		}
		if(facade && abs(wn.y)<.2){
			vec2 f=fract(UV);
			vec2 id=floor(UV);
			// The same window must keep the same blind across slanted walls.
			float seed=hash(id+floor(dot(wn.xz,g)*.347+.51));
			vec2 q=vec2(abs(f.x-.5),abs(f.y-.53));
			vec2 size=modern?vec2(.368,.27):(old?vec2(.208,.354):vec2(.265,.247));
			if(f.y>.94) c*=.93;
			if(q.x<size.x+.044 && f.y>.111 && f.y<.53+size.y)c*=.78;
			if(q.x<size.x+.033 && q.y<size.y+.035){
				c=mix(c,old ? vec3(.38,.294,.215) : vec3(.859,.837,.79),.91);
				if(q.x<size.x && q.y<size.y){
					float reflection=.61+.17*sin((wall.x+wall.y*.32)*.17);
					c=mix(vec3(.101,.143,.171),vec3(.25,.36,.434),reflection*seed+f.y*.35);
					polish=.22;
					if(far_detail>.001){
						vec3 reflected=sky_glass(reflect(incident,wn),1.78);
						c=mix(c,reflected,far_detail*.29);
						emission+=reflected*far_detail*.102;
					}
					if(q.x>size.x-.025 && f.x<.5 || f.y>.53+size.y-.029)c*=.49;
					float drape=step(.73,fract((f.x+seed)*9.1))*.106;
					if(seed<.48 && q.x>size.x*(.47+seed*.68)){
						c=mix(c,vec3(.679,.622,.52)-drape,.64);
					}
					if(seed<.32){
						c=mix(c,vec3(.93,.68,.36),night);
						emission+=night*vec3(.98,.56,.27)*(.5+seed);
					}
					if(q.x<.011 || f.y>.64 && f.y<.656){
						c=old ? vec3(.345,.289,.24) : vec3(.743,.738,.706);
						emission*=.06;
					}
					float shutter=seed>.56?(seed-.56)*1.23:0.;
					if(f.y>.53+size.y-shutter){
						c=vec3(.91,.878,.82)*(.85+.093*step(.44,fract(f.y*29.)));
						emission=vec3(0.);
					}
				}
			}
			if(q.x<size.x+.06 && abs(f.y-(.53-size.y-.045))<.018)c=vec3(.867,.806,.705);
		}
	}else if(k==5){
		vec2 st=abs(wn.y)>.535?g:wall;
		c*=.396+1.67*material(st*.237,5.).r;
	}else if(k==6 || k==12){
		c*=.45+.99*material(g*.061,9.).r+.13*noise2(g*.033);
		c*=.46+1.33*material(g*.361,8.).g;
		if(k==12)c*=.951+.057*sin(g.x*2.3+g.y*.7);
	}else if(k==7 || k==14 || k==15){
		emission=c*(k==7?night*.89:.44+night*.54);
	}else if(k==8){
		vec3 light=sky_glass(reflect(incident,wn),1.54);
		c=mix(c,light,.276);
		c*=.86+.15*fract(wall.x*.25);
		emission=light*.194+c*night*.31;
		polish=.183;
	}else if(k>=30 && k<=37){
		// Shop displays are inset. A restrained view-dependent offset moves the
		// shelves behind the real mouldings when walking past the glass.
		float layer=float(k-30);
		vec2 quadrant=vec2(mod(layer,2.),mod(floor(layer*.5),2.));
		vec2 drift=vec2(dot(incident.xz,tangent),-incident.y);
		float facing=clamp(-dot(incident,wn),0.,1.);
		vec2 box_uv=clamp(UV*.78+.11+drift*.116,vec2(.02),vec2(.98));
		vec3 inside=material((quadrant+box_uv)*.5,16.+floor(layer*.25));
		vec3 reflected=sky_glass(reflect(incident,wn),1.35);
		float edge=pow(1.-facing,3.);
		float trim=smoothstep(.0,.08,min(min(UV.y,1.-UV.y),min(UV.x,1.-UV.x)));
		vec3 scene=inside*vec3(.91,.929,.946)*(.63+.37*trim);
		float glow=k==36?.38:.69;
		c=mix(scene*.53,reflected,.138+.248*edge);
		emission=scene*(.326+night*glow)*(.981-.34*edge)+reflected*(.097+.138*edge);
		polish=.13;
	}else if(k==50 || k==51){
		// Coordinates in metres. Crossed wires open up to reveal what is behind.
		vec2 repeat_uv=(k==50)?vec2(UV.x*6.2,0.):vec2(UV.x+UV.y,UV.x-UV.y)*8.;
		vec2 f=abs(fract(repeat_uv)-.5);
		float gap=k==50?f.x:min(f.x,f.y);
		float edge=k==50?.091:.056;
		// Thin wires merge into the frame at a distance. Avoid a moiré curtain.
		if(gap>edge || -VERTEX.z>(k==50?72.:45.))discard;
		c*=.77+.28*(1.-gap/edge);
		polish=.36;
	}else if(k==48){
		// Skyline through diffusing polycarbonate over the covered gallery.
		vec3 daylight=sky_glass(normalize(vec3(incident.x,abs(incident.y)+.4,incident.z)),2.35);
		vec3 transmittance=c*(.55+daylight*.64);
		emission=transmittance*mix(.79,.13,night);
		c*=.47;
		polish=.22;
	}else if(k==49){
		// Honed stone paving. The joints follow the axis of the gallery.
		vec2 local=g-vec2(5876.4,-2124.5);
		vec2 uv=vec2(dot(local,vec2(.97665,-.21481)),dot(local,vec2(.21481,.97665)));
		c*=.72+.65*material(uv*.35,4.).r;
		c*=1.-.205*grid(uv/.5,.009)*far_detail;
		c*=1.-.38*smoothstep(8.9,10.38,abs(uv.x))*smoothstep(5.5,6.3,abs(uv.y));
		emission=c*(.136+.16*night);
		polish=.253;
	}else if(k==38){
		// Slate shingles over the pavilion and lantern roof.
		vec2 st=wall*vec2(4.,5.6);
		st.x+=step(.5,fract(st.y*.5))*.5;
		c*=.853+.243*hash(floor(st));
		c*=1.-grid(st,.022)*far_detail*.39;
		polish=.514-.316*wetness;
	}else if(k==39){
		float slat=fract(wall.y*13.);
		c*=.85+.22*slat-.28*step(.89,slat);
		c*=.813+.217*material(wall/3.5,4.).g;
		polish=.58;
	}else if(k==40){
		// Light transmission on the underside of the canvas.
		n=wn.y<0.?-wn:wn;
		float grain=material(wall*.69,4.).g;
		c*=.77+.22*grain+.076*noise2(g*2.7);
		emission=c*(.122-.115*night);
		polish=.966;
	}else if(k>=42 && k<=47){
		// 13 s green, 2 s amber, one second all-red before the other bank.
		// Keep the cycle synchronised with Navigation.light_state().
		float phase=mod(clock+(k>=45?16.:0.),32.);
		int active_lamp=phase<13.?0:phase<15.?1:2;
		bool on_lamp=(k-42)%3==active_lamp;
		emission=on_lamp?c*1.17:vec3(0.);
		c*=on_lamp?.84:.19;
		polish=.31;
	}else if(k==41){
		float foam=noise2(vec2(p.y*11.+clock*5.7,p.x*11.+p.z*7.));
		emission=sky_glass(reflect(incident,n),2.)*(.18+foam*.25);
		c*=.32+foam*.49;
		polish=.156;
	}else if(k==9){
		vec2 p1=g*vec2(.64,1.71)+vec2(clock*.13,clock*.061);
		vec2 b=material(p1*.54,12.).rg*2.-1.;
		vec2 ripple=vec2(noise2(p1),noise2(g*vec2(1.4,2.1)-clock*.42));
		n=normalize(wn+vec3(b.x,0.,b.y)*.186+vec3(ripple.x-.5,0.,ripple.y-.5)*.177);
		vec3 reflected=sky_glass(reflect(incident,n),2.97);
		float fresnel=pow(1.-clamp(abs(dot(n,incident)),0.,1.),3.);
		c*=.65+.19*ripple.x;
		emission=reflected*mix(.18,.62,fresnel);
		polish=.174;
	}else if(k==10 || k==11 || k==25){
		vec2 st=abs(wn.y)>.75?g:wall;
		c*=k==10?.921+.14*noise2(g*3.2):k==25?.237+material(st/3.68,11.).g*1.98:.442+material(st/2.86,10.).g*1.08;
	}else if(k==13){
		c*=.55+1.14*material(UV/2.4,15.).g;
	}else if(k==17){
		c*=.81+.16*step(.3,fract(wall.x*2.8));
		c*=.815+.344*material(wall*.17,4.).g;
	}
	// Keep the fictional aeroclub and sports pitches independent of aerial imagery.
	if ((k==12 || k==6 || k==11) && wn.y>.92 && p.y<.001 &&
		(g.x<310. || g.x>1272. || g.y<554. || g.y>2510.)){
		vec3 ortho=survey(g);
		float altitude=smoothstep(12.,109.,CAMERA_POSITION_WORLD.y-p.y);
		float dist=smoothstep(52.,280.,length(CAMERA_POSITION_WORLD-p));
		float blend=max(altitude,dist*.64);
		vec3 tint=clamp(ortho*1.45+.32,vec3(.69),vec3(1.23));
		c=mix(c*tint,ortho*(.88+.4*noise2(g*.022)),blend*.94);
	}
	// The central skylight and sign lighting bounce onto the two arcades.
	if(g.x>5854. && g.x<5899. && g.y>-2178. && g.y<-2071. && p.y<9.){
		vec2 local=g-vec2(5876.4,-2124.5);
		vec2 uv=abs(vec2(dot(local,vec2(.97665,-.21481)),dot(local,vec2(.21481,.97665))));
		float inside=(1.-smoothstep(10.24,10.55,uv.x))*(1.-smoothstep(49.4,51.35,uv.y));
		emission+=c*vec3(1.,.945,.862)*inside*(.121+.041*night);
	}
	c-=max(c-.72,vec3(0.))*.19*(1.-night);
	ALBEDO=OUTPUT_IS_SRGB?max(c,vec3(0.)):pow(max(c,vec3(0.)),vec3(2.2));
	NORMAL=normalize(mat3(VIEW_MATRIX)*n);
	EMISSION=emission;
	ROUGHNESS=polish;
	SPECULAR=.32;
}
